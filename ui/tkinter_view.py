"""Classic Tkinter implementation of the converter view."""

import tkinter as tk

from ui.tk_base import TkConverterBase


class TkinterConverterView(TkConverterBase):
    def __init__(self):
        super().__init__(tk.Tk())

    def _build_widgets(self):
        self.root.minsize(590, 240)
        body = tk.Frame(self.root)
        body.pack(fill="x", padx=25, pady=20)
        tk.Label(
            body, text="ANZ Excel \u2192 RentHQ OFX Converter",
            font=("Segoe UI", 14, "bold"),
        ).pack(pady=10)
        self.upload = self._drop_area(body, "white", "lightblue", "navy")
        self.source = tk.Label(
            body, text="", wraplength=530, font=("Segoe UI", 12, "bold"),
        )
        self.replace = self._link(body, "Upload another file")
        self.convert = tk.Button(body, text="Convert to OFX", height=2)
        self.status = tk.Label(body, fg="darkgreen")
        self.output = self._link(body, "Show in folder")

    @staticmethod
    def _link(parent, text):
        return tk.Button(
            parent, text=text, cursor="hand2", fg="blue", relief="flat",
            font=("Segoe UI", 10, "underline"),
        )
