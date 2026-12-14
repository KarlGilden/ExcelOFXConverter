"""CustomTkinter view for local statement conversion."""

import customtkinter as ctk

from ui.tk_base import TkConverterBase


INK = ("#102C48", "#EFF7FC")
MUTED = ("#486176", "#ABC1D3")
BLUE = ("#005FA8", "#87CCFF")
PANEL = ("#EFF7FC", "#18344D")
HOVER = ("#DCEFFF", "#204869")


class CustomTkinterConverterView(TkConverterBase):
    compact_height = 64

    def __init__(self):
        super().__init__(ctk.CTk(fg_color=("#FFFFFF", "#102235")))

    def _highlight_drop(self, active):
        self.upload.configure(fg_color=HOVER if active else PANEL)

    def _build_widgets(self):
        body = ctk.CTkFrame(self.root, fg_color="transparent")
        body.pack(padx=32, pady=28)

        ctk.CTkLabel(
            body, text="ANZ to RentHQ", font=("Segoe UI", 26, "bold"),
            text_color=INK,
        ).pack(anchor="w")
        ctk.CTkLabel(
            body, text="Convert an Excel bank statement to OFX",
            text_color=MUTED, font=("Segoe UI", 15),
        ).pack(anchor="w", pady=(0, 18))

        self.upload = ctk.CTkButton(
            body, text="Upload Excel file\nClick or drop one .xlsx or .xls file here",
            width=490, height=116, corner_radius=14, border_width=2,
            fg_color=PANEL, hover_color=HOVER, border_color=BLUE,
            font=("Segoe UI", 16, "bold"), text_color=BLUE,
        )
        self.upload.pack()

        self.source = self._path_label(body)
        self.convert = ctk.CTkButton(
            body, text="Convert to OFX", height=44, corner_radius=10,
            fg_color="#005FA8", hover_color="#004A85",
            text_color="white", font=("Segoe UI", 16, "bold"),
        )
        self.status = ctk.CTkLabel(
            body, text="", text_color=("#087566", "#79E3CC"),
            font=("Segoe UI", 15, "bold"),
        )
        self.output = self._path_label(body)
        ctk.CTkLabel(
            body, text="Required columns\nTransaction Date, Details, Reference, Amount",
            text_color=MUTED, font=("Segoe UI", 13),
        ).pack(side="bottom", pady=(20, 0))

    @staticmethod
    def _path_label(parent):
        return ctk.CTkLabel(
            parent, text="", cursor="hand2", wraplength=480,
            text_color=BLUE, font=("Segoe UI", 14, "underline"),
        )
