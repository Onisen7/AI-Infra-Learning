from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "examples"))
from lexer import Token, lex


class LexerTests(unittest.TestCase):
    def test_walkthrough_tokens(self):
        tokens = lex("2 + 3 * 4")
        self.assertEqual([token.kind for token in tokens], ["INTEGER", "+", "INTEGER", "*", "INTEGER", "EOF"])
        self.assertEqual([token.start for token in tokens], [0, 2, 4, 6, 8, 9])

    def test_identifier_and_multidigit_integer_have_separate_spans(self):
        text = "tile_2 - 105"
        tokens = lex(text)
        self.assertEqual(tokens[:3], [
            Token("NAME", "tile_2", 0, 6, 1, 1),
            Token("-", "-", 7, 8, 1, 8),
            Token("INTEGER", "105", 9, 12, 1, 10),
        ])
        for token in tokens:
            self.assertEqual(text[token.start:token.end], token.text)

    def test_empty_and_multiline_locations(self):
        self.assertEqual(lex(""), [Token("EOF", "", 0, 0, 1, 1)])
        self.assertEqual(lex("3\n  * 4")[1], Token("*", "*", 4, 5, 2, 3))

    def test_bad_character_is_reported_at_its_source_position(self):
        with self.assertRaisesRegex(ValueError, r"line 2, column 2.*@"):
            lex("2+\n @4")


if __name__ == "__main__":
    unittest.main()
