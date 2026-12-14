from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from application.converter import ConverterPresenter, ConverterService, ConverterView


class ConverterPresenterTests(unittest.TestCase):
    def setUp(self):
        self.directory = TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.log_file = Path(self.directory.name) / "error.log"
        self.filename = str(Path(self.directory.name) / "rent statement.xlsx")
        Path(self.filename).touch()
        self.view = Mock(spec=ConverterView)
        self.service = Mock(spec=ConverterService)
        self.presenter = ConverterPresenter(self.view, self.service, self.log_file)
        self.select_action, self.convert_action = self.view.bind_actions.call_args.args

    def test_conversion_requires_selection(self):
        self.convert_action()
        self.service.convert_file.assert_not_called()
        self.view.show_warning.assert_called_once_with(
            "No File Selected", "Please select an Excel file first."
        )

    def test_selected_file_is_converted_and_result_displayed(self):
        self.service.convert_file.return_value = (Path("rent.ofx"), 2)
        self.select_action(self.filename)
        self.convert_action()
        self.view.show_selected_file.assert_called_once_with(self.filename)
        self.service.convert_file.assert_called_once_with(self.filename)
        self.view.show_result.assert_called_once_with(Path("rent.ofx"), 2)

    def test_invalid_selection_does_not_enable_conversion(self):
        for filename in (self.filename + ".xlsx", str(self.log_file)):
            self.log_file.touch()
            self.select_action(filename)
            self.assertIsNone(self.presenter.selected_file)
        self.view.show_selected_file.assert_not_called()
        self.assertEqual(self.view.show_warning.call_count, 2)

    def test_cancelling_selection_keeps_previous_file(self):
        self.select_action(self.filename)
        self.select_action("")
        self.assertEqual(self.presenter.selected_file, self.filename)
        self.view.show_selected_file.assert_called_once_with(self.filename)

    def test_conversion_error_is_logged_and_displayed(self):
        self.service.convert_file.side_effect = ValueError("Invalid spreadsheet")
        self.select_action(self.filename)
        self.convert_action()
        self.view.show_error.assert_called_once_with(
            "Conversion Error", "Invalid spreadsheet"
        )
        self.assertIn("ValueError: Invalid spreadsheet", self.log_file.read_text())
        self.view.show_result.assert_not_called()

    def test_classic_startup(self):
        import ofx_converter

        with patch("ui.tkinter_view.TkinterConverterView") as classic:
            ofx_converter.main(["--ui", "tkinter"])
            classic.return_value.run.assert_called_once_with()

    def test_startup_connects_view_and_service_then_runs_view(self):
        import ofx_converter

        with patch("ui.customtkinter_view.CustomTkinterConverterView") as view_factory, \
                patch.object(ofx_converter, "ExcelOFXConverter") as service_factory:
            ofx_converter.main([])
            view = view_factory.return_value
            view.run.assert_called_once_with()
            select_action, convert_action = view.bind_actions.call_args.args
            service_factory.return_value.convert_file.return_value = (Path("rent.ofx"), 1)
            select_action(self.filename)
            convert_action()
            service_factory.return_value.convert_file.assert_called_once_with(self.filename)


if __name__ == "__main__":
    unittest.main()
