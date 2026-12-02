# Phân tích và thiết kế: kiểm tra voucher Lazada

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem lô voucher (`view_menu`) | Chọn cách xem `1`/`2`; nếu chọn `2` thì nhập `k` (chuỗi) | Chọn `1`: từng dòng `<số thứ tự>. <mã> \| <giá trị>k` rồi `Tổng: <n> voucher, giá trị <tổng>k`. Chọn `2`: `k` voucher cuối lô, **mới nhất trước**, đánh số từ 1 | Lô rỗng: `Lô voucher đang trống.`; `k` không phải số nguyên dương: `Lỗi: Số voucher phải là số nguyên dương`; menu phụ sai: `Lựa chọn không hợp lệ.` |
| 2. Phát thêm voucher | Mã voucher (chuỗi), giá trị (chuỗi) | `Đã phát LZ1X5W6D trị giá 10k. Lô có 8 voucher.` | Mã sai: `Lỗi: Mã voucher phải có 8 ký tự chữ hoặc số, bắt đầu bằng LZ`; giá trị sai: `Lỗi: Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)` |
| 3. Kiểm tra mã trùng (`duplicate_menu`) | Chọn giải pháp `1`/`2` | `Mã trùng: LZ3M9P0B (2 lần), LZ8K2Q1A (3 lần)` — mỗi mã một lần, xếp tăng dần theo mã | Không có mã trùng (kể cả lô rỗng, một voucher): `Không có mã trùng.`; menu phụ sai: `Lựa chọn không hợp lệ.` |
| 4. Đo so sánh (`benchmark_menu`) | Không nhập; dùng `SIZES = (1000, 2000, 4000)` | Bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)`, từ dòng thứ hai kèm hệ số `(x…)` so với dòng trước | Không có bẫy dữ liệu |
| 5. Thoát | `5` | `Đã khóa lô voucher. Tạm biệt!` rồi kết thúc | — |
| Menu chính | Số `1`–`5` (chuỗi) | Mở chức năng tương ứng | Lựa chọn khác: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và hỏi lại, **không thoát** |

Các bẫy riêng của hàm nghiệp vụ:

| Bẫy | Kết quả đúng |
|---|---|
| Một mã phát nhiều lần | Mỗi mã chỉ xuất hiện **một lần** trong kết quả, kèm đúng số lần |
| Mã hợp lệ | Đúng 8 ký tự chữ/số, bắt đầu bằng `LZ`; nhập thường `lz1x5w6d` được chuẩn hoá thành `LZ1X5W6D` |
| Giá trị hợp lệ | Chỉ nhận `10`, `20`, `50`, `100`; `30`, `0`, `-10`, `50.0`, `x` đều bị từ chối |
| Dữ liệu sai | Lô **không được thay đổi** (không phát voucher lỗi) |
| Kiểm tra trùng | Không làm đổi thứ tự lô, không dùng `dict`, `set`, `collections` |

## 2. Luồng chương trình

```
main():
    vouchers = make_vouchers()                 # 7 voucher mẫu
    lặp mãi:
        show_menu()
        menu = input("Chọn chức năng (1-5): ")
        "1" → view_menu(vouchers)
        "2" → hỏi mã, hỏi giá trị
              gọi issue(vouchers, mã, giá trị)
                 lỗi ValueError → in "Lỗi: <câu lỗi>", lô giữ nguyên
                 thành công     → in "Đã phát <mã> trị giá <giá trị>k. Lô có <n> voucher."
        "3" → duplicate_menu(vouchers)
        "4" → benchmark_menu()
        "5" → in "Đã khóa lô voucher. Tạm biệt!"; thoát
        khác → in "Lựa chọn không hợp lệ, ..."; tiếp tục lặp

view_menu(vouchers):
    in "1. Toàn bộ  2. k voucher gần nhất"
    nhập lựa chọn
    nếu "1": lô rỗng → "Lô voucher đang trống."
             ngược lại in từng voucher + dòng tổng
    nếu "2": nhập k; k không nguyên dương → lỗi
             lô rỗng → "Lô voucher đang trống."
             ngược lại in k voucher từ cuối lô ra đầu (mới nhất trước)
    khác: "Lựa chọn không hợp lệ."

duplicate_menu(vouchers):
    in "1. Giải pháp 1  2. Giải pháp 2"; nhập lựa chọn
    "1" → find_duplicates_v1(vouchers)
    "2" → find_duplicates_v2(vouchers)
    khác → "Lựa chọn không hợp lệ."
    kết quả rỗng → "Không có mã trùng."
    ngược lại → "Mã trùng: <mã> (<k> lần), ..."

benchmark_menu():
    rows = benchmark((1000, 2000, 4000))
    in tiêu đề; mỗi dòng n, ms giải pháp 1, ms giải pháp 2
    từ dòng 2 thêm (x…) = thời gian dòng này / dòng ngay trước
