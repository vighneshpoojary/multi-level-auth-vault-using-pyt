from PyQt6.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QHBoxLayout, QGridLayout, QFileDialog, QMessageBox,
    QStackedWidget, QFrame, QProgressBar, QTextEdit, QListWidget, QListWidgetItem,
    QTabWidget, QDialog, QDialogButtonBox, QScrollArea
)
from PyQt6.QtCore import Qt, QTimer, QSize, QPropertyAnimation, QEasingCurve, QPoint, pyqtProperty
from PyQt6.QtGui import QPixmap, QIcon, QFont, QPainter, QColor, QLinearGradient, QPalette
from PIL import Image
import sys, math, os, shutil, json, datetime
import pickle

# ---------------- User Database ----------------
user_db = {}

# ---------------- 3D Animation Effects ----------------
class AnimatedWidget(QWidget):
    def __init__(self):
        super().__init__()
        self._rotation = 0
        self._scale = 1.0
        self._opacity = 1.0
        
    def get_rotation(self):
        return self._rotation
        
    def set_rotation(self, rotation):
        self._rotation = rotation
        self.update()
        
    def get_scale(self):
        return self._scale
        
    def set_scale(self, scale):
        self._scale = scale
        self.update()
        
    def get_opacity(self):
        return self._opacity
        
    def set_opacity(self, opacity):
        self._opacity = opacity
        self.update()

    rotation = pyqtProperty(float, get_rotation, set_rotation)
    scale = pyqtProperty(float, get_scale, set_scale)
    opacity = pyqtProperty(float, get_opacity, set_opacity)

class FloatingButton(QPushButton):
    def __init__(self, text, color="#007ACC", font_size=16):
        super().__init__(text)
        self.setFixedHeight(60)
        self.original_style = f"""
            QPushButton {{
                background-color: {color};
                color: white;
                border: none;
                border-radius: 15px;
                font-size: {font_size}px;
                font-weight: bold;
                padding: 10px;
            }}
            QPushButton:hover {{
                background-color: {self.lighten_color(color)};
            }}
            QPushButton:pressed {{
                background-color: {self.darken_color(color)};
            }}
        """
        self.setStyleSheet(self.original_style)
        
        # Floating animation
        self.float_animation = QPropertyAnimation(self, b"pos")
        self.float_animation.setDuration(2000)
        self.float_animation.setLoopCount(-1)
        
    def start_floating(self):
        original_pos = self.pos()
        self.float_animation.setStartValue(original_pos)
        self.float_animation.setEndValue(original_pos + QPoint(0, -10))
        self.float_animation.setEasingCurve(QEasingCurve.Type.InOutQuad)
        self.float_animation.start()

    def lighten_color(self, hex_color):
        hex_color = hex_color.lstrip('#')
        rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        lighter = tuple(min(255, c + 40) for c in rgb)
        return '#%02x%02x%02x' % lighter

    def darken_color(self, hex_color):
        hex_color = hex_color.lstrip('#')
        rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        darker = tuple(max(0, c - 40) for c in rgb)
        return '#%02x%02x%02x' % darker

class GlowLabel(QLabel):
    def __init__(self, text, glow_color="#00ff88"):
        super().__init__(text)
        self._glow_intensity = 0
        self.glow_color = glow_color
        
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.update_style()
        
        self.glow_animation = QPropertyAnimation(self, b"glow_intensity")
        self.glow_animation.setDuration(1500)
        self.glow_animation.setStartValue(0)
        self.glow_animation.setEndValue(10)
        self.glow_animation.setLoopCount(-1)
        self.glow_animation.setEasingCurve(QEasingCurve.Type.InOutSine)

    def get_glow_intensity(self):
        return self._glow_intensity

    def set_glow_intensity(self, value):
        self._glow_intensity = value
        self.update_style()

    def update_style(self):
        self.setStyleSheet(f"""
            QLabel {{
                color: white;
                font-size: 32px;
                font-weight: bold;
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 {self.glow_color},
                    stop:0.5 transparent,
                    stop:1 {self.glow_color}
                );
                border-radius: 15px;
                padding: 10px;
            }}
        """)

    glow_intensity = pyqtProperty(float, get_glow_intensity, set_glow_intensity)

    def start_glow(self):
        self.glow_animation.start()

# ---------------- Modern Styled Widgets ----------------
class ModernLineEdit(QLineEdit):
    def __init__(self, placeholder="", font_size=16, password=False):
        super().__init__()
        self.setPlaceholderText(placeholder)
        self.setFixedHeight(50)
        self.setStyleSheet(f"""
            QLineEdit {{
                border: 2px solid #555;
                border-radius: 10px;
                padding: 0 15px;
                font-size: {font_size}px;
                background-color: #2a2a2a;
                color: white;
            }}
            QLineEdit:focus {{
                border-color: #007ACC;
                background-color: #333333;
            }}
        """)
        if password:
            self.setEchoMode(QLineEdit.EchoMode.Password)

