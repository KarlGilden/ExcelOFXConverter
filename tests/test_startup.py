"""Check startup imports in isolation from tests that already use pandas."""

from pathlib import Path
import subprocess
import sys
import unittest


class StartupTests(unittest.TestCase):
    def test_pandas_is_loaded_only_on_first_use(self):
        subprocess.run(
            [
                sys.executable,
                "-c",
                """
import sys
import ofx_converter
import ui.customtkinter_view
import ui.tkinter_view

service = ofx_converter.ExcelOFXConverter()
assert "pandas" not in sys.modules
service.parse_excel_date("05/03/2026")
assert "pandas" in sys.modules
""",
            ],
            cwd=Path(__file__).resolve().parents[1],
            check=True,
        )
