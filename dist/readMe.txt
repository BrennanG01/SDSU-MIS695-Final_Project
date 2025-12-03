AI Watermark Checker - Jacob Barnett, Brennan Goins

____________________________________________________________________________________________

Summary
A cross-platform desktop tool for detecting invisible zero-width watermarks (ZWS / ZWNJ) in text.
Supports both:

- CSV analysis (bulk processing)

- Pasted text analysis (single or multi-line)

The application works on Windows (standalone .exe) and macOS (standalone .app).

____________________________________________________________________________________________

Features
CSV Watermark Detection

- Drag and drop a .csv file or choose it with Browse

- Automatically detects the relevant text column:

	- text_content_watermarked

	- text_content

	- text

- If a label column is present, accuracy metrics are calculated

- Output CSV is written as <input>_watermark_results.csv

Pasted Text Analysis

- Paste any number of text lines

- Each line is evaluated independently

- Results displayed inline, color-coded:

	- Red = watermark detected

	- Green = no watermark found

Watermark Format Supported

The tool detects watermarks created using:

- Zero Width Space (U+200B) → bit 0

- Zero Width Non-Joiner (U+200C) → bit 1

Any ASCII string encoded using this bit scheme is detected, decoded, and flagged.

The detector does not care what the message is—only whether the watermark exists.

____________________________________________________________________________________________

Installation / Running
Windows

Download and run:

	gui_main.exe

No Python installation is required.

If SmartScreen warns about an unidentified developer:

- Click More info -> Run anyway

macOS

Run:

	gui_main.app

If macOS blocks it the first time:

1- Right-click the app

2- Choose Open

3- Click Open again to bypass Gatekeeper
(Required only once.)

____________________________________________________________________________________________

Building From Source
Prerequisites

- Python 3.12+

- pip install pandas tkinterdnd2 pyinstaller

Windows Build
	pyinstaller --onefile --noconsole gui_main.py

Outputs:
	dist/gui_main.exe

macOS Build
	pyinstaller --windowed --onefile gui_main.py

Outputs:

dist/gui_main.app

____________________________________________________________________________________________

Using the Application
CSV Mode

1- Launch the app

2- Drag a CSV file into the CSV pane or click Browse

3- Click Run watermark analysis on CSV

4- A popup will show summary results

5- Output file will be created next to your input CSV

Pasted Text Mode

1- Scroll to the Pasted text analysis section

2- Enter one or more lines of text

3- Click Analyze pasted text

4- The indicator will show:

	- Green if no watermark detected

	- Red with line numbers if watermarks exist

____________________________________________________________________________________________

CSV Output Fields

The detector adds:

- has_watermark (0 or 1)

- decoded_bits (raw binary)

- decoded_message (ASCII interpretation)

- Any original columns remain unchanged

If a label column exists, additional metrics include:

- Accuracy

- True Positive / True Negative

- False Positive / False Negative

____________________________________________________________________________________________

Known Limitations

- Excel may show mojibake (â€‹ characters) in watermarked entries when opening CSVs.
	- This is a display issue only; the invisible characters remain intact.

Solutions:

- Use the provided .xlsx format

- Or import CSV using “UTF-8” encoding

- macOS .app may require first-time “Right-click → Open” due to unsigned developer ID.

____________________________________________________________________________________________

