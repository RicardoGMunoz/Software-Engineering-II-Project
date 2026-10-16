import sys

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QToolBar,
    QPushButton,
    QDockWidget,
)

from document import Canvas, Document
from timeline import Timeline
from tools import BrushTool, EraserTool, PanTool
from layers import LayersPanel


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
        # Timeline
        # ----------------------------------------------------

        self.timeline = Timeline()

        self.create_timeline_dock()

        self.layers_panel = LayersPanel(self)

        self.create_layers_dock()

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
