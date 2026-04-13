# initiative_tracker.py
# D&D Initiative Tracker -- by Dec (with a little help from Dad)
#
# This program keeps track of who goes when in a D&D fight.
# You type in all the players and monsters, and it sorts them
# by their initiative roll. Then you press n to go to the next turn,
# e to add a status effect, s to see the order, or q to quit.


# -----------------------------------------------------------------------
# StatusEffect class
# A status effect is something like "Poisoned" or "Blessed" that is
# on a character for a certain amount of time.
# -----------------------------------------------------------------------

class StatusEffect:

    # this runs when you do StatusEffect("Poisoned", "rounds", 2)
    # name is what the effect is called
    # duration_type is "rounds", "start", or "end"
    # rounds_left is how many rounds it has left (only used if duration_type is "rounds")
    def __init__(self, name, duration_type, rounds_left=0):
        self.name = name                   # save the name so we can use it later
        self.duration_type = duration_type # save whether it lasts rounds, until start, or until end
        self.rounds_left = rounds_left     # save how many rounds are left (might be 0 if not rounds-based)

    # this gives back a string that describes the effect in a readable way
    # like "Poisoned (2 rounds left)" or "Blessed (until start of next turn)"
    def describe(self):
        # check if this effect lasts a certain number of rounds
        if self.duration_type == "rounds":
            # figure out whether to say "round" or "rounds" (plural)
            if self.rounds_left == 1:
                round_word = "rnd"   # just one round, no s
            else:
                round_word = "rnds"  # more than one, add s

            # put it all together into one string
            description = self.name + " (" + str(self.rounds_left) + " " + round_word + " left)"
            return description

        # check if this effect lasts until the start of the next turn
        if self.duration_type == "start":
            return self.name + " (until start of next turn)"

        # if we got here it must be "end", so it lasts until the end of the next turn
        return self.name + " (until end of next turn)"


# -----------------------------------------------------------------------
# Combatant class
# A combatant is any creature in the fight -- player or monster.
# Each one has a name, an initiative roll, and a list of status effects.
# -----------------------------------------------------------------------

class Combatant:

    # this runs when you do Combatant("Goblin", 8)
    # name is who this is, initiative is their roll
    def __init__(self, name, initiative):
        self.name = name             # save the name
        self.initiative = initiative # save the initiative roll number
        self.effects = []            # start with an empty list of status effects

    # this adds a new status effect to this combatant
    def add_effect(self, effect):
        # just stick it on the end of the list
        self.effects.append(effect)

    # this is called at the start or end of a turn to update all the effects
    # event should be "start" or "end" depending on which part of the turn it is
    # it returns a list of messages about effects that wore off
    def tick_effects(self, event):
        expired_messages = []  # we'll collect messages about things that expired
        still_active = []      # we'll collect effects that are still going

        # go through every effect one at a time
        for fx in self.effects:

            # if this effect lasts "until start of next turn" and it's now the start of a turn
            # then it wears off right now
            if fx.duration_type == "start" and event == "start":
                # add a message saying it ended
                expired_messages.append("  ✦ " + fx.name + " has ended on " + self.name)
                # don't add it to still_active, so it gets removed
                continue  # skip to the next effect in the loop

            # if this effect lasts "until end of next turn" and it's now the end of a turn
            # then it wears off right now
            if fx.duration_type == "end" and event == "end":
                # add a message saying it ended
                expired_messages.append("  ✦ " + fx.name + " has ended on " + self.name)
                # don't add it to still_active, so it gets removed
                continue  # skip to the next effect in the loop

            # if this effect counts down by rounds, tick it down at the start of a turn
            if fx.duration_type == "rounds" and event == "start":
                fx.rounds_left = fx.rounds_left - 1  # one fewer round remaining

                # check if it ran out of rounds
                if fx.rounds_left <= 0:
                    # add a message saying it ended
                    expired_messages.append("  ✦ " + fx.name + " has ended on " + self.name)
                    # don't add it to still_active
                    continue  # skip to the next effect in the loop

            # if we got here the effect is still going, so keep it
            still_active.append(fx)

        # replace the old effects list with only the ones still active
        self.effects = still_active

        # give back the list of expiry messages so whoever called this can print them
        return expired_messages


