from ui.screen import Screen
from ui.ui import *
class StubScreen(Screen):
    def __init__(self,mgr,inputs,title):
        self.manager=mgr; self.inputs=inputs; self.title=title
    def update(self):
        if self.inputs.b.pressed(): self.manager.pop()
    def draw(self,lcd):
        lcd.fill(BLACK)
        lcd.text(self.title,10,40,YELLOW)
        lcd.text('Not Implemented',20,100,WHITE)
        lcd.text('Press B',70,160,GREEN)
        lcd.show()
