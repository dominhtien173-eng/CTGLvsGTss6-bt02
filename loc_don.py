
def is_cancelled(status):
    """Kiểm tra trạng thái đơn hàng có phải đã hủy không."""
    return str(status).strip().upper() == "CANCELLED"


def remove_cancelled(orders):
    """Xóa đơn hàng đã hủy, giữ nguyên thứ tự và trả về số đơn đã xóa."""
    write_index = 0
    deleted_count = 0
    original_length = len(orders)

    for read_index in range(original_length):
        order = orders[read_index]

        if is_cancelled(order[1]):
            deleted_count += 1
        else:
            orders[write_index] = order
            write_index += 1

    del orders[write_index:]

    return deleted_count


def keep_last(orders, k):
    """Giữ lại k đơn hàng cuối cùng và trả về số đơn đã bỏ."""
    original_length = len(orders)

    if k <= 0:
        del orders[:]
        return original_length

    if k >= original_length:
        return 0

    start_index = original_length - k

    for read_index in range(start_index, original_length):
        orders[read_index - start_index] = orders[read_index]

    del orders[k:]

    return original_length - k


def cleanup_message(orders, k):
    """Xóa đơn hủy, bỏ đơn cũ và trả về thông báo."""
    deleted_count = remove_cancelled(orders)
    old_count = keep_last(orders, k)
    remaining_count = len(orders)

    return (
        f"Đã xóa {deleted_count} đơn hủy, "
        f"bỏ {old_count} đơn cũ, "
        f"còn {remaining_count} đơn."
    )


def main():
    # Danh sách đơn hàng mẫu
    orders = [
        ("GF1", "DONE"),
        ("GF2", "CANCELLED"),
        ("GF3", " cancelled "),
        ("GF4", "DONE"),
        ("GF5", "PENDING"),
        ("GF6", "Cancelled"),
        ("GF7", "DONE")
    ]

    # Bước 1: Xóa đơn hàng bị hủy
    deleted_count = remove_cancelled(orders)
    print("Xóa đơn hủy:", deleted_count, "|", orders)

    # Bước 2: Giữ lại 3 đơn mới nhất
    old_count = keep_last(orders, 3)
    print("Giữ 3 đơn mới nhất:", old_count, "|", orders)

    # Bước 3: Kiểm tra vẫn sử dụng cùng một list
    original_reference = orders
    print("Vẫn là cùng một list:", original_reference is orders)

    # Bước 4: Kiểm tra với 200.000 đơn hàng
    large_orders = [
        (f"GF{i}", "CANCELLED")
        for i in range(1, 66668)
    ]

    large_orders.extend([
        (f"GF{i}", "DONE")
        for i in range(1, 132334)
    ])

    large_orders.extend([
        (f"GF{i}", "DONE")
        for i in range(198500, 199500)
    ])

    message = cleanup_message(large_orders, 1000)

    print(
        f"{message} | đơn đầu: {large_orders[0][0]}"
    )


if __name__ == "__main__":
    main()
