# screens/tools/word_picker.py

from ui.screen import Screen

from fonts.font16 import Font16
from fonts.font24 import Font24

from data.word_index import WORD_INDEX

from ui.ui import *

LETTERS = "_ABCDEFGHIJKLMNOPQRSTUVWXYZ"


class WordPicker(Screen):

    def __init__(
        self,
        manager,
        inputs,
        callback=None,
        word_number=1,
        word_total=24
    ):

        self.manager = manager
        self.inputs = inputs

        #
        # Called when a word is accepted
        #
        self.callback = callback

        self.word_number = word_number
        self.word_total = word_total

        self.cursor = 0

        self.prefix = [
            "_",
            "_",
            "_",
            "_"
        ]

        self.matches = []

        self.selected_word = None

        self.update_matches()

    def get_prefix(self):

        return "".join(
            self.prefix
        ).replace(
            "_",
            ""
        ).lower()

    def accept_word(self):

        if not self.selected_word:
            return

        if self.callback:

            self.callback(
                self.selected_word
            )

        self.manager.pop()

    def update_matches(self):

        prefix = self.get_prefix()

        self.matches = []

        self.selected_word = None

        #
        # Nothing entered
        #

        if not prefix:
            return

        #
        # Exact 4-letter lookup
        #

        if len(prefix) == 4:

            word = WORD_INDEX.get(
                prefix
            )

            if word:

                self.selected_word = word

                self.matches = [
                    word.upper()
                ]

            return

        #
        # Partial lookup
        #

        count = 0

        for key, word in WORD_INDEX.items():

            if key.startswith(
                prefix
            ):

                self.matches.append(
                    word.upper()
                )

                count += 1

                if count >= 5:
                    break

    def letter_up(self):

        current = self.prefix[
            self.cursor
        ]

        idx = LETTERS.index(
            current
        )

        idx = (
            idx + 1
        ) % len(LETTERS)

        self.prefix[
            self.cursor
        ] = LETTERS[idx]

        self.update_matches()

    def letter_down(self):

        current = self.prefix[
            self.cursor
        ]

        idx = LETTERS.index(
            current
        )

        idx = (
            idx - 1
        ) % len(LETTERS)

        self.prefix[
            self.cursor
        ] = LETTERS[idx]

        self.update_matches()

    def update(self):

        #
        # Change letter
        #

        if self.inputs.up.pressed():

            self.letter_up()

        if self.inputs.down.pressed():

            self.letter_down()

        #
        # Move cursor
        #

        if self.inputs.left.pressed():

            if self.cursor > 0:

                self.cursor -= 1

        if self.inputs.right.pressed():

            if self.cursor < 3:

                self.cursor += 1

        #
        # Accept word
        #

        if self.inputs.a.pressed():

            self.accept_word()

        #
        # Fast accept
        #

        if self.inputs.center.pressed():

            self.accept_word()

        #
        # Back
        #

        if self.inputs.b.pressed():

            self.manager.pop()

    def draw(self, lcd):

        lcd.fill(BLACK)

        #
        # Header
        #

        Font24.draw_text(
            lcd,
            "WORD",
            8,
            4,
            YELLOW
        )

        Font16.draw_text(
            lcd,
            "%02d/%02d" %
            (
                self.word_number,
                self.word_total
            ),
            150,
            10,
            WHITE
        )

        lcd.hline(
            0,
            34,
            240,
            WHITE
        )

        #
        # Current prefix
        #

        prefix = "".join(
            self.prefix
        )

        Font24.draw_text(
            lcd,
            prefix,
            10,
            45,
            GREEN
        )

        #
        # Cursor underline
        #

        cursor_x = (
            10 +
            (
                self.cursor * 24
            )
        )

        lcd.hline(
            cursor_x,
            72,
            20,
            YELLOW
        )

        #
        # Candidate words
        #

        y = 95

        for word in self.matches:

            Font16.draw_text(
                lcd,
                word,
                4,
                y,
                WHITE
            )

            y += 22

        #
        # Ready-to-select indicator
        #

        if self.selected_word:

            lcd.fill_rect(
                0,
                205,
                240,
                35,
                GREEN
            )

            Font16.draw_text(
                lcd,
                self.selected_word.upper(),
                4,
                210,
                BLACK
            )

        lcd.show()