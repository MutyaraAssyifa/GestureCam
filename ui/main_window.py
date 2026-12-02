import os

from PySide6.QtWidgets import (
    QMainWindow,
    QLabel,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QPushButton,
    QDialog,
    QScrollArea,
    QGridLayout,
    QTabWidget,
    QSizePolicy,
    QMessageBox
)

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QImage, QPixmap, QDesktopServices

from ui.camera_worker import CameraWorker


# ==========================================
# GALLERY DIALOG
# ==========================================

class GalleryDialog(QDialog):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.project_path = os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )

        self.photo_folder = os.path.join(
            self.project_path, "captured_photos"
        )

        self.video_folder = os.path.join(
            self.project_path, "recorded_videos"
        )

        os.makedirs(self.photo_folder, exist_ok=True)
        os.makedirs(self.video_folder, exist_ok=True)

        self.setWindowTitle("GestureCam - My Gallery")
        self.resize(950, 680)

        self.setStyleSheet("""
            QDialog {
                background-color: #101820;
            }

            QLabel {
                color: white;
                border: none;
            }

            QTabWidget::pane {
                border: 1px solid #304253;
                border-radius: 10px;
                background-color: #172532;
            }

            QTabBar::tab {
                background-color: #1B2836;
                color: #AAB7B8;
                padding: 12px 30px;
                margin-right: 5px;
                border-radius: 6px;
            }

            QTabBar::tab:selected {
                background-color: #20C997;
                color: #101820;
                font-weight: bold;
            }

            QPushButton {
                background-color: #243747;
                color: white;
                border: 1px solid #304253;
                border-radius: 7px;
                padding: 8px;
            }

            QPushButton:hover {
                border: 1px solid #20C997;
            }
        """)

        self.init_ui()

    def init_ui(self):

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(25, 25, 25, 25)
        main_layout.setSpacing(18)

        title = QLabel("My Gallery")
        title.setStyleSheet("""
            font-size: 28px;
            font-weight: bold;
            color: #20C997;
        """)

        subtitle = QLabel(
            "Manage your captured photos and recorded videos"
        )

        subtitle.setStyleSheet("""
            color: #8495A7;
            font-size: 12px;
        """)

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        self.tabs = QTabWidget()

        self.photo_grid = self.create_gallery_tab(
            "No photos yet",
            "Photos captured using PEACE gesture will appear here."
        )

        self.video_grid = self.create_gallery_tab(
            "No videos yet",
            "Videos recorded using LOVE gesture will appear here."
        )

        main_layout.addWidget(self.tabs, 1)

        refresh_button = QPushButton("↻  Refresh Gallery")
        refresh_button.clicked.connect(self.refresh_gallery)

        main_layout.addWidget(refresh_button)

        self.refresh_gallery()

    def create_gallery_tab(self, empty_title, empty_description):

        page = QWidget()
        page_layout = QVBoxLayout(page)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
        """)

        content = QWidget()

        grid = QGridLayout(content)
        grid.setContentsMargins(15, 15, 15, 15)
        grid.setSpacing(15)

        scroll.setWidget(content)
        page_layout.addWidget(scroll)

        page.grid = grid
        page.empty_title = empty_title
        page.empty_description = empty_description

        tab_name = (
            "PHOTOS"
            if not hasattr(self, "photo_grid")
            else "VIDEOS"
        )

        self.tabs.addTab(page, tab_name)

        return page

    def clear_gallery(self, page):

        grid = page.grid

        while grid.count():
            item = grid.takeAt(0)
            widget = item.widget()

            if widget is not None:
                widget.deleteLater()

    def refresh_gallery(self):

        self.clear_gallery(self.photo_grid)
        self.clear_gallery(self.video_grid)

        self.load_photos()
        self.load_videos()

    def load_photos(self):

        files = []

        for name in os.listdir(self.photo_folder):
            if name.lower().endswith(
                (".jpg", ".jpeg", ".png")
            ):
                files.append(
                    os.path.join(self.photo_folder, name)
                )

        files.sort(key=os.path.getmtime, reverse=True)

        if not files:
            self.show_empty(self.photo_grid)
            return

        for index, path in enumerate(files):

            card = self.create_file_card(
                path,
                is_photo=True
            )

            self.photo_grid.grid.addWidget(
                card,
                index // 3,
                index % 3
            )

    def load_videos(self):

        files = []

        for name in os.listdir(self.video_folder):
            if name.lower().endswith(
                (".mp4", ".avi", ".mov")
            ):
                files.append(
                    os.path.join(self.video_folder, name)
                )

        files.sort(key=os.path.getmtime, reverse=True)

        if not files:
            self.show_empty(self.video_grid)
            return

        for index, path in enumerate(files):

            card = self.create_file_card(
                path,
                is_photo=False
            )

            self.video_grid.grid.addWidget(
                card,
                index // 3,
                index % 3
            )

    def create_file_card(self, path, is_photo):

        card = QFrame()
        card.setFixedSize(245, 245)

        card.setStyleSheet("""
            QFrame {
                background-color: #1B2836;
                border: 1px solid #304253;
                border-radius: 10px;
            }
        """)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)

        preview = QLabel()
        preview.setFixedHeight(125)

        preview.setAlignment(Qt.AlignmentFlag.AlignCenter)

        preview.setStyleSheet("""
            background-color: #111B25;
            border-radius: 7px;
            color: #20C997;
            font-size: 28px;
        """)

        if is_photo:

            pixmap = QPixmap(path)

            if not pixmap.isNull():
                preview.setPixmap(
                    pixmap.scaled(
                        210,
                        120,
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation
                    )
                )

        else:
            preview.setText("▶ VIDEO")

        layout.addWidget(preview)

        filename = QLabel(os.path.basename(path))

        filename.setStyleSheet("""
            color: #D4E0E8;
            font-size: 11px;
            font-weight: bold;
        """)

        filename.setWordWrap(True)
        layout.addWidget(filename)

        button_layout = QHBoxLayout()

        open_button = QPushButton(
            "View" if is_photo else "Open"
        )

        delete_button = QPushButton("Delete")

        delete_button.setStyleSheet("""
            QPushButton {
                background-color: #922B21;
                color: white;
                border: none;
                border-radius: 7px;
                padding: 8px;
            }

            QPushButton:hover {
                background-color: #C0392B;
            }
        """)

        open_button.clicked.connect(
            lambda checked=False, p=path, photo=is_photo:
            self.open_file(p, photo)
        )

        delete_button.clicked.connect(
            lambda checked=False, p=path:
            self.delete_file(p)
        )

        button_layout.addWidget(open_button)
        button_layout.addWidget(delete_button)

        layout.addLayout(button_layout)

        return card

    def show_empty(self, page):

        container = QWidget()

        layout = QVBoxLayout(container)
        layout.setContentsMargins(20, 60, 20, 60)

        title = QLabel(page.empty_title)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title.setStyleSheet("""
            color: #20C997;
            font-size: 22px;
            font-weight: bold;
        """)

        description = QLabel(page.empty_description)
        description.setAlignment(Qt.AlignmentFlag.AlignCenter)

        description.setStyleSheet("""
            color: #8495A7;
            font-size: 12px;
        """)

        layout.addWidget(title)
        layout.addWidget(description)

        page.grid.addWidget(container, 0, 0, 1, 3)

    def open_file(self, path, is_photo):

        if is_photo:

            dialog = QDialog(self)
            dialog.setWindowTitle("Photo Preview")
            dialog.resize(850, 650)

            layout = QVBoxLayout(dialog)

            image_label = QLabel()
            image_label.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            pixmap = QPixmap(path)

            image_label.setPixmap(
                pixmap.scaled(
                    800,
                    570,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
            )

            layout.addWidget(image_label)
            dialog.exec()

        else:

            QDesktopServices.openUrl(
                QUrl.fromLocalFile(path)
            )

    def delete_file(self, path):

        filename = os.path.basename(path)

        confirmation = QMessageBox.question(
            self,
            "Delete File",
            f"Are you sure you want to delete:\n\n{filename}?",
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if confirmation != QMessageBox.StandardButton.Yes:
            return

        try:

            os.remove(path)

            QMessageBox.information(
                self,
                "Success",
                "File successfully deleted!"
            )

            self.refresh_gallery()

        except OSError as error:

            QMessageBox.critical(
                self,
                "Delete Failed",
                f"Could not delete file:\n{error}"
            )


# ==========================================
# MAIN WINDOW
# ==========================================

class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle(
            "GestureCam - Touchless Camera Control"
        )

        self.setMinimumSize(1100, 720)
        self.resize(1400, 900)

        self.camera_worker = None
        self.is_closing = False

        self.current_gesture = "UNKNOWN"
        self.current_mode = "PHOTO"
        self.current_zoom = 1.0
        self.current_result = None

        self.setStyleSheet("""
            QMainWindow {
                background-color: #101820;
            }

            QLabel {
                color: white;
                border: none;
            }

            QPushButton {
                background-color: #20C997;
                color: #101820;
                border: none;
                border-radius: 9px;
                padding: 11px 20px;
                font-weight: bold;
                font-size: 12px;
            }

            QPushButton:hover {
                background-color: #38E0AC;
            }
        """)

        self.init_ui()
        self.start_camera()

    # ==========================================
    # MAIN UI
    # ==========================================

    def init_ui(self):

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(22, 18, 22, 18)
        main_layout.setSpacing(15)

        # HEADER

        header = QHBoxLayout()

        title_layout = QVBoxLayout()
        title_layout.setSpacing(2)

        title = QLabel("GestureCam")

        title.setStyleSheet("""
            font-size: 32px;
            font-weight: bold;
            color: #20C997;
        """)

        subtitle = QLabel(
            "TOUCHLESS CAMERA CONTROL  •  HAND GESTURE SYSTEM"
        )

        subtitle.setStyleSheet("""
            font-size: 10px;
            color: #8495A7;
            letter-spacing: 1.5px;
        """)

        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)

        header.addLayout(title_layout)
        header.addStretch()

        gallery_button = QPushButton("▦  MY GALLERY")
        gallery_button.setMinimumHeight(42)
        gallery_button.clicked.connect(self.open_gallery)

        header.addWidget(gallery_button)

        main_layout.addLayout(header)

        # MAIN CONTENT

        content_layout = QHBoxLayout()
        content_layout.setSpacing(16)

        # CAMERA PANEL

        camera_panel = QFrame()
        camera_panel.setStyleSheet("""
            QFrame {
                background-color: #1B2836;
                border: 1px solid #304253;
                border-radius: 15px;
            }
        """)

        camera_layout = QVBoxLayout(camera_panel)
        camera_layout.setContentsMargins(16, 15, 16, 16)
        camera_layout.setSpacing(12)

        camera_header = QHBoxLayout()

        camera_title = QLabel("LIVE CAMERA")

        camera_title.setStyleSheet("""
            font-size: 13px;
            font-weight: bold;
            color: #D4E0E8;
            letter-spacing: 1px;
        """)

        self.live_status = QLabel("● CONNECTING")

        self.live_status.setStyleSheet("""
            color: #F1C40F;
            font-size: 10px;
            font-weight: bold;
        """)

        camera_header.addWidget(camera_title)
        camera_header.addStretch()
        camera_header.addWidget(self.live_status)

        camera_layout.addLayout(camera_header)

        self.camera_preview = QLabel("Connecting Camera...")

        self.camera_preview.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.camera_preview.setMinimumSize(600, 450)

        self.camera_preview.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )

        self.camera_preview.setStyleSheet("""
            QLabel {
                background-color: #0B1219;
                color: #526575;
                border: 1px solid #304253;
                border-radius: 11px;
                font-size: 18px;
            }
        """)

        camera_layout.addWidget(self.camera_preview, 1)

        camera_footer = QLabel(
            "Keep your hand visible inside the camera frame."
        )

        camera_footer.setAlignment(Qt.AlignmentFlag.AlignCenter)

        camera_footer.setStyleSheet("""
            color: #8495A7;
            font-size: 10px;
            padding: 5px 0 0 0;
        """)

        camera_layout.addWidget(camera_footer)

        
        # GESTURE CONTROL PANEL

        guide_panel = QFrame()

        guide_panel.setMinimumWidth(235)
        guide_panel.setMaximumWidth(285)

        guide_panel.setStyleSheet("""
            QFrame {
                background-color: #172532;
                border: 1px solid #304253;
                border-radius: 15px;
            }
        """)

        guide_layout = QVBoxLayout(guide_panel)
        guide_layout.setContentsMargins(14, 17, 14, 15)
        guide_layout.setSpacing(9)

        guide_title = QLabel("GESTURE CONTROLS")

        guide_title.setStyleSheet("""
            color: #20C997;
            font-size: 13px;
            font-weight: bold;
            letter-spacing: 1px;
        """)

        guide_subtitle = QLabel(
            "Control your camera without touching it."
        )

        guide_subtitle.setWordWrap(True)

        guide_subtitle.setStyleSheet("""
            color: #8495A7;
            font-size: 10px;
        """)

        guide_layout.addWidget(guide_title)
        guide_layout.addWidget(guide_subtitle)
        guide_layout.addSpacing(5)

        gestures = [
            ("🤏", "PINCH", "Zoom in / out"),
            ("🖐", "OPEN PALM", "Reset zoom"),
            ("✌", "PEACE", "Take photo"),
            ("☝", "ONE FINGER", "Switch mode"),
            ("🤟", "LOVE", "Start recording"),
            ("✊", "FIST", "Stop recording"),
            ("👎", "THUMBS DOWN", "Cancel countdown")
        ]

        for icon, name, action in gestures:

            gesture_card = QFrame()

            gesture_card.setStyleSheet("""
                QFrame {
                    background-color: #1B2836;
                    border: 1px solid #304253;
                    border-radius: 9px;
                }
            """)

            gesture_row = QHBoxLayout(gesture_card)
            gesture_row.setContentsMargins(9, 8, 9, 8)
            gesture_row.setSpacing(9)

            icon_label = QLabel(icon)
            icon_label.setFixedWidth(32)

            icon_label.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            icon_label.setStyleSheet("""
                font-size: 21px;
                background: transparent;
            """)

            text_layout = QVBoxLayout()
            text_layout.setSpacing(3)

            name_label = QLabel(name)

            name_label.setStyleSheet("""
                color: #20C997;
                font-size: 10px;
                font-weight: bold;
                background: transparent;
            """)

            action_label = QLabel(action)

            action_label.setStyleSheet("""
                color: #AAB7B8;
                font-size: 9px;
                background: transparent;
            """)

            text_layout.addWidget(name_label)
            text_layout.addWidget(action_label)

            gesture_row.addWidget(icon_label)
            gesture_row.addLayout(text_layout, 1)

            guide_layout.addWidget(gesture_card)

        guide_layout.addStretch()

        # CONTENT WIDTH RATIO

        content_layout.addWidget(camera_panel, 8)
        content_layout.addWidget(guide_panel, 3)

        main_layout.addLayout(content_layout, 1)

        # INFORMATION CARDS

        info_layout = QHBoxLayout()
        info_layout.setSpacing(12)

        self.gesture_card = self.create_info_card(
            "CURRENT GESTURE", "UNKNOWN"
        )

        self.mode_card = self.create_info_card(
            "CAMERA MODE", "PHOTO"
        )

        self.zoom_card = self.create_info_card(
            "ZOOM LEVEL", "1.0x"
        )

        self.status_card = self.create_info_card(
            "SYSTEM STATUS", "READY"
        )

        info_layout.addWidget(self.gesture_card)
        info_layout.addWidget(self.mode_card)
        info_layout.addWidget(self.zoom_card)
        info_layout.addWidget(self.status_card)

        main_layout.addLayout(info_layout)

        # FOOTER

        footer = QLabel(
            "GestureCam  •  Powered by OpenCV, MediaPipe and PySide6"
        )

        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)

        footer.setStyleSheet("""
            color: #526575;
            font-size: 9px;
            padding-top: 3px;
        """)

        main_layout.addWidget(footer)

    # ==========================================
    # INFORMATION CARD
    # ==========================================

    def create_info_card(self, title, value):

        card = QFrame()

        card.setMinimumHeight(76)

        card.setStyleSheet("""
            QFrame {
                background-color: #1B2836;
                border: 1px solid #304253;
                border-radius: 11px;
            }
        """)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(5)

        title_label = QLabel(title)

        title_label.setStyleSheet("""
            color: #8495A7;
            font-size: 9px;
            font-weight: bold;
            background: transparent;
        """)

        value_label = QLabel(value)

        value_label.setStyleSheet("""
            color: #20C997;
            font-size: 18px;
            font-weight: bold;
            background: transparent;
        """)

        layout.addWidget(title_label)
        layout.addWidget(value_label)

        card.value_label = value_label

        return card

    # ==========================================
    # CAMERA
    # ==========================================

    def start_camera(self):

        self.camera_worker = CameraWorker()

        self.camera_worker.frame_updated.connect(
            self.update_camera_frame
        )

        self.camera_worker.camera_error.connect(
            self.show_camera_error
        )

        self.camera_worker.finished.connect(
            self.on_camera_finished
        )

        self.camera_worker.start()

    # ==========================================
    # UPDATE CAMERA FRAME
    # ==========================================

    def update_camera_frame(self, data):

        if self.is_closing:
            return

        frame = data["frame"]

        gesture = data["gesture"]
        mode = data["mode"]
        zoom = data["zoom"]
        result = data["result"]

        height, width, channel = frame.shape
        bytes_per_line = channel * width

        image = QImage(
            frame.data,
            width,
            height,
            bytes_per_line,
            QImage.Format.Format_BGR888
        ).copy()

        pixmap = QPixmap.fromImage(image)

        self.camera_preview.setPixmap(
            pixmap.scaled(
                self.camera_preview.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
        )

        # CAMERA STATUS

        if gesture == "INITIALIZING":

            self.live_status.setText("● INITIALIZING")

            self.live_status.setStyleSheet(
                "color: #F1C40F; font-weight: bold;"
            )

        else:

            self.live_status.setText("● CAMERA LIVE")

            self.live_status.setStyleSheet(
                "color: #20C997; font-weight: bold;"
            )

        # UPDATE INFORMATION

        self.current_gesture = gesture
        self.current_mode = mode
        self.current_zoom = zoom
        self.current_result = result

        self.gesture_card.value_label.setText(gesture)
        self.mode_card.value_label.setText(mode)
        self.zoom_card.value_label.setText(f"{zoom:.1f}x")

        if result is None:
            status = "READY"

        elif isinstance(result, int):
            status = f"COUNTDOWN {result}"

        else:
            status = str(result)

        self.status_card.value_label.setText(status)

    # ==========================================
    # CAMERA ERROR
    # ==========================================

    def show_camera_error(self, message):

        self.camera_preview.setText(message)

        self.live_status.setText("● OFFLINE")

        self.live_status.setStyleSheet(
            "color: #E74C3C; font-weight: bold;"
        )

        self.status_card.value_label.setText("ERROR")

    # ==========================================
    # OPEN GALLERY
    # ==========================================

    def open_gallery(self):

        gallery = GalleryDialog(self)
        gallery.exec()

    # ==========================================
    # CAMERA FINISHED
    # ==========================================

    def on_camera_finished(self):

        if self.is_closing:
            self.close()

    # ==========================================
    # CLOSE APPLICATION
    # ==========================================

    def closeEvent(self, event):

        if self.camera_worker is None:
            event.accept()
            return

        if not self.camera_worker.isRunning():
            event.accept()
            return

        if not self.is_closing:

            self.is_closing = True
            event.ignore()

            self.setEnabled(False)
            self.camera_worker.stop()

            return

        event.ignore()