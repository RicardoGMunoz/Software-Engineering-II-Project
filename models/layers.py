'''
Create the layer panel to handle adding new layers and seeing all layers at once 
or just one specific layer.
'''
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QPushButton,
    QLabel,
    QScrollArea,
    QFrame,
    QCheckBox,
)


class LayerThumbnail(QFrame):
    clicked = Signal(int)

    def __init__(self, number):
        super().__init__()

        self.layer_number = number
        self.setFixedHeight(65)

        layout = QVBoxLayout(self)

        self.label = QLabel(f"Layer {number}")
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.label)

        self.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 2px solid #cccccc;
                border-radius: 5px;
            }
        """)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            # Use the permanent layer number, not its list position.
            self.clicked.emit(self.layer_number - 1)

        super().mousePressEvent(event)


class LayersPanel(QWidget):
    def __init__(self, document, canvas, parent=None):
        super().__init__(parent)

        self.document = document
        self.canvas = canvas
        self.thumbnails = []
        self.current_layer = 0

        layout = QVBoxLayout(self)

        title = QLabel("Layers")
        title.setStyleSheet(
            "font-size: 18px; font-weight: bold;"
        )
        layout.addWidget(title)

        self.new_layer_button = QPushButton("+ New Layer")
        self.new_layer_button.clicked.connect(self.add_layer)
        layout.addWidget(self.new_layer_button)

        # Checked by default: selecting a layer isolates it for editing.
        self.solo_checkbox = QCheckBox("Solo selected layer")
        self.solo_checkbox.setChecked(self.document.solo_current_layer)
        self.solo_checkbox.toggled.connect(self.set_solo_mode)
        layout.addWidget(self.solo_checkbox)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)

        self.layer_container = QWidget()
        self.layer_layout = QVBoxLayout(self.layer_container)
        self.layer_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.scroll_area.setWidget(self.layer_container)
        layout.addWidget(self.scroll_area)

        self.refresh_layers()
        self.select_layer(len(self.document.layers) - 1)

    def set_solo_mode(self, checked):
        """Show only the selected layer, or composite all visible layers."""
        self.document.solo_current_layer = checked
        self.canvas.update_pixmap()

    def refresh_layers(self):
        # Remove the old thumbnail widgets.
        while self.layer_layout.count():
            item = self.layer_layout.takeAt(0)
            widget = item.widget()

            if widget is not None:
                widget.deleteLater()

        self.thumbnails = []

        # Display newest layer first.
        # Do not insert at index 0, because that reverses the order again.
        for index in reversed(range(len(self.document.layers))):
            layer = self.document.layers[index]

            thumbnail = LayerThumbnail(index + 1)
            thumbnail.label.setText(layer.name)
            thumbnail.clicked.connect(self.select_layer)

            self.thumbnails.append(thumbnail)
            self.layer_layout.addWidget(thumbnail)

    def add_layer(self):
        # Add the layer to the existing document.
        layer = self.document.add_layer()

        self.refresh_layers()

        # Select the new top layer.
        index = self.document.layers.index(layer)
        self.select_layer(index)

        self.canvas.update_pixmap()

    def select_layer(self, index):
        if not 0 <= index < len(self.document.layers):
            return

        self.current_layer = index

        # This is the layer BrushTool and EraserTool use.
        self.document.current_layer = self.document.layers[index]

        # Highlight the selected thumbnail.
        for thumbnail in self.thumbnails:
            if thumbnail.layer_number - 1 == index:
                thumbnail.setStyleSheet("""
                    QFrame {
                        background-color: #eeeeee;
                        border: 3px solid #4285f4;
                        border-radius: 5px;
                    }
                """)
            else:
                thumbnail.setStyleSheet("""
                    QFrame {
                        background-color: white;
                        border: 2px solid #cccccc;
                        border-radius: 5px;
                    }
                """)

        # Refresh the main canvas after changing layers.
        self.canvas.update_pixmap()
