#restore_seed.py
from ui.screen import Screen

from screens.tools.word_picker import WordPicker

from fonts.font16 import Font16
from fonts.font24 import Font24

from ui.ui import *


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

        self.word_count = word_count

        self.words = []

        self.launch_picker()

    #
    # Picker workflow
    #

    def launch_picker(self):

        self.manager.push(

            WordPicker(
                self.manager,
                self.inputs,
                callback=self.word_selected,
                word_number=len(
                    self.words
                ) + 1,
                word_total=self.word_count
            )

        )

    def word_selected(
        self,
        word
    ):

        self.words.append(
            word
        )

        #
        # Done?
        #

        if len(
            self.words
        ) >= self.word_count:

            self.seed_complete()

        else:

            self.launch_picker()

    #
    # Completion
    #

    def seed_complete(self):

        print(
            "SEED COMPLETE"
        )

        print(
            self.words
        )

        #
        # notify caller
        #

        if self.callback:

            self.callback(
                self.words
            )

        #
        # close restore screen
        #

        self.manager.pop()

    #
    # UI
    #

    def update(self):

        if self.inputs.b.pressed():

            self.manager.pop()

    def draw(self, lcd):

        lcd.fill(BLACK)

        #
        # title
        #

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

        #
        # progress
        #

        Font16.draw_text(
            lcd,
            (
                "%d/%d WORDS"
                % (
                    len(
                        self.words
                    ),
                    self.word_count
                )
            ),
            4,
            50,
            GREEN
        )

        #
        # recent words
        #

        y = 80

        recent = self.words[-5:]

        for word in recent:

            Font16.draw_text(
                lcd,
                word.upper(),
                4,
                y,
                WHITE
            )

            y += 20

        #
        # footer
        #

        Font16.draw_text(
            lcd,
            "B=BACK",
            4,
            220,
            YELLOW
        )

        lcd.show()