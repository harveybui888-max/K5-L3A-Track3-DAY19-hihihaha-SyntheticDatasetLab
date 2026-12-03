"""LAB 19 · Environment: hóa đơn giả -> JSON.

Hợp đồng chung của nhóm (KHÔNG đổi chữ ký):
    reset(seed)           -> {"task": {"doc_text", "ground_truth", "seed"}, "state": {...}}
    step(state, action)   -> {"state": ..., "output": action}   # task này chỉ có 1 bước
    verify(task, output)  -> {"pass": bool, "reason": str, "fields_correct": "3/5",
                              "field_results": {trường: {"expected", "got", "ok"}}}

Quy tắc chấm (ghi rõ trong README):
  * PASS chỉ khi 5/5 trường đúng sau chuẩn hoá.
  * Chuẩn hoá: strip khoảng trắng; ngày dd/mm/yyyy | dd-mm-yy | dd.mm.yyyy | yyyy-mm-dd -> ISO;
    số bỏ dấu chấm ngăn cách nghìn, bỏ "đ"/"VND"/"%" -> int; chuỗi so không phân biệt hoa/thường.
  * Output bọc ```json fence hoặc kèm chữ quanh JSON: vẫn được tách ra chấm
    (tách substring từ "{" đầu tiên tới "}" cuối cùng).
  * Extra keys trong output: bỏ qua, nhưng ghi vào reason.
  * Parse JSON thất bại -> FAIL với reason "json_error: ...", fields_correct "0/5".
  * Số dạng bool (true/false) hoặc 0.1 thay cho 10% -> FAIL (quyết định có chủ ý).
  * Số có phần lẻ hoặc không hữu hạn -> FAIL; không làm tròn.

KNOB độ khó (chỉnh ở đây, không đụng file khác):
  * Quá dễ: bật _NOISE_OFF hoặc rút gọn _DATE_FORMATS.
  * Quá khó: giảm số trường chấm (FIELDS) hoặc bỏ chuẩn hoá ngày.
"""

import json
import random
import re
from datetime import datetime
from decimal import Decimal, InvalidOperation

# 5 trường model phải trích xuất. Giữ nguyên thứ tự và tên.
FIELDS = ["invoice_no", "date", "buyer", "vat_rate", "total"]

_MISSING = object()

# ---------- dữ liệu mẫu (KNOB: thêm/bớt để đổi độ đa dạng) ----------

_SHOPS = [
    "ĐIỆN MÁY ANH KHÔI",
    "SIÊU THỊ NHÀ XANH",
    "CỬA HÀNG ĐIỆN TỬ MINH PHÁT",
    "TRUNG TÂM ĐIỆN MÁY THỊNH VƯỜNG",
    "CÔNG TY TNHH KỸ THUẬT HÒA BÌNH",
    "SIÊU THỊ ĐIỆN MÁY CHỢ LỚN",
    "CỬA HÀNG NHẬT TÂM",
    "ĐIỆN MÁY XANH HƯNG",
]

_ADDRESSES = [
    "25 Lê Lợi, Q.1, TP. Hồ Chí Minh",
    "128 Nguyễn Trãi, Thanh Xuân, Hà Nội",
    "47 Nguyễn Văn Linh, Hải Châu, Đà Nẵng",
    "309 Bạch Đằng, Ninh Kiều, Cần Thơ",
    "76 Hùng Vương, TP. Nha Trang",
]

_BUYERS = [
    "Nguyễn Thị Lan", "Trần Văn Đức", "Lê Thị Hồng Nhung", "Phạm Quốc Bảo",
    "Võ Minh Tuấn", "Đặng Thị Mai Anh", "Hoàng Trung Kiên", "Bùi Thanh Hà",
    "Nguyễn Đức Thắng", "Trịnh Thu Trang", "Phan Khánh Linh", "Lý Quốc Cường",
]

