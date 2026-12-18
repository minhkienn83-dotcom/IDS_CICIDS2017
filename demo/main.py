
import sys
from pathlib import Path

# ==========================================
# PROJECT PATH
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# ==========================================
# TEXTUAL IMPORTS
# ==========================================

from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Static, Button, Footer

from demo.screens.analyze_screen import AnalyzeScreen


# ==========================================
# IDS APPLICATION
# ==========================================

class IDSApp(App):

    TITLE = "IDS | CICIDS2017"
    SUB_TITLE = "Machine Learning Intrusion Detection System"

    CSS = """
    Screen {
        background: #0b0e14;
        color: #d6deeb;
    }

    #main-layout {
        height: 1fr;
    }

    #sidebar {
        width: 30;
        background: #111722;
        border-right: solid #263244;
        padding: 1 1;
    }

    #brand {
        height: 4;
        content-align: center middle;
        color: #7aa2f7;
        text-style: bold;
        border-bottom: solid #263244;
        margin-bottom: 1;
    }

    .menu-label {
        color: #64748b;
        margin: 1 1 0 1;
        text-style: bold;
    }

    .nav-button {
        width: 100%;
        margin: 0 0 1 0;
        background: #111722;
        color: #cbd5e1;
        border: none;
        text-align: left;
    }

    .nav-button:hover {
        background: #263244;
        color: #7aa2f7;
    }

    #content {
        width: 1fr;
        height: 1fr;
        padding: 2 4;
        overflow-y: auto;
    }

    #page-title {
        color: #7aa2f7;
        text-style: bold;
        margin-bottom: 1;
    }

    #page-description {
        color: #94a3b8;
        margin-bottom: 2;
    }

    #page-body {
        height: 1fr;
        width: 100%;
        overflow-y: auto;
    }

    .info-panel {
        background: #111722;
        border: round #263244;
        padding: 1 2;
        margin: 1 0;
        height: auto;
    }

    #status-bar {
        height: 1;
        background: #172033;
        color: #94a3b8;
        padding: 0 2;
    }
    """

    # ==========================================
    # MAIN LAYOUT
    # ==========================================

    def compose(self) -> ComposeResult:

        with Horizontal(id="main-layout"):

            # SIDEBAR
            with Vertical(id="sidebar"):

                yield Static(
                    "🛡 IDS TERMINAL",
                    id="brand"
                )

                yield Static(
                    "MAIN MENU",
                    classes="menu-label"
                )

                yield Button(
                    "⌂  Dashboard",
                    id="dashboard",
                    classes="nav-button"
                )

                yield Button(
                    "▣  Analyze PCAP",
                    id="analyze",
                    classes="nav-button"
                )

                yield Button(
                    "◈  Model Information",
                    id="models",
                    classes="nav-button"
                )

                yield Button(
                    "◷  Analysis History",
                    id="history",
                    classes="nav-button"
                )

                yield Static(
                    "SYSTEM",
                    classes="menu-label"
                )

                yield Button(
                    "⚙  Settings",
                    id="settings",
                    classes="nav-button"
                )

                yield Button(
                    "✕  Exit",
                    id="exit",
                    classes="nav-button"
                )

            # MAIN CONTENT
            with Vertical(id="content"):

                yield Static(
                    "IDS DASHBOARD",
                    id="page-title"
                )

                yield Static(
                    "Intrusion Detection System | CICIDS2017",
                    id="page-description"
                )

                with Vertical(id="page-body"):

                    yield Static(
                        "[bold #7aa2f7]SYSTEM OVERVIEW[/]\n\n"
                        "Welcome to IDS Terminal.\n"
                        "Hệ thống phát hiện xâm nhập mạng "
                        "sử dụng Machine Learning.",
                        classes="info-panel"
                    )

                    yield Static(
                        "[bold #7aa2f7]AVAILABLE MODELS[/]\n\n"
                        "• Logistic Regression\n"
                        "• Random Forest\n"
                        "• Multi-Layer Perceptron (MLP)\n"
                        "• XGBoost",
                        classes="info-panel"
                    )

                    yield Static(
                        "[bold #7aa2f7]SYSTEM STATUS[/]\n\n"
                        "Terminal UI: Initialized\n"
                        "Dataset: CICIDS2017\n"
                        "Model integration: Ready",
                        classes="info-panel"
                    )

        yield Static(
            " IDS READY  |  CICIDS2017  |  Textual UI",
            id="status-bar"
        )

        yield Footer()

    # ==========================================
    # PAGE NAVIGATION
    # ==========================================

    async def show_page(self, page: str) -> None:

        body = self.query_one(
            "#page-body",
            Vertical
        )

        # Wait until old widgets are removed.
        await body.remove_children()

        if page == "analyze":

            self.query_one(
                "#page-title",
                Static
            ).update("ANALYZE PCAP")

            self.query_one(
                "#page-description",
                Static
            ).update(
                "Phân tích lưu lượng mạng từ file PCAP."
            )

            await body.mount(AnalyzeScreen())
            return

        pages = {

            "dashboard": (
                "IDS DASHBOARD",
                "Tổng quan hệ thống IDS CICIDS2017.",
                "[bold #7aa2f7]SYSTEM OVERVIEW[/]\n\n"
                "Welcome to IDS Terminal.\n"
                "Hệ thống phát hiện xâm nhập mạng "
                "sử dụng Machine Learning."
            ),

            "models": (
                "MODEL INFORMATION",
                "Thông tin 4 mô hình Machine Learning.",
                "[bold #7aa2f7]AVAILABLE MODELS[/]\n\n"
                "• Logistic Regression\n"
                "• Random Forest\n"
                "• Multi-Layer Perceptron (MLP)\n"
                "• XGBoost"
            ),

            "history": (
                "ANALYSIS HISTORY",
                "Lịch sử các phiên phân tích PCAP.",
                "[bold #7aa2f7]ANALYSIS HISTORY[/]\n\n"
                "Chưa tải dữ liệu lịch sử."
            ),

            "settings": (
                "SYSTEM SETTINGS",
                "Cấu hình hệ thống IDS Terminal.",
                "[bold #7aa2f7]SYSTEM CONFIGURATION[/]\n\n"
                "CICFlowMeter: Configured\n"
                "Results directory: demo/terminal_results"
            )
        }

        if page in pages:

            title, description, content = pages[page]

            self.query_one(
                "#page-title",
                Static
            ).update(title)

            self.query_one(
                "#page-description",
                Static
            ).update(description)

            await body.mount(
                Static(
                    content,
                    classes="info-panel"
                )
            )

    # ==========================================
    # BUTTON EVENTS
    # ==========================================

    async def on_button_pressed(
        self,
        event: Button.Pressed
    ) -> None:

        page = event.button.id

        # Only process sidebar navigation buttons.
        navigation_pages = {
            "dashboard",
            "analyze",
            "models",
            "history",
            "settings"
        }

        if page == "exit":
            self.exit()
            return

        # Ignore buttons belonging to child screens.
        if page not in navigation_pages:
            return

        await self.show_page(page)


# ==========================================
# APPLICATION ENTRY POINT
# ==========================================

if __name__ == "__main__":
    IDSApp().run()

# set up java : 
# $env:JAVA_HOME = "K:\Android_Java\JDK\jkd26"
# $env:Path = "$env:JAVA_HOME\bin;$env:Path"

# chay giao dien: python .\demo\main.py