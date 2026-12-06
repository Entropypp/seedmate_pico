from machine import Pin
class Button:
    def __init__(self,pin):
        self.pin=Pin(pin,Pin.IN,Pin.PULL_UP)
        self.last=1
    def pressed(self):
        cur=self.pin.value()
        if self.last==1 and cur==0:
            self.last=cur
            return True
        self.last=cur
        return False
class Input:
    def __init__(self):
        self.up=Button(2); self.down=Button(18); self.left=Button(16); self.right=Button(20)
        self.a=Button(15); self.b=Button(17); self.x=Button(19); self.y=Button(21); self.center=Button(3)
