'''
Document file handles the canvas, artwork, layers, and the undo/redo function.
Also handles the onion skinning artwork as well.
'''
from PIL import Image

from PySide6.QtCore import Qt
from PySide6.QtGui import (
    QImage,
    QPainter,
    QPixmap,
)
from PySide6.QtWidgets import QWidget

from models.memento import DocumentMemento
from models.history import HistoryCaretaker


# ============================================================
# LAYER
# ============================================================

class Layer:
    """
    Basic image layer.

    For now a layer is simply a PIL RGBA image.
    """

    def __init__(
        self,
        width=800,
        height=600,
        color=(255, 255, 255, 255)
    ):

        self.name = "Layer 1"

        self.visible = True

        self.image = Image.new(
            "RGBA",
            (width, height),
            color
        )


# ============================================================
# DOCUMENT
# ============================================================

class Document:
    """
    Contains the artwork.

    This is intentionally basic for now.
    """

    def __init__(self):

        self.width = 800
        self.height = 600

        self.layers = []

        # Create the background layer.

        first_layer = Layer(
            self.width,
            self.height,
            (255, 255, 255, 255)
        )

        first_layer.name = "Background"

        self.layers.append(
            first_layer
        )

        # Keep the white Background layer separate.
        # Create a transparent drawing layer above it.

        self.current_layer = first_layer
        self.solo_current_layer = True

        drawing_layer = self.add_layer()
        drawing_layer.name = "Layer 1"

        self.current_layer = drawing_layer

        

        # When enabled, show only the active layer while editing it.
        # Other layers remain stored and are not modified.

    def add_layer(self):

        layer = Layer(
            self.width,
            self.height,
            (0, 0, 0, 0)
        )

        # Find the position of the currently selected layer.
        current_index = self.layers.index(self.current_layer)

        # Insert the new layer immediately above it.
        new_index = current_index + 1
        self.layers.insert(new_index, layer)

        # Update layer names.
        for index, existing_layer in enumerate(self.layers):
            if index == 0:
                existing_layer.name = "Background"
            else:
                existing_layer.name = f"Layer {index}"

        # Make the new layer active.
        self.current_layer = layer

        return layer

    # Create snapshot for undo and redo
    def create_memento(self):
        # Deep copy images
        return DocumentMemento(self.layers)

    def restore_memento(self, memento):
        for layer, img in zip(self.layers, memento.layers):
            layer.image = img.copy()


# ============================================================
# CANVAS
# ============================================================

