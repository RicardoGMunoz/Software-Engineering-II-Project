from PIL import ImageDraw

from PySide6.QtCore import Qt


class Tool:
    """
    Base class for canvas tools.

    Tools receive mouse events from the Canvas.
    """

    def __init__(self, canvas):
        self.canvas = canvas

    def mouse_press(self, event):
        pass

    def mouse_move(self, event):
        pass

    def mouse_release(self, event):
        pass


# ============================================================
# BRUSH
# ============================================================

class BrushTool(Tool):
    """
    Basic bitmap brush.

    Left mouse button + drag draws onto
    the current layer.
    """

    def __init__(self, canvas):
        super().__init__(canvas)

        self.size = 5

        # RGBA
        self.color = (
            0,
            0,
            0,
            255
        )

        self.is_drawing = False

    def mouse_press(self, event):

        if event.button() != Qt.LeftButton:
            return

        self.is_drawing = True

        self.draw(
            event.position().toPoint()
        )

    def mouse_move(self, event):

        if not self.is_drawing:
            return

        self.draw(
            event.position().toPoint()
        )

    def mouse_release(self, event):

        if event.button() == Qt.LeftButton:

            self.is_drawing = False

    def draw(self, position):

        image_position = (
            self.canvas.canvas_to_image(
                position
            )
        )

        if image_position is None:
            return

        x, y = image_position

        # Get the current layer from the document.
        layer = (
            self.canvas.document.current_layer
        )

        draw = ImageDraw.Draw(
            layer.image
        )

        radius = self.size / 2

        draw.ellipse(
            (
                x - radius,
                y - radius,
                x + radius,
                y + radius,
            ),
            fill=self.color
        )

        self.canvas.update_pixmap()


# ============================================================
# ERASER
# ============================================================

class EraserTool(Tool):
    """
    Basic bitmap eraser.

    Left mouse button + drag makes
    pixels transparent.
    """

    def __init__(self, canvas):
        super().__init__(canvas)

        self.size = 50

        self.is_drawing = False

    def mouse_press(self, event):

        if event.button() != Qt.LeftButton:
            return

        self.is_drawing = True

        self.erase(
            event.position().toPoint()
        )

    def mouse_move(self, event):

        if not self.is_drawing:
            return

        self.erase(
            event.position().toPoint()
        )

    def mouse_release(self, event):

        if event.button() == Qt.LeftButton:

            self.is_drawing = False

    def erase(self, position):

        image_position = (
            self.canvas.canvas_to_image(
                position
            )
        )

        if image_position is None:
            return

        x, y = image_position

        layer = (
            self.canvas.document.current_layer
        )

        draw = ImageDraw.Draw(
            layer.image
        )

        radius = self.size / 2

        draw.ellipse(
            (
                x - radius,
                y - radius,
                x + radius,
                y + radius,
            ),
            fill=(255, 255, 255, 255)
        )

        self.canvas.update_pixmap()


# ============================================================
# PAN
# ============================================================

class PanTool(Tool):
    """
    Navigation tool.

    Left mouse button + drag moves the image.
    """

    def __init__(self, canvas):
        super().__init__(canvas)

        self.is_panning = False

        self.last_mouse_position = None

    def mouse_press(self, event):

        if event.button() != Qt.LeftButton:
            return

        self.is_panning = True

        self.last_mouse_position = (
            event.position().toPoint()
        )

        self.canvas.setCursor(
            Qt.ClosedHandCursor
        )

    def mouse_move(self, event):

        if not self.is_panning:
            return

        current_position = (
            event.position().toPoint()
        )

        movement = (
            current_position
            - self.last_mouse_position
        )

        self.canvas.pan_x += movement.x()
        self.canvas.pan_y += movement.y()

        self.last_mouse_position = (
            current_position
        )

        self.canvas.update()

    def mouse_release(self, event):

        if event.button() != Qt.LeftButton:
            return

        self.is_panning = False

        self.last_mouse_position = None

        self.canvas.setCursor(
            Qt.ArrowCursor
        )
