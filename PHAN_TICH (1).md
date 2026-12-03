# PHAN_TICH.md

## 1. Phân tích Input/Output

### 1.1. `is_cancelled(status)`

- **Input:** `status`, trạng thái đơn (thông thường là chuỗi).
- **Xử lý:** chuyển thành chuỗi, bỏ khoảng trắng đầu/cuối bằng `strip()`, chuẩn hóa chữ hoa bằng `upper()`, rồi so sánh với `"CANCELLED"`.
- **Output:** `True` nếu trạng thái là đơn hủy; ngược lại `False`.
- Ví dụ: `"CANCELLED"`, `" cancelled "`, `"Cancelled"` đều trả về `True`.

### 1.2. `remove_cancelled(orders)`

- **Input:** `orders`, list các tuple/list đơn hàng, mỗi đơn có dạng `(mã, trạng thái)`.
- **Output:** số đơn hủy đã xóa (số nguyên không âm).
- **Trường hợp thường:** xóa tất cả đơn có trạng thái hủy, giữ nguyên thứ tự các đơn còn lại.
- **Không có đơn hủy:** trả `0`, nội dung list không đổi.
- **Tất cả đơn đều hủy:** trả số lượng ban đầu, list trở thành `[]`.
- **List rỗng:** trả `0`, list vẫn rỗng.
- **Đơn hủy liền nhau:** tất cả đều bị xóa, không bỏ sót.
- **Sửa tại chỗ:** không gán list mới cho `orders`; chỉ ghi đè các vị trí trong list và xóa phần đuôi. Vì vậy tham chiếu bên ngoài vẫn trỏ tới cùng đối tượng.

### 1.3. `keep_last(orders, k)`

- **Input:** `orders` là list đơn hàng; `k` là số nguyên biểu thị số đơn cuối cần giữ.
- **Output:** số đơn đã bỏ.
- **`k >= len(orders)`:** trả `0`, list giữ nguyên.
- **`k == 0` hoặc `k < 0`:** xóa toàn bộ list tại chỗ, trả số phần tử ban đầu.
- **List rỗng:** trả `0` với mọi `k`; list vẫn rỗng.
- **`0 < k < len(orders)`:** giữ đúng `k` phần tử cuối theo thứ tự cũ, trả `len(orders) - k`.
- **Sửa tại chỗ:** thao tác ghi đè và cắt đuôi trên chính list ban đầu.

### 1.4. `cleanup_message(orders, k)`

- **Input:** list đơn hàng `orders` và số đơn cuối cần giữ `k`.
- **Xử lý:** gọi `remove_cancelled` trước, sau đó gọi `keep_last`.
- **Output:** chuỗi thông báo theo mẫu: `Đã xóa X đơn hủy, bỏ Y đơn cũ, còn Z đơn.`
- `X` là số đơn hủy bị xóa; `Y` là số đơn hợp lệ cũ bị bỏ; `Z` là số đơn còn lại sau hai bước.

## 2. Phân tích cách cũ dùng `remove`

Ví dụ:

```python
orders = [
    ("GF1", "DONE"),
    ("GF2", "CANCELLED"),
    ("GF3", "CANCELLED"),
    ("GF4", "DONE"),
]
```

Nếu duyệt trực tiếp và xóa phần tử đang xét:

```python
for order in orders:
    if is_cancelled(order[1]):
        orders.remove(order)
```

Chạy tay:

1. Duyệt tới `GF1`: không xóa.
2. Duyệt tới `GF2`: `remove(GF2)` xóa phần tử ở chỉ số 1. `GF3` dịch từ chỉ số 2 sang chỉ số 1.
3. Vòng lặp chuyển sang chỉ số kế tiếp (chỉ số 2), nên bỏ qua `GF3` đang ở chỉ số 1.
4. Kết quả còn `GF3` dù đây là đơn hủy.

Như vậy, xóa phần tử làm list ngắn đi và phần tử phía sau dịch trái; chỉ số duyệt tăng tiếp khiến phần tử vừa dịch vào vị trí hiện tại bị bỏ qua.

Về chi phí, `remove(value)` phải tìm phần tử từ đầu list. Nếu xóa ở vị trí `i`, sau khi tìm còn phải dịch khoảng `n-i-1` tham chiếu. Một lần xóa có thể tốn `O(n)`; lặp xóa nhiều lần có thể lên tới `O(n²)`. Trên 200.000 đơn, cách này không phù hợp mục tiêu hiệu năng.

## 3. Thiết kế `remove_cancelled`: hai chỉ số đọc/ghi

