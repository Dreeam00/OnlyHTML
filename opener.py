import os
import sys
from PyQt6.QtCore import QUrl
from PyQt6.QtWebEngineCore import QWebEngineSettings
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWidgets import (
    QApplication,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class NoJsBrowser(QMainWindow):
    def __init__(self, initial_target: str | None = None):
        super().__init__()
        self.setWindowTitle("JavaScript無効化ブラウザ (PyQt6)")
        self.resize(1100, 750)

        # Webビューの作成とJavaScript無効化
        self.browser = QWebEngineView(self)
        settings = self.browser.settings()
        settings.setAttribute(QWebEngineSettings.WebAttribute.JavascriptEnabled, False)
        settings.setAttribute(
            QWebEngineSettings.WebAttribute.JavascriptCanOpenWindows, False
        )

        # ナビゲーションバー
        self.back_btn = QPushButton("←")
        self.forward_btn = QPushButton("→")
        self.reload_btn = QPushButton("再読込")
        self.open_html_btn = QPushButton("HTMLを開く")
        self.url_bar = QLineEdit()
        self.url_bar.setPlaceholderText("URL またはローカルHTMLパスを入力して Enter")
        self.js_toggle_btn = QPushButton("JS: OFF")
        self.js_toggle_btn.setCheckable(True)
        self.js_toggle_btn.setChecked(True)

        nav_layout = QHBoxLayout()
        nav_layout.addWidget(self.back_btn)
        nav_layout.addWidget(self.forward_btn)
        nav_layout.addWidget(self.reload_btn)
        nav_layout.addWidget(self.open_html_btn)
        nav_layout.addWidget(self.url_bar, stretch=1)
        nav_layout.addWidget(QLabel("状態:"))
        nav_layout.addWidget(self.js_toggle_btn)

        # メインレイアウト
        central = QWidget()
        main_layout = QVBoxLayout(central)
        main_layout.addLayout(nav_layout)
        main_layout.addWidget(self.browser, stretch=1)
        self.setCentralWidget(central)

        # シグナル接続
        self.back_btn.clicked.connect(self.browser.back)
        self.forward_btn.clicked.connect(self.browser.forward)
        self.reload_btn.clicked.connect(self.browser.reload)
        self.open_html_btn.clicked.connect(self.open_html_file)
        self.url_bar.returnPressed.connect(self.load_target)
        self.js_toggle_btn.clicked.connect(self.toggle_js)
        self.browser.urlChanged.connect(self.on_url_changed)
        self.browser.titleChanged.connect(self.on_title_changed)

        # 初期読み込み（引数があればローカルHTML優先）
        if initial_target:
            self.load_target(initial_target)
        else:
            self.load_target("https://example.com")

    def open_html_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "HTMLファイルを選択",
            "",
            "HTML Files (*.html *.htm);;All Files (*)",
        )
        if file_path:
            self.load_local_file(file_path)

    def load_local_file(self, file_path: str):
        abs_path = os.path.abspath(file_path)
        url = QUrl.fromLocalFile(abs_path)
        self.url_bar.setText(url.toString())
        self.browser.setUrl(url)

    def load_target(self, raw_text: str | None = None):
        text = (raw_text if raw_text is not None else self.url_bar.text()).strip()
        if not text:
            return

        # file:// または既存ファイルパスならローカルHTMLとして開く
        if text.startswith("file://"):
            self.url_bar.setText(text)
            self.browser.setUrl(QUrl(text))
            return
        if os.path.exists(text):
            self.load_local_file(text)
            return

        if not text.startswith(("http://", "https://")):
            text = "https://" + text
        self.url_bar.setText(text)
        self.browser.setUrl(QUrl(text))

    def toggle_js(self):
        js_disabled = self.js_toggle_btn.isChecked()
        settings = self.browser.settings()
        settings.setAttribute(
            QWebEngineSettings.WebAttribute.JavascriptEnabled, not js_disabled
        )
        self.js_toggle_btn.setText("JS: OFF" if js_disabled else "JS: ON")
        self.browser.reload()

    def on_url_changed(self, url: QUrl):
        self.url_bar.setText(url.toString())

    def on_title_changed(self, title: str):
        self.setWindowTitle(f"{title} - JS無効化ブラウザ")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    target = sys.argv[1] if len(sys.argv) > 1 else None
    window = NoJsBrowser(initial_target=target)
    window.show()
    sys.exit(app.exec())