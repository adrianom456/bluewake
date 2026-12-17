# Co-op

Two to four players in one Wind Waker world, on one PC or across a LAN. Each
player brings their own save; the world — rocks, chests, rupees, enemies, keys
and the shared progress behind them — is kept by a server everybody joins.

Co-op is off unless a player is given a server address, so a co-op build still
starts as an ordinary single-player game.

## Running it

Start the server once, anywhere on the network, and leave the window open:

```
BlueWakeServer.exe
```

It listens on TCP 24680 and prints the addresses it can be reached on. Pass a
port to use another one (`BlueWakeServer.exe 27800`).

Then start each player with the server's address:

```
set BLUEWAKE_COOP_ADDRESS=127.0.0.1
BlueWake.exe
```

A built package carries both as double-clickable scripts: `HOST_COOP.bat` starts
the server, and `JOIN_COOP.bat` joins one — on this PC by default, or
`JOIN_COOP.bat 192.168.1.20` for another. Two players on one PC run
`JOIN_COOP.bat` twice.

That is the whole join. There is no token to copy and no player number to pick:
the first four players to arrive get a slot, each keeps it across a
disconnect and rejoin, and a fifth player is turned away with "the server is
full". Players come and go while the others keep playing.

## Settings

Everything but the address is optional.

| Setting | Default | What it does |
| --- | --- | --- |
| `BLUEWAKE_COOP_ADDRESS` | unset (co-op off) | The server's address. Setting it is what turns co-op on. |
| `BLUEWAKE_COOP_PORT` | 24680 | The server's port, when it was given one. |
| `BLUEWAKE_COOP_SLOT` | any free slot | Pins this player to slot 1-4 instead of taking the next free one. |
| `BLUEWAKE_COOP_TOKEN` | unset (no token) | Closes the session: set it on every player to the token the server printed, and only those players are admitted. |
| `BLUEWAKE_COOP_RENDER_CLONES` | 1 | Draws the other players. `0` leaves them invisible. |
| `BLUEWAKE_COOP_FAST_CLAIM` | unset (off) | `1` shortens the chest-claim hitch. See below. |

A session with no token is reachable by anyone who can reach the port, which is
what you want on your own machine or a home network. Use a token when the
server's port is reachable from somewhere you do not control.

## Seeing the other players

Remote players are drawn by the `coop_render` option in the `betterww` mod, so
the module has to be built with that option present. The server refuses to admit
a player whose build does not match the rest of the session ("Client
build/settings do not match the session"), so every PC needs the same module,
app and mod options — the same build, not merely the same version number.

## When a join is refused

The server says why, and the player's log repeats it:

- **the server is full** — all four slots are taken. Someone has to leave.
- **Client build/settings do not match the session** — a different module, app,
  disc, mod or option set. Use the same build everywhere.
- **starting memory-card file does not match the session** — the save this
  campaign was started from is not the one this player brought.
- **player slot has pending rewards from a different PC identity** — that slot
  is holding an unfinished reward for another PC. Let that PC rejoin, or start
  a fresh session.
- **session token does not match the server** — the server was given a token and
  this player's `BLUEWAKE_COOP_TOKEN` is different or unset.

## When something will not be picked up

A rupee or a dropped item that bobs in place instead of being collected is a
pickup whose grant is being held: the player asked the server for the item and
the answer it is waiting for has not arrived, or arrived for a different item.
Run that player with

```
set BLUEWAKE_COOP_TRACE=1
```

and collect the session log. Each attempt prints a line per hook call:

```
[coop-pickup-hook] decision=N phase=N reward-depth=N ...
[coop-pickup-reject] reason=... actor=0x... live-item=N
```

`decision` is the action the pickup state machine chose, and `phase` is where
the transaction stands (waiting, rewarding, finalizing, committed, cancelled).
A run of `decision` values that never reaches the grant says which check is
turning it down, which is the thing worth reporting — the item number the hook
saw, the phase it was in, and whether a reservation came back at all.

## When one player runs rougher than another

Run `PLAYER_PROFILE_ALL.bat` in place of `JOIN_COOP.bat` for the player that
feels worse. It joins the same way with three opt-in profilers turned on
(`BLUEWAKE_COOP_PROFILE_TICK`, `_EXCHANGE` and `_ACTOR_INDEX`), each printing a
line a second: where the co-op tick's time goes, how long the frame exchange
with the server waits, and what the actor index costs. Running it for one player
and plain `JOIN_COOP.bat` for the other is what separates a cost both players
pay from one only a single client pays.

One hitch is already known. Opening a chest waits for the server to confirm the
claim before the reward is granted, and the player who opened it blocks on that
wait. The claim cannot come back faster than the client exchanges with the
server, which it does every 33 ms, and it takes two or three of those cycles —
so roughly 66-100 ms, or two or three dropped frames at 30 fps. The 1500 ms in
the code is only the ceiling before the claim is given up on, not the usual
cost; seeing a full 1500 ms means the server never answered.

`BLUEWAKE_COOP_FAST_CLAIM=1` shortens it: while any world event is waiting to
come back, the client exchanges every 8 ms instead of 33 ms, which cuts the
chest hitch to well under a frame. It is off by default because it raises the
exchange rate, and that has only been measured on one PC over loopback, not on
a real LAN where the extra traffic has to cross a network. Turn it on for one
player and leave it off for the other to see what it is worth.

Removing the wait altogether needs the chest flow moved onto the pickup state
machine the other rewards already use. That is not done: a chest reward is
granted once and a refusal costs the item, so the claim cannot simply be
answered with "not yet".

## What is tested, and on what

The co-op protocol, the server's admission and world state, and the pickup
transactions are covered by host tests that run on every build
(`ctest -R coop` in the Windows app build, and
`python -m unittest discover -s tests -p "coop_*.py"`). Those run the real
server binary over loopback, but they are not a substitute for playing: a build
that passes them has not been shown to play well. Say what was played, and on
what hardware.
