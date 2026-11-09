from tools import BrushTool
from document import Document, Canvas

#===============================
# Tests for Brush Tool
#===============================
document = Document()

canvas = Canvas(
    document
)

brush_tool = BrushTool(
    canvas
)

min = 1
max = 100

def min_size(brush_tool):
    try:
        brush_tool.size = min
    except ValueError:
        print("Brush size can not be less than " + min)

def max_size(brush_tool):
    try:
        brush_tool.size = min
    except ValueError:
        print("Brush size can not be greater than " + max)

def increment_size(brush_tool):
    while brush_tool.size <= 100:
        brush_tool.increase_size()

def decrement_size(brush_tool):
    while brush_tool.size >= 1:
        brush_tool.increase_size()

def exceed_max_size(brush_tool):
    try: 
        brush_tool.size = 500
    except ValueError:
        print("Brush size can not be greater than " + max)

def zero_size(brush_tool):
    try:
        brush_tool.size = 0
    except ValueError:
        print("Brush size can not be zero")

def negative_size(brush_tool):
    try:
        brush_tool.size = -5
    except ValueError:
        print("Brush size can not be negative")

def decimal_size(brush_tool):
    try:
        brush_tool.size = 5.5
    except ValueError:
        print("Brush size must be a integer")

def brush_not_selected(brush_tool):
    pass
