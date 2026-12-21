"""Kiểm tra tài khoản nhận tiền với danh sách cảnh báo lừa đảo của VietinBank."""
import timeit

MIN_AMOUNT = 10000


def make_blacklist():
    """Có sẵn. Danh sách tài khoản cảnh báo mẫu (có số viết kèm dấu cách, dấu gạch)."""
    return ["1903 5566 7788", "0071000123456", "108-869-123-456", "19035566778899", "123456789", "9704 1234 5678"]


def money(amount):
    """Có sẵn. Số tiền có dấu chấm ngăn cách hàng nghìn."""
    return f"{amount:,}".replace(",", ".")


def is_digits(text):
    """True khi text khác rỗng và chỉ gồm các chữ số 0-9."""
    # isdigit() một mình còn nhận cả ký tự như "²", nên cần thêm isascii()
    return text.isascii() and text.isdigit()


def normalize_account(text):
    """Bỏ dấu cách, dấu gạch; hợp lệ khi gồm 9 đến 14 chữ số."""
    # Giữ kiểu chuỗi vì số tài khoản có thể bắt đầu bằng 0
    account = text.strip().replace(" ", "").replace("-", "")
    if not (is_digits(account) and 9 <= len(account) <= 14):
        raise ValueError("Số tài khoản phải gồm 9 đến 14 chữ số")
    return account


def parse_amount(text):
    """Đổi số tiền nhập vào thành số nguyên từ 10000 trở lên."""
    message = f"Số tiền phải là số nguyên từ {MIN_AMOUNT} trở lên"
    digits = text.strip()
    # Dấu âm, dấu chấm thập phân, chữ cái, chuỗi rỗng đều không qua được is_digits
    if not is_digits(digits):
        raise ValueError(message)
    try:
        amount = int(digits)
    except ValueError:
        # Python từ chối đổi chuỗi dài hơn 4300 chữ số: vẫn báo bằng thông báo của đề
        raise ValueError(message) from None
    if amount < MIN_AMOUNT:
        raise ValueError(message)
    return amount


def build_index(accounts):
    """Set các số tài khoản đã chuẩn hóa (tạo một lần, tra nhiều lần)."""
    return {normalize_account(account) for account in accounts}


def check_transfer(index, account_text, amount_text):
    """Dòng kết quả kiểm tra một giao dịch."""
    account = normalize_account(account_text)
    amount = parse_amount(amount_text)
    if account in index:
        return f"CHẶN: tài khoản {account} nằm trong danh sách cảnh báo"
    return f"Cho phép chuyển {money(amount)}đ tới {account}"


def add_to_blacklist(index, account_text):
    """Thêm tài khoản cảnh báo; trả số đã chuẩn hóa."""
    # Chuẩn hóa trước khi tra nên số viết khác kiểu vẫn bị nhận ra là trùng
    account = normalize_account(account_text)
    if account in index:
        raise ValueError("Tài khoản đã có trong danh sách cảnh báo")
    index.add(account)
    return account


def screen_batch(index, batch_text):
    """Kiểm tra một lô số tài khoản cách nhau dấu phẩy; trả (số bị chặn, tổng số, list số bị chặn theo thứ tự)."""
    # Có một số sai định dạng thì báo lỗi cả lô, không bỏ qua âm thầm
    accounts = [normalize_account(part) for part in batch_text.split(",")]
    # Duyệt lô (không duyệt set) để giữ thứ tự nhập; mỗi lần tra O(1) trung bình
    blocked = [account for account in accounts if account in index]
    return len(blocked), len(accounts), blocked


def count_hits(container, lookups):
    """Tra lần lượt từng số trong lookups bằng `in`; trả số lần tìm thấy."""
    hits = 0
    for account in lookups:
        if account in container:
            hits += 1
    return hits


def bench(sizes, queries=2000):
    """Mỗi n: (n, ms tra queries lần bằng `in` trên list, ms tra bằng `in` trên set). Dữ liệu dựng ngoài phần tính giờ."""
    # Các số cần tra không có trong danh sách (đầu số khác), như đa số giao dịch thật:
    # list phải duyệt hết n phần tử, đây cũng là trường hợp xấu nhất của list
    lookups = [str(200000000 + i) for i in range(queries)]
    rows = []
    for n in sizes:
        account_list = [str(100000000 + i) for i in range(n)]
        account_set = set(account_list)
        # Chỉ count_hits nằm trong phần tính giờ; đo 3 lần lấy lần nhanh nhất để giảm nhiễu
        list_seconds = min(timeit.repeat(lambda: count_hits(account_list, lookups), number=1, repeat=3))
        set_seconds = min(timeit.repeat(lambda: count_hits(account_set, lookups), number=1, repeat=3))
        rows.append((n, list_seconds * 1000, set_seconds * 1000))
    return rows
