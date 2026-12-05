"""Minimal PySide6 window used only for the Windows packaging spike.

This is not the product UI. The smoke-test mode creates and closes a real
Qt Widgets application so PyInstaller's Qt runtime and platform plugin can
be exercised on a Windows runner.
"""
from __future__ import annotations

import argparse
import sys

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QLabel, QMainWindow


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke-test", action="store_true")
    args = parser.parse_args()

    app = QApplication(sys.argv)
    window = QMainWindow()
    window.setWindowTitle("Energy System Optimizer Pro — packaging spike")
    window.setCentralWidget(
        QLabel("PySide6 packaging smoke test. This is not the final product UI.")
    )
    window.resize(640, 240)
    window.show()

    if args.smoke_test:
        QTimer.singleShot(250, app.quit)

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
