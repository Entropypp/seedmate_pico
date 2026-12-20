# screens/tools/word_picker.py

from ui.screen import Screen
from ui.ui import *

from fonts.font16 import Font16
from fonts.font24 import Font24

from data.word_index import WORD_INDEX
from crypto.bip39_checksum import final_word_candidates


LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

MAX_VISIBLE = 3
LIST_Y = 124
ROW_HEIGHT = 22


class WordPicker(Screen):

    def __init__(
        self,
        manager,
        inputs,
        callback=None,
        word_number=1,
        word_total=24,
        previous_words=None
    ):

        self.manager = manager
        self.inputs = inputs
        self.callback = callback

        self.word_number = word_number
        self.word_total = word_total

        self.cursor = 0
        self.prefix = ["_", "_", "_", "_"]

        self.matches = []
        self.selected_match = 0
        self.selected_word = None

        self.letter_cache = {}

        # Checksum mode ONLY for final word
        self.is_final_word = (
            word_total in (12, 24)
            and word_number == word_total
        )

        self.valid_words = None

        if self.is_final_word:

            if previous_words is None:
                raise ValueError(
                    "Final word requires previous_words"
                )

            if len(previous_words) != word_total - 1:
                raise ValueError(
                    "Incorrect previous word count"
                )

            # Only calculate checksum candidates
            # for word 12 or 24.
            self.valid_words = sorted(
                final_word_candidates(previous_words)
            )

        self.update_matches()

    # ----------------------------------
    # PREFIX
    # ----------------------------------

    def get_prefix(self):

        result = ""

        for char in self.prefix:

            if char == "_":
                break

            result += char

        return result.lower()

    # ----------------------------------
    # AVAILABLE LETTERS
    # ----------------------------------

    def available_letters(self):

        # First letter
        if self.cursor == 0:

            if self.is_final_word:

                return "".join(sorted(set(
                    word[0].upper()
                    for word in self.valid_words
                )))

            return LETTERS

        prefix = "".join(
            self.prefix[:self.cursor]
        ).lower()

        if "_" in prefix:
            return ""

        if prefix in self.letter_cache:
            return self.letter_cache[prefix]

        available = set()

        if self.is_final_word:

            # Only checksum-valid words
            for word in self.valid_words:

                if (
                    len(word) > self.cursor
                    and word.startswith(prefix)
                ):

                    available.add(
                        word[self.cursor].upper()
                    )

        else:

            # Normal BIP39 prefix index
            for key in WORD_INDEX:

                if (
                    len(key) > self.cursor
                    and key.startswith(prefix)
                ):

                    available.add(
                        key[self.cursor].upper()
                    )

        result = "".join(sorted(available))

        self.letter_cache[prefix] = result

        return result

    # ----------------------------------
    # LETTER SELECTION
    # ----------------------------------

    def change_letter(self, direction):

        available = self.available_letters()

        if not available:
            return

        current = self.prefix[self.cursor]

        if current not in available:

            index = (
                0 if direction > 0
                else len(available) - 1
            )

        else:

            index = (
                available.index(current)
                + direction
            ) % len(available)

        self.prefix[self.cursor] = available[index]

        # Clear subsequent letters
        for i in range(self.cursor + 1, 4):
            self.prefix[i] = "_"

        self.update_matches()

    def letter_up(self):
        self.change_letter(1)

    def letter_down(self):
        self.change_letter(-1)

    # ----------------------------------
    # WORD MATCHING
    # ----------------------------------

    def update_matches(self, preferred_word=None):

        prefix = self.get_prefix()

        self.matches = []
        self.selected_match = 0
        self.selected_word = None

        if self.is_final_word:

            # Final word: checksum candidates only
            self.matches = [
                word
                for word in self.valid_words
                if word.startswith(prefix)
            ]

        else:

            # Normal words: full BIP39 index
            if not prefix:
                return

            if len(prefix) == 4:

                word = WORD_INDEX.get(prefix)

                if word:
                    self.matches = [word]

            else:

                for key, word in WORD_INDEX.items():

                    if key.startswith(prefix):
                        self.matches.append(word)

        self.matches.sort()

        if preferred_word in self.matches:

            self.selected_match = (
                self.matches.index(preferred_word)
            )

        self.update_selected_word()

    # ----------------------------------
    # SELECTED WORD
    # ----------------------------------

    def update_selected_word(self):

        if not self.matches:

            self.selected_word = None
            self.selected_match = 0
            return

        self.selected_match %= len(self.matches)

        self.selected_word = self.matches[
            self.selected_match
        ]

    # ----------------------------------
    # WORD NAVIGATION
    # ----------------------------------

    def next_word(self):

        if not self.matches:
            return

        self.selected_match = (
            self.selected_match + 1
        ) % len(self.matches)

        self.update_selected_word()

    def previous_word(self):

        if not self.matches:
            return

        self.selected_match = (
            self.selected_match - 1
        ) % len(self.matches)

        self.update_selected_word()

    # ----------------------------------
    # CURSOR NAVIGATION
    # ----------------------------------

    def move_right(self):

        if self.cursor >= 3:
            return

        if self.prefix[self.cursor] == "_":
            return

        word = self.selected_word

        if word is None:
            return

        next_cursor = self.cursor + 1

        if len(word) <= next_cursor:
            return

        self.cursor = next_cursor

        available = self.available_letters()

        predicted = word[self.cursor].upper()

        if predicted in available:

            self.prefix[self.cursor] = predicted

        elif available:

            self.prefix[self.cursor] = available[0]

        else:

            self.cursor -= 1
            return

        # Clear remaining positions
        for i in range(self.cursor + 1, 4):
            self.prefix[i] = "_"

        self.update_matches(
            preferred_word=word
        )

    def move_left(self):

        if self.cursor > 0:
            self.cursor -= 1

    # ----------------------------------
    # ACCEPT WORD
    # ----------------------------------

    def accept_word(self):

        if not self.selected_word:
            return

        word = self.selected_word
        callback = self.callback

        # Additional protection:
        # final word must be checksum-valid.
        if self.is_final_word:

            if word not in self.valid_words:
                return

        # Remove picker BEFORE callback.
        # RestoreSeed can then open the next
        # picker without stack problems.
        self.manager.pop()

        if callback:
            callback(word)

    # ----------------------------------
    # INPUT
    # ----------------------------------

    def update(self):

        if self.inputs.up.pressed():
            self.letter_up()
            return

        if self.inputs.down.pressed():
            self.letter_down()
            return

        if self.inputs.right.pressed():
            self.move_right()
            return

        if self.inputs.left.pressed():
            self.move_left()
            return

        # Y = next matching word
        if self.inputs.y.pressed():
            self.next_word()
            return

        # X = previous matching word
        if self.inputs.x.pressed():
            self.previous_word()
            return

        if self.inputs.a.pressed():
            self.accept_word()
            return

        if self.inputs.center.pressed():
            self.accept_word()
            return

        if self.inputs.b.pressed():
            self.manager.pop()
            return

    # ----------------------------------
    # DRAW
    # ----------------------------------

    def draw(self, lcd):

        lcd.fill(BLACK)

        # Header
        Font24.draw_text(
            lcd,
            "WORD",
            8,
            4,
            YELLOW
        )

        counter = "%02d/%02d" % (
            self.word_number,
            self.word_total
        )

        lcd.text(
            counter,
            185,
            12,
            WHITE
        )

        lcd.hline(
            0,
            34,
            240,
            WHITE
        )

        # Current prefix
        Font24.draw_text(
            lcd,
            "".join(self.prefix),
            10,
            45,
            GREEN
        )

        # Cursor underline
        cursor_x = 10 + self.cursor * 24

        lcd.hline(
            cursor_x,
            73,
            20,
            YELLOW
        )

        # Available letters
        available = self.available_letters()

        if self.is_final_word:
            heading = "CHECKSUM LETTERS:"
        else:
            heading = "VALID LETTERS:"

        lcd.text(
            heading,
            8,
            85,
            YELLOW
        )

        lcd.text(
            available,
            8,
            98,
            WHITE
        )

        lcd.hline(
            0,
            114,
            240,
            WHITE
        )

        # ----------------------------------
        # MATCHING WORDS
        # ----------------------------------

        total = len(self.matches)

        if total:

            # Keep selected word visible
            first = max(
                0,
                self.selected_match - MAX_VISIBLE + 1
            )

            first = min(
                first,
                max(0, total - MAX_VISIBLE)
            )

            end = min(
                first + MAX_VISIBLE,
                total
            )

            y = LIST_Y

            for index in range(first, end):

                word = self.matches[index]

                if index == self.selected_match:

                    lcd.fill_rect(
                        0,
                        y - 2,
                        240,
                        19,
                        YELLOW
                    )

                    color = BLACK

                else:

                    color = WHITE

                Font16.draw_text(
                    lcd,
                    word.upper()[:14],
                    4,
                    y,
                    color
                )

                y += ROW_HEIGHT

        # ----------------------------------
        # MATCH COUNTER
        # ----------------------------------

        if total:

            status = "%d/%d" % (
                self.selected_match + 1,
                total
            )

            lcd.text(
                status,
                190,
                194,
                GREEN
            )

        # ----------------------------------
        # FOOTER
        # ----------------------------------

        lcd.hline(
            0,
            199,
            240,
            WHITE
        )

        lcd.text(
            "Y=NEXT X=PREV",
            8,
            205,
            WHITE
        )

        lcd.text(
            "A=OK B=BACK",
            8,
            221,
            YELLOW
        )

        lcd.show()