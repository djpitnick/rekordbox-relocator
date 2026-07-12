import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_entrypoint_scripts_exist():
    assert (ROOT / "relocator.py").is_file()
    assert (ROOT / "relocator_gui.py").is_file()
    assert (ROOT / "setup.sh").is_file()


def test_setup_script_has_valid_bash_syntax():
    result = subprocess.run(
        ["bash", "-n", str(ROOT / "setup.sh")],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