Dùng hai chỉ số:

- `read_index`: duyệt lần lượt từng phần tử ban đầu.
- `write_index`: vị trí tiếp theo để ghi một đơn không bị hủy.

Với mỗi phần tử:
1. Đọc `orders[read_index]`.
2. Nếu trạng thái hủy: tăng bộ đếm `deleted_count`, không tăng `write_index`.
3. Nếu không hủy: ghi phần tử vào `orders[write_index]` (nếu hai vị trí khác nhau), rồi tăng `write_index`.
4. Sau khi duyệt hết, xóa phần đuôi `orders[write_index:]`.

Chạy tay với ví dụ 7 đơn:

| Đọc | Đơn | Trạng thái | Hành động | `write_index` sau bước |
|---:|---|---|---|---:|
| 0 | GF1 | DONE | Giữ tại vị trí 0 | 1 |
| 1 | GF2 | CANCELLED | Bỏ, tăng bộ đếm xóa | 1 |
| 2 | GF3 | cancelled | Bỏ, tăng bộ đếm xóa | 1 |
| 3 | GF4 | DONE | Ghi vào vị trí 1 | 2 |
| 4 | GF5 | PENDING | Ghi vào vị trí 2 | 3 |
| 5 | GF6 | Cancelled | Bỏ, tăng bộ đếm xóa | 3 |
| 6 | GF7 | DONE | Ghi vào vị trí 3 | 4 |

Trước khi cắt đuôi, bốn phần tử hợp lệ nằm ở đầu list: `GF1, GF4, GF5, GF7`. Cắt từ chỉ số 4 trở đi để loại các ô dư. Kết quả là:

```text
Xóa 3 đơn hủy:
[GF1, GF4, GF5, GF7]
```

Mỗi đơn được đọc đúng một lần; không cần tìm lại từ đầu và không dịch cả đoạn list sau mỗi lần gặp đơn hủy.

## 4. Thiết kế `keep_last`

Gọi `n = len(orders)`.

- Nếu `k <= 0`: xóa toàn bộ bằng `del orders[:]`, trả `n`.
- Nếu `k >= n`: không cần thay đổi, trả `0`.
- Nếu `0 < k < n`: tính `start_index = n - k`, rồi lần lượt chép `orders[start_index]` đến `orders[n-1]` về các vị trí `0` đến `k-1`. Cuối cùng cắt `del orders[k:]`.

### Có ghi đè phần tử chưa kịp dời không?

Không. Vì `k < n`, nên `start_index = n-k > 0`. Với mỗi lần lặp, chỉ số đích là `read_index - start_index`, luôn nhỏ hơn chỉ số nguồn `read_index`. Ta ghi về bên trái, không ghi lên các vị trí nguồn ở bên phải chưa đọc. Vì vậy thứ tự các đơn cuối được giữ nguyên và dữ liệu nguồn không bị phá hủy trước khi đọc.

Ví dụ list `[GF1, GF4, GF5, GF7]`, `k = 3`:

| Nguồn | Đích | Giá trị được chép |
|---:|---:|---|
| 1 | 0 | GF4 |
| 2 | 1 | GF5 |
| 3 | 2 | GF7 |

Sau khi chép, cắt từ chỉ số 3 trở đi. Kết quả: `[GF4, GF5, GF7]`, số đơn bỏ là `4 - 3 = 1`.

## 5. Vì sao không dùng list comprehension gán lại?

Đề xuất:

```python
orders = [o for o in orders if not is_cancelled(o[1])]
```

Cách này tạo một list mới rồi chỉ thay đổi biến cục bộ `orders` để trỏ tới list mới. Nếu màn hình hoặc bộ đếm doanh thu vẫn giữ tham chiếu tới list cũ, chúng sẽ không thấy kết quả dọn.

Có thể kiểm chứng:

```python
shared_orders = [("GF1", "DONE"), ("GF2", "CANCELLED")]
orders = shared_orders
orders = [o for o in orders if not is_cancelled(o[1])]

print(orders is shared_orders)  # False
```

Yêu cầu là sửa tại chỗ, nên phải ghi đè các phần tử trong list cũ và xóa phần đuôi, không gán list mới.

## 6. Chi phí cắt đuôi và Big-O

Lệnh `del orders[write_index:]` hoặc `del orders[k:]` xóa phần tử thừa ở cuối list. Nó cần giải phóng các tham chiếu của phần đuôi; số phần tử bị xóa tối đa là `O(n)`. Vì vậy riêng thao tác cắt đuôi có thể tốn `O(n)` trong trường hợp xóa nhiều phần tử.

