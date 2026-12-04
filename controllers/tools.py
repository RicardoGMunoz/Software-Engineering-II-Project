'''
File handles all canvas tools from the brush, eraser, and panning tool. 
'''
from PIL import ImageDraw

from PySide6.QtCore import Qt
from PySide6.QtGui import QCursor, QPixmap, QPainter, QPen, QColor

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
    MIN_SIZE = 1
    MAX_SIZE = 100

    def __init__(self, canvas):
        super().__init__(canvas)

        self.size = 5
        self.color = (0, 0, 0, 255) # Black
        self.is_drawing = False
        self.last_position = None

    def set_color(self, color):
        self.color = color

    # ---------------------------
    # Brush Size Methods
    # ---------------------------
    def set_size(self, size):
        if not isinstance(size, (int, float)):
            raise TypeError("Brush size must be numeric")

        if isinstance(size, bool):
            raise TypeError("Brush size cannot ne a boolean")

        if not float(size).is_integer():
            raise ValueError("Brush size must be an integer")

        if not self.MIN_SIZE <= size <= self.MAX_SIZE:
            raise ValueError("Brush size must be between 1 and 100")

        self.size = int(size)
        self.update_cursor()

    def increase_size(self):
        if self.size < self.MAX_SIZE:
            self.size += 1 # Increase brush size by 1 int
        
        self.update_cursor() # Update Cursor size along with brush size

        print(self.size) 

    def decrease_size(self):
        if self.size > self.MIN_SIZE:
            self.size -= 1 # Decrease brush size by 1 int
        
        self.update_cursor() # Update Cursor size along with brush size

        print(self.size) 

    def update_cursor(self):
        # Cursor diameter in screen pixels
        diameter = max(3, round (self.size * self.canvas.zoom))

        # Cursor size cap 
        diameter = min(diameter, 128)

        pixmap = QPixmap(diameter + 4, diameter +4)
        pixmap.fill(Qt.transparent)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Black Outline
        painter.setPen(QPen(QColor(0, 0, 0, 220), 3))
        painter.setBrush(Qt.NoBrush)
        painter.drawEllipse(2, 2, diameter, diameter)

        # White inner line
        painter.setPen(QPen(QColor(255, 255, 255, 230), 1))
        painter.drawEllipse(2, 2, diameter, diameter)

        painter.end()

        self.canvas.setCursor(
            QCursor(pixmap, pixmap.width() // 2, pixmap.height() // 2)
        )

    def mouse_press(self, event):

        if event.button() != Qt.LeftButton:
            return

        self.is_drawing = True
        self.last_position = None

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
            self.last_position = None

            # Save Memento after each brush stroke
            self.canvas.history.save_state(
                self.canvas.document.create_memento()
            )

    def draw(self, position):

        image_position = (
            self.canvas.canvas_to_image(
                position
            )
        )

        if image_position is None:
            self.last_position = None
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

        # First Point: single dabs from brush
        if self.last_position is None: 
            draw.ellipse(
                (
                    x - radius,
                    y - radius,
                    x + radius,
                    y + radius,
                ),
                fill=self.color
            )

        else:
            # Fill the gaps between brush points
            last_x, last_y = self.last_position

            distance = (
                (x - last_x) ** 2
                + (y - last_y) ** 2
            ) ** 0.5

            # Place brush dabs no larger than half the brush diameter
            spacing = max(1.0, self.size * 0.5)
            steps = max(1, int(distance / spacing))

            for i in range(1, steps + 1):
                t = i / steps

                px = round(last_x + (x - last_x) * t)
                py = round(last_y + (y - last_y) * t)

                draw.ellipse(
                    (
                        px - radius,
                        py - radius,
                        px + radius,
                        py + radius,
                    ),
                    fill=self.color
                )

        self.last_position = (x,y)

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
            fill=(0, 0, 0, 0)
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
