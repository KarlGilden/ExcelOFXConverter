"""CustomTkinter view for local statement conversion."""

import customtkinter as ctk

from ui.tk_base import TkConverterBase


INK = ("#102C48", "#EFF7FC")
MUTED = ("#486176", "#ABC1D3")
BLUE = ("#005FA8", "#87CCFF")
PANEL = ("#EFF7FC", "#18344D")
HOVER = ("#DCEFFF", "#204869")


class CustomTkinterConverterView(TkConverterBase):
    def __init__(self):
        super().__init__(ctk.CTk(fg_color=("#FFFFFF", "#102235")))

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

        theme = 1 if ctk.get_appearance_mode() == "Dark" else 0
        self.upload = self._drop_area(body, PANEL[theme], HOVER[theme], BLUE[theme])
        self.source = ctk.CTkLabel(
            body, text="", width=490, wraplength=480, text_color=INK,
            font=("Segoe UI", 17, "bold"),
        )
        self.replace = self._link(body, "Upload another file")
        self.convert = ctk.CTkButton(
            body, text="Convert to OFX", height=44, corner_radius=10,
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
