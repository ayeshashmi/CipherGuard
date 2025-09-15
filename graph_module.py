# graph_module.py
from PyQt5.QtWidgets import QWidget, QVBoxLayout
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

class PerformanceGraph(QWidget):
    def __init__(self, methods, times):
        super().__init__()
        self.setWindowTitle("CipherGuard: Performance Graph")
        self.setGeometry(200, 200, 700, 500)

        # Figure
        fig = Figure()
        self.canvas = FigureCanvas(fig)
        self.ax = fig.add_subplot(111)

        # Bar chart for real execution times
        self.ax.bar(methods, times, color=['blue','green','red'])
        self.ax.set_ylabel("Execution Time (s)")
        self.ax.set_title("Real Encryption / Signing Performance")

        layout = QVBoxLayout()
        layout.addWidget(self.canvas)
        self.setLayout(layout)
