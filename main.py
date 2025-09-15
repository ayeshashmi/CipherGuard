from PyQt5.QtWidgets import QApplication
from ui_main import CipherGuardUI
import sys

if __name__ == "__main__":
    app = QApplication(sys.argv)

    # Modern Dark + Blue Theme
    app.setStyleSheet("""
        QMainWindow {
            background-color: #0d1117;
            color: #c9d1d9;
            font-family: Segoe UI, Arial;
            font-size: 14px;
        }
        QLabel {
            color: #c9d1d9;
        }
        QLineEdit, QTextEdit {
            background-color: #161b22;
            color: #ffffff;
            border: 1px solid #30363d;
            border-radius: 6px;
            padding: 6px;
        }
        QLineEdit:focus, QTextEdit:focus {
            border: 1px solid #1f6feb;
        }
        QPushButton {
            background-color: qlineargradient(
                x1:0, y1:0, x2:0, y2:1,
                stop:0 #238636, stop:1 #1f6feb
            );
            color: white;
            border-radius: 8px;
            padding: 8px 12px;
            font-weight: bold;
        }
        QPushButton:hover {
            background-color: #1158c7;
        }
        QTabWidget::pane {
            border: 1px solid #30363d;
            background: #0d1117;
        }
        QTabBar::tab {
            background: #161b22;
            color: #c9d1d9;
            padding: 6px 12px;
            border-top-left-radius: 6px;
            border-top-right-radius: 6px;
        }
        QTabBar::tab:selected {
            background: #1f6feb;
            color: white;
        }
        QTextEdit[readOnly="true"] {
            background-color: #0f1720;
            color: #e6eef8;
        }
    """)

    try:
        window = CipherGuardUI()
        window.show()
        sys.exit(app.exec_())
    except Exception as e:
        print(f"Application failed to start: {e}")