```

Lô `vouchers` được truyền **tham chiếu** vào `issue`, nên voucher mới `append` vào cuối lô hiện ra ngay ở các chức năng sau.

## 3. Hai giải pháp tìm mã trùng

Dữ liệu mẫu (theo thứ tự phát):

```
LZ8K2Q1A, LZ3M9P0B, LZ8K2Q1A, LZ7T4R2C,
LZ3M9P0B, LZ1X5W6D, LZ8K2Q1A
```

### Giải pháp 1 — Với mỗi mã, quét cả lô để đếm

**Ý tưởng:** duyệt lô; nếu gặp mã chưa xét thì quét lại toàn lô đếm số lần xuất hiện; mã nào đếm được từ 2 lần trở lên thì ghi vào kết quả; cuối cùng sắp xếp kết quả theo mã.

**Minh họa trên lô mẫu:**

| Mã xét | Đếm trong lô | Ghi kết quả |
|---|---|---|
| `LZ8K2Q1A` | 3 | có |
| `LZ3M9P0B` | 2 | có |
| `LZ7T4R2C` | 1 | bỏ |
| `LZ1X5W6D` | 1 | bỏ |

Sau khi sắp xếp: `LZ3M9P0B (2 lần), LZ8K2Q1A (3 lần)`.

**Mã giả:**

```
result = []; seen = []
for mỗi voucher trong lô:
    code = mã voucher
    nếu code đã có trong seen: bỏ qua
    thêm code vào seen
    count = 0
    for mỗi voucher khác trong lô:
        nếu mã bằng code: count += 1
    nếu count >= 2: thêm (code, count) vào result
sắp xếp result theo mã
trả result
```

**Độ phức tạp:** `O(n² + m log m)` thời gian (chủ yếu là `n²`), `O(n)` bộ nhớ phụ (`seen`, `result`), với `n` là số voucher, `m` là số mã trùng.

### Giải pháp 2 — Sao chép mã, sắp xếp rồi đếm đoạn liên tiếp

**Ý tưởng:** tách các mã ra một list mới rồi sắp xếp; các mã giống nhau sẽ nằm cạnh nhau, chỉ cần duyệt và đếm độ dài từng đoạn giống nhau. Không sửa lô gốc.

**Minh họa trên lô mẫu:** sau khi sắp xếp mã:

```
LZ1X5W6D | LZ3M9P0B LZ3M9P0B | LZ7T4R2C | LZ8K2Q1A LZ8K2Q1A LZ8K2Q1A
   1 lần        2 lần            1 lần            3 lần
```

Giữ các đoạn dài từ 2: `LZ3M9P0B (2 lần), LZ8K2Q1A (3 lần)` — đã đúng thứ tự tăng dần theo mã.

**Mã giả:**

```
codes = []
for mỗi voucher trong lô: thêm mã vào codes
sắp xếp codes
result = []; i = 0
while i < len(codes):
    j = i + 1
    while j < len(codes) và codes[j] == codes[i]: j += 1
    count = j - i
    nếu count >= 2: thêm (codes[i], count) vào result
    i = j
trả result
```

**Độ phức tạp:** `O(n log n)` thời gian (sắp xếp), `O(n)` bộ nhớ phụ (list `codes`).

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | `O(n²)`; 1000/2000/4000 mã: **17.3 / 74.1 / 265.4 ms**, tăng gần `x4` khi `n` gấp đôi | `O(n log n)`; 1000/2000/4000 mã: **0.1 / 0.2 / 0.3 ms**, tăng khoảng `x2` |
| Bộ nhớ phụ | `O(n)` cho `seen` và `result` | `O(n)` cho bản sao `codes` và `result` |
| Độ dễ đọc | Dễ: hai vòng lặp lồng nhau, bám sát cách đếm thủ công | Trung bình: cần hiểu sắp xếp và đếm đoạn liên tiếp |
| Dễ bảo trì | Ít code, nhưng sửa/ tối ưu khó vì cấu trúc `O(n²)` | Ít vòng lặp lồng nhau, dễ nâng cấp, hợp dữ liệu lớn |
| Phù hợp lô 200.000 mã | Không: ước tính `265.4 ms × 50² ≈ 11 phút`, không kịp giờ mở bán | Có: đo thực tế khoảng **48 ms** cho 200.000 voucher |

Môi trường đo: Windows, Python 3.15.2, `timeit` một lần chạy mỗi hàm cho mỗi `n`.

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 1.000 | 17.3 | 0.1 |
| 2.000 | 74.1 (x4.3) | 0.2 (x1.8) |
| 4.000 | 265.4 (x3.6) | 0.3 (x1.9) |

Hệ số `(x…)` của giải pháp 1 xấp xỉ 4 khi `n` gấp đôi, đúng với `O(n²)`; của giải pháp 2 xấp xỉ 2, phù hợp với `O(n log n)`. Với 200.000 mã, `n²` quá lớn nên giải pháp 1 không khả thi.

**Lựa chọn: giải pháp 2.** Lý do: cùng kết quả nhưng nhanh hơn hàng nghìn lần ở lô lớn, vẫn chỉ dùng list và phép sắp xếp (không vi phạm ràng buộc `dict`/`set`/`collections`), không làm đổi lô, và xử lý 200.000 voucher trong khoảng 48 ms — thừa sức trước giờ mở bán.
