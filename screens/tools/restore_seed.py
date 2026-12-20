# screens/tools/restore_seed.py

from ui.screen import Screen
from ui.ui import *

from screens.tools.word_picker import WordPicker

from fonts.font16 import Font16
from fonts.font24 import Font24

from crypto.bip39_checksum import final_word_candidates
from crypto.fingerprints import master_fingerprint

from core.app_state import seed_store


class RestoreSeed(Screen):

    def __init__(
        self,
        manager,
        inputs,
        word_count=24,
        callback=None
    ):

        if word_count not in (12, 24):
            raise ValueError("Expected 12 or 24 words")

        self.manager = manager
        self.inputs = inputs
        self.callback = callback

        self.word_count = word_count
        self.words = []

        self.completed = False
        self.checksum_valid = False

        self.seed_id = None
        self.fingerprint = None
        self.save_error = None

        # Screen lifecycle
        self._picker_pending = True

        # Processing state
        self.processing = False
        self.processing_drawn = False

    # -----------------------------------
    # WORD PICKER
    # -----------------------------------

    def launch_picker(self):

        # Never launch another picker once complete
        if (
            self.completed
            or self.processing
            or len(self.words) >= self.word_count
        ):
            return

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

        if self.completed or self.processing:
            return

        if len(self.words) >= self.word_count:
            return

        self.words.append(word.lower())

        # Final word accepted
        if len(self.words) == self.word_count:

            self.processing = True
            self.processing_drawn = False
            return

        # Continue collecting words
        self.launch_picker()

    # -----------------------------------
    # VERIFY AND SAVE
    # -----------------------------------

    def seed_complete(self):

        self.checksum_valid = False
        self.seed_id = None
        self.fingerprint = None
        self.save_error = None

        # Require complete mnemonic
        if len(self.words) != self.word_count:

            self.save_error = "INCOMPLETE SEED"
            self.completed = True
            return

        # -----------------------------------
        # CHECKSUM VALIDATION
        # -----------------------------------

        try:

            candidates = final_word_candidates(
                self.words[:-1]
            )

            self.checksum_valid = (
                self.words[-1] in candidates
            )

        except (ValueError, IndexError):

            self.checksum_valid = False

        if not self.checksum_valid:

            self.save_error = "INVALID CHECKSUM"
            self.completed = True
            return

        # -----------------------------------
        # CAPACITY CHECK
        # -----------------------------------

        if seed_store.is_full():

            self.save_error = "SEED STORE FULL"
            self.completed = True
            return

        # -----------------------------------
        # FINGERPRINT CALCULATION
        # -----------------------------------

        try:

            self.fingerprint = master_fingerprint(
                self.words,
                passphrase=""
            )

        except Exception as e:

            self.save_error = "FINGERPRINT FAILED"
            self.completed = True

            # Diagnostic only.
            # Never print mnemonic words.
            print(
                "Fingerprint error:",
                type(e).__name__
            )

            return

        # -----------------------------------
        # SAVE SEED
        # -----------------------------------

        try:

            self.seed_id = seed_store.add(
                self.words,
                fingerprint=self.fingerprint,
                origin="restored"
            )

        except Exception as e:

            self.save_error = "SAVE FAILED"
            self.completed = True

            print(
                "SeedStore error:",
                type(e).__name__
            )

            return

        # -----------------------------------
        # SUCCESS
        # -----------------------------------

        self.completed = True
        self.save_error = None

    # -----------------------------------
    # INPUT
    # -----------------------------------

    def update(self):

        # First picker
        if self._picker_pending:

            self._picker_pending = False
            self.launch_picker()
            return

        # Waiting for calculation screen to render
        if self.processing:

            if not self.processing_drawn:
                return

            self.processing = False
            self.seed_complete()
            return

        # Completed
        if self.completed:

            if self.inputs.b.pressed():
                self.manager.pop()

            return

        # Exit workflow
        if self.inputs.b.pressed():
            self.manager.pop()
            return

        # Resume picker only when incomplete
        if len(self.words) < self.word_count:
            self.launch_picker()
            return
    # -----------------------------------
    # DRAW
    # -----------------------------------

    def draw(self, lcd):

        lcd.fill(BLACK)

        # -----------------------------------
        # HEADER
        # -----------------------------------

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

        # -----------------------------------
        # PROGRESS
        # -----------------------------------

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
        # PROCESSING
        # -----------------------------------

        if self.processing:

            lcd.text(
                "CALCULATING...",
                8,
                100,
                YELLOW
            )

            lcd.text(
                "PLEASE WAIT",
                8,
                120,
                WHITE
            )

            lcd.show()

            self.processing_drawn = True
            return

        # -----------------------------------
        # COMPLETED
        # -----------------------------------

        if self.completed:

            if not self.checksum_valid:

                lcd.text(
                    "INVALID CHECKSUM",
                    8,
                    100,
                    YELLOW
                )

            elif self.save_error:

                lcd.text(
                    self.save_error,
                    8,
                    100,
                    YELLOW
                )

            elif self.seed_id is not None:

                Font16.draw_text(
                    lcd,
                    "SEED VERIFIED",
                    4,
                    90,
                    GREEN
                )

                lcd.text(
                    "SAVED IN RAM",
                    8,
                    125,
                    WHITE
                )

                lcd.text(
                    "ID: %d" % self.seed_id,
                    8,
                    145,
                    WHITE
                )

                if self.fingerprint:

                    lcd.text(
                        "FP: %s" % self.fingerprint,
                        8,
                        165,
                        WHITE
                    )

            else:

                lcd.text(
                    "SAVE NOT COMPLETED",
                    8,
                    100,
                    YELLOW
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

        for word in self.words[-5:]:

            Font16.draw_text(
                lcd,
                word.upper()[:14],
                4,
                y,
                WHITE
            )

            y += 22

        # -----------------------------------
        # FOOTER
        # -----------------------------------

        lcd.hline(
            0,
            199,
            240,
            WHITE
        )

        lcd.text(
            "B=BACK",
            8,
            220,
            YELLOW
        )

        lcd.show()