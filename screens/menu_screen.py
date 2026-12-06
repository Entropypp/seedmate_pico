from ui.screen import Screen
from ui.ui import *
from screens.stub_screen import StubScreen
from fonts.font16 import Font16
from fonts.font24 import Font24
MENU = ["Dice","Coin","BIP39","SeedXOR","BIP85","Shamir","SeedQR","Settings"]
class MenuScreen(Screen):
    def __init__(self,mgr,inputs):
        self.manager=mgr; self.inputs=inputs; self.selected=0; self.scroll=0
    def update(self):
        if self.inputs.up.pressed() and self.selected>0:self.selected-=1
        if self.inputs.down.pressed() and self.selected<len(MENU)-1:self.selected+=1
        self.scroll+=((self.selected*20)-self.scroll)*0.25
        if self.inputs.a.pressed():
            self.manager.push(StubScreen(self.manager,self.inputs,MENU[self.selected]))
    def draw(self,lcd):
        lcd.fill(BLACK)
        # Large title
        Font24.draw_text(lcd,"SEEDMATE",10,4,YELLOW)
        # Divider below title
        lcd.hline(0,40,240,WHITE)
        start_y=55
        for i,item in enumerate(MENU):
            y = start_y + i * 20 - int(self.scroll)
            if y<45 or y>220: continue
            if i==self.selected:
                #lcd.fill_rect(0,y-2,240,18,YELLOW)
                Font16.draw_text(lcd,item,4,y,YELLOW)
            else:
                Font16.draw_text(lcd,item,4,y,WHITE)
        lcd.show()
