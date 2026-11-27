import contextlib
import io
import runpy
import unittest
from itertools import product
from unittest.mock import patch

import main


class DetermineWinnerTests(unittest.TestCase):
    def test_all_matchups(self):
        expected = {
            "rock": {
                "rock": "tie",
                "paper": "computer",
                "scissors": "player",
                "lizard": "player",
                "spock": "computer",
            },
            "paper": {
                "rock": "player",
                "paper": "tie",
                "scissors": "computer",
                "lizard": "computer",
                "spock": "player",
            },
            "scissors": {
                "rock": "computer",
                "paper": "player",
                "scissors": "tie",
                "lizard": "player",
                "spock": "computer",
            },
            "lizard": {
                "rock": "computer",
                "paper": "player",
                "scissors": "computer",
                "lizard": "tie",
                "spock": "player",
            },
            "spock": {
                "rock": "player",
                "paper": "computer",
                "scissors": "player",
                "lizard": "computer",
                "spock": "tie",
            },
        }

        for player, computer in product(main.CHOICES, repeat=2):
            with self.subTest(player=player, computer=computer):
                self.assertEqual(
                    main.determine_winner(player, computer),
                    expected[player][computer],
                )


class PlayerChoiceTests(unittest.TestCase):
    def test_numbered_choices(self):
        for number, expected_choice in enumerate(main.CHOICES, start=1):
            with self.subTest(number=number):
                output = io.StringIO()
                with patch("builtins.input", return_value=str(number)):
                    with contextlib.redirect_stdout(output):
                        choice = main.get_player_choice()
                self.assertEqual(choice, expected_choice)
                self.assertIn("Choose your option:", output.getvalue())
                self.assertIn(f"{number}.  {expected_choice.capitalize()}", output.getvalue())

    def test_names_and_shortcuts(self):
        inputs_and_choices = {
            " r ": "rock",
            "P": "paper",
            "s": "scissors",
            "L": "lizard",
            " Spock ": "spock",
        }
        for answer, expected_choice in inputs_and_choices.items():
            with self.subTest(answer=answer):
                with patch("builtins.input", return_value=answer):
                    with contextlib.redirect_stdout(io.StringIO()):
                        self.assertEqual(main.get_player_choice(), expected_choice)

    def test_invalid_choices_retry(self):
        output = io.StringIO()
        with patch("builtins.input", side_effect=["0", "6", "dragon", "2"]):
            with contextlib.redirect_stdout(output):
                choice = main.get_player_choice()

        self.assertEqual(choice, "paper")
        for invalid in ("0", "6", "dragon"):
            self.assertIn(f"'{invalid}' is not a valid choice.", output.getvalue())

    def test_quit_commands(self):
        for command in ("q", "quit", "exit"):
            with self.subTest(command=command):
                with patch("builtins.input", return_value=command):
                    with contextlib.redirect_stdout(io.StringIO()):
                        self.assertIsNone(main.get_player_choice())


class MainTests(unittest.TestCase):
    def test_reports_player_win(self):
        output = io.StringIO()
        with (
            patch.object(main, "get_player_choice", side_effect=["rock", None]),
            patch.object(main.random, "choice", return_value="scissors"),
            contextlib.redirect_stdout(output),
        ):
            main.main()

        self.assertIn("You win! Rock beats scissors.", output.getvalue())
        self.assertIn("Final score - You: 1, Computer: 0, Ties: 0", output.getvalue())

    def test_reports_computer_win(self):
        output = io.StringIO()
        with (
            patch.object(main, "get_player_choice", side_effect=["rock", None]),
            patch.object(main.random, "choice", return_value="paper"),
            contextlib.redirect_stdout(output),
        ):
            main.main()

        self.assertIn("You lose! Paper beats rock.", output.getvalue())
        self.assertIn("Final score - You: 0, Computer: 1, Ties: 0", output.getvalue())

    def test_reports_tie(self):
        output = io.StringIO()
        with (
            patch.object(main, "get_player_choice", side_effect=["spock", None]),
            patch.object(main.random, "choice", return_value="spock"),
            contextlib.redirect_stdout(output),
        ):
            main.main()

        self.assertIn("It's a tie!", output.getvalue())
        self.assertIn("Final score - You: 0, Computer: 0, Ties: 1", output.getvalue())

    def test_keyboard_and_input_interruptions_exit_cleanly(self):
        for interruption in (EOFError, KeyboardInterrupt):
            with self.subTest(interruption=interruption):
                output = io.StringIO()
                with (
                    patch.object(main, "get_player_choice", side_effect=interruption),
                    contextlib.redirect_stdout(output),
                ):
                    main.main()

                self.assertIn("Final score - You: 0, Computer: 0, Ties: 0", output.getvalue())
                self.assertIn("Thanks for playing!", output.getvalue())

    def test_module_entry_point(self):
        output = io.StringIO()
        with (
            patch("builtins.input", return_value="q"),
            contextlib.redirect_stdout(output),
        ):
            runpy.run_module("main", run_name="__main__")

        self.assertIn("Welcome to Rock, Paper, Scissors!", output.getvalue())
        self.assertIn("Thanks for playing!", output.getvalue())


if __name__ == "__main__":
    unittest.main()