# ---------------- Document Management System ----------------
class DocumentManager:
    @staticmethod
    def save_document(username, doc_name, content, is_file=False):
        doc_dir = f"user_docs/{username}"
        os.makedirs(doc_dir, exist_ok=True)
        
        doc_data = {
            'name': doc_name,
            'type': 'file' if is_file else 'text',
            'created': datetime.datetime.now().isoformat(),
            'content': content if not is_file else None,
            'file_path': content if is_file else None
        }
        
        doc_path = os.path.join(doc_dir, f"{doc_name}.pkl")
        with open(doc_path, 'wb') as f:
            pickle.dump(doc_data, f)
        
        return doc_path

    @staticmethod
    def load_documents(username):
        doc_dir = f"user_docs/{username}"
        if not os.path.exists(doc_dir):
            return []
        
        documents = []
        for file in os.listdir(doc_dir):
            if file.endswith('.pkl'):
                with open(os.path.join(doc_dir, file), 'rb') as f:
                    doc_data = pickle.load(f)
                    documents.append(doc_data)
        
        return documents

    @staticmethod
    def delete_document(username, doc_name):
        doc_path = f"user_docs/{username}/{doc_name}.pkl"
        if os.path.exists(doc_path):
            os.remove(doc_path)
            return True
        return False

