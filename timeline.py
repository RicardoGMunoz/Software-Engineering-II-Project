from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QLabel,
)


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

    def __init__(self, parent=None):
        super().__init__(parent)

        # ----------------------------------------------------
        # Frame Data
        # ----------------------------------------------------

        # Start with one frame.
        self.frames = [0]

        # Index of the currently selected frame.
        self.current_frame = 0

        # ----------------------------------------------------
        # Layout
        # ----------------------------------------------------

        main_layout = QVBoxLayout(self)

        # Frame buttons
        self.frame_layout = QHBoxLayout()

        main_layout.addLayout(
            self.frame_layout
        )

        # Controls
        controls_layout = QHBoxLayout()

        self.add_button = QPushButton("Add Frame")
        self.delete_button = QPushButton("Delete Frame")

        controls_layout.addWidget(
            self.add_button
        )

        controls_layout.addWidget(
            self.delete_button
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

        # ----------------------------------------------------
        # Initial Display
        # ----------------------------------------------------

        self.refresh()

    # ========================================================
    # Frame Management
    # ========================================================

    def add_frame(self):
        """
        Add a new frame after the current frame.
        """

        new_frame_index = (
            self.current_frame + 1
        )

        self.frames.insert(
            new_frame_index,
            0
        )

        # Select the newly created frame.
        self.current_frame = new_frame_index

        self.refresh()

        self.frame_changed.emit(
            self.current_frame
        )

    def delete_frame(self):
        """
        Delete the current frame.

        Keep at least one frame in the timeline.
        """

        if len(self.frames) <= 1:
            return

        self.frames.pop(
            self.current_frame
        )

        # Make sure current_frame still points
        # to a valid frame.
        if self.current_frame >= len(self.frames):
            self.current_frame = (
                len(self.frames) - 1
            )

        self.refresh()

        self.frame_changed.emit(
            self.current_frame
        )

    def select_frame(self, frame_index):
        """
        Select a frame by its index.
        """

        if frame_index < 0:
            return

        if frame_index >= len(self.frames):
            return

        self.current_frame = frame_index

        self.refresh()

        self.frame_changed.emit(
            self.current_frame
        )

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

        self.frame_layout.addStretch()
