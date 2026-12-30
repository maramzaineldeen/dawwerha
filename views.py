"""Presentation package: LoginScreen, ItemForm and SearchScreen as HTML."""
from html import escape

from .controllers import CATEGORIES, CONDITIONS


def page(title, body, session):
    nav = ""
    if session.get("user"):
        nav = (f'<a href="/">البحث</a><a href="/add">أضف غرضاً</a>'
               f'<form method="post" action="/logout">{token(session)}'
               f'<button class="link">خروج ({escape(session["user"]["name"])})</button></form>')
    return (f'<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{title} - دوّرها</title><link rel="stylesheet" href="/static/style.css">'
            f'</head><body><header><b>دوّرها</b><nav>{nav}</nav></header>'
            f'<main><h1>{title}</h1>{body}</main></body></html>')


def token(session):
    return f'<input type="hidden" name="csrf" value="{session["csrf"]}">'


def error(message):
    return f'<p class="error">{escape(message)}</p>' if message else ""


def options(values, selected=""):
    return "".join(f'<option {"selected" if v == selected else ""}>{v}</option>' for v in values)


def authScreen(session, register, message=""):
    title = "حساب جديد" if register else "تسجيل الدخول"
    action = "/register" if register else "/login"
    name = '<label>الاسم<input name="name" required></label>' if register else ""
    other = ('<a href="/login">عندي حساب</a>' if register
             else '<a href="/register">إنشاء حساب جديد</a>')
    body = (f'{error(message)}<form class="card" method="post" action="{action}">{token(session)}{name}'
            f'<label>الرقم الجامعي<input name="uni_id" inputmode="numeric" required></label>'
            f'<label>كلمة المرور<input type="password" name="password" required></label>'
            f'<button>{title}</button>{other}</form>')
    return page(title, body, session)


def itemForm(session, message=""):
    body = (f'{error(message)}<form class="card" method="post" action="/add" enctype="multipart/form-data">{token(session)}'
            f'<label>العنوان<input name="title" required></label>'
            f'<label>التصنيف<select name="category">{options(CATEGORIES)}</select></label>'
            f'<label>رمز المساق<input name="course_code" placeholder="CSCI 2313"></label>'
            f'<label>الحالة<select name="condition">{options(CONDITIONS)}</select></label>'
            f'<label>السعر (شيكل)<input name="price" type="number" min="0" step="0.5" required></label>'
            f'<label>الصورة (JPG أو PNG)<input type="file" name="photo" accept="image/png,image/jpeg" required></label>'
            f'<button>نشر</button></form>')
    return page("أضف غرضاً", body, session)


def searchScreen(session, items, q, message=""):
    cards = "".join(
        f'<article><img src="/uploads/{i["photo"]}" alt=""><h2 dir="auto">{escape(i["title"])}</h2>'
        f'<strong>{i["price"]:g} ₪</strong><p>{i["category"]} · {i["item_condition"]}'
        f' · <bdi>{escape(i["course_code"])}</bdi></p><p>البائع: {escape(i["seller"])}</p></article>'
        for i in items) or "<p>لا توجد نتائج.</p>"
    body = (f'{error(message)}<form class="filters" method="get" action="/">'
            f'<input name="q" placeholder="اسم الغرض أو رمز المساق" value="{escape(q.get("q", ""))}">'
            f'<select name="category"><option value="">كل التصنيفات</option>{options(CATEGORIES, q.get("category"))}</select>'
            f'<input name="max" type="number" min="0" step="any" placeholder="أعلى سعر" value="{escape(q.get("max", ""))}">'
            f'<button>بحث</button></form><section>{cards}</section>')
    return page("ابحث عن كتاب أو أداة", body, session)