# ---------------- Registration Window ----------------
class RegistrationWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Secure Vault - Registration")
        self.setGeometry(100, 100, 1000, 800)
        self.apply_3d_gradient()
        
        self.layout = QVBoxLayout()
        self.layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.setSpacing(20)
        self.setLayout(self.layout)

        # Animated title with glow
        self.title = GlowLabel("Create Your Secure Account", "#ff6b6b")
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(self.title)
        QTimer.singleShot(100, self.title.start_glow)

        # Progress indicator
        self.progress_bar = QProgressBar()
        self.progress_bar.setMaximum(4)
        self.progress_bar.setValue(1)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 2px solid #555;
                border-radius: 10px;
                text-align: center;
                color: white;
                height: 20px;
                background-color: #2a2a2a;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00ff88, stop:1 #00ccff);
                border-radius: 8px;
            }
        """)
        self.layout.addWidget(self.progress_bar)

        # Create stacked widget for different registration steps
        self.stacked_widget = QStackedWidget()
        self.layout.addWidget(self.stacked_widget)

        # Steps
        self.step1 = self.create_credentials_step()
        self.step2 = self.create_color_step()
        self.step3 = self.create_image_step()
        
        self.stacked_widget.addWidget(self.step1)
        self.stacked_widget.addWidget(self.step2)
        self.stacked_widget.addWidget(self.step3)

        self.current_step = 1
        self.user_data = {}

    def apply_3d_gradient(self):
        gradient = """
            background: qlineargradient(
                x1:0, y1:0, x2:1, y2:1,
                stop:0 #667eea,
                stop:0.5 #764ba2,
                stop:1 #f093fb
            );
        """
        self.setStyleSheet(f"background: {gradient}")

    def create_credentials_step(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(20)

        label = QLabel("Step 1: Create Your Credentials")
        label.setStyleSheet("font-size: 24px; color: white; font-weight: bold;")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)

        self.username_input = ModernLineEdit("Enter Username / Email", 18)
        layout.addWidget(self.username_input)

        self.password_input = ModernLineEdit("Enter Password", 18, password=True)
        layout.addWidget(self.password_input)

        next_btn = FloatingButton("Continue to Color Selection", "#00cc88")
        next_btn.clicked.connect(self.next_to_colors)
        layout.addWidget(next_btn)

        widget.setLayout(layout)
        return widget

    def create_color_step(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(20)

        label = QLabel("Step 2: Select 3 VIBGYOR Colors")
        label.setStyleSheet("font-size: 24px; color: white; font-weight: bold;")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)

        self.colours = ["Violet", "Indigo", "Blue", "Green", "Yellow", "Orange", "Red"]
        self.selected_colours = []
        
        color_layout = QGridLayout()
        color_layout.setSpacing(15)
        
        for i, colour in enumerate(self.colours):
            btn = QPushButton()
            btn.setCheckable(True)
            btn.setFixedSize(70, 70)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {colour.lower()};
                    border-radius: 35px;
                    border: 3px solid transparent;
                }}
                QPushButton:checked {{
                    border: 3px solid white;
                }}
                QPushButton:hover {{
                    border: 2px solid #ffffff;
                }}
            """)
            btn.clicked.connect(lambda checked, c=colour: self.toggle_colour(c, checked))
            color_layout.addWidget(btn, i // 4, i % 4)
        
        layout.addLayout(color_layout)

        self.selection_label = QLabel("Selected: None")
        self.selection_label.setStyleSheet("font-size: 16px; color: #cccccc;")
        self.selection_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.selection_label)

        btn_layout = QHBoxLayout()
        back_btn = FloatingButton("Back", "#ff6b6b")
        back_btn.clicked.connect(self.back_to_credentials)
        btn_layout.addWidget(back_btn)

        next_btn = FloatingButton("Continue to Image Puzzle", "#00cc88")
        next_btn.clicked.connect(self.next_to_image)
        btn_layout.addWidget(next_btn)

        layout.addLayout(btn_layout)
        widget.setLayout(layout)
        return widget

    def create_image_step(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(20)

        label = QLabel("Step 3: Create Image Puzzle")
        label.setStyleSheet("font-size: 24px; color: white; font-weight: bold;")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)

        self.image_btn = FloatingButton("Select Your Puzzle Image", "#9b59b6")
        self.image_btn.clicked.connect(self.select_image)
        layout.addWidget(self.image_btn)

        self.grid_container = QFrame()
        self.grid_container.setStyleSheet("background-color: rgba(0,0,0,0.3); border-radius: 15px; padding: 20px;")
        grid_layout = QVBoxLayout()
        self.grid_container.setLayout(grid_layout)

        self.grid_label = QLabel("Please select an image first")
        self.grid_label.setStyleSheet("font-size: 16px; color: #cccccc;")
        self.grid_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        grid_layout.addWidget(self.grid_label)

        self.grid_widget = QWidget()
        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(5)
        self.grid_widget.setLayout(self.grid_layout)
        grid_layout.addWidget(self.grid_widget)

        layout.addWidget(self.grid_container)

        self.grid_selection_label = QLabel("Selected pieces: 0/3")
        self.grid_selection_label.setStyleSheet("font-size: 16px; color: #00ff88; font-weight: bold;")
        self.grid_selection_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.grid_selection_label)

        btn_layout = QHBoxLayout()
        back_btn = FloatingButton("Back", "#ff6b6b")
        back_btn.clicked.connect(self.back_to_colors)
        btn_layout.addWidget(back_btn)

        self.register_btn = FloatingButton("Complete Registration", "#00cc88")
        self.register_btn.clicked.connect(self.complete_registration)
        btn_layout.addWidget(self.register_btn)

        layout.addLayout(btn_layout)
        widget.setLayout(layout)
        return widget

    def toggle_colour(self, colour, checked):
        if checked and colour not in self.selected_colours and len(self.selected_colours) < 3:
            self.selected_colours.append(colour)
        elif not checked and colour in self.selected_colours:
            self.selected_colours.remove(colour)
        
        status = ", ".join(self.selected_colours) if self.selected_colours else "None"
        self.selection_label.setText(f"Selected: {status}")

    def select_image(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Puzzle Image", "", "Images (*.png *.jpg *.jpeg *.bmp)"
        )
        if path:
            self.user_data['image_path'] = path
            self.show_image_grid(path)
            self.image_btn.setText("Image Selected ✓")
            self.image_btn.setStyleSheet(self.image_btn.styleSheet().replace("#9b59b6", "#27ae60"))

    def show_image_grid(self, image_path):
        for i in reversed(range(self.grid_layout.count())):
            widget = self.grid_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()

        self.grid_label.setText("Select exactly 3 grid pieces for your puzzle:")
        
        img = Image.open(image_path)
        w, h = img.size
        rows, cols = 4, 4
        piece_w, piece_h = w // cols, h // rows
        
        tmp_dir = "temp_pieces"
        if os.path.exists(tmp_dir):
            shutil.rmtree(tmp_dir)
        os.makedirs(tmp_dir)
        
        self.selected_pieces = []
        
        for i in range(rows):
            for j in range(cols):
                left = j * piece_w
                upper = i * piece_h
                right = (j + 1) * piece_w
                lower = (i + 1) * piece_h
                
                piece = img.crop((left, upper, right, lower))
                piece_path = os.path.join(tmp_dir, f"piece_{i}_{j}.png")
                piece.save(piece_path)
                
                btn = QPushButton()
                btn.setFixedSize(85, 85)
                pixmap = QPixmap(piece_path)
                btn.setIcon(QIcon(pixmap.scaled(80, 80, Qt.AspectRatioMode.KeepAspectRatio)))
                btn.setIconSize(QSize(80, 80))
                btn.setCheckable(True)
                btn.setStyleSheet("""
                    QPushButton {
                        border: 2px solid transparent;
                        border-radius: 5px;
                    }
                    QPushButton:checked {
                        border: 3px solid #00ff88;
                    }
                    QPushButton:hover {
                        border: 2px solid #ffffff;
                    }
                """)
                
                btn.clicked.connect(lambda checked, x=i, y=j: self.select_grid_piece(x, y, checked))
                self.grid_layout.addWidget(btn, i, j)

    def select_grid_piece(self, i, j, checked):
        piece = (i, j)
        
        if checked and piece not in self.selected_pieces:
            if len(self.selected_pieces) < 3:
                self.selected_pieces.append(piece)
            else:
                sender = self.sender()
                sender.setChecked(False)
                return
        elif not checked and piece in self.selected_pieces:
            self.selected_pieces.remove(piece)
        
        self.grid_selection_label.setText(f"Selected pieces: {len(self.selected_pieces)}/3")
        self.register_btn.setEnabled(len(self.selected_pieces) == 3)

    def next_to_colors(self):
        username = self.username_input.text()
        password = self.password_input.text()
        
        if not username or not password:
            QMessageBox.warning(self, "Missing Information", "Please enter both username and password!")
            return
        
        self.user_data['username'] = username
        self.user_data['password'] = password
        self.stacked_widget.setCurrentIndex(1)
        self.progress_bar.setValue(2)
        self.current_step = 2

    def next_to_image(self):
        if len(self.selected_colours) != 3:
            QMessageBox.warning(self, "Selection Required", "Please select exactly 3 colors!")
            return
        
        self.user_data['colors'] = self.selected_colours.copy()
        self.stacked_widget.setCurrentIndex(2)
        self.progress_bar.setValue(3)
        self.current_step = 3

    def back_to_credentials(self):
        self.stacked_widget.setCurrentIndex(0)
        self.progress_bar.setValue(1)
        self.current_step = 1

    def back_to_colors(self):
        self.stacked_widget.setCurrentIndex(1)
        self.progress_bar.setValue(2)
        self.current_step = 2

    def complete_registration(self):
        if len(self.selected_pieces) != 3:
            QMessageBox.warning(self, "Selection Required", "Please select exactly 3 grid pieces!")
            return
        
        user_db[self.user_data['username']] = {
            "password": self.user_data['password'],
            "colours": self.user_data['colors'],
            "image": self.user_data['image_path'],
            "grids": self.selected_pieces.copy(),
        }
        
        self.progress_bar.setValue(4)
        QMessageBox.information(self, "Success", "Registration Completed Successfully!")
        
        if os.path.exists("temp_pieces"):
            shutil.rmtree("temp_pieces")
        
        self.hide()
        self.login_window = FirstLevelAuth()
        self.login_window.show()

