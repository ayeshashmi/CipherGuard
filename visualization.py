from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel
import matplotlib
matplotlib.use('Qt5Agg')  # Explicitly set Qt5 backend
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas

class EncryptionVisualization(QWidget):
    def __init__(self):
        super().__init__()
        try:
            self.figure, self.ax = plt.subplots(figsize=(5, 2))
            self.canvas = FigureCanvas(self.figure)
            layout = QVBoxLayout()
            layout.addWidget(self.canvas)
            self.setLayout(layout)
        except Exception as e:
            print(f"Visualization init failed: {e}")
            self.figure = None
            self.ax = None
            self.canvas = None
            layout = QVBoxLayout()
            layout.addWidget(QLabel("Visualization failed to initialize"))
            self.setLayout(layout)

    def plot_encryption_flow(self, steps):
        if not self.ax or not self.canvas:
            return
        try:
            self.ax.clear()
            self.ax.plot(steps, range(len(steps)), marker='o')
            self.ax.set_title("Encryption Flow")
            self.ax.set_xlabel("Steps")
            self.ax.set_ylabel("Progress")
            self.canvas.draw()
        except Exception as e:
            print(f"Plotting failed: {e}")