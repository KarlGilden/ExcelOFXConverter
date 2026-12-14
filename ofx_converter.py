"""Application entry point: select and connect the service and UI adapter."""

import argparse
from pathlib import Path

from application.converter import ConverterPresenter
from services.excel_ofx_converter import ExcelOFXConverter


def main(argv=None):
    parser = argparse.ArgumentParser(description="Convert ANZ Excel statements to OFX")
    parser.add_argument("--ui", choices=("customtkinter", "tkinter"), default="customtkinter")
    args = parser.parse_args(argv)
    if args.ui == "tkinter":
        from ui.tkinter_view import TkinterConverterView

        view = TkinterConverterView()
    else:
        from ui.customtkinter_view import CustomTkinterConverterView

        view = CustomTkinterConverterView()

    presenter = ConverterPresenter(
        view=view,
        service=ExcelOFXConverter(),
        log_file=Path.home() / "anz_ofx_error.log",
    )
    view.run()


if __name__ == "__main__":
    main()
