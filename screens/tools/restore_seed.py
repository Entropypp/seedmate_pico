# screens/tools/restore_seed.py

from ui.screen import Screen
from ui.ui import *

from screens.tools.word_picker import WordPicker

from fonts.font16 import Font16
from fonts.font24 import Font24


class RestoreSeed(Screen):

    def __init__(
        self,
        manager,
        inputs,
        word_count=24,
        callback=None
    ):

        self.manager = manager
        self.inputs = inputs
        self.callback = callback

        if word_count not in (12, 24):
            raise ValueError("word_count must be 12 or 24")

        self.word_count = word_count
        self.words = []

        self.completed = False

        # Open picker after this screen
        # has been pushed onto the stack.
        self._picker_pending = True

    # -----------------------------------
    # WORD PICKER
    # -----------------------------------

    def launch_picker(self):

        next_word = len(self.words) + 1

        self.manager.push(
            WordPicker(
                self.manager,
                self.inputs,
                callback=self.word_selected,
                word_number=next_word,
                word_total=self.word_count,
                previous_words=self.words[:]
            )
        )

    # -----------------------------------
    # WORD SELECTED CALLBACK
    # -----------------------------------

    def word_selected(self, word):

        if self.completed:
            return

        self.words.append(word)

        if len(self.words) >= self.word_count:

            self.seed_complete()

        else:

            self.launch_picker()

    # -----------------------------------
    # SEED COMPLETE
    # -----------------------------------

    def seed_complete(self):

        self.completed = True

        # IMPORTANT:
        # Checksum verification is not
        # implemented yet.
        #
        # Do not treat the phrase as valid
        # until its BIP39 checksum passes.

        # Do not print seed words over USB.

    # -----------------------------------
    # INPUT
    # -----------------------------------

    def update(self):

        # Launch the first picker once
        # RestoreSeed is on the stack.

        if self._picker_pending:

            self._picker_pending = False

            self.launch_picker()

            return

        # Completed phrase
        if self.completed:

            if self.inputs.a.pressed():

                if self.callback:

                    self.callback(
                        self.words[:]
                    )

                self.manager.pop()

                return

            if self.inputs.b.pressed():

                self.manager.pop()

                return

            return

        # B exits restore workflow
        if self.inputs.b.pressed():

            self.manager.pop()

            return

        # Resume picker if this screen
        # becomes active again.
        if len(self.words) < self.word_count:

            self.launch_picker()

    # -----------------------------------
    # DRAW
    # -----------------------------------

    def draw(self, lcd):

        lcd.fill(BLACK)

        # Header
        Font24.draw_text(
            lcd,
            "RESTORE",
            4,
            4,
            YELLOW
        )

        lcd.hline(
            0,
            34,
            240,
            WHITE
        )

        # Progress
        progress = "%02d/%02d" % (
            len(self.words),
            self.word_count
        )

        Font16.draw_text(
            lcd,
            progress,
            4,
            48,
            GREEN
        )

        # -----------------------------------
        # COMPLETED
        # -----------------------------------

        if self.completed:

            Font16.draw_text(
                lcd,
                "ENTRY DONE",
                4,
                90,
                GREEN
            )

            lcd.text(
                "CHECKSUM NOT VERIFIED",
                8,
                135,
                YELLOW
            )

            lcd.text(
                "A=CONTINUE",
                8,
                205,
                WHITE
            )

            lcd.text(
                "B=BACK",
                8,
                220,
                WHITE
            )

            lcd.show()

            return

        # -----------------------------------
        # RECENT WORDS
        # -----------------------------------

        y = 80

        # Display only recent entries
        for word in self.words[-5:]:

            # 16px characters can occupy
            # significant screen width.
            display_word = word.upper()[:14]

            Font16.draw_text(
                lcd,
                display_word,
                4,
                y,
                WHITE
            )

            y += 22

        # Footer
        lcd.text(
            "B=BACK",
            8,
            225,
            YELLOW
        )

        lcd.show()