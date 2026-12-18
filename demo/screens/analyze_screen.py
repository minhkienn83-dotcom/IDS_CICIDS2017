
from pathlib import Path

from textual import work
from textual.app import ComposeResult
from textual.containers import Vertical, Horizontal
from textual.widgets import Static, Input, Button, DataTable

from demo.core.analysis_engine import AnalysisEngine


class AnalyzeScreen(Vertical):
    """PCAP analysis screen."""

    DEFAULT_CSS = """
    AnalyzeScreen {
        width: 100%;
        height: 1fr;
        overflow-y: auto;
    }

    #analyze-heading {
        color: #7aa2f7;
        text-style: bold;
        margin-bottom: 1;
    }

    #file-panel {
        height: auto;
        background: #111722;
        border: round #263244;
        padding: 1 2;
        margin-bottom: 1;
    }

    #pcap-path {
        width: 1fr;
    }

    #start-button {
        width: 24;
        background: #2563eb;
        color: white;
        border: none;
        margin-top: 1;
    }

    #start-button:disabled {
        background: #475569;
        color: #cbd5e1;
    }

    #analysis-status {
        height: auto;
        min-height: 3;
        background: #111722;
        border: round #263244;
        padding: 1 2;
        margin-bottom: 1;
    }

    #result-heading {
        color: #7aa2f7;
        text-style: bold;
        margin-top: 1;
        margin-bottom: 1;
    }

    #result-table {
        height: 12;
        background: #111722;
        border: round #263244;
    }

    #agreement-status {
        height: auto;
        background: #111722;
        border: round #263244;
        padding: 1 2;
        margin-top: 1;
    }
    """

    def compose(self) -> ComposeResult:
        yield Static(
            "ANALYZE PCAP",
            id="analyze-heading"
        )

        with Vertical(id="file-panel"):
            yield Static("[bold #7aa2f7]PCAP FILE[/]")

            yield Static(
                "Enter the full path to your PCAP file."
            )

            yield Input(
                placeholder=r"Example: C:\IDS-Lab\Data\PCAP\benign_ssh.pcap",
                id="pcap-path"
            )

            yield Button(
                "START ANALYSIS",
                id="start-button",
                variant="primary"
            )

        yield Static(
            "[bold #7aa2f7]ANALYSIS STATUS[/]\n\n"
            "Waiting for a PCAP file.",
            id="analysis-status"
        )

        yield Static(
            "MODEL PREDICTION RESULTS",
            id="result-heading"
        )

        table = DataTable(id="result-table")

        table.add_columns(
            "Model",
            "Prediction Distribution",
            "Avg Confidence"
        )

        yield table

        yield Static(
            "[bold #7aa2f7]MODEL AGREEMENT[/]\n\n"
            "No analysis has been performed.",
            id="agreement-status"
        )

    # ==========================================
    # BUTTON EVENTS
    # ==========================================

    def on_button_pressed(self, event: Button.Pressed) -> None:

        if event.button.id != "start-button":
            return

        pcap_path = self.query_one(
            "#pcap-path",
            Input
        ).value.strip()

        if not pcap_path:
            self.query_one(
                "#analysis-status",
                Static
            ).update(
                "[bold red]Please enter a PCAP file path.[/]"
            )
            return

        if Path(pcap_path).suffix.lower() != ".pcap":
            self.query_one(
                "#analysis-status",
                Static
            ).update(
                "[bold red]Only .pcap files are supported.[/]"
            )
            return

        if not Path(pcap_path).is_file():
            self.query_one(
                "#analysis-status",
                Static
            ).update(
                "[bold red]PCAP file does not exist.[/]\n\n"
                f"Path: {pcap_path}"
            )
            return

        self.query_one(
            "#result-table",
            DataTable
        ).clear()

        self.query_one(
            "#agreement-status",
            Static
        ).update(
            "[bold #7aa2f7]MODEL AGREEMENT[/]\n\n"
            "Analysis in progress..."
        )

        self.query_one(
            "#analysis-status",
            Static
        ).update(
            "[bold yellow]ANALYSIS RUNNING[/]\n\n"
            "Initializing IDS engine. Please wait..."
        )

        self.query_one(
            "#start-button",
            Button
        ).disabled = True

        self.run_analysis(pcap_path)

    # ==========================================
    # ANALYSIS ENGINE
    # ==========================================

    @work(thread=True, exclusive=True)
    def run_analysis(self, pcap_path: str) -> None:

        try:
            engine = AnalysisEngine()

            result = engine.analyze(pcap_path)

            self.app.call_from_thread(
                self.display_results,
                result
            )

        except Exception as error:

            self.app.call_from_thread(
                self.display_error,
                str(error)
            )

    # ==========================================
    # DISPLAY RESULTS
    # ==========================================

    def display_results(self, result: dict) -> None:

        table = self.query_one(
            "#result-table",
            DataTable
        )

        table.clear()

        for model_name, info in result["model_summary"].items():

            distribution = info["prediction_distribution"]

            distribution_text = ", ".join(
                f"{label}: {count}"
                for label, count in distribution.items()
            )

            confidence = info["confidence_percent"]

            table.add_row(
                model_name,
                distribution_text,
                f"{confidence:.2f}%"
            )

        flow_info = result["flow_info"]
        pcap_info = result["pcap_info"]

        self.query_one(
            "#analysis-status",
            Static
        ).update(
            "[bold green]ANALYSIS COMPLETED[/]\n\n"
            f"PCAP: {pcap_info['filename']}\n"
            f"Total flows: {flow_info['total_flows']}\n"
            f"Features: {flow_info['feature_count']}\n"
            f"Analysis ID: {result['analysis_id']}"
        )

        agreement = result["agreement"]

        if agreement["disagreement_flows"] > 0:

            agreement_message = (
                "[bold yellow]MODEL DISAGREEMENT DETECTED[/]\n\n"
                f"Total flows: {agreement['total_flows']}\n"
                f"Agreement: {agreement['agreement_flows']}\n"
                f"Disagreement: {agreement['disagreement_flows']}\n"
                f"Agreement rate: "
                f"{agreement['agreement_percent']:.2f}%\n\n"
                "Warning: Models do not completely agree."
            )

        else:

            agreement_message = (
                "[bold green]ALL MODELS AGREE[/]\n\n"
                f"Total flows: {agreement['total_flows']}\n"
                f"Agreement: {agreement['agreement_flows']}\n"
                f"Disagreement: {agreement['disagreement_flows']}\n"
                f"Agreement rate: "
                f"{agreement['agreement_percent']:.2f}%"
            )

        self.query_one(
            "#agreement-status",
            Static
        ).update(agreement_message)

        self.query_one(
            "#start-button",
            Button
        ).disabled = False

    # ==========================================
    # ERROR HANDLING
    # ==========================================

    def display_error(self, error_message: str) -> None:

        self.query_one(
            "#analysis-status",
            Static
        ).update(
            "[bold red]ANALYSIS FAILED[/]\n\n"
            f"Error: {error_message}"
        )

        self.query_one(
            "#start-button",
            Button
        ).disabled = False
