"""
Tests code for TDD
Brush tests
"""
import pytest

from PySide6.QtWidgets import QApplication

from controllers.tools import BrushTool
from models.document import Document, Canvas


@pytest.fixture(scope="session")
def app():
    application = QApplication.instance()

    if application is None:
        application = QApplication([])

    return application


@pytest.fixture
def brush_tool(app):
    document = Document()
    canvas = Canvas(document)

    return BrushTool(canvas)

# ==========================================
# Initialisation Tests
# ==========================================

def test_initial_brush_size(brush_tool):
    assert brush_tool.size == 5


def test_initial_brush_color(brush_tool):
    assert brush_tool.color == (0, 0, 0, 255)


def test_initial_drawing_state(brush_tool):
    assert brush_tool.is_drawing is False


# ==========================================
# Brush Size Boundary Tests
# ==========================================

def test_minimum_size(brush_tool):
    brush_tool.set_size(1)

    assert brush_tool.size == 1


def test_maximum_size(brush_tool):
    brush_tool.set_size(100)

    assert brush_tool.size == 100


def test_size_below_minimum(brush_tool):
    with pytest.raises(ValueError):
        brush_tool.set_size(0)


def test_negative_size(brush_tool):
    with pytest.raises(ValueError):
        brush_tool.set_size(-5)


def test_size_above_maximum(brush_tool):
    with pytest.raises(ValueError):
        brush_tool.set_size(101)


def test_extremely_large_size(brush_tool):
    with pytest.raises(ValueError):
        brush_tool.set_size(500)


# ==========================================
# Brush Size Type Tests
# ==========================================

def test_decimal_size(brush_tool):
    with pytest.raises(ValueError):
        brush_tool.set_size(5.5)


def test_string_size(brush_tool):
    with pytest.raises(TypeError):
        brush_tool.set_size("5")


def test_boolean_size(brush_tool):
    with pytest.raises(TypeError):
        brush_tool.set_size(True)


# ==========================================
# Increase Brush Size Tests
# ==========================================

def test_increase_size(brush_tool):
    original_size = brush_tool.size

    brush_tool.increase_size()

    assert brush_tool.size == original_size + 1


def test_increase_size_at_maximum(brush_tool):
    brush_tool.set_size(100)

    brush_tool.increase_size()

    assert brush_tool.size == 100


def test_increase_size_reaches_maximum(brush_tool):
    brush_tool.set_size(99)

    brush_tool.increase_size()

    assert brush_tool.size == 100


# ==========================================
# Decrease Brush Size Tests
# ==========================================

def test_decrease_size(brush_tool):
    original_size = brush_tool.size

    brush_tool.decrease_size()

    assert brush_tool.size == original_size - 1


def test_decrease_size_at_minimum(brush_tool):
    brush_tool.set_size(1)

    brush_tool.decrease_size()

    assert brush_tool.size == 1


def test_decrease_size_reaches_minimum(brush_tool):
    brush_tool.set_size(2)

    brush_tool.decrease_size()

    assert brush_tool.size == 1


# ==========================================
# Repeated Increase / Decrease Tests
# ==========================================

def test_repeated_increase(brush_tool):
    brush_tool.set_size(5)

    for _ in range(20):
        brush_tool.increase_size()

    assert brush_tool.size == 25


def test_repeated_decrease(brush_tool):
    brush_tool.set_size(20)

    for _ in range(15):
        brush_tool.decrease_size()

    assert brush_tool.size == 5


def test_repeated_increase_does_not_exceed_max(brush_tool):
    brush_tool.set_size(95)

    for _ in range(20):
        brush_tool.increase_size()

    assert brush_tool.size == 100


def test_repeated_decrease_does_not_go_below_min(brush_tool):
    brush_tool.set_size(5)

    for _ in range(20):
        brush_tool.decrease_size()

    assert brush_tool.size == 1


# ==========================================
# Brush Color Tests
# ==========================================

def test_set_brush_color(brush_tool):
    new_color = (255, 0, 0, 255)

    brush_tool.set_color(new_color)

    assert brush_tool.color == new_color
