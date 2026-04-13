# D&D Initiative Tracker

**By Dec (with engineering support from Dad)**

A terminal-based initiative tracker for Dungeons & Dragons. Handles turn
order, round counting, and status effects with timed durations.

---

## What You Need

- **Python 3.10+** (we use `list[...]` type hints that need 3.10 or newer)
- That's it — no external libraries, no `pip install` required

### Check your Python version

```bash
python3 --version
```

If it says 3.10 or higher, you're good. If you're on a school computer and
it says 3.9 or lower, ask your teacher — they may have a newer version
installed at a different path.

---

## How to Run

```bash
python3 initiative_tracker.py
```

The program will ask you to enter combatant names and initiative rolls, then
drop you into a turn loop where you can cycle turns, add status effects, and
see the current order.

### Commands during combat

| Key | What it does                          |
|-----|---------------------------------------|
| `n` | Advance to the next combatant's turn  |
| `e` | Add a status effect to someone        |
| `s` | Show the full initiative order        |
| `q` | Quit the tracker                      |

---

## How to Run the Test

```bash
python3 test_tracker.py
```

Or if you have `pytest` installed:

```bash
python3 -m pytest test_tracker.py -v
```

You should see `All checks passed` (or green output from pytest).

---

## Status Effect Duration Types

1. **Number of rounds** — counts down each time that combatant's turn starts.
   A 1-round effect expires at the *start* of their next turn.
2. **Until start of next turn** — wears off the moment their next turn begins.
3. **Until end of next turn** — wears off after their next turn ends.

---

## Common Challenges

### "python3 is not recognized"
You might need to use `python` instead of `python3` on Windows. Or Python
isn't installed / isn't on your PATH. Download it from https://python.org.

### "SyntaxError" on the type hints
You're running a Python version older than 3.10. The `list[...]` syntax
(lowercase) was added in 3.10. Upgrade Python or ask your teacher.

### The initiative order looks wrong
Higher initiative goes first (just like D&D). Ties are broken by entry
order — whoever you typed first goes first. If you need to break ties
with a roll-off, just give the winner a 1-point higher initiative.

### Unicode characters look weird
The program uses a few Unicode symbols (▸, ✦, ⚔, etc.) for readability.
If your terminal shows boxes instead, it's a font issue — the logic still
works fine. On Windows, try Windows Terminal instead of the old cmd.exe.

---

## Project Structure

```
initiative_tracker.py   ← the whole program (one file)
test_tracker.py         ← one test to prove it works
README.md               ← you're reading it
```

---

## For the Teacher

This project demonstrates:
- **Dataclasses** for clean data modeling without boilerplate
- **Composition** — `Tracker` owns a list of `Combatant`s, each owns `StatusEffect`s
- **Separation of concerns** — data logic in classes, I/O in helper functions
- **Type hints** throughout for clarity
- **A simple automated test** that validates core behavior without manual input

All code is standard-library Python 3 with no dependencies.
