"""
tach_thanh_anh.py
─────────────────────────────────────────────────────────
Tách từng trang PDF thành file ảnh (PNG / JPG)
Dùng thư viện PyMuPDF (fitz)

pip install pymupdf
"""

import sys
from pathlib import Path

try:
    import fitz  # PyMuPDF
except ImportError:
    print("[ERROR] Chưa cài PyMuPDF — chạy: pip install pymupdf")
    sys.exit(1)


def pdf_to_images(
    input_path: str,
    output_dir: str = None,
    fmt: str = "png",        # "png" hoặc "jpg"
    dpi: int = 150,          # 150 dpi = chất lượng ổn, 300 = chất lượng cao (file lớn hơn)
    prefix: str = "trang",   # tiền tố tên file ảnh
):
    """
    Tách từng trang PDF → ảnh riêng biệt.

    Tham số:
        input_path  : đường dẫn file PDF đầu vào
        output_dir  : thư mục lưu ảnh (mặc định: cùng thư mục PDF, tên thư mục = tên file)
        fmt         : định dạng ảnh "png" hoặc "jpg"
        dpi         : độ phân giải ảnh (150~300 là hợp lý)
        prefix      : tiền tố tên file, ví dụ "trang" → trang_001.png
    """
    input_path = Path(input_path)
    if not input_path.exists():
        raise FileNotFoundError(f"Không tìm thấy file: {input_path}")

    # Thư mục output mặc định: cùng chỗ với PDF, tên = tên file PDF
    if output_dir is None:
        output_dir = input_path.parent / input_path.stem
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    fmt = fmt.lower().strip(".")
    if fmt not in ("png", "jpg", "jpeg"):
        raise ValueError("fmt chỉ hỗ trợ 'png' hoặc 'jpg'")
    ext = "jpg" if fmt in ("jpg", "jpeg") else "png"

    # Tính zoom theo DPI (PDF mặc định 72 dpi)
    zoom = dpi / 72
    matrix = fitz.Matrix(zoom, zoom)

    doc = fitz.open(str(input_path))
    total = len(doc)
    print(f"[INFO] File    : {input_path.name}")
    print(f"[INFO] Trang   : {total}")
    print(f"[INFO] DPI     : {dpi}  |  Định dạng: {ext.upper()}")
    print(f"[INFO] Lưu vào : {output_dir}")
    print()

    for i, page in enumerate(doc):
        pix = page.get_pixmap(matrix=matrix, alpha=False)

        # Đặt tên: trang_001.png, trang_002.png, ...
        out_name = f"{prefix}_{i + 1:03d}.{ext}"
        out_path = output_dir / out_name

        if ext == "png":
            pix.save(str(out_path))
        else:
            # JPG cần chỉ định chất lượng nén
            pix.save(str(out_path), jpg_quality=90)

        # Hiện thanh tiến độ
        pct = (i + 1) / total * 100
        bar = "█" * int(pct / 5) + "░" * (20 - int(pct / 5))
        print(f"\r  [{bar}] {i+1}/{total} ({pct:.0f}%)  →  {out_name}", end="", flush=True)

    doc.close()
    print()
    print(f"\n[DONE] Đã xuất {total} ảnh vào: {output_dir}")


# ═══════════════════════════════════════════════════════
#  CẤU HÌNH — chỉnh tại đây rồi Run
# ═══════════════════════════════════════════════════════
if __name__ == "__main__":

    INPUT_FILE = r"D:\Cussor\TailieuTT\Danh_sach_tuyen_sinh.pdf"

    pdf_to_images(
        input_path = INPUT_FILE,
        output_dir = None,      # None = tự tạo thư mục cùng tên file PDF
        fmt        = "png",     # "png" hoặc "jpg"
        dpi        = 150,       # tăng lên 200 hoặc 300 nếu cần ảnh nét hơn
        prefix     = "trang",   # tên file: trang_001.png, trang_002.png, ...
    )
