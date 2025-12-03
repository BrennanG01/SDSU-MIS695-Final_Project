# detector.py
import os
import pandas as pd

# Zero width characters
ZWS = "\u200B"   # bit 0
ZWNJ = "\u200C"  # bit 1

def extract_watermark_bits(text: str) -> str:
    """Extract the sequence of hidden bits from zero width characters."""
    if not isinstance(text, str):
        return ""
    bits = []
    for c in text:
        if c == ZWS:
            bits.append("0")
        elif c == ZWNJ:
            bits.append("1")
    return "".join(bits)


def decode_bits_to_message(bits: str) -> str:
    """Convert bitstring (multiple of 8 bits) back into ASCII text."""
    chars = []
    for i in range(0, len(bits), 8):
        byte = bits[i:i+8]
        if len(byte) == 8:
            try:
                chars.append(chr(int(byte, 2)))
            except ValueError:
                # ignore malformed bytes
                continue
    return "".join(chars)


def detect_watermark(text: str):
    """
    Returns decoded message if watermark exists, otherwise None.
    """
    bits = extract_watermark_bits(text)
    if len(bits) < 8:
        return None
    message = decode_bits_to_message(bits)
    if not message:
        return None
    return message


def _guess_text_column(df: pd.DataFrame) -> str:
    """
    Try to automatically select the appropriate text column.
    Priority:
      1. 'text_content_watermarked'
      2. 'text_content'
      3. first column with 'text' in the name
      4. first object dtype column
    """
    preferred = ["text_content_watermarked", "text_content"]
    for col in preferred:
        if col in df.columns:
            return col

    # Column name contains 'text'
    text_like = [c for c in df.columns if "text" in c.lower()]
    if text_like:
        return text_like[0]

    # Fallback: first object column
    obj_cols = df.select_dtypes(include=["object"]).columns.tolist()
    if obj_cols:
        return obj_cols[0]

    raise ValueError(
        "Unable to auto-detect text column for watermark scanning; "
        "no suitable text-like or object columns found."
    )


def _guess_label_column(df: pd.DataFrame) -> str | None:
    """
    Auto-detect label column for metrics if present.
    Priority:
      1. 'label'
      2. any column containing 'label'
      3. otherwise None (no metrics)
    """
    if "label" in df.columns:
        return "label"

    candidates = [c for c in df.columns if "label" in c.lower()]
    return candidates[0] if candidates else None


def analyze_text_block(text: str):
    """
    Analyze raw pasted text for watermarks.

    - Splits text into non-empty lines.
    - Runs detect_watermark on each line.
    - Returns a dict with summary + per-line details.
    """
    lines = [ln for ln in text.splitlines() if ln.strip()]

    if not lines:
        return {
            "total_lines": 0,
            "lines_with_watermark": 0,
            "details": [],
        }

    details = []
    count_with = 0

    for idx, line in enumerate(lines, start=1):
        decoded = detect_watermark(line)
        has_wm = decoded is not None
        if has_wm:
            count_with += 1

        details.append(
            {
                "line_number": idx,
                "has_watermark": has_wm,
                "decoded_watermark": decoded,
                "line_preview": line[:80],  # first 80 chars for reference
            }
        )

    return {
        "total_lines": len(lines),
        "lines_with_watermark": count_with,
        "details": details,
    }


def analyze_csv(
    csv_path: str,
    text_column: str | None = None,
    label_column: str | None = None,
    save_output: bool = True,
    output_path: str | None = None,
):
    """
    Load CSV, auto-detect text column if needed, run watermark detection,
    and optionally compute label-based metrics and write an output CSV.

    Returns a dict with summary statistics.
    """
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"CSV not found: {csv_path}")

    df = pd.read_csv(csv_path)

    # Auto-detect text column if not provided
    if text_column is None:
        text_column = _guess_text_column(df)

    if text_column not in df.columns:
        raise ValueError(
            f"Text column '{text_column}' not found in CSV. "
            f"Available columns: {list(df.columns)}"
        )

    # Auto-detect label column (if not explicitly set / disabled)
    if label_column is None:
        label_column = _guess_label_column(df)

    # Apply detector
    df["decoded_watermark"] = df[text_column].apply(detect_watermark)
    df["has_watermark"] = df["decoded_watermark"].notna()

    n_rows = len(df)
    n_with = int(df["has_watermark"].sum())

    summary: dict[str, object] = {
        "csv_path": os.path.abspath(csv_path),
        "text_column_used": text_column,
        "rows_checked": n_rows,
        "rows_with_watermark": n_with,
        "ratio_with_watermark": n_with / n_rows if n_rows else 0.0,
    }

    # Optional label metrics
    if label_column and (label_column in df.columns):
        label_bool = df[label_column].astype(bool)
        detected = df["has_watermark"]

        tp = int(((label_bool == True) & (detected == True)).sum())
        tn = int(((label_bool == False) & (detected == False)).sum())
        fp = int(((label_bool == False) & (detected == True)).sum())
        fn = int(((label_bool == True) & (detected == False)).sum())

        accuracy = (tp + tn) / n_rows if n_rows else 0.0

        summary.update(
            {
                "label_column_used": label_column,
                "true_positive": tp,
                "true_negative": tn,
                "false_positive": fp,
                "false_negative": fn,
                "accuracy": accuracy,
            }
        )
    else:
        summary["label_column_used"] = None

    # Write output CSV with results
    if save_output:
        if output_path is None:
            base, ext = os.path.splitext(csv_path)
            output_path = base + "_watermark_results" + ext
        df.to_csv(output_path, index=False)
        summary["output_csv"] = os.path.abspath(output_path)

    return summary