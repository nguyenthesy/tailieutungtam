"""
add_header_pdf.py
─────────────────────────────────────────────────────────
1. REDACT (xoá hẳn) vùng header gốc — xoá PTT + chữ ký
2. Chèn header 2 dòng thương hiệu thay vào

Tọa độ thực tế từ file:
  PTT    y=39–69 pt  |  Chữ ký y=28–65 pt
  → cover_height=70 pt (che hết cả 2)

pip install pymupdf
"""

import sys
from pathlib import Path
from typing import Optional, Tuple

try:
    import fitz
except ImportError:
    print("[ERROR] pip install pymupdf"); sys.exit(1)

FONT_BOLD = [
    r"C:\Windows\Fonts\arialbd.ttf",
    r"C:\Windows\Fonts\arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
]
FONT_REGULAR = [
    r"C:\Windows\Fonts\arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/Library/Fonts/Arial.ttf",
]

def find_font(candidates):
    for p in candidates:
        if Path(p).exists():
            return str(p)
    return None

def measure_width(text, fontfile, fontname, fontsize):
    doc = fitz.open()
    page = doc.new_page(width=2000, height=100)
    page.insert_text((0, fontsize + 5), text,
                     fontfile=fontfile, fontname=fontname, fontsize=fontsize)
    blocks = page.get_textpage().extractBLOCKS()
    doc.close()
    return (blocks[0][2] - blocks[0][0]) if blocks else fontsize * len(text) * 0.6


def add_header_to_pdf(
    input_path:   str,
    output_path:  str,
    line1: str = "ANH NGỮ QUỐC TẾ - PHÚC YÊN EDU",
    line2: str = "ENGLISH TODAY - SUCCESS TOMORROW     |     0868.308.666  –  084.656.9896",
    line1_fs: int           = 12,
    line2_fs: int           = 9,
    text_color: Tuple       = (0.8, 0.0, 0.0),
    bg_color:   Tuple       = (1.0, 0.97, 0.97),
    cover_height: float     = 70,    # pt — tính từ tọa độ thực tế file
    password: Optional[str] = None,
) -> None:

    input_path  = Path(input_path)
    output_path = Path(output_path)

    if not input_path.exists():
        raise FileNotFoundError(f"Không tìm thấy: {input_path}")
    if output_path.resolve() == input_path.resolve():
        output_path = output_path.with_name(f"{output_path.stem}_branded.pdf")
        print(f"[WARN] Đổi output → {output_path}")

    bold_path    = find_font(FONT_BOLD)
    regular_path = find_font(FONT_REGULAR) or bold_path
    if bold_path:
        print(f"[INFO] Font: {Path(bold_path).name}")
    else:
        print("[WARN] Không tìm thấy font TTF — dấu có thể sai")

    doc = fitz.open(str(input_path))
    if doc.is_encrypted:
        if not password or not doc.authenticate(password):
            raise ValueError("PDF bị khoá / sai mật khẩu.")

    total = len(doc)
    print(f"[INFO] Tổng trang: {total}")

    # Đo width text 1 lần dùng lại
    if bold_path:
        tw1 = measure_width(line1, bold_path,    "B", line1_fs)
        tw2 = measure_width(line2, regular_path, "R", line2_fs)
    else:
        tw1 = fitz.get_text_length(line1, fontname="hebo", fontsize=line1_fs)
        tw2 = fitz.get_text_length(line2, fontname="helv", fontsize=line2_fs)

    # Baseline Y căn giữa trong cover_height
    total_text_h = line1_fs + 4 + line2_fs
    y_start = (cover_height - total_text_h) / 2
    y1 = y_start + line1_fs
    y2 = y1 + 4 + line2_fs

    for i, page in enumerate(doc):
        pw = page.rect.width
        cover_rect = fitz.Rect(0, 0, pw, cover_height)

        # ── BƯỚC 1: Redact — xoá hẳn PTT + chữ ký khỏi PDF ──────────────
        page.add_redact_annot(cover_rect)
        page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_PIXELS)

        # ── BƯỚC 2: Vẽ nền thương hiệu ───────────────────────────────────
        page.draw_rect(cover_rect, color=None, fill=bg_color)

        # ── BƯỚC 3: Dòng 1 — tên trường (bold) ───────────────────────────
        x1 = (pw - tw1) / 2
        if bold_path:
            page.insert_text((x1, y1), line1,
                             fontfile=bold_path, fontname="B",
                             fontsize=line1_fs, color=text_color)
        else:
            page.insert_text((x1, y1), line1,
                             fontname="hebo", fontsize=line1_fs, color=text_color)

        # ── BƯỚC 4: Dòng 2 — slogan + SĐT ───────────────────────────────
        x2 = (pw - tw2) / 2
        if regular_path:
            page.insert_text((x2, y2), line2,
                             fontfile=regular_path, fontname="R",
                             fontsize=line2_fs, color=text_color)
        else:
            page.insert_text((x2, y2), line2,
                             fontname="helv", fontsize=line2_fs, color=text_color)

        # Progress
        if (i + 1) % 50 == 0 or (i + 1) == total:
            pct = (i + 1) / total * 100
            bar = "█" * int(pct / 5) + "░" * (20 - int(pct / 5))
            print(f"\r  [{bar}] {i+1}/{total} ({pct:.0f}%)", end="", flush=True)

    print()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path), garbage=4, deflate=True)
    doc.close()
    mb = output_path.stat().st_size / 1024 / 1024
    print(f"[DONE] {output_path}  ({mb:.1f} MB)")


# ═══════════════════════════════════════════════════════
#  CẤU HÌNH — chỉnh tại đây rồi Run
# ═══════════════════════════════════════════════════════
if __name__ == "__main__":

    INPUT_FILE  = r"D:\Cussor\TailieuTT\Toan_Tổng hợp đề thi chính thức vào lớp 6 trường THCS Cầu Giấy_2012-2023.pdf"   # << file gốc
    OUTPUT_FILE = r"D:\Cussor\TailieuTT\Toan_Tổng hợp đề thi chính thức vào lớp 6 trường THCS Cầu Giấy_2012-2023 v2.pdf"  # << file kết quả

    add_header_to_pdf(
        input_path   = INPUT_FILE,
        output_path  = OUTPUT_FILE,
        line1        = "ANH NGỮ QUỐC TẾ - PHÚC YÊN EDU",
        line2        = "ENGLISH TODAY - SUCCESS TOMORROW     |     0868.308.666  –  084.656.9896",
        cover_height = 48,   # pt — tính từ tọa độ thực tế: PTT y69, chữ ký y65
    )