import os
import tempfile
import unittest

from app.controllers import AppError, AuthController, ItemController
from app.db import Database

PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 20


class DawwerhaTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        db = Database(os.path.join(self.tmp.name, "t.db"))
        self.auth = AuthController(db)
        self.items = ItemController(db, self.tmp.name)
        self.user = self.auth.register("1001", "Test", "password123")

    def tearDown(self):
        self.tmp.cleanup()

    def add(self, photo=PNG):
        return self.items.addItem(self.user["id"], "Software Engineering", "كتب",
                                  "CSCI 2313", "جيد", "20", photo)

    def test_register(self):
        self.assertEqual(self.auth.login("1001", "password123")["name"], "Test")

    def test_duplicate_register(self):
        with self.assertRaises(AppError):
            self.auth.register("1001", "Other", "password123")

    def test_wrong_password(self):
        with self.assertRaises(AppError):
            self.auth.login("1001", "wrong-password")

    def test_post_item(self):
        self.add()
        self.assertEqual(len(self.items.search()), 1)

    def test_invalid_photo(self):
        with self.assertRaises(AppError):
            self.add(b"%PDF-1.7")
        self.assertEqual(len(self.items.search()), 0)

    def test_search_by_course_code(self):
        self.add()
        self.assertEqual(len(self.items.search("csci 2313")), 1)
        self.assertEqual(len(self.items.search("MATH")), 0)
        self.assertEqual(len(self.items.search(maxPrice="10")), 0)


if __name__ == "__main__":
    unittest.main()