# (tên hàng, giá dưới, giá trên) — giá sinh theo bội số 1000đ.
_ITEMS = [
    ("Bàn ủi Phillip", 350_000, 700_000),
    ("Quạt trần Senko", 900_000, 1_600_000),
    ("Nồi cơm điện Sharp", 700_000, 1_300_000),
    ("Máy lọc nước Kangaroo", 1_500_000, 3_200_000),
    ("Bình đun siêu tốc Sunhouse", 250_000, 500_000),
    ("Máy xay sinh tố Panasonic", 800_000, 1_500_000),
    ("Bếp gas âm Rinnai", 1_800_000, 3_500_000),
    ("Điều hòa Aqua 1HP", 5_500_000, 8_500_000),
    ("Tivi LED Casper 43 inch", 4_500_000, 7_000_000),
    ("Máy giặt Aqua 7kg", 4_500_000, 7_000_000),
    ("Nồi chiên không dầu Lock&Lock", 1_500_000, 3_000_000),
    ("Ấm siêu tốc Lucky", 150_000, 350_000),
    ("Quạt đứng Mitsubishi", 600_000, 1_100_000),
    ("Máy hút mùi Kangaroo", 1_200_000, 2_200_000),
]

# KNOB: bộ format ngày in trên hóa đơn. Rút bớt nếu model FAIL nhiều vì ngày.
_DATE_FORMATS = ["d/m/Y", "d-m-y", "Y-m-d", "d.m.Y"]

_PAID_BEFORE = [0, 200_000, 300_000, 500_000, 1_000_000]


def _money(x: int) -> str:
    """2409000 -> '2.409.000đ'"""
    return f"{x:,}".replace(",", ".") + "đ"


def _render_doc(shop, addr, tax_id, serial, inv_no, date_str, buyer, lines,
                subtotal, vat_rate, vat, total, paid, remaining) -> str:
    w = 66
    out = [
        shop,
        f"Địa chỉ: {addr}",
        f"Mã số thuế: {tax_id}        Serial: {serial}",
        f"Số hóa đơn: {inv_no}        Ngày: {date_str}",
        f"Khách hàng: {buyer}",
        "-" * w,
        f"{'STT':<4}{'Tên hàng':<32}{'SL':>3}   {'Đơn giá':>13}   {'Thành tiền':>13}",
    ]
    for i, name, qty, price, amount in lines:
        out.append(f"{i:<4}{name:<32}{qty:>3}   {_money(price):>13}   {_money(amount):>13}")
    out += [
        "-" * w,
        f"{'Cộng tiền hàng:':<40}{_money(subtotal):>26}",
        f"{'Thuế GTGT (' + str(vat_rate) + '%):':<40}{_money(vat):>26}",
        f"{'TỔNG CỘNG (Thanh toán):':<40}{_money(total):>26}",
        f"{'Đã trả trước:':<40}{_money(paid):>26}",
        f"{'Còn lại:':<40}{_money(remaining):>26}",
    ]
    return "\n".join(out)


# ---------- hợp đồng: reset / step / verify ----------

def reset(seed: int) -> dict:
    """Sinh một hóa đơn từ seed. Cùng seed -> cùng doc_text, bit-for-bit."""
    rng = random.Random(seed)

    shop = rng.choice(_SHOPS)
    addr = rng.choice(_ADDRESSES)
    buyer = rng.choice(_BUYERS)
    tax_id = f"0{rng.randint(2, 9)}{rng.randint(10**7, 10**8 - 1)}"
    serial = f"{rng.choice('ABCDE')}{rng.choice('ABCDE')}/{rng.randint(24, 26)}{rng.choice('ABCDE')}"
    inv_no = f"HD-{rng.randint(24, 26)}{rng.randint(1, 12):02d}-{rng.randint(1, 9999):04d}"

    year = rng.randint(2025, 2026)
    month = rng.randint(1, 12)
    day = rng.randint(1, 28)
    date_iso = f"{year:04d}-{month:02d}-{day:02d}"
    date_fmt = rng.choice(_DATE_FORMATS)
    if date_fmt == "d/m/Y":
        date_str = f"{day:02d}/{month:02d}/{year}"
    elif date_fmt == "d-m-y":
        date_str = f"{day:02d}-{month:02d}-{year % 100:02d}"
    elif date_fmt == "d.m.Y":
        date_str = f"{day:02d}.{month:02d}.{year}"
    else:  # Y-m-d
        date_str = date_iso

    n_items = rng.randint(1, 5)
    chosen = rng.sample(_ITEMS, k=min(n_items, len(_ITEMS)))
    lines, subtotal = [], 0
    for i, (name, lo, hi) in enumerate(chosen, 1):
        qty = rng.randint(1, 5)
        price = rng.randrange(lo, hi + 1, 1000)
        amount = qty * price
        subtotal += amount
        lines.append((i, name, qty, price, amount))

    vat_rate = rng.choice([8, 10])
    vat = subtotal * vat_rate // 100
    total = subtotal + vat

    # Trường nhiễu: "Còn lại" là bẫy chính — model hay nhầm với TỔNG CỘNG.
    paid = rng.choice(_PAID_BEFORE)
    remaining = total - paid

    doc_text = _render_doc(shop, addr, tax_id, serial, inv_no, date_str, buyer,
                           lines, subtotal, vat_rate, vat, total, paid, remaining)

    task = {
        "doc_text": doc_text,
        "ground_truth": {
            "invoice_no": inv_no,
            "date": date_iso,
            "buyer": buyer,
            "vat_rate": vat_rate,
            "total": total,
        },
        "seed": seed,
    }
    return {"task": task, "state": {"seed": seed}}


