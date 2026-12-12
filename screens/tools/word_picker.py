# screens/tools/word_picker.py

from ui.screen import Screen
from ui.ui import *

from fonts.font16 import Font16
from fonts.font24 import Font24

from data.word_index import WORD_INDEX


LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

MAX_SUGGESTIONS = 5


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
        self.callback = callback

        self.word_number = word_number
        self.word_total = word_total

        self.cursor = 0
        self.prefix = ["_", "_", "_", "_"]

        self.matches = []
        self.selected_word = None

        self.letter_cache = {}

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

        if self.cursor == 0:
            return LETTERS

        prefix = "".join(
            self.prefix[:self.cursor]
        ).lower()

        if "_" in prefix:
            return ""

        if prefix in self.letter_cache:
            return self.letter_cache[prefix]

        available = set()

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

            if direction > 0:
                index = 0
            else:
                index = len(available) - 1

        else:

            index = (
                available.index(current)
                + direction
            ) % len(available)

        self.prefix[self.cursor] = available[index]

        # Reset subsequent letters
        for i in range(self.cursor + 1, 4):
            self.prefix[i] = "_"

        self.update_matches()

    def letter_up(self):
        self.change_letter(1)

    def letter_down(self):
        self.change_letter(-1)

    # ----------------------------------
    # CURSOR NAVIGATION
    # ----------------------------------

    def move_right(self):

        if self.cursor >= 3:
            return

        if self.prefix[self.cursor] == "_":
            return

        old_cursor = self.cursor

        self.cursor += 1

        available = self.available_letters()

        if not available:
            self.cursor = old_cursor
            return

        if self.prefix[self.cursor] not in available:
            self.prefix[self.cursor] = available[0]

        self.update_matches()

    def move_left(self):

        if self.cursor > 0:
            self.cursor -= 1

    # ----------------------------------
    # WORD MATCHING
    # ----------------------------------

    def update_matches(self):

        prefix = self.get_prefix()

        self.matches = []
        self.selected_word = None

        if not prefix:
            return

        # Exact four-letter lookup
        if len(prefix) == 4:

            word = WORD_INDEX.get(prefix)

            if word:
                self.selected_word = word
                self.matches = [word.upper()]

            return

        # Partial prefix lookup
        count = 0
        unique_word = None

        for key, word in WORD_INDEX.items():

            if key.startswith(prefix):

                count += 1
                unique_word = word

                if len(self.matches) < MAX_SUGGESTIONS:
                    self.matches.append(word.upper())

        # Allow accepting a unique prefix
        if count == 1:
            self.selected_word = unique_word

    # ----------------------------------
    # ACCEPT WORD
    # ----------------------------------

    def accept_word(self):

        if not self.selected_word:
            return

        word = self.selected_word
        callback = self.callback

        # Remove picker before callback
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

        # Word number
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

        # Divider
        lcd.hline(
            0,
            34,
            240,
            WHITE
        )

        # Current prefix
        prefix_text = "".join(self.prefix)

        Font24.draw_text(
            lcd,
            prefix_text,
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

        lcd.text(
            "VALID NEXT:",
            8,
            85,
            YELLOW
        )

        lcd.text(
            available[:26],
            8,
            98,
            WHITE
        )

        # Divider
        lcd.hline(
            0,
            114,
            240,
            WHITE
        )

        # Matching words
        y = 122

        for word in self.matches:

            Font16.draw_text(
                lcd,
                word[:14],
                4,
                y,
                WHITE
            )

            y += 20

        # Footer
        if self.selected_word:

            lcd.text(
                "A=SELECT  B=BACK",
                8,
                228,
                GREEN
            )

        else:

            lcd.text(
                "UP/DN LETTER  B=BACK",
                8,
                228,
                YELLOW
            )

        lcd.show()