Tuy nhiên, cả hàm cũng chỉ có tổng cộng `O(n)` công việc:
- Duyệt/chép tối đa `n` phần tử: `O(n)`.
- Cắt phần đuôi tối đa `n` phần tử: `O(n)`.
- Cộng hai phần tuyến tính vẫn là `O(n)`, không thành `O(n²)`.

Bộ nhớ phụ của hai hàm là `O(1)`: chỉ dùng một vài biến đếm/chỉ số, không tạo list phụ có kích thước phụ thuộc `n`.

## 7. Độ phức tạp

| Cách làm | Thời gian | Bộ nhớ phụ | Giải thích |
|---|---|---|---|
| Bản cũ duyệt và gọi `remove` | Tệ nhất `O(n²)` | `O(1)` nếu xóa trực tiếp | Mỗi lần `remove` tìm từ đầu và có thể dịch phần tử; có thể lặp tới `n` lần |
| `remove_cancelled` hai chỉ số | `O(n)` | `O(1)` | Mỗi đơn đọc một lần, ghi tối đa một lần, cắt đuôi |
| `keep_last` | `O(k) + O(n-k) = O(n)` khi `0 < k < n`; trường hợp biên có thể `O(1)` hoặc `O(n)` khi xóa hết | `O(1)` | Chép `k` phần tử cuối sang trái rồi cắt đuôi |
| `cleanup_message` | `O(n)` | `O(1)` | Gọi hai bước tuyến tính liên tiếp |

## 8. Bộ dữ liệu kiểm thử

Các kết quả mong đợi được tính trước theo yêu cầu nghiệp vụ.

| # | Đầu vào | Thao tác | Kết quả mong đợi |
|---:|---|---|---|
| 1 | `[GF1 DONE, GF2 CANCELLED, GF3 cancelled, GF4 DONE]` | `remove_cancelled` | Trả `2`; list còn `[GF1, GF4]` |
| 2 | `[GF1 DONE, GF2 PENDING]` | `remove_cancelled` | Trả `0`; list giữ nguyên |
| 3 | `[GF1 CANCELLED, GF2 cancelled]` | `remove_cancelled` | Trả `2`; list thành `[]` |
| 4 | `[GF1, GF2, GF3]`, `k=5` | `keep_last` | Trả `0`; giữ `[GF1, GF2, GF3]` |
| 5 | `[GF1, GF2, GF3]`, `k=0` | `keep_last` | Trả `3`; list thành `[]` |
| 6 | `[GF1, GF2, GF3]`, `k=-2` | `keep_last` | Trả `3`; list thành `[]` |
| 7 | `[GF1, GF2, GF3, GF4]`, `k=2` | `keep_last` | Trả `2`; list còn `[GF3, GF4]` |
| 8 | List có tham chiếu `shared`, gọi hàm dọn | Kiểm tra `orders is shared` | `True` |
| 9 | 200.000 đơn: 66.667 hủy, 133.333 hợp lệ; giữ 1.000 | `cleanup_message` | Xóa `66667`, bỏ `132333`, còn `1000`; đơn đầu `GF198500` |

**Kết quả chạy thật:** khi chạy `python loc_don.py`, chương trình in đúng bốn dòng theo kịch bản đề bài. File `test_loc_don.py` đi kèm có 7 kiểm thử tự động để chạy bằng `pytest -q`.

## 9. Kết quả Console cần đạt

```text
Xóa đơn hủy: 3 | [('GF1', 'DONE'), ('GF4', 'DONE'), ('GF5', 'PENDING'), ('GF7', 'DONE')]
Giữ 3 đơn mới nhất: 1 | [('GF4', 'DONE'), ('GF5', 'PENDING'), ('GF7', 'DONE')]
Vẫn là cùng một list: True
Đã xóa 66667 đơn hủy, bỏ 132333 đơn cũ, còn 1000 đơn. | đơn đầu: GF198500
```

## 10. Kết luận

Giải pháp hai chỉ số đọc/ghi đáp ứng yêu cầu sửa list tại chỗ, giữ thứ tự đơn hợp lệ, xử lý được các trạng thái hủy không đồng nhất về chữ hoa/khoảng trắng và không bỏ sót các đơn hủy liền nhau. Hai hàm không dùng `remove`, `pop`, `insert`; thời gian chạy tuyến tính `O(n)` và bộ nhớ phụ `O(1)`. Với 200.000 đơn, thuật toán tuyến tính phù hợp hơn rõ rệt so với cách xóa lặp lại có thể đạt `O(n²)`.
