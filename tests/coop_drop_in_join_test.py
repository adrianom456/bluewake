# SPDX-License-Identifier: GPL-3.0-or-later
"""A player joins with an address and nothing else.

The join carries no session token and no player number: the server assigns the
lowest free slot, answers with it, and turns away a fifth player. These pin the
source contracts that make that safe, which the native
bluewake_coop_drop_in_admission_integration_test then exercises over a socket.
"""
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
CLIENT = (ROOT / "runtime/host/src/coop_client.c").read_text(encoding="utf-8")
SERVER = (ROOT / "windows/src/coop_server.c").read_text(encoding="utf-8")
PROTOCOL = (ROOT / "runtime/host/src/coop_protocol.h").read_text(encoding="utf-8")
MAIN = (ROOT / "runtime/host/src/main.c").read_text(encoding="utf-8")


class DropInJoinContract(unittest.TestCase):
    def test_sentinel_is_distinct_from_the_simulator_and_real_slots(self):
        self.assertIn("#define BLUEWAKE_COOP_ANY_SLOT 0xFEu", PROTOCOL)
        self.assertIn("#define BLUEWAKE_COOP_SIMULATOR_SLOT 0xFFu", PROTOCOL)
        self.assertIn("#define BLUEWAKE_COOP_PLAYERS 4u", PROTOCOL)

    def test_a_full_server_has_its_own_reject_reason(self):
        self.assertIn("BLUEWAKE_COOP_REJECT_SERVER_FULL = 7", PROTOCOL)
        self.assertIn("BLUEWAKE_COOP_REJECT_SERVER_FULL", SERVER)

    def test_player_and_server_share_one_default_port(self):
        self.assertIn("#define BLUEWAKE_COOP_DEFAULT_PORT", PROTOCOL)
        # Neither side may carry its own copy of the number.
        self.assertIn("kDefaultPort = BLUEWAKE_COOP_DEFAULT_PORT", SERVER)
        self.assertIn("BLUEWAKE_COOP_DEFAULT_PORT", MAIN)

    def test_only_the_address_is_required_to_join(self):
        # Port, slot and token are each optional; the address is what turns
        # co-op on, so a co-op build still starts as a single-player game.
        for setting in ("BLUEWAKE_COOP_PORT", "BLUEWAKE_COOP_SLOT",
                        "BLUEWAKE_COOP_TOKEN"):
            self.assertIn(setting, MAIN)
        self.assertIn("slot_given", MAIN)
        self.assertIn("token_given", MAIN)
        self.assertIn("port_given", MAIN)
        self.assertIn("BLUEWAKE_COOP_ANY_SLOT", MAIN)

    def test_a_tokenless_hello_is_admitted_but_a_wrong_token_is_not(self):
        self.assertIn("token_is_zero(hello.session_token)", SERVER)
        self.assertIn("offers_token", SERVER)
        # The match still runs for a client that did send one.
        self.assertIn("token_matches(hello.session_token, g_session_token)",
                      SERVER)

    def test_the_assigned_slot_is_settled_before_the_per_slot_outboxes_open(self):
        # The durable reward outboxes are named player-<slot>-...: opening them
        # before the slot is known gave every player on one PC slot 1's file.
        assign = CLIENT.index("g_slot = ready.slot;")
        beedle = CLIENT.index("client_beedle_outbox_open(g_slot")
        tbox = CLIENT.index("client_tbox_outbox_open(g_slot")
        self.assertLess(assign, beedle)
        self.assertLess(assign, tbox)

    def test_a_rejoin_returns_to_the_slot_the_server_gave(self):
        # The stored hello is what a reconnect replays, so it must carry the
        # assigned slot rather than ask for any free one a second time.
        self.assertIn("g_client_hello.slot = ready.slot;", CLIENT)

    def test_a_drop_in_player_has_one_identity_per_pc(self):
        # The server matches a rejoin on this identity to hand back the same
        # slot and its pending rewards, so it cannot be keyed by slot.
        self.assertIn("player-drop-in.identity", CLIENT)


if __name__ == "__main__":
    unittest.main()
