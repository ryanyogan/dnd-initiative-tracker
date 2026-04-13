# test_tracker.py
# These are tests for the initiative tracker.
# A "test" is just a function that checks whether the program is doing the right thing.
# If something goes wrong, the assert line will crash and tell you what failed.
#
# Run with:  uv run pytest -v
# Or just:   uv run pytest

# import the classes we wrote so we can use them in the tests
from dnd_tracker.initiative_tracker import Tracker, StatusEffect


# this is our one big test function
# pytest will find it automatically because the name starts with "test_"
def test_turn_order_and_round_advancement():

    # -----------------------------------------------------------------------
    # Step 1: Set up a tracker and add three combatants OUT of order on purpose.
    # We want to make sure the tracker sorts them correctly (highest init first).
    # -----------------------------------------------------------------------

    # make a brand new tracker
    tracker = Tracker()

    # add a goblin with initiative 8 -- this should end up LAST
    tracker.add_combatant("Goblin", 8)

    # add a paladin with initiative 15 -- this should end up SECOND
    tracker.add_combatant("Paladin", 15)

    # add a rogue with initiative 20 -- this should end up FIRST
    tracker.add_combatant("Rogue", 20)

    # now build a plain list of just the names in the order the tracker has them
    names = []  # start empty
    for combatant in tracker.combatants:
        names.append(combatant.name)  # add each name to the list

    # check that the order is correct: Rogue (20) > Paladin (15) > Goblin (8)
    assert names == ["Rogue", "Paladin", "Goblin"], "Sort is wrong, got: " + str(names)

    # -----------------------------------------------------------------------
    # Step 2: Check that we're starting on Round 1 with Rogue going first.
    # -----------------------------------------------------------------------

    # make sure we're on round 1 at the start
    assert tracker.round_number == 1, "Should start on round 1"

    # make sure it's Rogue's turn (index 0 = first in the sorted list)
    assert tracker.current_combatant().name == "Rogue", "Rogue should go first"

    # -----------------------------------------------------------------------
    # Step 3: Add a 1-round poison to the Paladin and check it shows up.
    # -----------------------------------------------------------------------

    # combatants[1] is the Paladin (second in the sorted list)
    poison = StatusEffect("Poisoned", "rounds", 1)  # make a 1-round poison effect
    tracker.combatants[1].add_effect(poison)  # put it on the Paladin

    # make sure the Paladin now has exactly 1 effect
    assert len(tracker.combatants[1].effects) == 1, "Paladin should have 1 effect"

    # -----------------------------------------------------------------------
    # Step 4: Advance the turn from Rogue to Paladin.
    # At the START of Paladin's turn, the 1-round poison should tick down to 0
    # and get removed automatically.
    # -----------------------------------------------------------------------

    # move to the next turn (Rogue's turn ends, Paladin's turn starts)
    tracker.next_turn()

    # check that it's now Paladin's turn
    assert tracker.current_combatant().name == "Paladin", "Should be Paladin's turn now"

    # the poison had 1 round left -- it ticked at the start of Paladin's turn
    # so it should be gone now (0 effects left)
    assert len(tracker.combatants[1].effects) == 0, "Poison should have expired by now"

    # -----------------------------------------------------------------------
    # Step 5: Advance to Goblin's turn. We're still on Round 1.
    # -----------------------------------------------------------------------

    # move to the next turn (Paladin's turn ends, Goblin's turn starts)
    tracker.next_turn()

    # check that it's Goblin's turn
    assert tracker.current_combatant().name == "Goblin", "Should be Goblin's turn now"

    # we haven't gone through everyone yet so we should still be on round 1
    assert tracker.round_number == 1, "Should still be round 1"

    # -----------------------------------------------------------------------
    # Step 6: Advance past Goblin. This wraps around back to Rogue.
    # That means everyone has gone, so it should now be Round 2.
    # -----------------------------------------------------------------------

    # move to the next turn (Goblin's turn ends, wraps back to Rogue)
    tracker.next_turn()

    # check that we wrapped back to Rogue
    assert tracker.current_combatant().name == "Rogue", (
        "Should have wrapped back to Rogue"
    )

    # check that the round counter went up to 2
    assert tracker.round_number == 2, "Should be round 2 now, got: " + str(
        tracker.round_number
    )

    # if we got here without any assert crashing, everything passed!
    print("  All checks passed. Nice work, Dec.")