# -----------------------------------------------------------------------
# Tracker class
# This is the main thing that runs the whole fight.
# It holds the list of combatants, tracks whose turn it is,
# and counts what round we're on.
# -----------------------------------------------------------------------

class Tracker:

    # set up a fresh tracker with no combatants
    def __init__(self):
        self.combatants = []     # empty list -- we'll fill it before combat starts
        self.current_index = 0   # index 0 means it's the first person's turn
        self.round_number = 1    # we start on round 1

    # add one combatant to the fight, then re-sort everyone by initiative
    def add_combatant(self, name, initiative):
        # make a new Combatant object and stick it in the list
        new_combatant = Combatant(name, initiative)
        self.combatants.append(new_combatant)

        # now we need to sort the list so highest initiative is first
        # we do a simple bubble sort here -- swap neighbors until everything is in order
        # we loop len-1 times because each full pass bubbles the smallest to the end
        for i in range(len(self.combatants) - 1):
            for j in range(len(self.combatants) - 1 - i):
                # if the person at j has a LOWER initiative than the person after them, swap
                if self.combatants[j].initiative < self.combatants[j + 1].initiative:
                    # store one temporarily so we don't lose it during the swap
                    temp = self.combatants[j]
                    self.combatants[j] = self.combatants[j + 1]
                    self.combatants[j + 1] = temp

    # returns whoever's turn it currently is
    def current_combatant(self):
        # current_index tells us the position in the list
        return self.combatants[self.current_index]

    # move on to the next person's turn
    # returns a list of messages (like "Poisoned has ended on Goblin")
    def next_turn(self):
        messages = []  # start with an empty list of messages

        # first handle any end-of-turn effects for the person whose turn is ending
        end_messages = self.current_combatant().tick_effects("end")
        # add those messages to our list one by one
        for msg in end_messages:
            messages.append(msg)

        # move to the next person
        # add 1 to current_index, but if we go past the end, wrap back to 0
        self.current_index = self.current_index + 1
        if self.current_index >= len(self.combatants):
            self.current_index = 0  # wrap around to the start of the list

        # if we wrapped back to index 0, a full round just finished
        if self.current_index == 0:
            self.round_number = self.round_number + 1  # tick up the round counter
            # print a big divider so it's obvious a new round started
            messages.append("")
            messages.append("========================================")
            messages.append("  ⚔  Round " + str(self.round_number) + " begins!")
            messages.append("========================================")

        # now handle any start-of-turn effects for the person whose turn is starting
        start_messages = self.current_combatant().tick_effects("start")
        # add those messages to our list one by one
        for msg in start_messages:
            messages.append(msg)

        # hand all the messages back so main() can print them
        return messages

    # print the full list of who's in the fight and whose turn it is
    def show_order(self):
        print("")  # blank line before the list looks nicer
        print("-- Round " + str(self.round_number) + " --")

        # go through every combatant in order
        for i in range(len(self.combatants)):
            c = self.combatants[i]  # grab the combatant at position i

            # put an arrow next to whoever's turn it is right now
            if i == self.current_index:
                marker = "▸ "  # this person is active
            else:
                marker = "  "  # not their turn yet

            # build up the text for any status effects they have
            effects_text = ""
            if len(c.effects) > 0:
                # build a comma-separated string of effect descriptions
                effect_parts = []
                for fx in c.effects:
                    effect_parts.append(fx.describe())  # get the readable description

                # join them all with ", " between each one
                effects_string = ", ".join(effect_parts)
                effects_text = "  |  " + effects_string  # add a separator before the effects

            # print the line for this combatant
            print("  " + marker + c.name + "  init " + str(c.initiative) + effects_text)

        print("")  # blank line after the list


# -----------------------------------------------------------------------
# Helper functions
# These are little functions that help with user input
# -----------------------------------------------------------------------

# keep asking the user for a number until they actually type a number
def read_int(prompt):
    while True:  # loop forever until we get a good answer
        answer = input(prompt)  # ask the question
        try:
            # try to convert what they typed into an integer
            number = int(answer)
            return number  # it worked! give back the number
        except ValueError:
            # int() threw an error because it wasn't a number
            print("  That's not a number, try again.")


