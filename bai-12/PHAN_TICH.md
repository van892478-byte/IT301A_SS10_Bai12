# Phân tích và thiết kế: sản phẩm đã xem gần đây

## 1. Input / Output

| Phương thức | Đầu vào | Trả về / tác dụng | Trong các bẫy |
|---|---|---|---|
| `RecentlyViewed(limit)` | `limit` (`int`, $\ge 1$) | Khởi tạo danh sách rỗng có `maxlen = limit` | Bẫy 3: `limit = 1` hợp lệ. Bẫy 5: `0`, `-1`, `2.5`, `"3"` báo `ValueError("Giới hạn phải là số nguyên dương")` |
| `view(product)` | `product` (`str`) | Không trả về (`None`); chuẩn hóa mã và đưa lên đầu | Bẫy 1: đã có thì đưa lên đầu, không trùng. Bẫy 2: `"sp01"`, `" SP01 "` $\rightarrow$ `"SP01"`; `""`, `"   "` bị bỏ qua. Bẫy 3: `limit = 1` chỉ giữ mã vừa xem |
| `items()` | Không có | `list[str]` theo thứ tự mới nhất trước | Danh sách rỗng trả về `[]` |
| `set_limit(limit)`, `clear()` | `set_limit`: `limit` (`int`, $\ge 1$); `clear`: không có | `set_limit` đổi giới hạn; `clear` xóa toàn bộ lịch sử | Bẫy 4: giảm giới hạn giữ các mã mới nhất, tăng giới hạn giữ nguyên rồi mở rộng thêm khi xem mới. Bẫy 5: `limit` sai báo `ValueError` và giữ nguyên danh sách hiện tại |

## 2. Đầu nào là mới nhất; maxlen bỏ phía nào

- Chọn **đầu bên trái** của `deque` làm vị trí **mới nhất**, thêm vào bằng `appendleft(...)`, nên sản phẩm cũ nhất luôn nằm ở **đầu bên phải**.
- Khi `deque` đã đầy (`len == maxlen`), `appendleft(...)` tự động loại bỏ phần tử ở **đầu bên phải** — chính là sản phẩm **cũ nhất**.
- Nếu thêm nhầm vào đầu bên phải bằng `append(...)` khi có `maxlen`, phần tử bị tự đẩy ra lại nằm ở đầu bên trái (hoặc thứ tự hiển thị sẽ ngược/lệch với đầu thêm và đầu bị cắt).

## 3. Các bước của view; chạy tay

**Các bước của `view(product)` khi sản phẩm đã có:**
1. Chuẩn hóa chuỗi: `ma = str(product).strip().upper()`. Nếu `ma` rỗng thì kết thúc ngay.
2. Kiểm tra `ma in self._items`.
3. Nếu đã có: nếu `self._items[0] == ma` (đang ở đầu sẵn) thì dừng; ngược lại gọi `self._items.remove(ma)` để xóa vị trí cũ.
4. Gọi `self._items.appendleft(ma)` để đưa lên đầu (nếu là mã mới và đang đầy thì `maxlen` tự đẩy mã cũ nhất bên phải).

**Chạy tay ví dụ mục 2.3 (`limit = 3`):**

| Lượt xem | Danh sách sau lượt |
|---|---|
| `SP01` | `['SP01']` |
| `sp02` | `['SP02', 'SP01']` |
| `' SP03 '` | `['SP03', 'SP02', 'SP01']` |
| `SP04` | `['SP04', 'SP03', 'SP02']` (`SP01` cũ nhất bị đẩy ra) |
| `SP02` | `['SP02', 'SP04', 'SP03']` (`SP02` được gỡ và đưa lên đầu) |

## 4. set_limit, kiểm tra trùng và so sánh với list

- **Cách hoạt động của `set_limit(limit)`:** Thuộc tính `maxlen` của `deque` không sửa trực tiếp sau khi tạo. Do đó cần kiểm tra `limit` hợp lệ (`type(limit) is int and limit >= 1`), rồi tạo một `deque` mới bằng `deque(islice(self._items, limit), maxlen=limit)` để chỉ lấy tối đa `limit` sản phẩm mới nhất từ đầu bên trái (tránh truyền thẳng `deque(self._items, maxlen=limit)` vì hàm tạo `deque` duyệt từ trái sang phải nên sẽ giữ lại các phần tử cũ ở bên phải khi thu hẹp).
- **Chi phí kiểm tra "sản phẩm đã có":** Kiểm tra `ma in self._items` và `remove(ma)` tốn tối đa $N$ phép so sánh (với $N$ là `limit`). Test dùng `limit = 20` cho `200.000` lượt xem vì ngoài thực tế điện thoại chỉ hiển thị khoảng 20 sản phẩm gần nhất; với $N = 20$ cố định thì mỗi lượt xem tốn rất ít phép tính nên 200.000 lượt vẫn hoàn thành nhanh trong dưới 2 giây.
- **So sánh với `list` dùng `insert(0, ...)`:** Dùng `list` khi thêm vào đầu bằng `insert(0, ...)` phải dịch toàn bộ phần tử phía sau sang phải ($O(N)$ ngay cả khi thêm mã mới) và phải tự kiểm tra cắt đuôi bằng `pop()`. `deque(maxlen=N)` giúp thêm đầu `appendleft` chỉ mất $O(1)$ và tự động cắt phần tử cũ nhất khi đầy, đúng khuyến nghị của Lesson 04.

## 5. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `limit=3`, xem `A, B, C, A` (Bẫy 1) | `['A', 'C', 'B']` | `['A', 'C', 'B']` |
| `limit=3`, xem `"sp01", " SP01 ", "   ", ""` (Bẫy 2) | `['SP01']` | `['SP01']` |
| `limit=1`, xem `A, B` (Bẫy 3) | `['B']` | `['B']` |
| `limit=4`, xem `A, B, C, D` $\rightarrow$ `set_limit(2)` $\rightarrow$ `set_limit(3)`, xem `E` (Bẫy 4) | Sau giảm: `['D', 'C']`; sau tăng và xem `E`: `['E', 'D', 'C']` | `['D', 'C']`; `['E', 'D', 'C']` |
| `RecentlyViewed(0)` và `set_limit("3")` trên lịch sử có `['A']` (Bẫy 5) | Cả hai báo `ValueError`; lịch sử vẫn là `['A']` | Báo `ValueError`, lịch sử giữ `['A']` |
| `limit=20`, xem `SP0..SP49` lặp `200.000` lượt (Bẫy 5) | Xong dưới 2 giây, 2 mã đầu là `['SP49', 'SP48']` | Đạt dưới 2 giây, `['SP49', 'SP48']` |

## 6. Độ phức tạp

Theo $N$ là giới hạn hiện tại (`limit`):
- `view(product)`: **$O(N)$** trong trường hợp xấu nhất (tìm và gỡ mã trùng bằng `in` / `remove`), thao tác chèn đầu `appendleft` là $O(1)$. Vì $N$ trên giao diện di động rất nhỏ (mặc định 20) nên chi phí $O(N)$ thực tế rất nhỏ và chấp nhận được.
- `items()`: **$O(N)$** để sao chép tối đa $N$ mã từ `deque` sang `list`.
- `set_limit(limit)`: **$O(\min(N_{\text{cũ}}, N_{\text{mới}}))$** để chép các phần tử mới nhất sang `deque` mới.
- `clear()`: **$O(N)$** để xóa toàn bộ phần tử trong `deque`.
