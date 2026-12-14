"""CustomTkinter view for local statement conversion."""

import customtkinter as ctk

from ui.tk_base import TkConverterBase


CORNER_RADIUS = 10
WINDOW = ("#FFFFFF", "#102235")
INK = ("#102C48", "#EFF7FC")
MUTED = ("#486176", "#ABC1D3")
BLUE = ("#005FA8", "#87CCFF")
PANEL = ("#EFF7FC", "#18344D")
HOVER = ("#DCEFFF", "#204869")


class CustomTkinterConverterView(TkConverterBase):
    def __init__(self):
        super().__init__(ctk.CTk(fg_color=WINDOW))

    def _build_widgets(self):
        self.root.minsize(604, 290)
        body = ctk.CTkFrame(self.root, fg_color="transparent")
        body.pack(fill="x", padx=32, pady=28)

        ctk.CTkLabel(
            body, text="Excel to OFX Converter", font=("Segoe UI", 26, "bold"),
            text_color=INK,
        ).pack(anchor="w")
        ctk.CTkLabel(
            body, text="Convert an Excel bank statement to RentHQ compatible OFX",
            text_color=MUTED, font=("Segoe UI", 15),
        ).pack(anchor="w", pady=(0, 18))

        theme = 1 if ctk.get_appearance_mode() == "Dark" else 0
        self.upload = self._drop_area(
            body, PANEL[theme], HOVER[theme], BLUE[theme],
            surface=WINDOW[theme], radius=CORNER_RADIUS,
            scale=ctk.ScalingTracker.get_widget_scaling(self.root),
        )
        self.source = ctk.CTkLabel(
            body, text="", width=540, wraplength=530, text_color=INK,
            font=("Segoe UI", 17, "bold"),
        )
        self.replace = self._link(body, "Upload another file")
        self.convert = ctk.CTkButton(
            body, text="Convert to OFX", height=44, corner_radius=CORNER_RADIUS,
            fg_color="#005FA8", hover_color="#004A85",
            text_color="white", font=("Segoe UI", 16, "bold"),
        )
        self.status = ctk.CTkLabel(
            body, text="", text_color=("#087566", "#79E3CC"),
            font=("Segoe UI", 15, "bold"),
        )
        self.output = self._link(body, "Show in folder")

    @staticmethod
    def _link(parent, text):
        return ctk.CTkButton(
            parent, text=text, fg_color="transparent", hover_color=PANEL,
            text_color=BLUE, font=("Segoe UI", 14, "underline"),
        )
