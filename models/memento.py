"""
Creates a copy using the memento pattern
for allowing undo and redo functionality
"""
from copy import deepcopy

class DocumentMemento:
    def __init__(self, layers):
        self.layers = [deepcopy(layer.image) for layer in layers]