# walk the user through adding a status effect to one of the combatants
def add_effect_prompt(tracker):
    print("")
    print("Who gets the effect?")

    # show a numbered list of everyone in the fight
    for i in range(len(tracker.combatants)):
        # i + 1 so the list starts at 1 instead of 0 (friendlier for the user)
        print("  " + str(i + 1) + ". " + tracker.combatants[i].name)

    # ask which number they want
    choice = read_int("Enter number: ")
    choice = choice - 1  # subtract 1 to convert back to a 0-based index

    # make sure the number they typed is actually in the list
    if choice < 0 or choice >= len(tracker.combatants):
        print("  Invalid choice.")
        return  # bail out of this function early

    # grab the combatant they picked
    target = tracker.combatants[choice]

    # ask what the effect is called
    effect_name = input("Effect name (e.g. Poisoned): ")
    effect_name = effect_name.strip()  # remove any extra spaces they might have typed

    # ask how long it lasts
    print("Duration type:")
    print("  1. Number of rounds")
    print("  2. Until start of their next turn")
    print("  3. Until end of their next turn")
    dur_choice = read_int("Enter 1/2/3: ")

    # create the right kind of StatusEffect based on what they picked
    if dur_choice == 1:
        # round-based -- ask how many rounds
        rounds = read_int("How many rounds? ")
        new_effect = StatusEffect(effect_name, "rounds", rounds)  # make the effect
        target.add_effect(new_effect)                             # add it to the target

    elif dur_choice == 2:
        # lasts until the start of their next turn
        new_effect = StatusEffect(effect_name, "start")  # make the effect (rounds_left stays 0)
        target.add_effect(new_effect)                    # add it to the target

    elif dur_choice == 3:
        # lasts until the end of their next turn
        new_effect = StatusEffect(effect_name, "end")  # make the effect
        target.add_effect(new_effect)                  # add it to the target

    else:
        # they typed something other than 1, 2, or 3
        print("  Invalid choice, skipping.")
        return  # bail out early

    # let them know it worked
    print("  ✓ Added '" + effect_name + "' to " + target.name)


# -----------------------------------------------------------------------
# Main function -- this is where the program actually starts
# -----------------------------------------------------------------------

def main():
    # print a welcome banner
    print("======================================")
    print("   D&D Initiative Tracker -- Dec Ed.  ")
    print("======================================")
    print("")

    # make a new Tracker to hold everything
    tracker = Tracker()

    # ask how many people/monsters are in the fight
    count = read_int("How many combatants? ")

    # loop that many times to get each combatant's info
    for i in range(count):
        print("")
        print("  Combatant " + str(i + 1) + ":")  # i+1 so it shows 1, 2, 3... not 0, 1, 2...
        name = input("    Name: ")
        name = name.strip()              # remove extra spaces
        init = read_int("    Initiative roll: ")
        tracker.add_combatant(name, init)  # add them to the tracker

    # show the starting order before the first turn
    tracker.show_order()

    # this is the main game loop -- it keeps going until the user quits
    while True:
        # figure out whose turn it is right now
        active = tracker.current_combatant()
        print("  ▸ It is " + active.name + "'s turn.")

        # show the menu of things the user can do
        print("    [n] Next turn")
        print("    [e] Add a status effect")
        print("    [s] Show initiative order")
        print("    [q] Quit")

        # get their input and make it lowercase so N and n both work
        action = input("    > ")
        action = action.strip().lower()

        if action == "n":
            # advance to the next turn and get any messages back
            messages = tracker.next_turn()

            # print each message (like "Poisoned has ended on Goblin")
            for msg in messages:
                print(msg)

            # show whose turn it is now
            active = tracker.current_combatant()
            print("")
            print("  ▸ It is now " + active.name + "'s turn.")

        elif action == "e":
            # let them add a status effect to someone
            add_effect_prompt(tracker)

        elif action == "s":
            # show the full initiative order
            tracker.show_order()

        elif action == "q":
            # they want to quit
            print("")
            print("  Good game, Dec. Pack up your dice.")
            break  # break out of the while loop, which ends the program

        else:
            # they typed something we don't recognize
            print("  Unknown command, try n/e/s/q.")


# this makes sure main() only runs when you run THIS file directly
# if someone imports this file to use in tests, main() won't run automatically
if __name__ == "__main__":
    main()
