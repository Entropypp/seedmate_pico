# screens/tools/show_seed.py

from ui.screen import Screen
from ui.ui import *

from fonts.font16 import Font16
from fonts.font24 import Font24

from core.app_state import seed_store


class ShowSeed(Screen):

    def __init__(
        self,
        manager,
        inputs,
        seed_id
    ):

        self.manager = manager
        self.inputs = inputs

        self.seed_id = seed_id

        self.seed = seed_store.get(seed_id)

        if self.seed is None:
            raise ValueError("Seed not found")

        self.words = self.seed["words"]

        self.selected = 0

        # Hide words initially
        self.revealed = False

    def update(self):

        if self.inputs.up.pressed():

            self.selected = max(
                0,
                self.selected - 1
            )

        if self.inputs.down.pressed():

            self.selected = min(
                len(self.words) - 1,
                self.selected + 1
            )

        # X toggles mnemonic visibility
        if self.inputs.x.pressed():

            self.revealed = not self.revealed

        if self.inputs.b.pressed():

            self.revealed = False

            self.manager.pop()
            return

    def draw(self, lcd):

        lcd.fill(BLACK)

        Font24.draw_text(
            lcd,
            "SEED",
            8,
            4,
            YELLOW
        )

        lcd.text(
            "%d WORDS" % len(self.words),
            150,
            12,
            WHITE
        )

        lcd.hline(
            0,
            34,
            240,
            WHITE
        )

        fingerprint = (
            self.seed["fingerprint"]
            or "--------"
        )

        lcd.text(
            "FP: %s" % fingerprint,
            8,
            43,
            GREEN
        )

        # ----------------------------------
        # WORD LIST
        # ----------------------------------

        visible = 5

        first = max(
            0,
            self.selected - visible + 1
        )

        first = min(
            first,
            max(0, len(self.words) - visible)
        )

        y = 65

        for index in range(
            first,
            min(first + visible, len(self.words))
        ):

            if self.revealed:

                word = self.words[index].upper()

            else:

                word = "********"

            # 8px built-in font for index
            lcd.text(
                "%02d" % (index + 1),
                4,
                y + 4,
                WHITE
            )

            color = (
                YELLOW
                if index == self.selected
                else WHITE
            )

            Font16.draw_text(
                lcd,
                word[:12],
                32,
                y,
                color
            )

            y += 26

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
            "X=HIDE" if self.revealed else "X=REVEAL",
            8,
            207,
            YELLOW
        )

        lcd.text(
            "B=BACK",
            8,
            223,
            WHITE
        )

        lcd.show()