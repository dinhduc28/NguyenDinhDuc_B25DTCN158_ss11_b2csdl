class Node:
    def __init__(self, data):
        self.data = data
        self.next = None


class LinkedStack:
    def __init__(self):
        self.top = None
        self.count = 0

    def push(self, value):
        # Thêm phần tử vào đầu Stack
        new_node = Node(value)
        new_node.next = self.top
        self.top = new_node
        self.count += 1

    def pop(self):
        # Lấy phần tử trên đỉnh Stack
        if self.is_empty():
            raise IndexError("ngăn xếp rỗng")

        value = self.top.data
        self.top = self.top.next
        self.count -= 1
        return value

    def peek(self):
        # Xem phần tử trên đỉnh Stack
        if self.is_empty():
            raise IndexError("ngăn xếp rỗng")
        return self.top.data

    def is_empty(self):
        return self.top is None

    def size(self):
        return self.count


def clean(value):
    # Xóa khoảng trắng ở hai đầu chuỗi
    return value.strip()


def make_templates():
    # Danh sách mẫu in ban đầu
    return [
        "Khách: {ten_khach} - Đơn [ma_don]",
        "Tổng tiền: (tong_tien) đồng",
        'Ghi chú: "(không xuất hóa đơn đỏ" {ghi_chu}'
    ]


def check_template(template):
    """
    Kiểm tra mẫu in bằng LinkedStack.

    Trả về:
    (True, "") nếu hợp lệ.

    (False, thông báo lỗi) nếu không hợp lệ.

    Các lỗi:
    1. Dấu đóng không có dấu mở:
       Vị trí x: dấu ')' không có dấu mở tương ứng

    2. Dấu đóng không khớp:
       Vị trí x: dấu ']' không khớp với '(' ở vị trí y

    3. Nháy kép chưa đóng:
       Vị trí x: dấu '"' chưa được đóng

    4. Ngoặc mở chưa đóng:
       Vị trí x: dấu '{' chưa được đóng
    """

    template = clean(template)

    stack = LinkedStack()
    opening_brackets = "([{"
    closing_brackets = ")]}"
    matching = {
        ")": "(",
        "]": "[",
        "}": "{"
    }

    # Theo dõi trạng thái trong dấu nháy kép
    in_quote = False
    quote_position = 0

    # Duyệt từng ký tự trong mẫu
    for index, char in enumerate(template, start=1):

        # Xử lý dấu nháy kép
        if char == '"':
            if not in_quote:
                in_quote = True
                quote_position = index
            else:
                in_quote = False

            continue

        # Bỏ qua các ký tự trong nháy kép
        if in_quote:
            continue

        # Gặp ngoặc mở
        if char in opening_brackets:
            stack.push((char, index))

        # Gặp ngoặc đóng
        elif char in closing_brackets:

            # Không có ngoặc mở
            if stack.is_empty():
                return False, (
                    f"Vị trí {index}: dấu '{char}' "
                    f"không có dấu mở tương ứng"
                )

            # Lấy ngoặc mở trên đỉnh để kiểm tra
            opening_char, opening_position = stack.peek()

            # Hai ngoặc không khớp
            if opening_char != matching[char]:
                return False, (
                    f"Vị trí {index}: dấu '{char}' không khớp "
                    f"với '{opening_char}' ở vị trí {opening_position}"
                )

            # Hai ngoặc khớp nhau
            stack.pop()

    # Kiểm tra nháy kép chưa đóng
    if in_quote:
        return False, (
            f"Vị trí {quote_position}: dấu '\"' chưa được đóng"
        )

    # Kiểm tra ngoặc mở chưa đóng
    if not stack.is_empty():
        opening_char, opening_position = stack.peek()

        return False, (
            f"Vị trí {opening_position}: dấu '{opening_char}' "
            f"chưa được đóng"
        )

    return True, ""


def add_template(templates, template):
    # Làm sạch mẫu in
    template = clean(template)

    # Kiểm tra độ dài
    if len(template) == 0:
        return False, "Lỗi: Mẫu in không được để trống"

    if len(template) > 200:
        return False, "Lỗi: Mẫu in không được dài quá 200 ký tự"

    # Kiểm tra ngoặc
    is_valid, error_message = check_template(template)

    if not is_valid:
        return False, error_message

    templates.append(template)
    return True, "Đã thêm mẫu in"


def check_template_detail(template):
    # Trả về thông tin kiểm tra chi tiết
    template = clean(template)

    if len(template) == 0:
        return False, "Lỗi: Mẫu in không được để trống"

    if len(template) > 200:
        return False, "Lỗi: Mẫu in không được dài quá 200 ký tự"

    return check_template(template)