# ---------------- First-Level Login ----------------
class FirstLevelAuth(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Secure Vault - Login")
        self.setGeometry(100, 100, 900, 700)
        self.apply_3d_gradient()
        
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(30)
        self.setLayout(layout)

        title = GlowLabel("Welcome to Secure Vault", "#00ccff")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        QTimer.singleShot(100, title.start_glow)

        subtitle = QLabel("Step 1: Enter Your Credentials")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("font-size: 18px; color: #cccccc; margin-bottom: 30px;")
        layout.addWidget(subtitle)

        form_container = QFrame()
        form_container.setFixedSize(400, 300)
        form_container.setStyleSheet("""
            QFrame {
                background-color: rgba(255, 255, 255, 0.1);
                border-radius: 20px;
                border: 1px solid rgba(255, 255, 255, 0.2);
            }
        """)
        form_layout = QVBoxLayout()
        form_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        form_layout.setSpacing(20)
        form_container.setLayout(form_layout)

        self.username_input = ModernLineEdit("Username / Email", 16)
        form_layout.addWidget(self.username_input)

        self.password_input = ModernLineEdit("Password", 16, password=True)
        form_layout.addWidget(self.password_input)

        login_btn = FloatingButton("Login to Continue", "#00cc88", 18)
        login_btn.clicked.connect(self.login)
        form_layout.addWidget(login_btn)

        layout.addWidget(form_container)

        footer = QLabel("Multi-Level Authentication System")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setStyleSheet("font-size: 14px; color: #aaaaaa; margin-top: 20px;")
        layout.addWidget(footer)

    def apply_3d_gradient(self):
        gradient = """
            background: qlineargradient(
                x1:0, y1:0, x2:1, y2:1,
                stop:0 #667eea,
                stop:0.3 #764ba2,
                stop:0.7 #f093fb,
                stop:1 #f5576c
            );
        """
        self.setStyleSheet(f"background: {gradient}")

    def login(self):
        username = self.username_input.text()
        password = self.password_input.text()
        
        if username in user_db and user_db[username]["password"] == password:
            QMessageBox.information(self, "Success", "✓ First-Level Authentication Passed!")
            self.hide()
            self.second_level = SecondLevelAuth(username)
            self.second_level.show()
        else:
            QMessageBox.warning(self, "Access Denied", "Incorrect username or password!")

# ---------------- Second-Level Colour Puzzle ----------------
class SecondLevelAuth(QWidget):
    def __init__(self, username):
        super().__init__()
        self.username = username
        self.setWindowTitle("Secure Vault - Color Puzzle")
        self.setGeometry(100, 100, 900, 700)
        self.apply_3d_gradient()
        
        self.selected = []
        
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(30)
        self.setLayout(layout)

        title = GlowLabel("Step 2: Color Verification", "#ffd700")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        QTimer.singleShot(100, title.start_glow)

        instruction = QLabel("Select your 3 registered VIBGYOR colors")
        instruction.setAlignment(Qt.AlignmentFlag.AlignCenter)
        instruction.setStyleSheet("font-size: 18px; color: #333333;")
        layout.addWidget(instruction)

        colors_container = QFrame()
        colors_container.setFixedSize(600, 200)
        colors_layout = QGridLayout()
        colors_layout.setSpacing(15)
        colors_container.setLayout(colors_layout)

        self.colours = ["Violet", "Indigo", "Blue", "Green", "Yellow", "Orange", "Red"]
        self.color_buttons = []
        
        for i, colour in enumerate(self.colours):
            btn = QPushButton()
            btn.setCheckable(True)
            btn.setFixedSize(80, 80)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {colour.lower()};
                    border-radius: 40px;
                    border: 3px solid transparent;
                }}
                QPushButton:checked {{
                    border: 3px solid white;
                }}
                QPushButton:hover {{
                    border: 3px solid #ffffff;
                }}
            """)
            btn.clicked.connect(lambda checked, c=colour: self.toggle_color(c, checked))
            colors_layout.addWidget(btn, i // 4, i % 4)
            self.color_buttons.append(btn)

        layout.addWidget(colors_container)

        self.selection_display = QLabel("Selected: None")
        self.selection_display.setStyleSheet("font-size: 16px; font-weight: bold; color: #333333;")
        self.selection_display.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.selection_display)

        submit_btn = FloatingButton("Verify Colors", "#00cc88", 18)
        submit_btn.clicked.connect(self.verify_colors)
        layout.addWidget(submit_btn)

    def apply_3d_gradient(self):
        gradient = """
            background: qlineargradient(
                x1:0, y1:0, x2:1, y2:1,
                stop:0 #ff7e5f,
                stop:0.5 #feb47b,
                stop:1 #f5576c
            );
        """
        self.setStyleSheet(f"background: {gradient}")

    def toggle_color(self, color, checked):
        if checked and color not in self.selected and len(self.selected) < 3:
            self.selected.append(color)
        elif not checked and color in self.selected:
            self.selected.remove(color)
        
        status = ", ".join(self.selected) if self.selected else "None"
        self.selection_display.setText(f"Selected: {status}")

    def verify_colors(self):
        correct_colors = set(user_db[self.username]["colours"])
        selected_colors = set(self.selected)
        
        if selected_colors == correct_colors:
            QMessageBox.information(self, "Success", "✓ Second-Level Authentication Passed!")
            self.hide()
            self.third_level = ThirdLevelAuth(self.username)
            self.third_level.show()
        else:
            QMessageBox.warning(self, "Verification Failed", 
                              f"Selected colors don't match!\nExpected: {', '.join(correct_colors)}")

# ---------------- Third-Level Grid Verification ----------------
class ThirdLevelAuth(QWidget):
    def __init__(self, username):
        super().__init__()
        self.username = username
        self.setWindowTitle("Secure Vault - Grid Puzzle")
        self.setGeometry(100, 100, 1000, 800)
        self.apply_3d_gradient()
        
        self.selected_pieces = []
        
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(25)
        self.setLayout(layout)

        title = GlowLabel("Step 3: Grid Puzzle Verification", "#00ff88")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        QTimer.singleShot(100, title.start_glow)

        instruction = QLabel("Select your 3 registered grid pieces")
        instruction.setAlignment(Qt.AlignmentFlag.AlignCenter)
        instruction.setStyleSheet("font-size: 18px; color: #cccccc;")
        layout.addWidget(instruction)

        grid_container = QFrame()
        grid_container.setStyleSheet("""
            QFrame {
                background-color: rgba(255, 255, 255, 0.1);
                border-radius: 15px;
                padding: 20px;
            }
        """)
        grid_main_layout = QVBoxLayout()
        grid_container.setLayout(grid_main_layout)

        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(8)
        
        grid_widget = QWidget()
        grid_widget.setLayout(self.grid_layout)
        grid_main_layout.addWidget(grid_widget)

        layout.addWidget(grid_container)

        self.selection_info = QLabel("Selected pieces: 0/3")
        self.selection_info.setStyleSheet("font-size: 18px; font-weight: bold; color: #00ff88;")
        self.selection_info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.selection_info)

        verify_btn = FloatingButton("Verify Grid Selection", "#00cc88", 18)
        verify_btn.clicked.connect(self.verify_grid)
        layout.addWidget(verify_btn)

        self.load_image_grid()

    def apply_3d_gradient(self):
        gradient = """
            background: qlineargradient(
                x1:0, y1:0, x2:1, y2:1,
                stop:0 #667eea,
                stop:0.3 #764ba2,
                stop:0.7 #f093fb,
                stop:1 #f5576c
            );
        """
        self.setStyleSheet(f"background: {gradient}")

    def load_image_grid(self):
        path = user_db[self.username]["image"]
        img = Image.open(path)
        w, h = img.size
        rows, cols = 4, 4
        piece_w, piece_h = w // cols, h // rows
        
        tmp_dir = "temp_login_pieces"
        if os.path.exists(tmp_dir):
            shutil.rmtree(tmp_dir)
        os.makedirs(tmp_dir)

        for i in range(rows):
            for j in range(cols):
                left = j * piece_w
                upper = i * piece_h
                right = (j + 1) * piece_w
                lower = (i + 1) * piece_h
                
                piece = img.crop((left, upper, right, lower))
                piece_path = os.path.join(tmp_dir, f"piece_{i}_{j}.png")
                piece.save(piece_path)

                btn = QPushButton()
                btn.setFixedSize(105, 105)
                pixmap = QPixmap(piece_path)
                btn.setIcon(QIcon(pixmap.scaled(100, 100, Qt.AspectRatioMode.KeepAspectRatio)))
                btn.setIconSize(QSize(100, 100))
                btn.setCheckable(True)
                btn.setStyleSheet("""
                    QPushButton {
                        border: 2px solid transparent;
                        border-radius: 5px;
                    }
                    QPushButton:checked {
                        border: 3px solid #00ff88;
                    }
                    QPushButton:hover {
                        border: 2px solid #ffffff;
                    }
                """)
                
                btn.clicked.connect(lambda checked, x=i, y=j: self.select_piece(x, y, checked))
                self.grid_layout.addWidget(btn, i, j)

    def select_piece(self, i, j, checked):
        piece = (i, j)
        
        if checked and piece not in self.selected_pieces:
            if len(self.selected_pieces) < 3:
                self.selected_pieces.append(piece)
            else:
                sender = self.sender()
                sender.setChecked(False)
                return
        elif not checked and piece in self.selected_pieces:
            self.selected_pieces.remove(piece)
        
        self.selection_info.setText(f"Selected pieces: {len(self.selected_pieces)}/3")

    def verify_grid(self):
        if set(self.selected_pieces) == set(user_db[self.username]["grids"]):
            QMessageBox.information(self, "Access Granted", "🎉 All authentication levels passed! Vault unlocked!")
            self.hide()
            self.vault = VaultWindow(self.username)
            self.vault.show()
        else:
            QMessageBox.warning(self, "Access Denied", "Incorrect grid pieces selected!")

# ---------------- Change Password Dialog ----------------
class ChangePasswordDialog(QDialog):
    def __init__(self, username, parent=None):
        super().__init__(parent)
        self.username = username
        self.setWindowTitle("Change Password")
        self.setFixedSize(400, 300)
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #667eea, stop:1 #764ba2);
                border-radius: 15px;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(20)
        
        title = QLabel("Change Password")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: white;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        self.old_password = ModernLineEdit("Current Password", 14, password=True)
        layout.addWidget(self.old_password)
        
        self.new_password = ModernLineEdit("New Password", 14, password=True)
        layout.addWidget(self.new_password)
        
        self.confirm_password = ModernLineEdit("Confirm New Password", 14, password=True)
        layout.addWidget(self.confirm_password)
        
        button_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        button_box.accepted.connect(self.change_password)
        button_box.rejected.connect(self.reject)
        button_box.setStyleSheet("""
            QPushButton {
                background-color: #007ACC;
                color: white;
                border: none;
                border-radius: 10px;
                padding: 10px;
                font-size: 14px;
            }
        """)
        layout.addWidget(button_box)
        
        self.setLayout(layout)
    
    def change_password(self):
        old_pass = self.old_password.text()
        new_pass = self.new_password.text()
        confirm_pass = self.confirm_password.text()
        
        if user_db[self.username]["password"] != old_pass:
            QMessageBox.warning(self, "Error", "Current password is incorrect!")
            return
            
        if new_pass != confirm_pass:
            QMessageBox.warning(self, "Error", "New passwords don't match!")
            return
            
        if len(new_pass) < 4:
            QMessageBox.warning(self, "Error", "Password must be at least 4 characters!")
            return
            
        user_db[self.username]["password"] = new_pass
        QMessageBox.information(self, "Success", "Password changed successfully!")
        self.accept()

# ---------------- Add Document Dialog ----------------
class AddDocumentDialog(QDialog):
    def __init__(self, username, parent=None):
        super().__init__(parent)
        self.username = username
        self.setWindowTitle("Add Document")
        self.setFixedSize(500, 400)
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #667eea, stop:1 #764ba2);
                border-radius: 15px;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(20)
        
        title = QLabel("Add New Document")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: white;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        self.doc_name = ModernLineEdit("Document Name", 14)
        layout.addWidget(self.doc_name)
        
        self.doc_type = QLabel("Select Document Type:")
        self.doc_type.setStyleSheet("font-size: 16px; color: white;")
        layout.addWidget(self.doc_type)
        
        type_layout = QHBoxLayout()
        self.text_radio = QPushButton("Text Document")
        self.file_radio = QPushButton("Upload File")
        self.text_radio.setCheckable(True)
        self.file_radio.setCheckable(True)
        self.text_radio.setChecked(True)
        
        for btn in [self.text_radio, self.file_radio]:
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #555;
                    color: white;
                    border: none;
                    border-radius: 10px;
                    padding: 10px;
                }
                QPushButton:checked {
                    background-color: #007ACC;
                }
            """)
            type_layout.addWidget(btn)
        
        layout.addLayout(type_layout)
        
        self.text_content = QTextEdit()
        self.text_content.setPlaceholderText("Enter your text content here...")
        self.text_content.setStyleSheet("""
            QTextEdit {
                background-color: #2a2a2a;
                color: white;
                border: 2px solid #555;
                border-radius: 10px;
                padding: 10px;
                font-size: 14px;
            }
        """)
        layout.addWidget(self.text_content)
        
        self.file_btn = FloatingButton("Select File", "#9b59b6")
        self.file_btn.clicked.connect(self.select_file)
        self.file_btn.hide()
        layout.addWidget(self.file_btn)
        
        self.text_radio.clicked.connect(self.toggle_doc_type)
        self.file_radio.clicked.connect(self.toggle_doc_type)
        
        button_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        button_box.accepted.connect(self.save_document)
        button_box.rejected.connect(self.reject)
        button_box.setStyleSheet("""
            QPushButton {
                background-color: #007ACC;
                color: white;
                border: none;
                border-radius: 10px;
                padding: 10px;
                font-size: 14px;
            }
        """)
        layout.addWidget(button_box)
        
        self.setLayout(layout)
        self.selected_file = None
    
    def toggle_doc_type(self):
        if self.sender() == self.text_radio:
            self.text_content.show()
            self.file_btn.hide()
            self.text_radio.setChecked(True)
            self.file_radio.setChecked(False)
        else:
            self.text_content.hide()
            self.file_btn.show()
            self.text_radio.setChecked(False)
            self.file_radio.setChecked(True)
    
    def select_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select File")
        if path:
            self.selected_file = path
            self.file_btn.setText(f"File Selected: {os.path.basename(path)}")
    
    def save_document(self):
        name = self.doc_name.text()
        if not name:
            QMessageBox.warning(self, "Error", "Please enter a document name!")
            return
            
        if self.text_radio.isChecked():
            content = self.text_content.toPlainText()
            if not content:
                QMessageBox.warning(self, "Error", "Please enter some text content!")
                return
            DocumentManager.save_document(self.username, name, content, False)
        else:
            if not self.selected_file:
                QMessageBox.warning(self, "Error", "Please select a file!")
                return
            DocumentManager.save_document(self.username, name, self.selected_file, True)
            
        QMessageBox.information(self, "Success", "Document saved successfully!")
        self.accept()

