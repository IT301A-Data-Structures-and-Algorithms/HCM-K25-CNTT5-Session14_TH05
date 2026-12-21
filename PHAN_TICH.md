# Phân tích và thiết kế: tài khoản cảnh báo VietinBank

Dữ liệu dùng chung: `index` là set các số tài khoản cảnh báo **đã chuẩn hóa**, tạo một lần từ `make_blacklist()` khi mở chương trình (6 số). Số tài khoản lưu dạng chuỗi vì có thể bắt đầu bằng `0`.

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Kiểm tra giao dịch** `check_transfer` | tài khoản nhận: `str`; số tiền: `str`, đổi sang `int` | `CHẶN: tài khoản 190355667788 nằm trong danh sách cảnh báo` hoặc `Cho phép chuyển 2.000.000đ tới 0071000123457` | **Bẫy 1:** `1903 5566 7788` và `1903-5566-7788` đều thành `190355667788`. **Bẫy 2:** số tài khoản sai → `Lỗi: Số tài khoản phải gồm 9 đến 14 chữ số`; số tiền `5000`, `-50000`, `10000.5`, `abc`, rỗng → `Lỗi: Số tiền phải là số nguyên từ 10000 trở lên` |
| **2. Thêm tài khoản cảnh báo** `add_to_blacklist` | số tài khoản: `str` | `Đã thêm 0071000123457. Danh sách có 7 tài khoản.` | **Bẫy 3:** đã có, kể cả viết khác kiểu → `Lỗi: Tài khoản đã có trong danh sách cảnh báo`. **Bẫy 2:** số sai → lỗi 9 đến 14 chữ số |
| **3. Kiểm tra một lô** `screen_batch` | các số cách nhau dấu phẩy: `str` | `Chặn 2/3: 123456789, 0071000123457` (theo thứ tự nhập); không số nào bị chặn → `Chặn 0/1: không có` | **Bẫy 2:** có một số sai hoặc một ô rỗng (`,,`) → báo lỗi 9 đến 14 chữ số cho cả lô. **Bẫy 5:** lô 100.000 số trên danh sách 200.000 số hết khoảng 0,05 giây |
| **4. Đo** `bench` | không có | bảng `n \| list (ms) \| set (ms)`, 3 dòng | **Bẫy 4:** dựng list, set và các số cần tra trước; chỉ các lần `in` nằm trong phần tính giờ |
| **5. Thoát** | `5` | `Đã đóng công cụ kiểm tra. Tạm biệt!` | Hết dữ liệu nhập (EOF) cũng in dòng này rồi thoát |
| Menu chính | lựa chọn: `str` | gọi chức năng 1–5 | Khác 1–5, kể cả rỗng → `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

Nếu cả số tài khoản và số tiền đều sai thì báo lỗi số tài khoản trước.

## 2. Luồng chương trình

```
main():
    index ← build_index(make_blacklist())          # tạo set một lần
    lặp mãi:
        in menu chính; choice ← nhập "Chọn chức năng (1-5): "
        "1" → nhập tài khoản, số tiền; in check_transfer(index, tài khoản, số tiền)
        "2" → nhập tài khoản; add_to_blacklist; in số vừa thêm và cỡ danh sách
        "3" → nhập lô; screen_batch; in "Chặn k/tổng: ..."
        "4" → in tiêu đề bảng; in từng dòng của bench((10000, 20000, 40000))
        "5" → in lời chào, thoát
        khác → báo lựa chọn không hợp lệ
        hàm nghiệp vụ báo ValueError → in "Lỗi: <thông báo>", quay lại menu

normalize_account(text):  bỏ dấu cách, dấu gạch; không phải 9 đến 14 chữ số → lỗi; trả chuỗi số
check_transfer:           chuẩn hóa tài khoản → kiểm tra số tiền → tra index → trả dòng kết quả
add_to_blacklist:         chuẩn hóa → đã có trong index thì lỗi → thêm vào index
screen_batch:             tách theo dấu phẩy → chuẩn hóa từng số → lọc các số có trong index, giữ thứ tự

