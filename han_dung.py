"""Quản lý lô thuốc theo hạn dùng ở nhà thuốc Pharmacity: hết hạn trước, xuất trước."""


def make_lots():
    """Có sẵn. Dữ liệu mẫu: list các lô [mã lô, tên thuốc, hạn dùng YYYY-MM-DD] theo thứ tự nhập kho."""
    return [["L01", "Paracetamol 500mg", "2027-03-15"], ["L02", "Vitamin C", "2026-11-30"],
            ["L03", "Oresol", "2027-01-10"], ["L04", "Siro ho", "2026-08-05"]]


def check_date(text):
    """Ngày dạng YYYY-MM-DD, năm 2020-2040, tháng 01-12, ngày 01-31; trả chuỗi đã bỏ khoảng trắng; sai thì ValueError."""
    cleaned = text.strip()
    if len(cleaned) != 10 or cleaned[4] != "-" or cleaned[7] != "-":
        raise ValueError("Ngày phải có dạng YYYY-MM-DD hợp lệ")
    year_str, month_str, day_str = cleaned[:4], cleaned[5:7], cleaned[8:10]
    if not all(part.isascii() and part.isdigit() for part in (year_str, month_str, day_str)):
        raise ValueError("Ngày phải có dạng YYYY-MM-DD hợp lệ")

    year, month, day = int(year_str), int(month_str), int(day_str)
    if not (2020 <= year <= 2040 and 1 <= month <= 12 and 1 <= day <= 31):
        raise ValueError("Ngày phải có dạng YYYY-MM-DD hợp lệ")
    return cleaned


def _lot_key(lot):
    """Khóa xếp thứ tự: hạn dùng tăng dần, cùng hạn thì theo mã lô tăng dần."""
    return lot[2], lot[0]


def add_lot(lots, code, drug, date_text):
    """Nhập lô mới vào cuối; mã lô viết hoa, không trùng; trả mã lô."""
    norm_code = code.strip().upper()
    if not norm_code:
        raise ValueError("Mã lô không được để trống")
    norm_drug = drug.strip()
    if not norm_drug:
        raise ValueError("Tên thuốc không được để trống")
    for existing in lots:
        if existing[0] == norm_code:
            raise ValueError(f"Mã lô đã có: {norm_code}")
    valid_date = check_date(date_text)
    lots.append([norm_code, norm_drug, valid_date])
    return norm_code


def sort_by_expiry(lots):
    """List MỚI các lô xếp hạn dùng tăng dần, cùng hạn thì theo mã lô; Insertion sort, không sửa lots."""
    copied = [lot[:] for lot in lots]
    for i in range(1, len(copied)):
        key_lot = copied[i]
        key_pair = _lot_key(key_lot)
        j = i - 1
        while j >= 0 and _lot_key(copied[j]) > key_pair:
            copied[j + 1] = copied[j]
            j -= 1
        copied[j + 1] = key_lot
    return copied


def next_to_sell(lots):
    """Lấy ra lô có hạn dùng sớm nhất (cùng hạn: mã nhỏ hơn) để bán trước; trả lô đó."""
    if not lots:
        raise ValueError("Kho trống")
    best_index = 0
    best_pair = _lot_key(lots[0])
    for index in range(1, len(lots)):
        current_pair = _lot_key(lots[index])
        if current_pair < best_pair:
            best_pair = current_pair
            best_index = index
    return lots.pop(best_index)


def expired(lots, today_text):
    """Các lô có hạn dùng TRƯỚC ngày today, xếp theo hạn dùng."""
    today = check_date(today_text)
    expired_lots = [lot[:] for lot in lots if lot[2] < today]
    return sort_by_expiry(expired_lots)
