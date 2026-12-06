from drivers.LCD_1inch3 import LCD_1inch3
from machine import PWM,Pin
from drivers.input import Input
from ui.screen_manager import ScreenManager
from screens.menu_screen import MenuScreen
import time

pwm=PWM(Pin(13)); pwm.freq(1000); pwm.duty_u16(50000)
lcd=LCD_1inch3()
inputs=Input()
mgr=ScreenManager()
mgr.push(MenuScreen(mgr,inputs))
last=time.ticks_ms()
while True:
    now=time.ticks_ms()
    if time.ticks_diff(now,last)<16: continue
    last=now
    s=mgr.current(); s.update(); s.draw(lcd)
