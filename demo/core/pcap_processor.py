
from pathlib import Path
import os
import subprocess


class PCAPProcessor:
    """Convert PCAP files into flow CSV files using CICFlowMeter."""

    def __init__(self, cfm_bin=None, timeout=600):
        self.project_root = Path(__file__).resolve().parents[2]

        self.cfm_bin = Path(
            cfm_bin
            or r"C:\IDS-Lab\Tools\CICFlowMeter\distribution\CICFlowMeter-4.0\bin"
        )

        self.cfm_script = self.cfm_bin / "cfm.bat"
        self.timeout = timeout

        if not self.cfm_bin.is_dir():
            raise FileNotFoundError(
                f"CICFlowMeter bin directory not found: {self.cfm_bin}"
            )

        if not self.cfm_script.is_file():
            raise FileNotFoundError(
                f"CICFlowMeter script not found: {self.cfm_script}"
            )

    def process(self, pcap_path, output_dir):
        """Convert one PCAP file and return its generated CSV path."""

        pcap_path = Path(pcap_path).resolve()
        output_dir = Path(output_dir).resolve()

        if not pcap_path.is_file():
            raise FileNotFoundError(f"PCAP file not found: {pcap_path}")

        if pcap_path.suffix.lower() != ".pcap":
            raise ValueError("Input file must have a .pcap extension.")

        output_dir.mkdir(parents=True, exist_ok=True)

        expected_csv = output_dir / f"{pcap_path.name}_Flow.csv"

        if expected_csv.exists():
            expected_csv.unlink()

        command = (
    		f'"{self.cfm_script}" '
    		f'"{pcap_path}" '
    		f'"{output_dir}"'
	)

        env = os.environ.copy()

        try:
            result = subprocess.run(
    command,
    shell=True,
    cwd=str(self.cfm_bin),
    env=env,
    capture_output=True,
    text=True,
    encoding="utf-8",
    errors="replace",
    timeout=self.timeout,
    check=False,
)
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError(
                f"CICFlowMeter timed out after {self.timeout} seconds."
            ) from exc

        if result.returncode != 0:
            raise RuntimeError(
                "CICFlowMeter failed.\n"
                f"Return code: {result.returncode}\n"
                f"STDOUT:\n{result.stdout}\n"
                f"STDERR:\n{result.stderr}"
            )

        if not expected_csv.is_file():
            raise RuntimeError(
                "CICFlowMeter finished but the expected CSV was not found.\n"
                f"Expected: {expected_csv}\n"
                f"STDOUT:\n{result.stdout}\n"
                f"STDERR:\n{result.stderr}"
            )

        return {
            "pcap_path": pcap_path,
            "csv_path": expected_csv,
            "output_dir": output_dir,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "csv_size": expected_csv.stat().st_size,
        }
