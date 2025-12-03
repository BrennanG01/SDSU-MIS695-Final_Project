# gui_main.py
import os
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext

from tkinterdnd2 import DND_FILES, TkinterDnD

from detector import analyze_csv, analyze_text_block


class WatermarkApp(TkinterDnD.Tk):
    def __init__(self):
        super().__init__()

        # Obvious title so you know this version is loaded
        self.title("AI Watermark Checker - TEXT v2")
        self.geometry("750x540")

        self.csv_path_var = tk.StringVar()

        self._build_ui()
        self._configure_dnd()

    # ---------------- UI BUILD ----------------

    def _build_ui(self):
        padding = {"padx": 15, "pady": 10}

        intro = (
            "You can either:\n"
            "  1) Analyze a CSV file (drag and drop or Browse), or\n"
            "  2) Paste text samples and analyze them directly.\n\n"
            "CSV mode auto-detects the text column (prefers 'text_content_watermarked'),\n"
            "and uses 'label' if present for accuracy metrics."
        )
        lbl_intro = tk.Label(self, text=intro, justify="left")
        lbl_intro.pack(anchor="w", **padding)

        # ------- CSV SECTION -------
        frame_csv = tk.LabelFrame(self, text="CSV analysis", padx=10, pady=10)
        frame_csv.pack(fill="x", padx=15, pady=(0, 10))

        frame_path = tk.Frame(frame_csv)
        frame_path.pack(fill="x", pady=(0, 5))

        tk.Label(frame_path, text="Selected CSV:").pack(side="left")
        entry = tk.Entry(frame_path, textvariable=self.csv_path_var, width=50)
        entry.pack(side="left", padx=(5, 5), fill="x", expand=True)

        btn_browse = tk.Button(frame_path, text="Browse...", command=self._browse_csv)
        btn_browse.pack(side="left")

        self.drop_label = tk.Label(
            frame_csv,
            text="Drag and drop a CSV file here.",
            relief="groove",
            height=2,
        )
        self.drop_label.pack(fill="x", pady=(5, 5))

        btn_run_csv = tk.Button(
            frame_csv,
            text="Run watermark analysis on CSV",
            command=self._run_analysis_csv,
        )
        btn_run_csv.pack(pady=(5, 0))

        # ------- TEXT SECTION -------
        frame_text = tk.LabelFrame(self, text="Pasted text analysis", padx=10, pady=10)
        frame_text.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        lbl_text = tk.Label(
            frame_text,
            text=(
                "Paste one or more samples below.\n"
                "Each non-empty line is treated as a separate sample.\n"
                "Watermark detection runs on each line independently."
            ),
            justify="left",
        )
        lbl_text.pack(anchor="w")

        self.text_input = scrolledtext.ScrolledText(
            frame_text, wrap="word", height=8
        )
        self.text_input.pack(fill="both", expand=True, pady=(5, 5))

        # Row with button and colored result label
        row = tk.Frame(frame_text)
        row.pack(fill="x", pady=(5, 0))

        self.btn_run_text = tk.Button(
            row,
            text="Analyze pasted text",
            command=self._run_analysis_text,
        )
        self.btn_run_text.pack(side="left")

        self.text_result_label = tk.Label(
            row,
            text="No text analysis run yet.",
            fg="gray",
            anchor="w",
        )
        self.text_result_label.pack(side="left", padx=(10, 0), fill="x", expand=True)

    # ---------------- DND SETUP ----------------

    def _configure_dnd(self):
        self.drop_label.drop_target_register(DND_FILES)
        self.drop_label.dnd_bind("<<Drop>>", self._on_drop_csv)

        # Also allow dropping anywhere on the window
        self.drop_target_register(DND_FILES)
        self.dnd_bind("<<Drop>>", self._on_drop_csv)

    def _sanitize_dropped_path(self, data: str) -> str:
        path = data.strip()
        if path.startswith("{") and path.endswith("}"):
            path = path[1:-1]
        return path

    def _on_drop_csv(self, event):
        path = self._sanitize_dropped_path(event.data)

        if " " in path and not os.path.exists(path):
            parts = path.split()
            if parts:
                path = parts[0]

        if os.path.isdir(path):
            messagebox.showwarning("Invalid drop", "Please drop a CSV file, not a folder.")
            return

        if not path.lower().endswith(".csv"):
            if not messagebox.askyesno(
                "File type check",
                "The dropped file does not look like a CSV (.csv).\n"
                "Do you want to use it anyway?"
            ):
                return

        self.csv_path_var.set(path)

    # ---------------- CSV HANDLERS ----------------

    def _browse_csv(self):
        path = filedialog.askopenfilename(
            title="Select CSV file",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if path:
            self.csv_path_var.set(path)

    def _run_analysis_csv(self):
        csv_path = self.csv_path_var.get().strip()
        if not csv_path:
            messagebox.showerror("No file selected", "Please select or drop a CSV file.")
            return

        if not os.path.exists(csv_path):
            messagebox.showerror("File not found", f"File not found:\n{csv_path}")
            return

        try:
            summary = analyze_csv(
                csv_path=csv_path,
                text_column=None,
                label_column=None,
                save_output=True,
                output_path=None,
            )
        except Exception as e:
            messagebox.showerror("Error during CSV analysis", str(e))
            return

        lines = [
            f"CSV: {summary.get('csv_path')}",
            f"Text column used: {summary.get('text_column_used')}",
            "",
            f"Rows checked: {summary.get('rows_checked')}",
            f"Rows with watermark: {summary.get('rows_with_watermark')}",
            f"Ratio with watermark: {summary.get('ratio_with_watermark'):.3f}",
        ]

        label_col = summary.get("label_column_used")
        if label_col:
            lines.append("")
            lines.append(f"Label column used: {label_col}")
            lines.append(f"Accuracy: {summary.get('accuracy'):.3f}")
            lines.append(
                f"TP: {summary.get('true_positive')}, "
                f"TN: {summary.get('true_negative')}, "
                f"FP: {summary.get('false_positive')}, "
                f"FN: {summary.get('false_negative')}"
            )

        output_csv = summary.get("output_csv")
        if output_csv:
            lines.append("")
            lines.append(f"Results saved to:\n{output_csv}")

        messagebox.showinfo("CSV watermark analysis complete", "\n".join(lines))

    # ---------------- TEXT HANDLER ----------------

    def _run_analysis_text(self):
        text = self.text_input.get("1.0", tk.END).strip()
        if not text:
            self.text_result_label.config(
                text="No text to analyze.",
                fg="gray",
            )
            return

        try:
            summary = analyze_text_block(text)
        except Exception as e:
            self.text_result_label.config(
                text=f"Error: {e}",
                fg="red",
            )
            return

        total = summary["total_lines"]
        with_wm = summary["lines_with_watermark"]

        if total == 0:
            self.text_result_label.config(
                text="No non-empty lines to analyze.",
                fg="gray",
            )
            return

        wm_lines = [
            str(item["line_number"])
            for item in summary["details"]
            if item["has_watermark"]
        ]

        if with_wm > 0:
            # RED = watermark present
            shown = ", ".join(wm_lines[:5])
            if len(wm_lines) > 5:
                shown += ", ..."
            msg = f"Watermark detected in {with_wm}/{total} line(s) (lines: {shown})."
            self.text_result_label.config(text=msg, fg="red")
        else:
            # GREEN = clean
            msg = f"No watermark detected in {total} line(s)."
            self.text_result_label.config(text=msg, fg="green")


def main():
    app = WatermarkApp()
    app.mainloop()


if __name__ == "__main__":
    main()
