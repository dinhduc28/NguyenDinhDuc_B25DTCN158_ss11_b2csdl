import unittest
import subprocess
import sys

from mau_in import (
    LinkedStack,
    make_templates,
    clean,
    check_template,
    check_template_detail,
    add_template
)


class TestLinkedStack(unittest.TestCase):

    def test_push_pop(self):
        stack = LinkedStack()

        stack.push("A")
        stack.push("B")

        self.assertEqual(stack.size(), 2)
        self.assertEqual(stack.pop(), "B")
        self.assertEqual(stack.pop(), "A")
        self.assertTrue(stack.is_empty())

    def test_peek(self):
        stack = LinkedStack()

        stack.push("A")
        stack.push("B")

        self.assertEqual(stack.peek(), "B")
        self.assertEqual(stack.peek(), "B")
        self.assertEqual(stack.size(), 2)

    def test_empty_stack(self):
        stack = LinkedStack()

        with self.assertRaises(IndexError):
            stack.pop()

        with self.assertRaises(IndexError):
            stack.peek()


class TestCleanAndTemplates(unittest.TestCase):

    def test_clean(self):
        self.assertEqual(clean("  Hello  "), "Hello")

    def test_make_templates(self):
        templates = make_templates()

        self.assertEqual(len(templates), 3)
        self.assertIn("{ten_khach}", templates[0])
        self.assertIn("[ma_don]", templates[0])


class TestCheckTemplate(unittest.TestCase):

    def test_valid_template(self):
        samples = [
            "Khách: {ten_khach}",
            "Đơn hàng: [ma_don]",
            "Tổng tiền: (tong_tien)",
            "([{}])",
            '"{ } [ ] ( )"',
            '"{" "}"',
            'Ghi chú: "(không xuất hóa đơn đỏ" {ghi_chu}'
        ]

        for sample in samples:
            is_valid, message = check_template(sample)
            self.assertTrue(is_valid, sample)
            self.assertEqual(message, "")

    def test_wrong_order(self):
        is_valid, message = check_template("([)]")

        self.assertFalse(is_valid)
        self.assertEqual(
            message,
            "Vị trí 3: dấu ')' không khớp với '[' ở vị trí 2"
        )

    def test_unmatched_closing(self):
        is_valid, message = check_template("a)(")

        self.assertFalse(is_valid)
        self.assertEqual(
            message,
            "Vị trí 2: dấu ')' không có dấu mở tương ứng"
        )

    def test_unclosed_opening(self):
        is_valid, message = check_template("{[(")

        self.assertFalse(is_valid)
        self.assertEqual(
            message,
            "Vị trí 3: dấu '(' chưa được đóng"
        )

    def test_mismatched_bracket(self):
        is_valid, message = check_template("Giảm (10%]")

        self.assertFalse(is_valid)
        self.assertEqual(
            message,
            "Vị trí 10: dấu ']' không khớp với '(' ở vị trí 6"
        )

    def test_unclosed_quote(self):
        is_valid, message = check_template('"Xin chao')

        self.assertFalse(is_valid)
        self.assertEqual(
            message,
            'Vị trí 1: dấu \'"\' chưa được đóng'
        )

    def test_empty_and_long_template(self):
        is_valid, message = check_template("")

        self.assertFalse(is_valid)

        is_valid, message = check_template("A" * 201)

        self.assertFalse(is_valid)


class TestAddTemplate(unittest.TestCase):

    def setUp(self):
        self.templates = make_templates()

    def test_add_valid(self):
        is_added, message = add_template(
            self.templates,
            "Mã đơn: {ma_don}"
        )

        self.assertTrue(is_added)
        self.assertEqual(len(self.templates), 4)

    def test_add_invalid(self):
        old_size = len(self.templates)

        is_added, message = add_template(
            self.templates,
            "([)]"
        )

        self.assertFalse(is_added)
        self.assertEqual(len(self.templates), old_size)

    def test_add_empty(self):
        is_added, message = add_template(
            self.templates,
            "   "
        )

        self.assertFalse(is_added)

    def test_add_too_long(self):
        is_added, message = add_template(
            self.templates,
            "A" * 201
        )

        self.assertFalse(is_added)


class TestMainProgram(unittest.TestCase):

    def test_main_input(self):
        # Kiểm tra chương trình với nhiều lựa chọn liên tiếp
        test_input = (
            "1\n"
            "3\n"
            "2\n"
            "Tổng: {tong_tien\n"
            "3\n"
            "2\n"
            "Giảm (10%]\n"
            "3\n"
            "1\n"
            "([)]\n"
            "2\n"
            "([)]\n"
            "2\n"
            "   \n"
            "2\n"
            + "A" * 201 + "\n"
            + "3\n"
            "9\n"
            "8\n"
            "4\n"
        )

        result = subprocess.run(
            [sys.executable, "main.py"],
            input=test_input,
            text=True,
            capture_output=True,
            timeout=10
        )

        output = result.stdout

        self.assertEqual(result.returncode, 0)

        self.assertIn("Khách: {ten_khach}", output)
        self.assertIn(
            "Vị trí 7: dấu '{' chưa được đóng",
            output
        )
        self.assertIn(
            "Vị trí 10: dấu ']' không khớp với '(' ở vị trí 6",
            output
        )
        self.assertIn("Không hợp lệ", output)
        self.assertIn(
            "Vị trí 3: dấu ')' không khớp với '[' ở vị trí 2",
            output
        )
        self.assertIn(
            "Lỗi: Mẫu in không được để trống",
            output
        )
        self.assertIn(
            "Lỗi: Mẫu in không được dài quá 200 ký tự",
            output
        )
        self.assertIn(
            "Lỗi: Vui lòng chọn cách kiểm tra 1 hoặc 2",
            output
        )
        self.assertIn(
            "Lỗi: Vui lòng chọn chức năng từ 1 đến 4",
            output
        )
        self.assertIn("Đã thoát chương trình.", output)


if __name__ == "__main__":
    unittest.main(verbosity=2)