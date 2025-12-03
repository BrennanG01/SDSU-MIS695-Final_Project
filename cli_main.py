# cli_main.py
import argparse
from detector import analyze_csv


def main():
    parser = argparse.ArgumentParser(
        description="Check a CSV for embedded zero-width-character watermarks."
    )
    parser.add_argument(
        "csv_path",
        help="Path to the CSV file to analyze.",
    )
    parser.add_argument(
        "--text-column",
        default=None,
        help=(
            "Text column name to scan. "
            "If omitted, the program auto-detects (prefers 'text_content_watermarked')."
        ),
    )
    parser.add_argument(
        "--label-column",
        default=None,
        help=(
            "Label column name for metrics. "
            "If omitted, auto-detects (prefers 'label') if present. "
            "Use '' to force no label metrics."
        ),
    )
    parser.add_argument(
        "--no-save",
        action="store_true",
        help="Do not write output CSV, only print summary.",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Optional output CSV path. Default: <input>_watermark_results.csv",
    )

    args = parser.parse_args()

    label_column = args.label_column
    if label_column == "":
        label_column = None  # explicitly disable

    result = analyze_csv(
        csv_path=args.csv_path,
        text_column=args.text_column,
        label_column=label_column,
        save_output=not args.no_save,
        output_path=args.output,
    )

    print("=== Watermark analysis summary ===")
    for k, v in result.items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()