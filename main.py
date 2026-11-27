# Write a rock, paper, scissors game
# import random module
import random

CHOICES = ("rock", "paper", "scissors", "lizard", "spock")
# Each choice beats the two choices in its value.
BEATS = {
    "rock": ("scissors", "lizard"),
    "paper": ("rock", "spock"),
    "scissors": ("paper", "lizard"),
    "lizard": ("spock", "paper"),
    "spock": ("scissors", "rock"),
}
SHORTCUTS = {"r": "rock", "p": "paper", "s": "scissors", "l": "lizard"}


def determine_winner(player, computer):
    """Return 'tie', 'player' or 'computer' for the given pair of choices."""
    if player == computer:
        return "tie"
    return "player" if computer in BEATS[player] else "computer"


def get_player_choice():
    """Prompt until the player enters a valid choice. Return None to quit."""
    while True:
        print("Choose your option:")
        for number, choice in enumerate(CHOICES, start=1):
            print(f"{number}.  {choice.capitalize()}")
        print("q.  Quit")
        answer = input("Enter a number or choice: ").strip().lower()
        if answer in ("q", "quit", "exit"):
            return None
        if answer.isdigit() and 1 <= int(answer) <= len(CHOICES):
            choice = CHOICES[int(answer) - 1]
        else:
            choice = SHORTCUTS.get(answer, answer)
        if choice in CHOICES:
            return choice
        print(f"'{answer}' is not a valid choice. Please try again.")


# define main function that handles all the logic
def main():
    print("Welcome to Rock, Paper, Scissors!")
    scores = {"player": 0, "computer": 0, "tie": 0}

    while True:
        try:
            player = get_player_choice()
        except (EOFError, KeyboardInterrupt):
            print()
            player = None
        if player is None:
            break

        computer = random.choice(CHOICES)
        print(f"You chose {player}, the computer chose {computer}.")

        result = determine_winner(player, computer)
        scores[result] += 1
        if result == "tie":
            print("It's a tie!")
        elif result == "player":
            print(f"You win! {player.capitalize()} beats {computer}.")
        else:
            print(f"You lose! {computer.capitalize()} beats {player}.")
        print()

    print(
        f"Final score - You: {scores['player']}, "
        f"Computer: {scores['computer']}, Ties: {scores['tie']}"
    )
    print("Thanks for playing!")


# call main function
if __name__ == "__main__":
    main()
