"""View contracts and presentation logic for Excel-to-OFX conversion."""

from pathlib import Path
import traceback
from typing import Callable, Protocol, Tuple


class ConverterService(Protocol):
    def convert_file(self, excel_file: str) -> Tuple[Path, int]:
        ...


class ConverterView(Protocol):
    def bind_actions(
        self, select_file: Callable[[str], None], convert_file: Callable[[], None]
    ) -> None:
        ...

    def show_selected_file(self, filename: str) -> None:
        ...

    def show_warning(self, title: str, message: str) -> None:
        ...

    def show_result(self, output_file: Path, count: int) -> None:
        ...

    def show_error(self, title: str, message: str) -> None:
        ...

    def run(self) -> None:
        ...


class ConverterPresenter:
    """Coordinate a view and conversion service through injected interfaces."""

    def __init__(
        self,
        view: ConverterView,
        service: ConverterService,
        log_file: Path,
    ) -> None:
        self.view = view
        self.service = service
        self.log_file = log_file
        self.selected_file = None
        self.view.bind_actions(self.select_file, self.convert_file)

    def select_file(self, filename: str) -> None:
        if not filename:
            return
        path = Path(filename)
        if path.suffix.lower() not in {".xls", ".xlsx"} or not path.is_file():
            self.view.show_warning("Invalid file", "Choose an existing .xlsx or .xls file.")
            return
        self.selected_file = filename
        self.view.show_selected_file(filename)

    def convert_file(self) -> None:
        try:
            if not self.selected_file:
                self.view.show_warning(
                    "No File Selected",
                    "Please select an Excel file first.",
                )
                return
            output_file, count = self.service.convert_file(self.selected_file)
            self.view.show_result(output_file, count)
        except Exception as ex:
            with open(self.log_file, "w", encoding="utf-8") as file:
                file.write(traceback.format_exc())
            self.view.show_error("Conversion Error", str(ex))
