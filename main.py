'''
Software Eng II
Group Project
Animation Software
'''
# Import PySide6 (Qt) for GUI and Pillow for Image Processing
import sys

from PIL import Image

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QImage, QPixmap, QPainter
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QLabel,
    QDockWidget,
    QVBoxLayout,
    QPushButton,
)

# Canvas
class Canvas(QLabel):

    def __init__(self):
        super().__init__()

        self.setAlignment(Qt.AlignCenter)
        self.setMinimumSize(1, 1)

        self.setStyleSheet(
            "background-color: #303030;"
            "border: 1px solid #555;"
        )

        # Zoom
        self.zoom = 1.0

        self.min_zoom = 0.1
        self.max_zoom = 10.0

        # Pan
        self.pan_x = 0
        self.pan_y = 0

        self.last_mouse_position = None
        self.is_panning = False

        # Original Image
        self.pixmap_original = None

    # Set Image
    def set_image(self, pixmap):

        self.pixmap_original = pixmap

        self.update()

    # Center Image
    def center_image(self):

        if self.pixmap_original is None:
            return

        # Get the size of the image at the current zoom
        image_width = (
            self.pixmap_original.width()
            * self.zoom
        )

        image_height = (
            self.pixmap_original.height()
            * self.zoom
        )

        # Center image inside the canvas
        self.pan_x = (
            self.width() - image_width
        ) / 2

        self.pan_y = (
            self.height() - image_height
        ) / 2

        self.update()

    # Get Scaled Image Size
    def get_scaled_size(self):

        if self.pixmap_original is None:
            return 0, 0

        width = (
            self.pixmap_original.width()
            * self.zoom
        )

        height = (
            self.pixmap_original.height()
            * self.zoom
        )

        return width, height

    # Paint Image
    def paintEvent(self, event):

        # Paint the canvas background first
        super().paintEvent(event)

        if self.pixmap_original is None:
            return

        # Get scaled size
        width, height = self.get_scaled_size()

        # Scale image
        scaled_pixmap = self.pixmap_original.scaled(
            int(width),
            int(height),
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation,
        )

        # Draw image
        painter = QPainter(self)

        painter.drawPixmap(
            int(self.pan_x),
            int(self.pan_y),
            scaled_pixmap
        )

        painter.end()

    # Mouse Wheel - Zoom Around Cursor
    def wheelEvent(self, event):

        if self.pixmap_original is None:
            return

        # Get mouse position
        mouse_pos = event.position()

        mouse_x = mouse_pos.x()
        mouse_y = mouse_pos.y()

        # Store old zoom
        old_zoom = self.zoom

        # Change zoom
        delta = event.angleDelta().y()

        if delta > 0:

            self.zoom *= 1.1

        elif delta < 0:

            self.zoom /= 1.1

        # Clamp zoom
        self.zoom = max(
            self.min_zoom,
            min(self.zoom, self.max_zoom)
        )

        # Check if zoom actually changed
        if self.zoom == old_zoom:

            event.accept()

            return

        # Keep the point underneath the mouse stationary
        # Convert mouse position into image coordinates
        image_x = (
            mouse_x - self.pan_x
        ) / old_zoom

        image_y = (
            mouse_y - self.pan_y
        ) / old_zoom

        # Calculate new pan position

        self.pan_x = (
            mouse_x
            - image_x * self.zoom
        )

        self.pan_y = (
            mouse_y
            - image_y * self.zoom
        )

        # Redraw canvas
        self.update()

        event.accept()

    # Middle Mouse Button - Start Pan
    def mousePressEvent(self, event):

        if event.button() == Qt.MiddleButton:

            self.is_panning = True

            self.last_mouse_position = (
                event.position().toPoint()
            )

            self.setCursor(
                Qt.ClosedHandCursor
            )

            event.accept()

            return

        super().mousePressEvent(event)

    # Middle Mouse Button - Pan
    def mouseMoveEvent(self, event):

        if self.is_panning:

            current_position = (
                event.position().toPoint()
            )

            # Calculate mouse movement
            movement = (
                current_position
                - self.last_mouse_position
            )

            # Move image
            self.pan_x += movement.x()
            self.pan_y += movement.y()

            # Store new mouse position
            self.last_mouse_position = current_position

            # Redraw
            self.update()

            event.accept()

            return

        super().mouseMoveEvent(event)

    # Middle Mouse Button - Stop Pan
    def mouseReleaseEvent(self, event):

        if event.button() == Qt.MiddleButton:

            self.is_panning = False

            self.last_mouse_position = None

            self.setCursor(
                Qt.ArrowCursor
            )

            event.accept()

            return

        super().mouseReleaseEvent(event)

    # Canvas Resized
    def resizeEvent(self, event):

        # Do not automatically recenter here.
        # This is intentional. If the user has panned or
        # zoomed the image and then resizes the window,
        # their view should remain where they left it.

        super().resizeEvent(event)

# Animation Editor
class AnimationEditor(QMainWindow):

    def __init__(self):
        super().__init__()

        # Window
        self.setWindowTitle(
            "Animation Editor"
        )

        self.resize(
            1000,
            700
        )

        # Pillow Image
        self.image = Image.new(
            "RGBA",
            (800, 600),
            "white"
        )

        # Canvas
        self.canvas = Canvas()

        # Central Widget
        central_widget = QWidget()

        layout = QVBoxLayout(
            central_widget
        )

        layout.setContentsMargins(
            0,
            0,
            0,
            0
        )

        layout.addWidget(
            self.canvas
        )

        self.setCentralWidget(
            central_widget
        )

        # Tools Dock
        self.tools_dock = QDockWidget(
            "Tools",
            self
        )

        self.tools_dock.setAllowedAreas(
            Qt.LeftDockWidgetArea |
            Qt.RightDockWidgetArea
        )

        tools_widget = QWidget()

        tools_layout = QVBoxLayout(
            tools_widget
        )

        tools_layout.addWidget(
            QPushButton("Tool 1")
        )

        tools_layout.addWidget(
            QPushButton("Tool 2")
        )

        tools_layout.addWidget(
            QPushButton("Tool 3")
        )

        tools_layout.addStretch()

        self.tools_dock.setWidget(
            tools_widget
        )

        self.addDockWidget(
            Qt.LeftDockWidgetArea,
            self.tools_dock
        )

        # Convert Pillow Image to Qt Image
        self.update_canvas()

        # Center Canvas After Qt Has Finished Layout
        QTimer.singleShot(
            0,
            self.canvas.center_image
        )

    # Convert Pillow Image to Qt Image
    def update_canvas(self):

        image = self.image.convert(
            "RGBA"
        )

        self.qimage = QImage(
            image.tobytes("raw", "RGBA"),
            image.width,
            image.height,
            QImage.Format_RGBA8888,
        )

        pixmap = QPixmap.fromImage(
            self.qimage
        )

        self.canvas.set_image(
            pixmap
        )

# Start Application
if __name__ == "__main__":

    app = QApplication(
        sys.argv
    )

    window = AnimationEditor()

    window.show()

    sys.exit(
        app.exec()
    )
