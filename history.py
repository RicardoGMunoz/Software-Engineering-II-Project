"""
Caretaker code for handling brush stroke history
"""

class HistoryCaretaker:
    def __init__(self):
        self.undos = []
        self.redos = []
        self.current = None # Current state

    def save_state(self, memento):
        if self.current is not None:
            self.undos.append(self.current)
        self.current = memento
        self.redos.clear()

    def undo(self):
        if self.undos:
            self.redos.append(self.current)
            self.current = self.undos.pop()
            return self.current
        return None

    def redo(self):
        if self.redos:
            self.undos.append(self.current)
            self.current = self.redos.pop()
            return self.current
        return None

    def get_current_state(self):
        return self.current