class Canvas(QWidget):
    """
    Displays the current document.

    Handles:
    - drawing the image
    - zoom
    - navigation
    - converting mouse coordinates
    - forwarding mouse events to tools
    """

    def __init__(self, document):

        super().__init__()

        self.document = document

        self.setMinimumSize(
            1,
            1
        )

        self.setStyleSheet(
            "background-color: #303030;"
            "border: 1px solid #555;"
        )

        # ----------------------------------------------------
        # Undo History
        # ----------------------------------------------------

        self.history = HistoryCaretaker()
        # Initial snapshot
        self.history.save_state(self.document.create_memento())

        # ----------------------------------------------------
        # Zoom
        # ----------------------------------------------------

        self.zoom = 1.0

        self.min_zoom = 0.1
        self.max_zoom = 10.0

        # ----------------------------------------------------
        # Pan
        # ----------------------------------------------------

        self.pan_x = 0
        self.pan_y = 0

        # ----------------------------------------------------
        # Pixmap
        # ----------------------------------------------------

        self.pixmap_original = None

        # ----------------------------------------------------
        # Onion Skinning 
        # ----------------------------------------------------
        
        self.onion_previous_pixmap = None
        self.onion_next_pixmap = None

        # ----------------------------------------------------
        # Current Tool
        # ----------------------------------------------------

        self.current_tool = None

        # Used by middle mouse navigation.
        self.middle_pan = False

        self.middle_pan_position = None

        # Create initial pixmap.
        self.update_pixmap()

    # ========================================================
    # TOOL
    # ========================================================

    def set_tool(self, tool):

        self.current_tool = tool

        if hasattr(tool, "update_cursor"):
            tool.update_cursor()
        else:
            self.setCursor(Qt.ArrowCursor)

    # ========================================================
    # IMAGE
    # ========================================================

    def update_pixmap(self):
        # Create a transparent artwork composite.
        composite = Image.new(
            "RGBA",
            (
                self.document.width,
                self.document.height
            ),
            (0, 0, 0, 0)
        )

        if self.document.solo_current_layer:
            # Isolate the selected layer. The other layers are hidden only
            # for display; their image data is preserved unchanged.
            layer = self.document.current_layer

            if (
                layer is not None
                and layer.visible
                and layer.name != "Background"
            ):
                composite.alpha_composite(layer.image)

        else:
            # Combine visible drawing layers.
            for layer in self.document.layers:
                if not layer.visible:
                    continue

                if layer.name == "Background":
                    continue

                composite.alpha_composite(layer.image)

        image = composite.convert("RGBA")

        self.qimage = QImage(
            image.tobytes("raw", "RGBA"),
            image.width,
            image.height,
            QImage.Format_RGBA8888
        )

        self.pixmap_original = QPixmap.fromImage(
            self.qimage.copy()
        )

        self.update()
        
    #
    # Onion Skinning
    #
    def set_onion_skin(self, previous_image = None, next_image = None):
        """
        Set previous and next frame as ghost images 
    
        """
    
        def convert_to_pixmap(image):
    
            if image is None: 
                return None
    
            image = image.convert("RGBA")
    
            qimage = QImage(
                image.tobytes("raw", "RGBA"),
                image.width,
                image.height,
                QImage.Format_RGBA8888
            )
    
            return QPixmap.fromImage(qimage.copy())
    
        self.onion_previous_pixmap = convert_to_pixmap(
            previous_image
        )
    
        self.onion_next_pixmap = convert_to_pixmap(
            next_image
        )
    
        self.update()

    # ========================================================
    # COORDINATES
    # ========================================================

    def canvas_to_image(self, position):

        if self.pixmap_original is None:
            return None

        image_x = (
            position.x() - self.pan_x
        ) / self.zoom

        image_y = (
            position.y() - self.pan_y
        ) / self.zoom

        if (
            image_x < 0
            or image_y < 0
            or image_x >= self.document.width
            or image_y >= self.document.height
        ):
            return None

        return (
            int(image_x),
            int(image_y)
        )

    # ========================================================
    # Undo and Redo 
    # ========================================================
    def undo(self):
        memento = self.history.undo()
        if memento:
            self.document.restore_memento(memento)
            self.update_pixmap()

    def redo(self):
        memento = self.history.redo()
        if memento:
            self.document.restore_memento(memento)
            self.update_pixmap()

    # ========================================================
    # CENTER IMAGE
    # ========================================================

    def center_image(self):

        if self.pixmap_original is None:
            return

        image_width = (
            self.pixmap_original.width()
            * self.zoom
        )

        image_height = (
            self.pixmap_original.height()
            * self.zoom
        )

        self.pan_x = (
            self.width() - image_width
        ) / 2

        self.pan_y = (
            self.height() - image_height
        ) / 2

        self.update()

    # ========================================================
    # ZOOM
    # ========================================================

    def wheelEvent(self, event):

        if self.pixmap_original is None:
            return

        mouse_pos = event.position()

        mouse_x = mouse_pos.x()
        mouse_y = mouse_pos.y()

        old_zoom = self.zoom

        delta = event.angleDelta().y()

        if delta > 0:
            self.zoom *= 1.1

        elif delta < 0:
            self.zoom /= 1.1

        self.zoom = max(
            self.min_zoom,
            min(
                self.zoom,
                self.max_zoom
            )
        )

        if self.zoom == old_zoom:
            event.accept()
            return

        # Find the image coordinate underneath
        # the mouse before changing the zoom.
        image_x = (
            mouse_x - self.pan_x
        ) / old_zoom

        image_y = (
            mouse_y - self.pan_y
        ) / old_zoom

        # Move the image so the same image point
        # remains underneath the mouse.
        self.pan_x = (
            mouse_x
            - image_x * self.zoom
        )

        self.pan_y = (
            mouse_y
            - image_y * self.zoom
        )

        # Reset Brush Cursor
        if hasattr(self.current_tool, "update_cursor"):
            self.current_tool.update_cursor()

        self.update()

        event.accept()

    # ========================================================
    # MOUSE PRESS
    # ========================================================

    def mousePressEvent(self, event):

        # Middle mouse always pans.
        #
        # This means middle mouse continues to work
        # regardless of which tool is selected.
        if event.button() == Qt.MiddleButton:

            self.middle_pan = True

            self.middle_pan_position = (
                event.position().toPoint()
            )

            self.setCursor(
                Qt.ClosedHandCursor
            )

            event.accept()

            return

        # Send left mouse events to the selected tool.
        if self.current_tool:

            self.current_tool.mouse_press(
                event
            )

        event.accept()

    # ========================================================
    # MOUSE MOVE
    # ========================================================

    def mouseMoveEvent(self, event):

        # Middle mouse panning.
        if self.middle_pan:

            current_position = (
                event.position().toPoint()
            )

            movement = (
                current_position
                - self.middle_pan_position
            )

            self.pan_x += movement.x()
            self.pan_y += movement.y()

            self.middle_pan_position = (
                current_position
            )

            self.update()

            event.accept()

            return

        # Send movement to selected tool.
        if self.current_tool:

            self.current_tool.mouse_move(
                event
            )

        event.accept()

    # ========================================================
    # MOUSE RELEASE
    # ========================================================

    def mouseReleaseEvent(self, event):

        # Middle mouse navigation.
        if event.button() == Qt.MiddleButton:

            self.middle_pan = False

            self.middle_pan_position = None

            self.setCursor(
                Qt.ArrowCursor
            )

            event.accept()

            return

        # Send release to selected tool.
        if self.current_tool:

            self.current_tool.mouse_release(
                event
            )

        event.accept()

    # ========================================================
    # PAINT
    # ========================================================

    def paintEvent(self, event):

        painter = QPainter(self)

        # Dark gray surrounding workspace.
        painter.fillRect(self.rect(), Qt.darkGray)

        if self.pixmap_original is None:

            painter.end()

            return

        width = int(
            self.document.width * self.zoom
        )

        height = int(
            self.document.height * self.zoom
        )

        x = int(self.pan_x)
        y = int(self.pan_y)

        # 1. Draw solid white canvas.
        painter.setOpacity(1.0)

        painter.fillRect(
            x,
            y,
            width,
            height,
            Qt.white
        )

        # 2. Draw previous frame.
        if self.onion_previous_pixmap is not None:

            previous_scaled = self.onion_previous_pixmap.scaled(
                width,
                height,
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )

            painter.setOpacity(1.0)

            painter.drawPixmap(
                x,
                y,
                previous_scaled
            )

        # 3. Draw next frame.
        if self.onion_next_pixmap is not None:

            next_scaled = self.onion_next_pixmap.scaled(
                width,
                height,
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )

            painter.setOpacity(1.0)

            painter.drawPixmap(
                x,
                y,
                next_scaled
            )

        # 4. Draw current frame at full opacity.
        scaled_pixmap = self.pixmap_original.scaled(
            width,
            height,
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation
        )

        painter.setOpacity(1.0)

        painter.drawPixmap(
            x,
            y,
            scaled_pixmap
        )

        painter.end()

        # ========================================================
        # RESIZE
        # ========================================================

    def resizeEvent(self, event):

        # Don't recenter when the window is resized.
        # This preserves the user's current view.

        super().resizeEvent(event)