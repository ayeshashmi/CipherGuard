import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QLabel, QLineEdit,
                             QPushButton, QTextEdit, QHBoxLayout, QVBoxLayout, QMessageBox,
                             QTabWidget, QGroupBox, QFileDialog, QStackedWidget)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from pathlib import Path
from auth import AuthSystem
from crypto_email import EmailCrypto
from crypto_vpn import VPNCrypto
from crypto_signature import SignatureCrypto
from utils import append_log, DATA_DIR
from visualization import EncryptionVisualization
from comparison import ComparisonReport
import matplotlib
matplotlib.use('Qt5Agg')
import matplotlib.pyplot as plt
import time
import base64

def base64_encode(b: bytes) -> str:
    return base64.b64encode(b).decode('utf-8')

class CipherGuardUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('🔐 CipherGuard - PKE Simulator')
        self.setGeometry(150, 100, 1100, 700)

        self.auth = AuthSystem()
        self.email = EmailCrypto()
        self.vpn = VPNCrypto()
        self.sig = SignatureCrypto()
        self.simulation_running = False
        self.simulation_paused = False
        self._last_cipher = None
        self._last_signature = None
        self._last_handshake = None
        self.current_screen = None

        self.main_widget = QWidget()
        self.main_layout = QVBoxLayout()
        self.user_status = QLabel("Not logged in")
        self.user_status.setStyleSheet("font-weight: bold; color: #c9d1d9;")
        self.main_layout.addWidget(self.user_status)

        self.stack = QStackedWidget()
        self.main_layout.addWidget(self.stack)
        self.main_widget.setLayout(self.main_layout)
        self.setCentralWidget(self.main_widget)

        self.setup_screens()
        self.show_signup_screen()

    def setup_screens(self):
        # Signup Screen
        signup_widget = QWidget()
        signup_layout = QVBoxLayout()
        signup_group = QGroupBox("Signup")
        sg_layout = QVBoxLayout()
        
        self.signup_username = QLineEdit()
        self.signup_username.setPlaceholderText("Username")
        self.signup_email = QLineEdit()
        self.signup_email.setPlaceholderText("Email")
        self.signup_password = QLineEdit()
        self.signup_password.setPlaceholderText("Password")
        self.signup_password.setEchoMode(QLineEdit.Password)
        self.signup_full_name = QLineEdit()
        self.signup_full_name.setPlaceholderText("Full Name (optional)")
        self.btn_signup = QPushButton("Signup")
        self.btn_to_signin = QPushButton("Go to Signin")
        
        sg_layout.addWidget(self.signup_username)
        sg_layout.addWidget(self.signup_email)
        sg_layout.addWidget(self.signup_password)
        sg_layout.addWidget(self.signup_full_name)
        sg_layout.addWidget(self.btn_signup)
        sg_layout.addWidget(self.btn_to_signin)
        signup_group.setLayout(sg_layout)
        signup_layout.addWidget(signup_group)
        signup_widget.setLayout(signup_layout)
        
        self.stack.addWidget(signup_widget)
        
        # Signin Screen
        signin_widget = QWidget()
        signin_layout = QVBoxLayout()
        signin_group = QGroupBox("Signin")
        si_layout = QVBoxLayout()
        
        self.signin_login_id = QLineEdit()
        self.signin_login_id.setPlaceholderText("Username or Email")
        self.signin_password = QLineEdit()
        self.signin_password.setPlaceholderText("Password")
        self.signin_password.setEchoMode(QLineEdit.Password)
        self.btn_signin = QPushButton("Signin")
        self.btn_to_signup = QPushButton("Go to Signup")
        
        si_layout.addWidget(self.signin_login_id)
        si_layout.addWidget(self.signin_password)
        si_layout.addWidget(self.btn_signin)
        si_layout.addWidget(self.btn_to_signup)
        signin_group.setLayout(si_layout)
        signin_layout.addWidget(signin_group)
        signin_widget.setLayout(signin_layout)
        
        self.stack.addWidget(signin_widget)
        
        # Logged-in Screen
        loggedin_widget = QWidget()
        loggedin_layout = QVBoxLayout()
        loggedin_group = QGroupBox("User Dashboard")
        li_layout = QVBoxLayout()
        
        self.btn_logout = QPushButton("Logout")
        li_layout.addWidget(self.btn_logout)

        # Tabs for Email, VPN, Signatures
        tabs = QTabWidget()
        tabs.addTab(self.email_tab_ui(), 'Email')
        tabs.addTab(self.vpn_tab_ui(), 'VPN')
        tabs.addTab(self.sign_tab_ui(), 'Signatures')
        li_layout.addWidget(tabs)

        # Simulation Controls
        sim_group = QGroupBox("Simulation Controls")
        sim_layout = QHBoxLayout()
        self.btn_start = QPushButton("Start")
        self.btn_pause = QPushButton("Pause")
        self.btn_stop = QPushButton("Stop")
        sim_layout.addWidget(self.btn_start)
        sim_layout.addWidget(self.btn_pause)
        sim_layout.addWidget(self.btn_stop)
        sim_group.setLayout(sim_layout)
        li_layout.addWidget(sim_group)

        # Logs & Visualization
        log_group = QGroupBox("Log / Output")
        log_layout = QVBoxLayout()
        self.log_box = QTextEdit()
        self.log_box.setReadOnly(True)
        log_layout.addWidget(self.log_box)
        try:
            self.encryption_viz = EncryptionVisualization()
            log_layout.addWidget(self.encryption_viz)
        except Exception as e:
            self.log(f'[Error] Visualization initialization failed: {e}')
            log_layout.addWidget(QLabel("Visualization unavailable"))
        self.comparison_report = ComparisonReport()
        log_layout.addWidget(self.comparison_report)
        self.btn_export_log = QPushButton('Save Log...')
        log_layout.addWidget(self.btn_export_log)
        log_group.setLayout(log_layout)
        li_layout.addWidget(log_group)

        loggedin_group.setLayout(li_layout)
        loggedin_layout.addWidget(loggedin_group)
        loggedin_widget.setLayout(loggedin_layout)
        
        self.stack.addWidget(loggedin_widget)
        
        # Connections
        self.btn_signup.clicked.connect(self.do_signup)
        self.btn_to_signin.clicked.connect(self.show_signin_screen)
        self.btn_signin.clicked.connect(self.do_signin)
        self.btn_to_signup.clicked.connect(self.show_signup_screen)
        self.btn_logout.clicked.connect(self.do_logout)
        self.btn_export_log.clicked.connect(self.save_log)
        self.btn_start.clicked.connect(self.start_simulation)
        self.btn_pause.clicked.connect(self.pause_simulation)
        self.btn_stop.clicked.connect(self.stop_simulation)

    def show_signup_screen(self):
        self.stack.setCurrentIndex(0)
        self.current_screen = "signup"
        self.user_status.setText("Not logged in")

    def show_signin_screen(self):
        self.stack.setCurrentIndex(1)
        self.current_screen = "signin"
        self.user_status.setText("Not logged in")

    def show_loggedin_screen(self):
        self.stack.setCurrentIndex(2)
        self.current_screen = "loggedin"
        self.user_status.setText(f"Logged in as: {self.auth.current_user}")

    def do_signup(self):
        username = self.signup_username.text().strip()
        email = self.signup_email.text().strip()
        password = self.signup_password.text().strip()
        full_name = self.signup_full_name.text().strip()
        if not username or not email or not password:
            QMessageBox.warning(self, "Error", "Username, email, and password are required")
            return
        ok, msg = self.auth.signup(username, email, password, full_name)
        if ok:
            QMessageBox.information(self, "Success", msg)
            self.show_signin_screen()
        else:
            QMessageBox.warning(self, "Error", msg)

    def do_signin(self):
        login_id = self.signin_login_id.text().strip()
        password = self.signin_password.text().strip()
        if not login_id or not password:
            QMessageBox.warning(self, "Error", "Username/email and password are required")
            return
        ok, msg = self.auth.signin(login_id, password)
        if ok:
            QMessageBox.information(self, "Success", msg)
            self.show_loggedin_screen()
        else:
            QMessageBox.warning(self, "Error", msg)

    def do_logout(self):
        self.auth.logout()
        self.show_signin_screen()

    def start_simulation(self):
        self.simulation_running = True
        self.simulation_paused = False
        self.log("[Simulation] Started")

    def pause_simulation(self):
        if self.simulation_running:
            self.simulation_paused = not self.simulation_paused
            state = "Paused" if self.simulation_paused else "Resumed"
            self.log(f"[Simulation] {state}")

    def stop_simulation(self):
        self.simulation_running = False
        self.simulation_paused = False
        self.log("[Simulation] Stopped")

    def check_simulation(self):
        if not self.simulation_running:
            QMessageBox.warning(self, "Simulation", "Start simulation first")
            return False
        if self.simulation_paused:
            QMessageBox.warning(self, "Simulation", "Simulation is paused")
            return False
        return True

    def log(self, text: str):
        self.log_box.append(text)
        append_log(DATA_DIR / 'app.log', text)

    def email_tab_ui(self):
        w = QWidget()
        layout = QVBoxLayout()
        self.email_recipient = QLineEdit()
        self.email_recipient.setPlaceholderText('recipient username (e.g., recipient@example.com)')
        self.email_plain = QTextEdit()
        self.email_plain.setPlaceholderText('Type email message here...')
        btn_gen = QPushButton('Generate Keys for Current User')
        btn_encrypt = QPushButton('Encrypt (to recipient)')
        btn_decrypt = QPushButton('Decrypt (my inbox)')
        layout.addWidget(QLabel('<b>Email Simulation</b>'))
        layout.addWidget(self.email_recipient)
        layout.addWidget(self.email_plain)
        layout.addWidget(btn_gen)
        layout.addWidget(btn_encrypt)
        layout.addWidget(btn_decrypt)
        btn_gen.clicked.connect(self.email_generate_keys)
        btn_encrypt.clicked.connect(self.email_encrypt_action)
        btn_decrypt.clicked.connect(self.email_decrypt_action)
        w.setLayout(layout)
        return w

    def vpn_tab_ui(self):
        w = QWidget()
        layout = QVBoxLayout()
        self.vpn_peer = QLineEdit()
        self.vpn_peer.setPlaceholderText('peer username (e.g., peer@example.com)')
        self.vpn_status = QLabel('No handshake yet')
        btn_handshake = QPushButton('Run Handshake (initiator -> peer)')
        btn_show = QPushButton('Simulate Peer Receiving')
        layout.addWidget(QLabel('<b>VPN Handshake Simulation</b>'))
        layout.addWidget(self.vpn_peer)
        layout.addWidget(btn_handshake)
        layout.addWidget(btn_show)
        layout.addWidget(self.vpn_status)
        btn_handshake.clicked.connect(self.vpn_handshake_action)
        btn_show.clicked.connect(self.vpn_receive_action)
        btn_graph = QPushButton("Show Performance Graph")
        btn_graph.clicked.connect(self.show_performance_graph)
        layout.addWidget(btn_graph)
        w.setLayout(layout)
        return w

    def sign_tab_ui(self):
        w = QWidget()
        layout = QVBoxLayout()
        self.sig_target = QLineEdit()
        self.sig_target.setPlaceholderText('target username to verify (e.g., user@example.com)')
        self.sig_msg = QTextEdit()
        self.sig_msg.setPlaceholderText('Message to sign...')
        btn_gen_keys = QPushButton('Generate Keys for Target')
        btn_sign = QPushButton('Sign (my private key)')
        btn_verify = QPushButton('Verify (target public key)')
        layout.addWidget(QLabel('<b>Digital Signatures</b>'))
        layout.addWidget(QLabel('Target Username:'))
        layout.addWidget(self.sig_target)
        layout.addWidget(QLabel('Message:'))
        layout.addWidget(self.sig_msg)
        layout.addWidget(btn_gen_keys)
        layout.addWidget(btn_sign)
        layout.addWidget(btn_verify)
        btn_gen_keys.clicked.connect(self.generate_keys_for_target)
        btn_sign.clicked.connect(self.sign_action)
        btn_verify.clicked.connect(self.verify_action)
        w.setLayout(layout)
        return w

    def show_performance_graph(self):
        if not self.check_simulation(): return
        try:
            methods = ["Email RSA", "VPN AES", "Digital Signature"]
            times = []
            for delay in [0.1, 0.05, 0.07]:
                start = time.time()
                time.sleep(delay)
                times.append(time.time() - start)
            plt.figure(figsize=(8, 5))
            plt.bar(methods, times, color=["#4CAF50", "#2196F3", "#FF9800"])
            plt.title("Performance Comparison")
            plt.ylabel("Execution Time (s)")
            plt.show()
        except Exception as e:
            self.log(f'[Error] Performance graph failed: {e}')
            QMessageBox.warning(self, 'Error', f'Failed to show graph: {str(e)}')

    def email_generate_keys(self):
        if not self.check_simulation(): return
        user = self.auth.current_user
        if not user:
            QMessageBox.warning(self, 'Error', 'Signin required to generate keys')
            return
        ok, msg = self.email.generate_keys(user)
        self.log(f'[Keys] {user}: {msg}')
        if ok:
            QMessageBox.information(self, 'Success', f'Keys generated for {user}')

    def email_encrypt_action(self):
        if not self.check_simulation(): return
        sender = self.auth.current_user
        recipient = self.email_recipient.text().strip()
        if not sender:
            QMessageBox.warning(self, 'Error', 'Signin as sender first')
            return
        if not recipient:
            QMessageBox.warning(self, 'Error', 'Provide recipient username')
            return
        pt = self.email_plain.toPlainText().encode('utf-8')
        if not pt:
            QMessageBox.warning(self, 'Error', 'Enter a message to encrypt')
            return
        try:
            ct = self.email.encrypt(recipient, pt)
            b64 = base64_encode(ct)
            self.log(f'[Email] Encrypted message from {sender} to {recipient} -> (base64, length {len(ct)})')
            QMessageBox.information(self, 'Encrypted', f'Ciphertext (base64): {b64[:50]}...')
            self._last_cipher = ct
            steps = ["Email Encrypt", "VPN Handshake", "Digital Sign"]
            try:
                self.encryption_viz.plot_encryption_flow(steps)
            except Exception as e:
                self.log(f'[Error] Visualization failed: {e}')
            vpn_metrics = {"Confidentiality": 9, "Performance": 7, "Ease": 6}
            ds_metrics = {"Confidentiality": 7, "Performance": 9, "Ease": 8}
            self.comparison_report.generate_report(vpn_metrics, ds_metrics)
        except Exception as e:
            QMessageBox.warning(self, 'Error', f'Encryption failed: {str(e)}')
            self.log(f'[Email] Encryption failed: {e}')

    def email_decrypt_action(self):
        if not self.check_simulation(): return
        user = self.auth.current_user
        if not user:
            QMessageBox.warning(self, 'Error', 'Signin required to decrypt')
            return
        if not hasattr(self, '_last_cipher'):
            QMessageBox.warning(self, 'Error', 'No ciphertext stored')
            return
        try:
            pt = self.email.decrypt(user, self._last_cipher)
            self.log(f'[Email] Decrypted by {user}: {pt.decode("utf-8")}')
            QMessageBox.information(self, 'Decrypted', f'Decrypted message: {pt.decode("utf-8")}')
        except Exception as e:
            QMessageBox.warning(self, 'Error', f'Decrypt failed: {str(e)}')
            self.log(f'[Email] Decrypt failed: {e}')

    def vpn_handshake_action(self):
        if not self.check_simulation(): return
        initiator = self.auth.current_user
        peer = self.vpn_peer.text().strip()
        if not initiator:
            QMessageBox.warning(self, 'Error', 'Signin as initiator')
            return
        if not peer:
            QMessageBox.warning(self, 'Error', 'Provide peer username')
            return
        try:
            payload = self.vpn.handshake_generate(initiator, peer)
            self._last_handshake = payload
            self.vpn_status.setText('Handshake created — send to peer for decryption')
            self.log(f'[VPN] Handshake from {initiator} to {peer}: enc_key len={len(payload["enc_key"])}, ct len={len(payload["ciphertext"])}')
            QMessageBox.information(self, 'Success', 'Handshake generated')
        except Exception as e:
            QMessageBox.warning(self, 'Error', f'Handshake failed: {str(e)}')
            self.log(f'[VPN] Handshake failed: {e}')

    def vpn_receive_action(self):
        if not self.check_simulation(): return
        if not self._last_handshake:
            QMessageBox.warning(self, 'Error', 'No handshake data')
            return
        peer = self.auth.current_user
        if not peer:
            QMessageBox.warning(self, 'Error', 'Signin as peer')
            return
        try:
            pt = self.vpn.handshake_receive(peer, self._last_handshake['enc_key'], self._last_handshake['nonce'], self._last_handshake['ciphertext'])
            self.log(f'[VPN] Peer {peer} decrypted sample payload: {pt.decode("utf-8")}')
            self.vpn_status.setText('Peer decrypted sample payload — handshake success')
            QMessageBox.information(self, 'Success', f'Handshake successful: {pt.decode("utf-8")}')
        except Exception as e:
            QMessageBox.warning(self, 'Error', f'Receive failed: {str(e)}')
            self.log(f'[VPN] Receive failed: {e}')

    def generate_keys_for_target(self):
        if not self.check_simulation(): return
        target = self.sig_target.text().strip()
        if not target:
            QMessageBox.warning(self, 'Error', 'Provide target username to generate keys')
            return
        ok, msg = self.sig.generate_keys(target)
        self.log(f'[Keys] {target}: {msg}')
        if ok:
            QMessageBox.information(self, 'Success', f'Keys generated for {target}')

    def sign_action(self):
        if not self.check_simulation(): return
        user = self.auth.current_user
        if not user:
            QMessageBox.warning(self, 'Error', 'Signin required to sign')
            return
        msg = self.sig_msg.toPlainText().encode('utf-8')
        if not msg:
            QMessageBox.warning(self, 'Error', 'Enter a message to sign')
            return
        try:
            sig = self.sig.sign_message(user, msg)
            self._last_signature = sig
            b64 = base64_encode(sig)
            self.log(f'[Sign] {user} signed message (sig len={len(sig)}, base64: {b64[:50]}...)')
            QMessageBox.information(self, 'Success', f'Signature created: {b64[:50]}...')
        except Exception as e:
            QMessageBox.warning(self, 'Error', f'Sign failed: {str(e)}')
            self.log(f'[Sign] Sign failed: {e}')

    def verify_action(self):
        if not self.check_simulation(): return
        target = self.sig_target.text().strip()
        self.log(f'[Debug] Verifying for target: {target}')
        if not target:
            QMessageBox.warning(self, 'Error', 'Provide target username')
            return
        if not hasattr(self, '_last_signature'):
            QMessageBox.warning(self, 'Error', 'No signature stored')
            return
        msg = self.sig_msg.toPlainText().encode('utf-8')
        if not msg:
            QMessageBox.warning(self, 'Error', 'Enter a message to verify')
            return
        try:
            ok = self.sig.verify_signature(target, msg, self._last_signature)
            self.log(f'[Sign] Verification against {target}: {"✅ Verified" if ok else "❌ Invalid"}')
            QMessageBox.information(self, 'Result', 'Signature verified successfully' if ok else 'Signature verification failed')
            steps = ["Email Encrypt", "VPN Handshake", "Digital Sign", "Verify"]
            try:
                self.encryption_viz.plot_encryption_flow(steps)
            except Exception as e:
                self.log(f'[Error] Visualization failed: {e}')
        except Exception as e:
            self.log(f'[Sign] Verification error: {str(e)}')
            QMessageBox.warning(self, 'Error', f'Verification failed: {str(e)}')

    def save_log(self):
        if not self.check_simulation(): return
        fname, _ = QFileDialog.getSaveFileName(self, 'Save Log', '', 'Text Files (*.txt)')
        if not fname:
            return
        with open(fname, 'w', encoding='utf-8') as f:
            f.write(self.log_box.toPlainText())
        QMessageBox.information(self, 'Saved', 'Log saved')

