"""Control package: business rules. No HTML and no SQL here."""
import hashlib
import hmac
import math
import os
import secrets
import sqlite3

from .entities import Item, User

CATEGORIES = ["كتب", "أدوات هندسية", "إلكترونيات", "أخرى"]
CONDITIONS = ["جديد تقريباً", "جيد", "مقبول"]
MAX_PHOTO = 2_000_000  # bytes


class AppError(Exception):
    """A message that can safely be shown to the user."""


def hashPassword(password, salt=None):
    salt = salt or os.urandom(16)
    key = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)
    return salt.hex() + ":" + key.hex()


def verifyPassword(password, stored):
    salt = bytes.fromhex(stored.split(":")[0])
    return hmac.compare_digest(hashPassword(password, salt), stored)


class AuthController:
    def __init__(self, db):
        self.users = User(db)

    def register(self, uniId, name, password):
        uniId, name = uniId.strip(), name.strip()
        if not (uniId.isascii() and uniId.isdigit()) or not name:
            raise AppError("أدخل الاسم ورقماً جامعياً صحيحاً (أرقام فقط).")
        if len(password) < 8:
            raise AppError("كلمة المرور يجب أن تكون 8 خانات على الأقل.")
        try:
            userId = self.users.create(uniId, name, hashPassword(password))
        except sqlite3.IntegrityError:
            raise AppError("الرقم الجامعي مسجل مسبقاً.")
        return {"id": userId, "name": name}

    def login(self, uniId, password):
        user = self.users.findByUniId(uniId.strip())
        if not user or not verifyPassword(password, user["password_hash"]):
            raise AppError("الرقم الجامعي أو كلمة المرور غير صحيحة.")
        return {"id": user["id"], "name": user["name"]}


class ItemController:
    def __init__(self, db, uploadDir):
        self.items = Item(db)
        self.uploadDir = uploadDir

    def addItem(self, sellerId, title, category, courseCode, condition, price, photo):
        title = title.strip()
        try:
            price = float(price)
        except ValueError:
            raise AppError("السعر يجب أن يكون رقماً.")
        if not title or not math.isfinite(price) or price < 0:
            raise AppError("أدخل عنواناً وسعراً صحيحاً.")
        if category not in CATEGORIES or condition not in CONDITIONS:
            raise AppError("اختر التصنيف والحالة.")
        # check the file content itself, not only its name
        if photo.startswith(b"\xff\xd8\xff"):
            ext = ".jpg"
        elif photo.startswith(b"\x89PNG\r\n\x1a\n"):
            ext = ".png"
        else:
            raise AppError("الصورة يجب أن تكون JPG أو PNG.")
        if len(photo) > MAX_PHOTO:
            raise AppError("حجم الصورة أكبر من 2MB.")
        fileName = secrets.token_hex(16) + ext
        with open(os.path.join(self.uploadDir, fileName), "wb") as f:
            f.write(photo)
        return self.items.create(sellerId, title, category, courseCode.strip(),
                                 condition, price, fileName)

    def search(self, keyword="", category="", maxPrice=""):
        try:
            limit = float(maxPrice) if maxPrice else None
        except ValueError:
            raise AppError("أعلى سعر يجب أن يكون رقماً.")
        return self.items.findAvailable(keyword.strip(), category, limit)
