# screens/tools/seed_manager.py

from ui.screen import Screen
from ui.ui import *

from fonts.font16 import Font16
from fonts.font24 import Font24

from core.app_state import seed_store
from screens.tools.show_seed import ShowSeed


class SeedManager(Screen):

    def __init__(self, manager, inputs):

        self.manager = manager
        self.inputs = inputs

        self.selected = 0
        self.seeds = []

        self.refresh()

    def refresh(self):

        self.seeds = seed_store.list_seeds()

        if self.selected >= len(self.seeds):
            self.selected = max(0, len(self.seeds) - 1)

    def update(self):

        if self.inputs.up.pressed():

            if self.seeds:
                self.selected = (
                    self.selected - 1
                ) % len(self.seeds)

        if self.inputs.down.pressed():

            if self.seeds:
                self.selected = (
                    self.selected + 1
                ) % len(self.seeds)

        if self.inputs.a.pressed():

            if self.seeds:

                seed_id = self.seeds[
                    self.selected
                ]["id"]

                self.manager.push(
                    ShowSeed(
                        self.manager,
                        self.inputs,
                        seed_id
                    )
                )

            return

        if self.inputs.b.pressed():

            self.manager.pop()
            return

    def draw(self, lcd):

        lcd.fill(BLACK)

        Font24.draw_text(
            lcd,
            "SEEDS",
            8,
            4,
            YELLOW
        )

        lcd.hline(0, 34, 240, WHITE)

        # Refresh metadata
        self.refresh()

        count = len(self.seeds)

        lcd.text(
            "%d/10 LOADED" % count,
            8,
            43,
            GREEN
        )

        if not count:

            Font16.draw_text(
                lcd,
                "NO SEEDS",
                8,
                100,
                WHITE
            )

        else:

            visible = 5

            first = max(
                0,
                self.selected - visible + 1
            )

            first = min(
                first,
                max(0, count - visible)
            )

            y = 65

            for index in range(
                first,
                min(first + visible, count)
            ):

                seed = self.seeds[index]

                # Limit to 14 characters
                label = seed["label"].upper()[:14]

                color = (
                    YELLOW
                    if index == self.selected
                    else WHITE
                )

                Font16.draw_text(
                    lcd,
                    label,
                    4,
                    y,
                    color
                )

                fingerprint = (
                    seed["fingerprint"]
                    or "--------"
                )

                lcd.text(
                    "%d WORDS  %s" % (
                        seed["word_count"],
                        fingerprint
                    ),
                    8,
                    y + 17,
                    WHITE
                )

                y += 31

        lcd.hline(0, 199, 240, WHITE)

        lcd.text(
            "A=OPEN",
            8,
            207,
            WHITE
        )

        lcd.text(
            "B=BACK",
            8,
            223,
            YELLOW
        )

        lcd.show()