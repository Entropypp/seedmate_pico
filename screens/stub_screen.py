from ui.screen import Screen
from fonts.font16 import Font16
from ui.ui import *
class StubScreen(Screen):
    def __init__(self,manager,inputs,title="NOT IMPLEMENTED"):
        self.manager = manager
        self.inputs = inputs
        self.title = title
    def update(self):
        if self.inputs.b.pressed(): self.manager.pop()
    def draw(self,lcd):
        lcd.fill(BLACK)
        Font16.draw_text(lcd, self.title, 10, 4, YELLOW)
        Font16.draw_text(lcd,'Not Implemented',4,80,WHITE)
        Font16.draw_text(lcd,'Press B',4,150,GREEN)
        lcd.show()