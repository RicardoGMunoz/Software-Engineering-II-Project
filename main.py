'''
Main file is for running the application.
'''
import sys

from PySide6.QtWidgets import (
    QApplication,
)

from views.gui import AnimationEditor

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