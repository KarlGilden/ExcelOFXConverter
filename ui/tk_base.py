"""Shared interactions for the two Tk-based converter views."""

from pathlib import Path
import subprocess
import sys
from tkinter import filedialog, messagebox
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
        self.upload.configure(command=self._browse)
        for label in (self.source, self.output):
            label.bind(
                "<Button-1>",
                lambda event, link=label: self._reveal(Path(link.cget("text"))),
            )
        self.upload.drop_target_register(DND_FILES)
        self.upload.dnd_bind("<<DropEnter>>", self._drag_enter)
        self.upload.dnd_bind("<<DropLeave>>", self._drag_leave)
        self.upload.dnd_bind("<<Drop>>", self._drop)

        self.root.bind("<Control-o>", lambda event: self._browse())
        self.root.bind("<Return>", self._enter)

    @staticmethod
    def _show_path(label, path):
        label.configure(text=str(path))
        label.pack(pady=(4, 0))

    def _reveal(self, path):
        try:
            reveal_file(path)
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
        self._highlight_drop(True)
        return COPY

    def _drag_leave(self, event):
        self._highlight_drop(False)

    def _drop(self, event):
        self._drag_leave(event)
        files = self.root.tk.splitlist(event.data)
        if len(files) != 1:
            self.show_warning("Multiple files", "Drop one workbook at a time.")
            return REFUSE_DROP
        self._select_file(files[0])
        return COPY

    def show_selected_file(self, filename):
        self.status.pack_forget()
        self.output.pack_forget()
        self.upload.configure(text="Choose another file or drop it here", height=self.compact_height)
        self._show_path(self.source, Path(filename))
        self.convert.pack(fill="x", pady=(14, 0))

    def show_result(self, output_file, count):
        self.convert.pack_forget()
        unit = "transaction" if count == 1 else "transactions"
        self.status.configure(text=f"OFX saved with {count} {unit}")
        self.status.pack(pady=(14, 0))
        self._show_path(self.output, output_file)

    def show_warning(self, title, message):
        messagebox.showwarning(title, message, parent=self.root)

    def show_error(self, title, message):
        messagebox.showerror(title, message, parent=self.root)

    def run(self):
        self.root.mainloop()