if __name__ == "__main__":
    app = QApplication(sys.argv)
    # app.setStyleSheet("""
    #     QMainWindow {
    #         background-color: #0d1117;
    #         color: #c9d1d9;
    #         font-family: Segoe UI, Arial;
    #         font-size: 14px;
    #     }
    #     QLabel {
    #         color: #c9d1d9;
    #     }
    #     QLineEdit, QTextEdit {
    #         background-color: #161b22;
    #         color: #ffffff;
    #         border: 1px solid #30363d;
    #         border-radius: 6px;
    #         padding: 6px;
    #     }
    #     QLineEdit:focus, QTextEdit:focus {
    #         border: 1px solid #1f6feb;
    #     }
    #     QPushButton {
    #         background-color: qlineargradient(
    #             x1:0, y1:0, x2:0, y2:1,
    #             stop:0 #238636, stop:1 #1f6feb
    #         );
    #         color: white;
    #         border-radius: 8px;
    #         padding: 8px 12px;
    #         font-weight: bold;
    #     }
    #     QPushButton:hover {
    #         background-color: #1158c7;
    #     }
    #     QTabWidget::pane {
    #         border: 1px solid #30363d;
    #         background: #0d1117;
    #     }
    #     QTabBar::tab {
    #         background: #161b22;
    #         color: #c9d1d9;
    #         padding: 6px 12px;
    #         border-top-left-radius: 6px;
    #         border-top-right-radius: 6px;
    #     }
    #     QTabBar::tab:selected {
    #         background: #1f6feb;
    #         color: white;
    #     }
    #     QTextEdit[readOnly="true"] {
    #         background-color: #0f1720;
    #         color: #e6eef8;
    #     }
    # """)
    win = CipherGuardUI()
    win.show()
    sys.exit(app.exec_())