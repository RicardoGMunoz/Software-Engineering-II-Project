import sys

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QToolBar,
    QPushButton,
    QDockWidget,
    QWidget,
    QColorDialog,
    QVBoxLayout,
    QLabel,
)
from PySide6.QtGui import (
    QColor,
    QShortcut,
    QKeySequence,
)

from models.document import Canvas, Document
from controllers.timeline import Timeline
from controllers.tools import BrushTool, EraserTool, PanTool
from models.layers import LayersPanel


class AnimationEditor(QMainWindow):

    def __init__(self):
        super().__init__()

        # ----------------------------------------------------
        # Window
        # ----------------------------------------------------

        self.setWindowTitle("Animation Editor")

        self.resize(
            1000,
            700
        )

        # ----------------------------------------------------
        # Document
        # ----------------------------------------------------

        self.document = Document()

        # ----------------------------------------------------
        # Canvas
        # ----------------------------------------------------

        self.canvas = Canvas(
            self.document
        )

        self.setCentralWidget(
            self.canvas
        )

        # ----------------------------------------------------
        # Tools
        # ----------------------------------------------------

        self.brush_tool = BrushTool(
            self.canvas
        )

        self.eraser_tool = EraserTool(
            self.canvas
        )

        self.pan_tool = PanTool(
            self.canvas
        )

        # Start with brush selected.
        self.canvas.set_tool(
            self.brush_tool
        )

        # ----------------------------------------------------
        # Top Toolbar
        # ----------------------------------------------------

        self.create_toolbar()

        # ----------------------------------------------------
        # Color Picker
        # ----------------------------------------------------
        self.color_picker = ColorPicker(self)
        self.create_color_dock()

        # ----------------------------------------------------
        # Timeline
        # ----------------------------------------------------

        self.timeline = Timeline()

        self.create_timeline_dock()

        self.layers_panel = LayersPanel(
            self.document,
            self.canvas,
            self
        )

        self.create_layers_dock()


        # Connect color to brush
        self.color_picker.color_changed.connect(
            self.brush_tool.set_color
        )

        self.timeline.set_document(
            self.document,
            self.canvas,
            self.layers_panel,
        )

        # ----------------------------------------------------
        # Center Canvas
        # ----------------------------------------------------

        QTimer.singleShot(
            0,
            self.canvas.center_image
        )

        # ----------------------------------------------------
        # Undo and Redo Shortcut
        # ----------------------------------------------------
        unod_shortcut = QShortcut(QKeySequence("Ctrl+Z"), self)
        unod_shortcut.activated.connect(self.canvas.undo)

        redo_shortcut = QShortcut(QKeySequence("Ctrl+Shift+Z"), self)
        redo_shortcut.activated.connect(self.canvas.redo)

        # ----------------------------------------------------
        # Brush size shortcuts
        # ----------------------------------------------------
        brush_size_up = QShortcut(QKeySequence("]"),self)
        brush_size_up.activated.connect(self.brush_tool.increase_size)

        brush_size_down = QShortcut(QKeySequence("["),self)
        brush_size_down.activated.connect(self.brush_tool.decrease_size)

    # --------------------------------------------------------
    # Toolbar
    # --------------------------------------------------------

    def create_toolbar(self):

        toolbar = QToolBar(
            "Tools",
            self
        )

        toolbar.setMovable(False)

        self.addToolBar(
            Qt.TopToolBarArea,
            toolbar
        )

        # Brush
        brush_button = QPushButton(
            "Brush"
        )

        brush_button.clicked.connect(
            lambda: self.canvas.set_tool(
                self.brush_tool
            )
        )

        toolbar.addWidget(
            brush_button
        )

        # Eraser
        eraser_button = QPushButton(
            "Eraser"
        )

        eraser_button.clicked.connect(
            lambda: self.canvas.set_tool(
                self.eraser_tool
            )
        )

        toolbar.addWidget(
            eraser_button
        )

        # Pan
        pan_button = QPushButton(
            "Pan"
        )

        pan_button.clicked.connect(
            lambda: self.canvas.set_tool(
                self.pan_tool
            )
        )

        toolbar.addWidget(
            pan_button
        )

    # --------------------------------------------------------
    # Color Dock
    # --------------------------------------------------------
    def create_color_dock(self):
        color_dock = QDockWidget("Color Picker", self)

        color_dock.setAllowedAreas(Qt.DockWidgetArea.LeftDockWidgetArea)

        color_dock.setMinimumWidth(200)

        color_dock.setWidget(self.color_picker)

        self.addDockWidget(
            Qt.DockWidgetArea.LeftDockWidgetArea,
            color_dock
        )

    # --------------------------------------------------------
    # Timeline Dock
    # --------------------------------------------------------

    def create_timeline_dock(self):

        timeline_dock = QDockWidget(
            "Timeline",
            self
        )

        timeline_dock.setAllowedAreas(
            Qt.BottomDockWidgetArea
        )

        timeline_dock.setWidget(
            self.timeline
        )

        self.addDockWidget(
            Qt.BottomDockWidgetArea,
            timeline_dock
        )

    def create_layers_dock(self):

        layers_dock = QDockWidget(
        "Layers",
        self
        )

        layers_dock.setAllowedAreas(
        Qt.RightDockWidgetArea
        )

        layers_dock.setMinimumWidth(
        210
        )

        layers_dock.setWidget(
        self.layers_panel
        )

        self.addDockWidget(
        Qt.RightDockWidgetArea,
        layers_dock
        )

# ============================================================
# Color Picker Class
# ============================================================
class ColorPicker(QWidget):

    color_changed = Signal(object)

    def __init__(self, parent=None):
        super().__init__(parent)

        self.selected_color = QColor("#000000")

        self.button = QPushButton("Choose Color")
        self.color_preview = QLabel(" #000000")

        self.color_preview.setAlignment(
            Qt.AlignmentFlag.AlignHCenter
        )
        self.color_preview.setMinimumHeight(40)

        layout = QVBoxLayout(self)
        layout.addWidget(self.button)
        layout.addWidget(self.color_preview)
        layout.addStretch()

        self.button.clicked.connect(self.select_color)
        self.update_preview()

    def select_color(self):
        color = QColorDialog.getColor(
            self.selected_color,
            self,
            "Choose Brush Color"
        )

        if not color.isValid():
            return

        self.selected_color = color
        self.update_preview()

        # Convert QColor to RGBA for Pillow
        rgba = (
            color.red(),
            color.green(),
            color.blue(),
            color.alpha()
        )

        self.color_changed.emit(rgba)

    def update_preview(self):
        color_name = self.selected_color.name()

        self.color_preview.setText(color_name)
        self.color_preview.setStyleSheet(
            f"""
            background-color: {color_name};
            color: {
                "white"
                if self.selected_color.lightness() < 128
                else "black"
            };
            border: 1px solid grey;
            """
        )

# ============================================================
# START APPLICATION
# ============================================================

if __name__ == "__main__":

    app = QApplication(
        sys.argv
    )

    window = AnimationEditor()

    window.show()

    sys.exit(
        app.exec()
    )
