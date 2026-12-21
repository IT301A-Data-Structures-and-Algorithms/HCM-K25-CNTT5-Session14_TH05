"""Chương trình menu dòng lệnh kiểm tra tài khoản cảnh báo VietinBank. Chạy: python main.py"""
from danh_sach_den import make_blacklist, build_index, check_transfer, add_to_blacklist, screen_batch, bench

SIZES = (10000, 20000, 40000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VIETINBANK - CẢNH BÁO TÀI KHOẢN =====")
    print("1. Kiểm tra giao dịch")
    print("2. Thêm tài khoản cảnh báo")
    print("3. Kiểm tra một lô tài khoản")
    print("4. Đo tra cứu list và set")
    print("5. Thoát")


def check_transaction(index):
    # Chức năng 1: hỏi đủ hai ô rồi mới kiểm tra, đúng như màn hình mẫu
    account_text = input("Tài khoản nhận: ")
    amount_text = input("Số tiền: ")
    print(check_transfer(index, account_text, amount_text))


def add_account(index):
    # Chức năng 2: số sai hoặc đã có thì add_to_blacklist báo ValueError, main in "Lỗi: ..."
    account = add_to_blacklist(index, input("Tài khoản cảnh báo: "))
    print(f"Đã thêm {account}. Danh sách có {len(index)} tài khoản.")


def check_batch(index):
    # Chức năng 3: không có số nào bị chặn thì in "không có"
    blocked_count, total, blocked = screen_batch(index, input("Các tài khoản (cách nhau dấu phẩy): "))
    print(f"Chặn {blocked_count}/{total}: {', '.join(blocked) or 'không có'}")


def show_bench(index):
    # Chức năng 4: đo trên dữ liệu tự dựng, không dùng danh sách cảnh báo đang có
    print("n | list (ms) | set (ms)")
    for n, list_ms, set_ms in bench(SIZES):
        print(f"{n} | {list_ms:.1f} | {set_ms:.2f}")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    # Tạo set một lần khi mở chương trình, sau đó mọi thao tác chỉ tra trên set này
    index = build_index(make_blacklist())
    # Bảng chọn chức năng 1-4; chức năng 5 (thoát) xử lý riêng
    actions = {
        "1": check_transaction,
        "2": add_account,
        "3": check_batch,
        "4": show_bench,
    }
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "5":
                print("Đã đóng công cụ kiểm tra. Tạm biệt!")
                break
            if choice in actions:
                actions[choice](index)
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except EOFError:
            # Hết dữ liệu nhập (ví dụ chạy tự động) thì thoát, không báo lỗi
            print()
            print("Đã đóng công cụ kiểm tra. Tạm biệt!")
            break
        except Exception as error:
            # ValueError từ hàm nghiệp vụ, hoặc lỗi bất ngờ: báo rồi quay lại menu, không dừng
            print(f"Lỗi: {error}")


if __name__ == "__main__":
    main()
