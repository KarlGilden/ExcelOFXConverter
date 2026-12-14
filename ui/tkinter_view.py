"""Classic Tkinter implementation of the converter view."""

import tkinter as tk

from ui.tk_base import TkConverterBase


class TkinterConverterView(TkConverterBase):
    compact_height = 2

    def __init__(self):
        super().__init__(tk.Tk())

    def _build_widgets(self):
        body = tk.Frame(self.root)
        body.pack(padx=25, pady=15)
        tk.Label(
            body, text="ANZ Excel \u2192 RentHQ OFX Converter",
            font=("Segoe UI", 14, "bold"),
        ).pack(pady=10)
        tk.Label(body, text="Select an ANZ Excel file", fg="navy").pack(pady=5)
        self.upload = tk.Button(
            body, text="Upload Excel file\nClick or drop one .xlsx or .xls file here",
            width=60, height=4,
        )
        self.upload.pack(pady=5)
        self._normal_background = self.upload.cget("background")
        self.source = self._path_label(body)
        self.convert = tk.Button(body, text="Convert to OFX", height=2)
        self.status = tk.Label(body, fg="darkgreen")
        self.output = self._path_label(body)
        tk.Label(
            body,
            text="Required columns\nTransaction Date | Details | Reference | Amount",
            fg="gray",
        ).pack(side="bottom", pady=10)

    @staticmethod
    def _path_label(parent):
        return tk.Label(
            parent, cursor="hand2", wraplength=550, fg="blue",
            font=("Segoe UI", 10, "underline"),
        )

    def _highlight_drop(self, active):
        self.upload.configure(bg="lightblue" if active else self._normal_background)
