# SPDX-License-Identifier: GPL-3.0-or-later
"""BLUEWAKE_COOP_FAST_CLAIM polls faster while a world event is in flight.

The submitter of a world event cannot see it until the server has committed it
and the next exchange brings it back, and the game thread blocks on that for a
chest reward. At the ordinary 33 ms cadence that costs two or three cycles. The
switch shortens the cadence while an event is pending, and is off by default
because a higher exchange rate has not been measured on a real LAN.
"""
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
CLIENT = ROOT / "runtime/host/src/coop_client.c"


class FastClaimSwitch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = CLIENT.read_text(encoding="utf-8")

    def test_switch_is_read_from_the_environment(self):
        self.assertIn('getenv("BLUEWAKE_COOP_FAST_CLAIM")', self.source)

    def test_switch_is_off_unless_set_to_one(self):
        # Anything other than exactly "1" leaves the ordinary cadence alone, so
        # an empty or stray value cannot quietly raise the exchange rate.
        guard = re.search(
            r'getenv\("BLUEWAKE_COOP_FAST_CLAIM"\);\s*'
            r'g_world_event_fast_claim_enabled\s*=\s*'
            r'setting != NULL && strcmp\(setting, "1"\) == 0;',
            self.source)
        self.assertIsNotNone(
            guard, "the switch must be enabled only by the exact value 1")

    def test_the_two_cadences_are_named_and_ordered(self):
        ordinary = re.search(
            r'#define BLUEWAKE_COOP_EXCHANGE_POLL_MS (\d+)u', self.source)
        fast = re.search(
            r'#define BLUEWAKE_COOP_FAST_CLAIM_POLL_MS (\d+)u', self.source)
        self.assertIsNotNone(ordinary)
        self.assertIsNotNone(fast)
        self.assertEqual(int(ordinary.group(1)), 33,
                         "the ordinary cadence must stay 33 ms")
        self.assertGreater(int(fast.group(1)), 0)
        self.assertLess(int(fast.group(1)), int(ordinary.group(1)),
                        "the fast cadence must be shorter than the ordinary one")

    def test_the_faster_cadence_needs_both_the_switch_and_a_pending_event(self):
        # Neither condition alone may shorten the sleep: the switch off keeps
        # the ordinary cadence, and an idle client does not poll faster for
        # nothing.
        block = re.search(
            r'unsigned poll_ms = BLUEWAKE_COOP_EXCHANGE_POLL_MS;\s*'
            r'if \(client_world_event_fast_claim_enabled\(\)\) \{\s*'
            r'mailbox_lock\(\);\s*'
            r'const bool event_in_flight = g_pending_world_event_count != 0u;\s*'
            r'mailbox_unlock\(\);\s*'
            r'if \(event_in_flight\)\s*'
            r'poll_ms = BLUEWAKE_COOP_FAST_CLAIM_POLL_MS;',
            self.source)
        self.assertIsNotNone(
            block,
            "the faster cadence must require the switch and an in-flight event")

    def test_the_pending_count_is_read_under_the_mailbox_lock(self):
        # g_pending_world_event_count is owned by the mailbox lock; reading it
        # unlocked from the network thread would race the game thread's submit.
        read = re.search(
            r'mailbox_lock\(\);\s*'
            r'const bool event_in_flight = g_pending_world_event_count != 0u;\s*'
            r'mailbox_unlock\(\);',
            self.source)
        self.assertIsNotNone(read)

    def test_the_sleep_uses_the_chosen_cadence_on_both_platforms(self):
        # Windows and POSIX must both honour the cadence that was chosen, or the
        # switch would do nothing on one of them.
        self.assertIn("Sleep(poll_ms);", self.source)
        self.assertIn("(long)poll_ms * 1000000L", self.source)

    def test_the_player_worker_no_longer_hard_codes_the_cadence(self):
        # The player network worker is the one whose frame a chest blocks. It is
        # the loop that ends with ++g_next_frame, and its sleep has to be the
        # chosen poll_ms rather than a literal 33 ms.
        worker_tail = re.search(
            r'\+\+g_next_frame;\s*\}(?P<tail>.{0,600}?)\n    \}', self.source,
            re.DOTALL)
        self.assertIsNotNone(worker_tail, "could not find the player worker loop")
        tail = worker_tail.group("tail")
        self.assertIn("poll_ms", tail)
        self.assertNotIn("Sleep(33u)", tail)

    def test_the_simulator_worker_is_left_alone(self):
        # The switch is about a player's own blocked frame. A headless
        # simulator has no game thread waiting on it, so its cadence stays put.
        self.assertEqual(
            self.source.count("poll_ms = BLUEWAKE_COOP_FAST_CLAIM_POLL_MS;"), 1)


if __name__ == "__main__":
    unittest.main()
