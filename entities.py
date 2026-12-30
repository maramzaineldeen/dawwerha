"""Entity package: User and Item, as in the class diagram."""


class User:
    def __init__(self, db):
        self.db = db

    def create(self, uniId, name, passwordHash):
        return self.db.run(
            "INSERT INTO users(uni_id, name, password_hash) VALUES (?,?,?)",
            (uniId, name, passwordHash))[1]

    def findByUniId(self, uniId):
        rows = self.db.run("SELECT * FROM users WHERE uni_id = ?", (uniId,))[0]
        return rows[0] if rows else None


class Item:
    def __init__(self, db):
        self.db = db

    def create(self, sellerId, title, category, courseCode, condition, price, photo):
        return self.db.run(
            "INSERT INTO items(seller_id, title, category, course_code,"
            " item_condition, price, photo) VALUES (?,?,?,?,?,?,?)",
            (sellerId, title, category, courseCode, condition, price, photo))[1]

    def findAvailable(self, keyword="", category="", maxPrice=None):
        sql = ("SELECT items.*, users.name AS seller FROM items"
               " JOIN users ON users.id = items.seller_id"
               " WHERE status = 'available'"
               " AND (instr(lower(title), lower(?)) > 0"
               " OR instr(lower(course_code), lower(?)) > 0 OR ? = '')")
        args = [keyword, keyword, keyword]
        if category:
            sql += " AND category = ?"
            args.append(category)
        if maxPrice is not None:
            sql += " AND price <= ?"
            args.append(maxPrice)
        return self.db.run(sql + " ORDER BY items.id DESC", args)[0]
