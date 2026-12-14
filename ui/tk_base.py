"""Shared interactions for the two Tk-based converter views."""

from pathlib import Path
import subprocess
import sys
from tkinter import Canvas, filedialog, messagebox
import webbrowser

from tkinterdnd2 import COPY, DND_FILES, REFUSE_DROP, TkinterDnD


def reveal_file(path: Path) -> None:
    """Reveal a local file without launching its associated application."""
    if not path.is_file():
        raise FileNotFoundError(f"File no longer available\n{path}")
    if sys.platform == "win32":
        subprocess.Popen(["explorer.exe", "/select,", str(path.absolute())])
    elif sys.platform == "darwin":
        subprocess.Popen(["open", "-R", str(path)])
    else:
        webbrowser.open(path.absolute().parent.as_uri())


class TkConverterBase:
    """Subclasses supply the widgets and toolkit-specific button styling."""

    def __init__(self, root):
        self.root = root
        TkinterDnD.require(root)
        root.title("ANZ to RentHQ OFX Converter")
        root.resizable(False, False)
        self._build_widgets()
        self.output_file = None
        self.upload.bind("<Button-1>", lambda event: self._browse())
        self.upload.bind("<Enter>", self._drag_enter)
        self.upload.bind("<Leave>", self._drag_leave)
        self.replace.configure(command=self._browse)
        self.output.configure(command=self._reveal)
        self.upload.drop_target_register(DND_FILES)
        self.upload.dnd_bind("<<DropEnter>>", self._drag_enter)
        self.upload.dnd_bind("<<DropLeave>>", self._drag_leave)
        self.upload.dnd_bind("<<Drop>>", self._drop)

        self.root.bind("<Control-o>", lambda event: self._browse())
        self.root.bind("<Return>", self._enter)

    def _drop_area(self, parent, background, hover, accent):
        self._background = background
        self._hover = hover
        area = Canvas(
            parent, width=490, height=116, background=background,
            cursor="hand2", highlightthickness=0, borderwidth=0,
        )
        area.create_rectangle(2, 2, 488, 114, dash=(7, 5), width=2, outline=accent)
        area.create_text(
            245, 44, text="Upload Excel file", fill=accent,
            font=("Segoe UI", -18, "bold"),
        )
        area.create_text(
            245, 73, text="Click or drop one .xlsx or .xls file here",
            fill=accent, font=("Segoe UI", -14),
        )
        area.pack()
        return area

    def _reveal(self):
        if self.output_file is None:
            return
        try:
            reveal_file(self.output_file)
        except OSError as error:
            self.show_error("Cannot show file", str(error))

    def bind_actions(self, select_file, convert_file):
        self._select_file = select_file
        self.convert.configure(command=convert_file)

    def _enter(self, event):
        if self.convert.winfo_ismapped():
            self.convert.invoke()
        else:
            self._browse()

    def _browse(self):
        filename = filedialog.askopenfilename(
            parent=self.root, title="Select ANZ Excel file",
            filetypes=[("Excel files", "*.xlsx *.xls")],
        )
        self._select_file(filename)

    def _drag_enter(self, event):
        self.upload.configure(background=self._hover)
        return COPY

    def _drag_leave(self, event):
        self.upload.configure(background=self._background)

    def _drop(self, event):
        self._drag_leave(event)
        files = self.root.tk.splitlist(event.data)
        if len(files) != 1:
            self.show_warning("Multiple files", "Drop one workbook at a time.")
            return REFUSE_DROP
        self._select_file(files[0])
        return COPY

    def show_selected_file(self, filename):
        self.output_file = None
        self.upload.pack_forget()
        self.status.pack_forget()
        self.output.pack_forget()
        self.source.configure(text=Path(filename).name)
        self.source.pack()
        self.replace.pack(pady=(2, 0))
        self.convert.pack(fill="x", pady=(14, 0))

    def show_result(self, output_file, count):
        self.convert.pack_forget()
        unit = "transaction" if count == 1 else "transactions"
        self.status.configure(text=f"OFX saved with {count} {unit}")
        self.status.pack(pady=(14, 0))
        self.output_file = output_file
        self.output.pack(pady=(4, 0))

    def show_warning(self, title, message):
        messagebox.showwarning(title, message, parent=self.root)

    def show_error(self, title, message):
        messagebox.showerror(title, message, parent=self.root)

    def run(self):
        self.root.mainloop()
