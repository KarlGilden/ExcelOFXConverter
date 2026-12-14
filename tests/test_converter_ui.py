"""Run on a desktop with python -m unittest discover -s tests -p test_converter_ui.py."""

from pathlib import Path
from tempfile import TemporaryDirectory
from tkinter import TclError
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import pandas as pd
from tkinterdnd2 import REFUSE_DROP

from application.converter import ConverterPresenter
from services.excel_ofx_converter import ExcelOFXConverter
from ui.customtkinter_view import CustomTkinterConverterView
from ui.tkinter_view import TkinterConverterView


class ConverterUITests(unittest.TestCase):
    def test_classic_workflow(self):
        self.check_workflow(TkinterConverterView)

    def test_modern_workflow(self):
        self.check_workflow(CustomTkinterConverterView)

    def check_workflow(self, view_factory):
        try:
            view = view_factory()
        except TclError as error:
            if "display" in str(error):
                self.skipTest(str(error))
            raise
        self.addCleanup(view.root.destroy)
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        source = Path(directory.name) / "ANZ rent.xlsx"
        output = source.with_suffix(".ofx")
        pd.DataFrame({
            "Transaction Date": ["05/03/2026"],
            "Details": ["Rent"],
            "Reference": ["A1"],
            "Amount": [125],
        }).to_excel(source, index=False)
        ConverterPresenter(view, ExcelOFXConverter(), source.with_suffix(".log"))
        view.root.update()
        self.assertFalse(view.convert.winfo_ismapped())
        self.assertTrue(view.upload.winfo_ismapped())
        self.assertFalse(view.replace.winfo_ismapped())
        with patch("ui.tk_base.filedialog.askopenfilename", return_value="") as browse:
            view.upload.event_generate("<Button-1>")
            browse.assert_called_once()
        self.assertTrue(view.upload.winfo_ismapped())
        with patch.object(view, "show_warning") as warning:
            result = view._drop(SimpleNamespace(data="one.xls two.xlsx"))
            self.assertEqual(result, REFUSE_DROP)
            warning.assert_called_once()
        view._drop(SimpleNamespace(data=f"{{{source}}}"))
        view.root.update()
        self.assertTrue(view.convert.winfo_ismapped())
        self.assertFalse(view.upload.winfo_ismapped())
        self.assertEqual(view.source.cget("text"), source.name)
        self.assertTrue(view.replace.winfo_ismapped())
        self.assertFalse(view.output.winfo_ismapped())
        with patch.object(view, "show_error") as error:
            view.convert.invoke()
            error.assert_not_called()
        view.root.update()
        self.assertTrue(output.is_file())
        self.assertTrue(view.output.winfo_ismapped())
        self.assertEqual(view.output.cget("text"), "Show in folder")
        with patch("ui.tk_base.reveal_file") as reveal:
            view.output.invoke()
            reveal.assert_called_once_with(output)
        other = source.with_name("another statement.xlsx")
        other.touch()
        with patch("ui.tk_base.filedialog.askopenfilename", return_value=str(other)):
            view.replace.invoke()
        view.root.update()
        self.assertEqual(view.source.cget("text"), other.name)
        self.assertIsNone(view.output_file)
        self.assertFalse(view.output.winfo_ismapped())
        self.assertTrue(view.convert.winfo_ismapped())
