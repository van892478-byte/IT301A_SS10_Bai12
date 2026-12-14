"""Mục "Sản phẩm đã xem gần đây" trên ứng dụng Tiki, dùng deque có giới hạn."""


from collections import deque
from itertools import islice


class RecentlyViewed:
    """Giữ tối đa limit sản phẩm đã xem gần nhất, mới nhất trước; xem lại sản phẩm đã có thì đưa nó lên đầu."""

    def __init__(self, limit):
        if type(limit) is not int or limit < 1:
            raise ValueError("Giới hạn phải là số nguyên dương")
        self._items = deque(maxlen=limit)          # mới nhất ở bên trái

    def view(self, product):
        """Ghi nhận khách vừa xem product (mã đã bỏ khoảng trắng hai đầu và đổi sang chữ in hoa)."""
        ma_san_pham = str(product).strip().upper()
        if not ma_san_pham:
            return

        # Kiểm tra trùng trong tối đa N phần tử (O(N)); nếu đã ở đầu thì bỏ qua, ngược lại gỡ bản cũ trước khi đưa lên đầu
        if ma_san_pham in self._items:
            if self._items[0] == ma_san_pham:
                return
            self._items.remove(ma_san_pham)

        # Thêm vào bên trái trong O(1); khi đầy maxlen tự đẩy phần tử cũ nhất bên phải
        self._items.appendleft(ma_san_pham)

    def items(self):
        """List mã sản phẩm, mới nhất trước."""
        return list(self._items)

    def set_limit(self, limit):
        """Đổi giới hạn; giới hạn nhỏ hơn thì chỉ giữ các sản phẩm mới nhất."""
        if type(limit) is not int or limit < 1:
            raise ValueError("Giới hạn phải là số nguyên dương")

        # Tạo deque mới với maxlen mới, lấy tối đa limit phần tử mới nhất từ bên trái (O(min(N_cu, limit)))
        self._items = deque(islice(self._items, limit), maxlen=limit)

    def clear(self):
        """Xóa toàn bộ lịch sử xem."""
        self._items.clear()


if __name__ == "__main__":
    history = RecentlyViewed(3)
    for product in ("SP01", "sp02", " SP03 ", "SP04", "SP02", "   "):
        history.view(product)
        print(f"Xem {product!r:9} -> {history.items()}")
    history.set_limit(2)
    print("Giới hạn 2:", history.items())
    history.set_limit(5)
    history.view("SP09")
    print("Giới hạn 5, xem SP09:", history.items())
