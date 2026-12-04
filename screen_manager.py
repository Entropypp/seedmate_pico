class ScreenManager:
    def __init__(self): self.stack=[]
    def push(self,s): self.stack.append(s)
    def pop(self):
        if len(self.stack)>1:self.stack.pop()
    def current(self): return self.stack[-1]