def step(state, action):
    """Task trích xuất chỉ có một bước: action = output của model."""
    return {"state": state, "output": action}


# ---------- chuẩn hoá ----------

def _norm_text(v):
    if not isinstance(v, str):
        return None
    return re.sub(r"\s+", " ", v.strip()).lower()


def _norm_date(v):
    if not isinstance(v, str):
        return None
    s = v.strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y",
                "%d/%m/%y", "%d-%m-%y", "%d.%m.%y"):
        try:
            return datetime.strptime(s, fmt).strftime("%Y-%m-%d")
        except ValueError:
            pass
    return None


def _norm_number(v):
    if isinstance(v, bool):
        return None
    if isinstance(v, int):
        return v
    if isinstance(v, float):
        return v if v.is_integer() else None
    if isinstance(v, Decimal):
        return v if v.is_finite() and v == v.to_integral_value() else None
    if isinstance(v, str):
        s = v.strip().lower().replace("đ", "").replace("vnd", "")
        s = s.replace("%", "").replace("vat", "").strip()
        if re.fullmatch(r"\d{1,3}([.,\s]\d{3})+", s):  # 2.409.000 / 2,409,000 / 2 409 000
            s = re.sub(r"[.,\s]", "", s)
        else:
            s = s.replace(",", "")
        try:
            return int(s)
        except ValueError:
            try:
                number = Decimal(s)
            except InvalidOperation:
                return None
            return _norm_number(number)
    return None


def _norm(field, value):
    if field in ("vat_rate", "total"):
        return _norm_number(value)
    if field == "date":
        return _norm_date(value)
    return _norm_text(value)


def _extract_json(output):
    """Chấp nhận dict thẳng, hoặc chuỗi có/bọc JSON. Trả dict hoặc None."""
    if isinstance(output, dict):
        return output
    if not isinstance(output, str):
        return None
    s = output.strip()
    s = re.sub(r"^```[a-zA-Z]*\s*", "", s)   # ```json / ```
    s = re.sub(r"\s*```\s*$", "", s)
    i, j = s.find("{"), s.rfind("}")
    if i == -1 or j <= i:
        return None
    try:
        obj = json.loads(s[i:j + 1])
    except Exception:
        return None
    return obj if isinstance(obj, dict) else None


def verify(task, output) -> dict:
    """Chấm output của model. LUÔN trả reason có nội dung, kể cả PASS."""
    gt = task["ground_truth"]
    parsed = _extract_json(output)
    if parsed is None:
        return {"pass": False, "reason": "json_error: không parse được JSON",
                "fields_correct": "0/5", "field_results": {}}

    field_results, wrong = {}, []
    for f in FIELDS:
        got = parsed.get(f, _MISSING)
        ok = got is not _MISSING and _norm(f, got) == _norm(f, gt[f])
        field_results[f] = {
            "expected": gt[f],
            "got": None if got is _MISSING else got,
            "ok": ok,
        }
        if not ok:
            wrong.append(f)

    extra = sorted(k for k in parsed.keys() if k not in FIELDS)
    if wrong:
        reason = "sai trường: " + ", ".join(wrong)
    else:
        reason = "all 5 fields match"
    if extra:
        reason += "; extra keys (bỏ qua): " + ", ".join(extra)

    return {
        "pass": not wrong,
        "reason": reason,
        "fields_correct": f"{len(FIELDS) - len(wrong)}/{len(FIELDS)}",
        "field_results": field_results,
    }