# ---------------- Vault Window ----------------
class VaultWindow(QWidget):
    def __init__(self, username):
        super().__init__()
        self.username = username
        self.setWindowTitle(f"Secure Vault - {username}'s Vault")
        self.setGeometry(100, 100, 1200, 800)
        self.apply_3d_gradient()
        
        layout = QVBoxLayout()
        layout.setSpacing(0)
        self.setLayout(layout)

        # Header with animations
        header = QFrame()
        header.setFixedHeight(120)
        header.setStyleSheet("""
            QFrame {
                background-color: rgba(0, 0, 0, 0.3);
                border-bottom: 2px solid rgba(255, 255, 255, 0.2);
            }
        """)
        header_layout = QHBoxLayout()
        header.setLayout(header_layout)
        
        welcome_label = GlowLabel(f"Welcome, {username}!", "#00ff88")
        welcome_label.setStyleSheet("font-size: 36px;")
        welcome_label.start_glow()
        header_layout.addWidget(welcome_label)
        
        header_layout.addStretch()
        
        self.logout_btn = FloatingButton("Logout", "#ff6b6b")
        self.logout_btn.clicked.connect(self.logout)
        header_layout.addWidget(self.logout_btn)
        
        layout.addWidget(header)

        # Main content with tabs
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane {
                border: none;
                background: transparent;
            }
            QTabBar::tab {
                background-color: rgba(255, 255, 255, 0.1);
                color: white;
                padding: 15px 25px;
                margin: 5px;
                border-radius: 10px;
                font-size: 16px;
                font-weight: bold;
            }
            QTabBar::tab:selected {
                background-color: rgba(0, 204, 136, 0.3);
                border: 2px solid #00ff88;
            }
            QTabBar::tab:hover {
                background-color: rgba(255, 255, 255, 0.2);
            }
        """)
        layout.addWidget(self.tabs)

        # Dashboard Tab
        self.create_dashboard_tab()
        
        # Documents Tab
        self.create_documents_tab()
        
        # Settings Tab
        self.create_settings_tab()

        # Start floating animations
        QTimer.singleShot(100, self.start_animations)

    def apply_3d_gradient(self):
        gradient = """
            background: qlineargradient(
                x1:0, y1:0, x2:1, y2:1,
                stop:0 #11998e,
                stop:0.3 #38ef7d,
                stop:0.7 #00ff88,
                stop:1 #00ccff
            );
        """
        self.setStyleSheet(f"background: {gradient}")

    def create_dashboard_tab(self):
        dashboard = QWidget()
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(30)
        
        # Security status
        security_frame = QFrame()
        security_frame.setFixedSize(600, 150)
        security_frame.setStyleSheet("""
            QFrame {
                background-color: rgba(255, 255, 255, 0.15);
                border-radius: 20px;
                border: 2px solid rgba(0, 255, 136, 0.5);
            }
        """)
        security_layout = QVBoxLayout()
        security_frame.setLayout(security_layout)
        
        security_label = QLabel("🔒 Vault Security Status: MAXIMUM")
        security_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #00ff88;")
        security_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        security_layout.addWidget(security_label)
        
        status_info = QLabel("Multi-level authentication active\nAll security layers verified")
        status_info.setStyleSheet("font-size: 16px; color: #cccccc;")
        status_info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        security_layout.addWidget(status_info)
        
        layout.addWidget(security_frame)
        
        # Quick actions
        actions_label = QLabel("Quick Actions")
        actions_label.setStyleSheet("font-size: 20px; font-weight: bold; color: white;")
        actions_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(actions_label)
        
        actions_layout = QHBoxLayout()
        
        add_doc_btn = FloatingButton("➕ Add Document", "#9b59b6")
        add_doc_btn.clicked.connect(self.add_document)
        actions_layout.addWidget(add_doc_btn)
        
        change_pass_btn = FloatingButton("🔑 Change Password", "#3498db")
        change_pass_btn.clicked.connect(self.change_password)
        actions_layout.addWidget(change_pass_btn)
        
        layout.addLayout(actions_layout)
        
        dashboard.setLayout(layout)
        self.tabs.addTab(dashboard, "🏠 Dashboard")

    def create_documents_tab(self):
        documents = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(20)
        
        # Header
        doc_header = QHBoxLayout()
        doc_title = QLabel("Your Documents")
        doc_title.setStyleSheet("font-size: 24px; font-weight: bold; color: white;")
        doc_header.addWidget(doc_title)
        
        doc_header.addStretch()
        
        refresh_btn = FloatingButton("🔄 Refresh", "#3498db")
        refresh_btn.clicked.connect(self.load_documents)
        doc_header.addWidget(refresh_btn)
        
        add_btn = FloatingButton("➕ Add Document", "#00cc88")
        add_btn.clicked.connect(self.add_document)
        doc_header.addWidget(add_btn)
        
        layout.addLayout(doc_header)
        
        # Documents list
        self.doc_list = QListWidget()
        self.doc_list.setStyleSheet("""
            QListWidget {
                background-color: rgba(255, 255, 255, 0.1);
                border-radius: 15px;
                border: 2px solid rgba(255, 255, 255, 0.2);
                color: white;
                font-size: 14px;
                padding: 10px;
            }
            QListWidget::item {
                background-color: rgba(255, 255, 255, 0.1);
                border-radius: 10px;
                margin: 5px;
                padding: 15px;
            }
            QListWidget::item:hover {
                background-color: rgba(255, 255, 255, 0.2);
            }
            QListWidget::item:selected {
                background-color: rgba(0, 204, 136, 0.3);
                border: 1px solid #00ff88;
            }
        """)
        layout.addWidget(self.doc_list)
        
        # Document actions
        doc_actions = QHBoxLayout()
        
        view_btn = FloatingButton("👁️ View Document", "#3498db")
        view_btn.clicked.connect(self.view_document)
        doc_actions.addWidget(view_btn)
        
        delete_btn = FloatingButton("🗑️ Delete Document", "#e74c3c")
        delete_btn.clicked.connect(self.delete_document)
        doc_actions.addWidget(delete_btn)
        
        layout.addLayout(doc_actions)
        
        documents.setLayout(layout)
        self.tabs.addTab(documents, "📁 Documents")
        
        self.load_documents()

    def create_settings_tab(self):
        settings = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(20)
        
        title = QLabel("Account Settings")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: white;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # Security settings
        security_group = QFrame()
        security_group.setStyleSheet("""
            QFrame {
                background-color: rgba(255, 255, 255, 0.1);
                border-radius: 15px;
                padding: 20px;
            }
        """)
        security_layout = QVBoxLayout()
        security_group.setLayout(security_layout)
        
        security_title = QLabel("Security Settings")
        security_title.setStyleSheet("font-size: 20px; font-weight: bold; color: #00ff88;")
        security_layout.addWidget(security_title)
        
        change_pass_btn = FloatingButton("Change Password", "#3498db")
        change_pass_btn.clicked.connect(self.change_password)
        security_layout.addWidget(change_pass_btn)
        
        layout.addWidget(security_group)
        
        # Account info
        info_group = QFrame()
        info_group.setStyleSheet("""
            QFrame {
                background-color: rgba(255, 255, 255, 0.1);
                border-radius: 15px;
                padding: 20px;
            }
        """)
        info_layout = QVBoxLayout()
        info_group.setLayout(info_layout)
        
        info_title = QLabel("Account Information")
        info_title.setStyleSheet("font-size: 20px; font-weight: bold; color: #00ff88;")
        info_layout.addWidget(info_title)
        
        username_label = QLabel(f"Username: {self.username}")
        username_label.setStyleSheet("font-size: 16px; color: white;")
        info_layout.addWidget(username_label)
        
        auth_label = QLabel("Authentication: Multi-Level (3 Layers)")
        auth_label.setStyleSheet("font-size: 16px; color: white;")
        info_layout.addWidget(auth_label)
        
        layout.addWidget(info_group)
        
        settings.setLayout(layout)
        self.tabs.addTab(settings, "⚙️ Settings")

    def start_animations(self):
        # Start floating animations for all floating buttons
        for btn in self.findChildren(FloatingButton):
            btn.start_floating()

    def load_documents(self):
        self.doc_list.clear()
        documents = DocumentManager.load_documents(self.username)
        for doc in documents:
            item = QListWidgetItem(f"{doc['name']} ({doc['type']}) - {doc['created'][:10]}")
            item.setData(Qt.ItemDataRole.UserRole, doc)
            self.doc_list.addItem(item)

    def add_document(self):
        dialog = AddDocumentDialog(self.username, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_documents()

    def view_document(self):
        current_item = self.doc_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "Error", "Please select a document to view!")
            return
            
        doc_data = current_item.data(Qt.ItemDataRole.UserRole)
        if doc_data['type'] == 'text':
            content = doc_data['content']
        else:
            content = f"File: {doc_data['file_path']}"
            
        QMessageBox.information(self, doc_data['name'], f"Content:\n{content}")

    def delete_document(self):
        current_item = self.doc_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "Error", "Please select a document to delete!")
            return
            
        doc_data = current_item.data(Qt.ItemDataRole.UserRole)
        reply = QMessageBox.question(self, "Confirm Delete", 
                                   f"Are you sure you want to delete '{doc_data['name']}'?")
        if reply == QMessageBox.StandardButton.Yes:
            if DocumentManager.delete_document(self.username, doc_data['name']):
                self.load_documents()
                QMessageBox.information(self, "Success", "Document deleted successfully!")

    def change_password(self):
        dialog = ChangePasswordDialog(self.username, self)
        dialog.exec()

    def logout(self):
        # Cleanup temp files
        for temp_dir in ["temp_pieces", "temp_login_pieces"]:
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
                
        QMessageBox.information(self, "Logout", "You have been securely logged out.")
        self.hide()
        self.login_window = FirstLevelAuth()
        self.login_window.show()

# ---------------- Run Application ----------------
if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Set application-wide font
    font = QFont("Segoe UI", 12)
    app.setFont(font)
    
    registration = RegistrationWindow()
    registration.show()
    
    sys.exit(app.exec())
