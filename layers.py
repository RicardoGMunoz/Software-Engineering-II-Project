from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QPushButton,
    QLabel,
    QScrollArea,
    QFrame,
)


class LayerThumbnail(QFrame):

    clicked = Signal(int)

    def __init__(self, layer_number):
        super().__init__()

        self.layer_number = layer_number

        self.setFixedSize(180, 125)
        self.setFrameShape(QFrame.Box)

        self.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 2px solid #cccccc;
                border-radius: 5px;
            }
        """)

        layout = QVBoxLayout(self)

        label = QLabel(
            f"Layer {layer_number}"
        )

        label.setAlignment(
            Qt.AlignCenter
        )

        layout.addWidget(label)

    def mousePressEvent(self, event):

        self.clicked.emit(
            self.layer_number
        )

        super().mousePressEvent(event)


class LayersPanel(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.layers = []
        self.current_layer = 1

        self.layout = QVBoxLayout(self)

        # New Layer button
        self.new_layer_button = QPushButton(
            "+ New Layer"
        )

        self.new_layer_button.clicked.connect(
            self.add_layer
        )

        self.layout.addWidget(
            self.new_layer_button
        )

        # Scroll area
        self.scroll_area = QScrollArea()

        self.scroll_area.setWidgetResizable(
            True
        )

        self.layer_container = QWidget()

        self.layer_layout = QVBoxLayout(
            self.layer_container
        )

        self.layer_layout.setAlignment(
            Qt.AlignTop
        )

        self.scroll_area.setWidget(
            self.layer_container
        )

        self.layout.addWidget(
            self.scroll_area
        )

        # Start with one layer
        self.add_layer()

    def add_layer(self):

        layer_number = len(self.layers) + 1

        layer = LayerThumbnail(
            layer_number
        )

        layer.clicked.connect(
            self.select_layer
        )

        self.layers.append(
            layer
        )

        self.layer_layout.addWidget(
            layer
        )

        self.select_layer(
            layer_number
        )

    def select_layer(self, layer_number):

        self.current_layer = layer_number

        print(
            f"Selected Layer {layer_number}"
        )

        # Highlight selected layer
        for layer in self.layers:

            if layer.layer_number == layer_number:

                layer.setStyleSheet("""
                    QFrame {
                        background-color: #eeeeee;
                        border: 3px solid #4285f4;
                        border-radius: 5px;
                    }
                """)

            else:

                layer.setStyleSheet("""
                    QFrame {
                        background-color: white;
                        border: 2px solid #cccccc;
                        border-radius: 5px;
                    }
                """)