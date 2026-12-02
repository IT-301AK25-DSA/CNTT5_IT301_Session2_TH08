"""Chương trình menu dòng lệnh kiểm tra voucher Lazada. Chạy: python main.py"""
from voucher import make_vouchers, issue, total_value, find_duplicates_v1, find_duplicates_v2, benchmark

SIZES = (1000, 2000, 4000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== LAZADA - KIỂM TRA VOUCHER ĐỢT 11.11 =====")
    print("1. Xem lô voucher")
    print("2. Phát thêm voucher")
    print("3. Kiểm tra mã trùng")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def view_menu(vouchers):
    """Chức năng 1, menu phụ: 1 toàn bộ kèm tổng giá trị; 2 k voucher phát gần nhất (mới nhất trước)."""
    print("1. Toàn bộ  2. k voucher gần nhất")
    choice = input("Chọn cách xem: ")

    if choice == "1":
        if not vouchers:
            print("Lô voucher đang trống.")
            return
        for i in range(len(vouchers)):
            print(f"{i + 1}. {vouchers[i][0]} | {vouchers[i][1]}k")
        print(f"Tổng: {len(vouchers)} voucher, giá trị {total_value(vouchers)}k")
    elif choice == "2":
        k_text = input("Số voucher gần nhất: ")
        try:
            k = int(k_text.strip())
        except (TypeError, ValueError):
            print("Lỗi: Số voucher phải là số nguyên dương")
            return
        if k <= 0:
            print("Lỗi: Số voucher phải là số nguyên dương")
            return
        if not vouchers:
            print("Lô voucher đang trống.")
            return

        if k > len(vouchers):
            k = len(vouchers)
        for i in range(k):
            voucher = vouchers[len(vouchers) - 1 - i]
            print(f"{i + 1}. {voucher[0]} | {voucher[1]}k")
    else:
        print("Lựa chọn không hợp lệ.")


def duplicate_menu(vouchers):
    """Chức năng 3, menu phụ: chọn giải pháp; in "Mã trùng: <mã> (<k> lần), ..." hoặc "Không có mã trùng."."""
    print("1. Giải pháp 1  2. Giải pháp 2")
    choice = input("Chọn giải pháp: ")

    if choice == "1":
        duplicates = find_duplicates_v1(vouchers)
    elif choice == "2":
        duplicates = find_duplicates_v2(vouchers)
    else:
        print("Lựa chọn không hợp lệ.")
        return

    if not duplicates:
        print("Không có mã trùng.")
        return

    parts = []
    for code, count in duplicates:
        parts.append(f"{code} ({count} lần)")
    print("Mã trùng: " + ", ".join(parts))


def benchmark_menu():
    """Chức năng 4: in bảng thời gian hai giải pháp với n = 1.000, 2.000, 4.000."""
    rows = benchmark(SIZES)
    print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")

    previous = None                     # (n, ms giải pháp 1, ms giải pháp 2) của dòng trước
    for n, ms_v1, ms_v2 in rows:
        v1_text = f"{ms_v1:.1f}"
        v2_text = f"{ms_v2:.1f}"
        if previous is not None:        # từ dòng thứ hai mới có hệ số so với dòng trước
            if previous[1] > 0:
                v1_text += f" (x{ms_v1 / previous[1]:.1f})"
            if previous[2] > 0:
                v2_text += f" (x{ms_v2 / previous[2]:.1f})"
        print(f"{n} | {v1_text} | {v2_text}")
        previous = (n, ms_v1, ms_v2)


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    vouchers = make_vouchers()
    while True:
        show_menu()
        menu = input("Chọn chức năng (1-5): ")

        match menu:
            case "1":
                view_menu(vouchers)
            case "2":
                code_text = input("Mã voucher: ")
                value_text = input("Giá trị (nghìn đồng): ")
                try:
                    voucher = issue(vouchers, code_text, value_text)
                except ValueError as error:
                    print(f"Lỗi: {error}")
                else:
                    print(f"Đã phát {voucher[0]} trị giá {voucher[1]}k. Lô có {len(vouchers)} voucher.")
            case "3":
                duplicate_menu(vouchers)
            case "4":
                benchmark_menu()
            case "5":
                print("Đã khóa lô voucher. Tạm biệt!")
                return
            case _:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
