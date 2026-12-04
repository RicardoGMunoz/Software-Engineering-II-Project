'''
Timeline files handles all functionalities of the timeline. 
Includes all the buttons that manages the frames, a scroll area for the frames, artwork storage and onion skinning. 
'''
from PySide6.QtCore import Signal, QTimer, Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QScrollArea,
)

from copy import deepcopy
from PIL import Image

class FramePrototype: 
    """
    Creates copies of existing frames
    """

    def __init__(self, artwork):
        self.artwork = artwork

    def clone(self): 

        if self.artwork is None: 
            return None

        return {
            "layers": [
                {
                    "name": layer["name"],
                    "visible": layer["visible"],
                    "image": layer["image"].copy(),
                }
                for layer in self.artwork["layers"]
            ],
            "current_layer_index":
            self.artwork["current_layer_index"],
        }
        
class Timeline(QWidget):
    """
    Basic animation timeline.

    For now the timeline only handles:
        - Creating frames
        - Deleting frames
        - Selecting frames
        - Displaying frames

    It does NOT handle:
        - Playback
        - FPS
        - Keyframes
        - Interpolation
        - Onion skinning
    """

    # This signal tells the rest of the application
    # that the selected frame has changed.
    frame_changed = Signal(int)
    frame_added = Signal(int)
    frame_deleted = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)

        # ----------------------------------------------------
        # Frame Data
        # ----------------------------------------------------

        self.max_frames = 100

        # Start with one frame.
        self.frames = [0]

        # Index of the currently selected frame.
        self.current_frame = 0

        self.document = None
        self.canvas = None
        self.layers_panel = None
        self.frame_artwork = []

        #Playback

        self.play_timer = QTimer(self)

        self.play_timer.timeout.connect(
            self.play_next_frame
        )

        # ----------------------------------------------------
        # Layout
        # ----------------------------------------------------

        #Frames Scroll Area

        main_layout = QVBoxLayout(self)

        self.frame_scroll = QScrollArea(self)

        self.frame_scroll.setWidgetResizable(False)

        self.frame_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAsNeeded
        )

        self.frame_scroll.setVerticalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )

        self.frame_scroll.setMinimumHeight(70)

        self.frame_container = QWidget()

        self.frame_layout = QHBoxLayout(
            self.frame_container
        )

        self.frame_layout.setContentsMargins(4, 4, 4, 4)

        self.frame_layout.setSpacing(5)

        self.frame_layout.setSizeConstraint(
            QHBoxLayout.SizeConstraint.SetFixedSize
        )

        self.frame_scroll.setWidget(self.frame_container)

        main_layout.addWidget(self.frame_scroll)


        # Controls
        controls_layout = QHBoxLayout()

        self.add_button = QPushButton("Add Frame")
        self.delete_button = QPushButton("Delete Frame")
        self.copy_button = QPushButton("Copy Frame")
        self.left_button = QPushButton("Left")
        self.play_button = QPushButton("Play")
        self.right_button = QPushButton("Right")
        self.pause_button = QPushButton("Pause")
        self.stop_button = QPushButton("Stop")
        self.onion_button = QPushButton("Onion Skinning")

        self.onion_button.setCheckable(True)
        self.onion_button.setChecked(False)


        controls_layout.addWidget(
            self.add_button
        )

        controls_layout.addWidget(
            self.delete_button
        )

        controls_layout.addWidget(
            self.copy_button
        )

        controls_layout.addWidget(
            self.left_button
        )

        controls_layout.addWidget(
            self.play_button
        )

        controls_layout.addWidget(
            self.right_button
        )

        controls_layout.addWidget(
            self.pause_button
        )

        controls_layout.addWidget(
            self.stop_button
        )

        controls_layout.addWidget(
            self.onion_button
        )

        controls_layout.addStretch()

        main_layout.addLayout(
            controls_layout
        )


        # ----------------------------------------------------
        # Connections
        # ----------------------------------------------------

        self.add_button.clicked.connect(
            self.add_frame
        )

        self.delete_button.clicked.connect(
            self.delete_frame
        )

        self.copy_button.clicked.connect(
            self.copy_frame
        )

        self.left_button.clicked.connect(
            self.move_left
        )

        self.play_button.clicked.connect(
            self.play_frames
        )

        self.right_button.clicked.connect(
            self.move_right
        )

        self.pause_button.clicked.connect(
            self.pause_frames
        )

        self.stop_button.clicked.connect(
            self.stop_frames
        )

        self.onion_button.toggled.connect(
            self.onion_skin
        )

        # ----------------------------------------------------
        # Initial Display
        # ----------------------------------------------------

        self.refresh()

     # ========================================================
    # Document Connection
    # ========================================================

    def set_document(self, document, canvas, layers_panel = None):
        """
        Connect timeline to existing application
        """

        self.document = document
        self.canvas = canvas
        self.layers_panel = layers_panel

        self.frame_artwork = [
            self.capture_frame()
        ]

        self.current_frame = 0

        self.update_onion_skin()

    # ========================================================
    # Artwork Storage
    # ========================================================

    def capture_frame(self):
        """
        Copy current frame's layers and images
        """

        if self.document is None:
            return None

        saved_layers = []
        current_layer_index = 0

        for index, layer in enumerate(self.document.layers):
            saved_layers.append({
                "name": layer.name,
                "visible": layer.visible,
                "image": layer.image.copy(),
            })

            if layer is self.document.current_layer:
                current_layer_index = index

        return {
            "layers": saved_layers,
            "current_layer_index": current_layer_index,
        }

    def create_blank_frame(self):

        if self.document is None:
            return None

        image = Image.new(
            "RGBA",
            (
                self.document.width,
                self.document.height
            ),
            (0,0,0,0), 
        )

        return {
            "layers": [{
                "name": "Layer 1",
                "visible": True,
                "image": image,
            }],
            "current_layer_index": 0
        }

    def save_current_frame(self):
        """Save edits to the currently selected frame."""

        if (
            self.document is not None
            and 0 <= self.current_frame < len(self.frame_artwork)
        ):
            self.frame_artwork[self.current_frame] = (
                self.capture_frame()
            )

    def restore_frame(self, frame_index):
        """Restore the selected frame into the existing document."""

        if self.document is None or self.canvas is None:
            return

        if not 0 <= frame_index < len(self.frame_artwork):
            return

        artwork = self.frame_artwork[frame_index]
        restored_layers = []

        # Rebuild layers using the existing Layer class.
        from models.document import Layer # THIS SHOULD BE AT THE TOP OF THE FILE
 
        for saved_layer in artwork["layers"]:

            layer = Layer(
                self.document.width,
                self.document.height,
                (0, 0, 0, 0),
            )

            layer.name = saved_layer["name"]
            layer.visible = saved_layer["visible"]
            layer.image = saved_layer["image"].copy()

            restored_layers.append(layer)

        # Update the existing document's layer list.
        self.document.layers[:] = restored_layers

        if restored_layers:
            layer_index = artwork["current_layer_index"]
            layer_index = max(
                0,
                min(layer_index, len(restored_layers) - 1),
            )

            self.document.current_layer = restored_layers[layer_index]

        self.current_frame = frame_index

        self.canvas.update_pixmap()

        # Refresh the layer panel if it exposes refresh().
        if callable(getattr(self.layers_panel, "refresh", None)):
            self.layers_panel.refresh()

        self.refresh()
        self.update_onion_skin()
        self.frame_changed.emit(frame_index)

    def create_onion_image(self, frame_index):
        """
        Create a 50% opacity image from the frame
        """

        if not 0 <= frame_index < len(self.frame_artwork):
            return None

        artwork = self.frame_artwork[frame_index]

        if artwork is None: 
            return None

        composite = Image.new(
            "RGBA",
            (
                self.document.width,
                self.document.height
            ),
            (0, 0, 0, 0)
        )

        for index, layer in enumerate(artwork["layers"]):

            if not layer["visible"]:
                continue

            # Do not include the white Background layer.
            if layer["name"] == "Background":
                continue

            composite.alpha_composite(
                layer["image"]
            )

        alpha = composite.getchannel("A")

        # Make only the previous/next frame artwork 35% opaque.
        alpha = alpha.point(
            lambda value: int(value * 0.35)
        )

        composite.putalpha(alpha)

        return composite

    def update_onion_skin(self):
        """
        Display previous and enxt frame at 50% opacity
        """

        if self.canvas is None: 
            return

        # Onion skin diabled
        if not self.onion_button.isChecked():

            self.canvas.set_onion_skin(
                None,
                None
            )

            return

        previous_image = None
        next_image = None

        # Previous frame
        previous_index = self.current_frame - 1

        if previous_index >= 0:

            previous_image = self.create_onion_image(
                previous_index,
            )

        # Next frame
        next_index = self.current_frame + 1

        if next_index < len(self.frame_artwork):

            next_image = self.create_onion_image(
                next_index, 
            )

        self.canvas.set_onion_skin(
            previous_image,
            next_image
        )

    # ========================================================
    # Frame Management
    # ========================================================

    def add_frame(self):
        """
        Add a new frame after the current frame.
        """

        if self.document is None:
            return

        if len(self.frames) >= self.max_frames:
            return

        self.save_current_frame()

        new_index = self.current_frame + 1

        self.frame_artwork.insert(
            new_index,
            self.create_blank_frame(),
        )

        self.frames.insert(new_index, 0)

        self.current_frame = new_index

        self.frame_added.emit(new_index)

        self.restore_frame(new_index)


    def delete_frame(self):
        """
        Delete the current frame.

        Keep at least one frame in the timeline.
        """

        if len(self.frames) <= 1:
            return

        self.save_current_frame()

        deleted_index = self.current_frame

        self.frames.pop(deleted_index)
        self.frame_artwork.pop(deleted_index)

        self.frame_deleted.emit(deleted_index)

        self.current_frame = min(
            deleted_index,
            len(self.frames) - 1,
        )

        self.restore_frame(self.current_frame)

    def copy_frame(self): 
        """
        Duplicate existing frame using Prototype Pattern
        """

        if self.document is None or not self.frame_artwork:
            return

        if len(self.frames) >= self.max_frames:
            return

        self.save_current_frame()

        source_artwork = self.frame_artwork[self.current_frame]

        prototype = FramePrototype(source_artwork)

        cloned_artwork = prototype.clone()

        if cloned_artwork is None:
            return

        new_index = self.current_frame + 1

        self.frame_artwork.insert(
            new_index,
            cloned_artwork,
        )

        self.frames.insert(
            new_index,
            0,
        )

        self.current_frame = new_index

        self.frame_added.emit(new_index)

        self.restore_frame(new_index)

    def select_frame(self, frame_index):
        """
        Select a frame by its index.
        """

        if not 0 <= frame_index < len(self.frames):
            return

        if frame_index == self.current_frame:
            return

        self.save_current_frame()
        self.restore_frame(frame_index)

    def move_left(self):
        """
        Moves to the frame on the left of the current frame
        """
        if not self.frames:
            return

        self.select_frame(
            (self.current_frame - 1) % len(self.frames)
        )

    def play_frames(self):
       "Plays one frame at a time"

       if len(self.frames) <= 1:
           return

       if self.play_timer.isActive():
           return

       self.play_timer.start(round(1000/24))

    def play_next_frame(self):
        "Advance to next frame during playback"

        if not self.frames:
            return

        next_index = (self.current_frame + 1) % len(self.frames)
        self.select_frame(next_index)
        
    def move_right(self):
        "Moves to the frame on the right of the current frame"

        if not self.frames:
            return

        self.select_frame(
            (self.current_frame + 1) % len(self.frames)
        )

    def pause_frames(self, frame_index): 
        "Pause on current frame of the timeline"

        self.play_timer.stop()

    def stop_frames(self, frame_index):
        "Stops play feature and reset to the first frame of the timeline"

        self.play_timer.stop()
        self.select_frame(0)

    def onion_skin(self, checked = False):
        """
        When clicked, shows the previous, current, and next frame. 
        """

        if checked: 

            self.onion_button.setText(
                "Onion Skin: ON"
            )

        else: 

            self.onion_button.setText(
                "Onion Skinning"
            )

        self.update_onion_skin()


    # ========================================================
    # UI
    # ========================================================

    def refresh(self):
        """
        Rebuild the frame buttons.
        """

        # Remove existing frame buttons.
        while self.frame_layout.count():

            item = self.frame_layout.takeAt(0)

            widget = item.widget()

            if widget:
                widget.deleteLater()

        buttons = []

        # Create buttons for each frame.
        for index in range(len(self.frames)):

            button = QPushButton(
                str(index + 1)
            )

            button.setFixedSize(
                50,
                40
            )

            # Highlight current frame.
            if index == self.current_frame:

                button.setStyleSheet(
                    """
                    QPushButton {
                        background-color: #4a90e2;
                        color: white;
                        border: 2px solid #ffffff;
                    }
                    """
                )

            else:

                button.setStyleSheet(
                    """
                    QPushButton {
                        background-color: #444444;
                        color: white;
                        border: 1px solid #666666;
                    }
                    """
                )

            # Important:
            # Capture the index now so the button
            # knows which frame it represents.
            button.clicked.connect(
                lambda checked=False,
                i=index:
                self.select_frame(i)
            )

            self.frame_layout.addWidget(
                button
            )

            buttons.append(button)

        self.frame_layout.activate()

        self.frame_container.adjustSize()

        if buttons:
            self.frame_scroll.ensureWidgetVisible(
                buttons[self.current_frame]
            )