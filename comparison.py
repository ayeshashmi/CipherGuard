from PyQt5.QtWidgets import QWidget, QTextEdit, QVBoxLayout

class ComparisonReport(QWidget):
    def __init__(self):
        super().__init__()
        self.text_edit = QTextEdit()
        self.text_edit.setReadOnly(True)
        layout = QVBoxLayout()
        layout.addWidget(self.text_edit)
        self.setLayout(layout)

    def generate_report(self, vpn_metrics, ds_metrics):
        report = f"""
        Comparison Report:
        VPN Metrics: {vpn_metrics}
        Digital Signature Metrics: {ds_metrics}
        """
        self.text_edit.setText(report)