from ui.screen import Screen
from ui.ui import *
from screens.stub_screen import StubScreen
from fonts.font16 import Font16
from fonts.font24 import Font24
from screens.tools.restore_seed import RestoreSeed
from screens.tools.seed_manager import SeedManager

MENU = [
    ("DICE ENTROPY", lambda m, i: StubScreen(m, i, "DICE ENTROPY")),
    ("COIN ENTROPY", lambda m, i: StubScreen(m, i, "COIN ENTROPY")),
    ("RESTORE 24", lambda m, i: RestoreSeed(m, i, word_count=24)),
    ("RESTORE 12", lambda m, i: RestoreSeed(m, i, word_count=12)),
    ("SEED XOR", lambda m, i: StubScreen(m, i, "SEED XOR")),
    ("BIP85", lambda m, i: StubScreen(m, i, "BIP85")),
    ("MY SEEDS", lambda m, i: SeedManager(m, i)),
]
class MenuScreen(Screen):
    def __init__(self,mgr,inputs):
        self.manager=mgr; self.inputs=inputs; self.selected=0; self.scroll=0

    def draw(self, lcd):
        lcd.fill(BLACK)
        Font24.draw_text(lcd, "SEEDMATE", 10, 4, YELLOW)
        lcd.hline(0, 40, 240, WHITE)
        start_y = 55
        for i, (label, factory) in enumerate(MENU):
            y = start_y + i * 20 - int(self.scroll)
            if y < 45 or y > 220:
                continue
            color = YELLOW if i == self.selected else WHITE
            Font16.draw_text(lcd, label, 4, y, color)
        lcd.show()

    def update(self):
        if self.inputs.up.pressed():
            self.selected = (self.selected - 1) % len(MENU)
        if self.inputs.down.pressed():
            self.selected = (self.selected + 1) % len(MENU)
        target = self.selected * 20
        self.scroll += (target - self.scroll) * 0.25
        if self.inputs.a.pressed():
            label, factory = MENU[self.selected]
            screen = factory(
                self.manager,
                self.inputs
            )
            self.manager.push(screen)