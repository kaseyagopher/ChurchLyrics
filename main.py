import sys

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QPushButton,
    QTextEdit,
    QLabel,
    QHBoxLayout,
    QComboBox,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QScreen


class ProjectionWindow(QWidget):
    def __init__(self, title: str = "Projection", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle(title)

        self.label = QLabel("", self)
        self.label.setAlignment(Qt.AlignCenter)
        font = QFont("Arial", 48)
        self.label.setFont(font)
        self.label.setStyleSheet("color: white;")

        layout = QVBoxLayout(self)
        layout.addWidget(self.label)

        self.setStyleSheet("background-color: black;")

    def set_text(self, text: str) -> None:
        self.label.setText(text)

    def go_fullscreen_on_screen(self, screen: QScreen) -> None:
        if self.windowHandle() is not None:
            self.windowHandle().setScreen(screen)
        self.showFullScreen()

    def exit_fullscreen(self) -> None:
        if self.isFullScreen():
            self.showNormal()


class MainWindow(QMainWindow):
    def __init__(self, app: QApplication) -> None:
        super().__init__()
        self.setWindowTitle("ChurchLyrics (Contrôle)")
        self.app = app

        self.projection: ProjectionWindow | None = None

        central = QWidget()
        main_layout = QVBoxLayout(central)

        self.screen_combo = QComboBox()
        self.screens = self.app.screens()
        for i, screen in enumerate(self.screens):
            name = screen.name() or f"Écran {i + 1}"
            self.screen_combo.addItem(name, i)
        main_layout.addWidget(QLabel("Écran de projection (plein écran) :"))
        main_layout.addWidget(self.screen_combo)

        self.text_edit = QTextEdit()
        self.text_edit.setPlaceholderText("Texte à projeter (lyrics, verset, citation)")
        main_layout.addWidget(self.text_edit)

        btn_layout = QHBoxLayout()

        self.btn_open = QPushButton("Ouvrir/Montrer projection")
        self.btn_open.clicked.connect(self.on_open_projection)
        btn_layout.addWidget(self.btn_open)

        self.btn_update = QPushButton("Mettre à jour le texte")
        self.btn_update.clicked.connect(self.on_update_text)
        btn_layout.addWidget(self.btn_update)

        self.btn_hide = QPushButton("Masquer projection")
        self.btn_hide.clicked.connect(self.on_hide_projection)
        btn_layout.addWidget(self.btn_hide)

        self.btn_windowed = QPushButton("Mode fenêtre")
        self.btn_windowed.clicked.connect(self.on_windowed_mode)
        btn_layout.addWidget(self.btn_windowed)

        self.btn_fullscreen = QPushButton("Mode plein écran")
        self.btn_fullscreen.clicked.connect(self.on_fullscreen_mode)
        btn_layout.addWidget(self.btn_fullscreen)

        main_layout.addLayout(btn_layout)

        self.status_label = QLabel("Projection: fermée")
        main_layout.addWidget(self.status_label)

        self.setCentralWidget(central)
        self.resize(600, 400)

    def ensure_projection_exists(self) -> ProjectionWindow:
        if self.projection is None:
            self.projection = ProjectionWindow(title="Projection ChurchLyrics")
        return self.projection

    def on_open_projection(self) -> None:
        proj = self.ensure_projection_exists()
        proj.show()
        proj.raise_()
        proj.activateWindow()
        self.status_label.setText("Projection: visible (fenêtre)")

    def on_update_text(self) -> None:
        if self.projection is None or not self.projection.isVisible():
            self.status_label.setText("Projection: non visible")
            return
        text = self.text_edit.toPlainText()
        self.projection.set_text(text)
        self.status_label.setText("Texte mis à jour")

    def on_hide_projection(self) -> None:
        if self.projection is not None:
            self.projection.hide()
            self.status_label.setText("Projection: masquée")

    def on_windowed_mode(self) -> None:
        proj = self.ensure_projection_exists()
        proj.exit_fullscreen()
        proj.show()
        proj.raise_()
        self.status_label.setText(
            "Projection: mode fenêtre (pour capture de fenêtre OBS)"
        )

    def on_fullscreen_mode(self) -> None:
        proj = self.ensure_projection_exists()
        index = int(self.screen_combo.currentData())
        screens = self.app.screens()
        if index < 0 or index >= len(screens):
            self.status_label.setText("Écran invalide")
            return
        screen = screens[index]
        proj.go_fullscreen_on_screen(screen)
        self.status_label.setText(f"Projection: plein écran sur {screen.name()}")


def main() -> None:
    app = QApplication(sys.argv)
    window = MainWindow(app)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