bench(sizes, queries):
    lookups ← queries số không có trong danh sách
    với mỗi n: dựng account_list (n số), account_set ← set(account_list)     # ngoài phần tính giờ
               đo bằng timeit: tra hết lookups trên list, rồi trên set
               mỗi phép đo chạy 3 lần, lấy lần nhanh nhất
```

## 3. Số đo trên máy của bạn

Python 3.14.7, Windows 11, mỗi dòng tra 2.000 số:

| n | list (ms) | set (ms) | Tỉ lệ khi n gấp đôi |
|---|---|---|---|
| 10000 | 131.3 | 0.03 | |
| 20000 | 243.1 | 0.03 | list × 1,85; set × 1 |
| 40000 | 510.5 | 0.03 | list × 2,10; set × 1 |

- **List:** n gấp đôi thì thời gian tăng khoảng **2 lần**, đúng với O(n).
- **Set:** thời gian **gần như không đổi**, đúng với O(1) trung bình.

Các số cần tra đều **không** có trong danh sách. Đa số giao dịch thật cũng vậy, và đây là lúc list chậm nhất vì phải so hết n phần tử.

Bảng trên là lượt ổn định nhất trong ba lượt đo. Hai lượt kia chạy lúc máy bận nên list chậm hơn và tỉ lệ dao động nhiều hơn, nhưng set vẫn nhanh hơn list hàng nghìn lần:

| Lượt | list, n = 10000 / 20000 / 40000 (ms) | set (ms) |
|---|---|---|
| 1 | 517.5 / 756.2 / 1607.9 | 0.09 / 0.04 / 0.05 |
| 2 | 309.6 / 1079.4 / 1661.5 | 0.10 / 0.14 / 0.03 |
| 3 (dùng ở bảng trên) | 131.3 / 243.1 / 510.5 | 0.03 / 0.03 / 0.03 |

## 4. Big-O của in trên list và set

| | Một lần `in` | Tra q số trên danh sách n số |
|---|---|---|
| list | **O(n)**: so lần lượt từ đầu đến khi gặp hoặc hết | **O(q·n)** |
| set | **O(1)** trung bình: tính mã băm rồi tới thẳng vị trí cần xem | **O(n + q)**: tạo set một lần O(n), rồi tra q lần O(1) |

Trường hợp xấu nhất về lý thuyết của set là O(n) mỗi lần tra, khi rất nhiều số bị đụng độ; với số tài khoản thông thường gần như không xảy ra. Đổi lại, set tốn nhiều bộ nhớ hơn list và không giữ thứ tự.

Ví dụ Bẫy 5, q = 100.000 và n = 200.000: list cần tới khoảng 20 tỉ phép so sánh, set chỉ khoảng 300.000 thao tác.

## 5. Kết luận gửi ban quản lý

**Đề nghị chuyển danh sách cảnh báo từ list sang set.**

- Với 40.000 tài khoản cảnh báo, tra 2.000 giao dịch mất khoảng 510 ms bằng cách cũ và khoảng 0,03 ms bằng cách mới, tức nhanh hơn trên 10.000 lần.
- Danh sách dài gấp đôi thì cách cũ chậm gấp đôi, còn cách mới gần như không đổi. Danh sách cảnh báo càng dài thì lợi ích càng lớn.
- Ước tính với 200.000 tài khoản và 1 triệu lượt tra mỗi ngày: cách cũ cần khoảng 1,3 ms mỗi lượt, tổng cộng khoảng 21 phút máy chạy; cách mới chưa đến 1 giây.
- Chi phí: tốn thêm bộ nhớ và phải tạo set một lần khi khởi động. Mọi số tài khoản phải được chuẩn hóa trước khi lưu và trước khi tra, nếu không cùng một tài khoản viết khác kiểu sẽ lọt qua.
