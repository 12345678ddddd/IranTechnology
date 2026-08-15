from flask import Flask, request, redirect, session, jsonify
import sqlite3
from functools import wraps

app = Flask(__name__)
app.secret_key = "iran-technology-secret-key"

DATABASE = "iran_technology.db"


# =========================================================
# DATABASE
# =========================================================

def get_db():
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    return db


def init_db():

    db = get_db()

    db.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            brand TEXT NOT NULL,
            price INTEGER NOT NULL,
            old_price INTEGER DEFAULT 0,
            storage TEXT DEFAULT '128GB',
            stock INTEGER DEFAULT 10,
            image TEXT DEFAULT '',
            description TEXT DEFAULT ''
        )
    """)

    db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    db.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer TEXT NOT NULL,
            email TEXT NOT NULL,
            address TEXT NOT NULL,
            items TEXT NOT NULL,
            total INTEGER NOT NULL,
            status TEXT DEFAULT 'در انتظار بررسی'
        )
    """)

    count = db.execute(
        "SELECT COUNT(*) FROM products"
    ).fetchone()[0]

    if count == 0:

        products = [

            (
                "iPhone 16",
                "Apple",
                69900000,
                74900000,
                "128GB",
                15,
                "https://images.unsplash.com/photo-1695048133142-1a20484d2569?w=900",
                "آیفون 16 با طراحی جدید و عملکرد قدرتمند."
            ),

            (
                "iPhone 15",
                "Apple",
                59900000,
                64900000,
                "128GB",
                12,
                "https://images.unsplash.com/photo-1592286927505-2fd0c3e8f6b8?w=900",
                "آیفون 15 با دوربین قدرتمند."
            ),

            (
                "Galaxy S24",
                "Samsung",
                49500000,
                52900000,
                "256GB",
                20,
                "https://images.unsplash.com/photo-1610945265064-0e34e5519bbf?w=900",
                "پرچمدار سامسونگ با نمایشگر باکیفیت."
            ),

            (
                "Galaxy A55",
                "Samsung",
                24500000,
                26900000,
                "256GB",
                25,
                "https://images.unsplash.com/photo-1565849904461-04a58ad377e0?w=900",
                "گوشی میان‌رده قدرتمند سامسونگ."
            ),

            (
                "Xiaomi 14",
                "Xiaomi",
                35900000,
                38900000,
                "256GB",
                18,
                "https://images.unsplash.com/photo-1598327105666-5b89351aff97?w=900",
                "گوشی سریع و قدرتمند شیائومی."
            ),

            (
                "Redmi Note 14",
                "Xiaomi",
                18900000,
                20900000,
                "256GB",
                30,
                "https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=900",
                "گوشی اقتصادی با امکانات کامل."
            ),

            (
                "Pixel 9",
                "Google",
                42800000,
                45900000,
                "128GB",
                10,
                "https://images.unsplash.com/photo-1598327105666-5b89351aff97?w=900",
                "تجربه خالص اندروید و دوربین عالی."
            ),

            (
                "Nothing Phone 2",
                "Nothing",
                31900000,
                34900000,
                "256GB",
                8,
                "https://images.unsplash.com/photo-1598327105666-5b89351aff97?w=900",
                "طراحی متفاوت و جذاب."
            )
        ]

        db.executemany("""
            INSERT INTO products
            (
                name,
                brand,
                price,
                old_price,
                storage,
                stock,
                image,
                description
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, products)

    db.commit()
    db.close()


# =========================================================
# HTML GENERATOR
# =========================================================

def page(title, content):

    return f"""
<!DOCTYPE html>

<html lang="fa" dir="rtl">

<head>

<meta charset="UTF-8">

<meta name="viewport"
content="width=device-width, initial-scale=1.0">

<title>{title}</title>

<style>

* {{
    box-sizing: border-box;
}}

body {{
    margin: 0;
    background: #f5f6f8;
    font-family: Tahoma, Arial, sans-serif;
    color: #222;
}}

a {{
    text-decoration: none;
    color: inherit;
}}

.container {{
    max-width: 1200px;
    margin: auto;
    padding: 0 20px;
}}

header {{
    background: white;
    position: sticky;
    top: 0;
    z-index: 100;
    box-shadow: 0 2px 15px rgba(0,0,0,.08);
}}

.top {{
    min-height: 75px;
    display: flex;
    align-items: center;
    gap: 15px;
}}

.logo {{
    font-size: 25px;
    font-weight: 900;
    color: #e91e63;
    white-space: nowrap;
}}

.logo span {{
    color: #222;
}}

.search {{
    flex: 1;
    display: flex;
    background: #f1f2f4;
    border-radius: 12px;
    overflow: hidden;
}}

.search input {{
    flex: 1;
    border: 0;
    outline: 0;
    background: transparent;
    padding: 14px;
}}

.search button {{
    border: 0;
    background: transparent;
    padding: 0 18px;
    cursor: pointer;
}}

.nav {{
    display: flex;
    gap: 28px;
    padding-bottom: 15px;
    color: #555;
    overflow-x: auto;
}}

.button {{
    border: 0;
    border-radius: 10px;
    padding: 12px 20px;
    cursor: pointer;
}}

.primary {{
    background: #e91e63;
    color: white;
}}

.outline {{
    border: 1px solid #ddd;
    background: white;
}}

.hero {{
    margin-top: 30px;
    padding: 55px;
    border-radius: 25px;
    color: white;
    background:
        linear-gradient(120deg, #111, #444);
    display: flex;
    align-items: center;
    justify-content: space-between;
}}

.hero h1 {{
    font-size: 42px;
    line-height: 1.5;
}}

.hero-phone {{
    font-size: 150px;
    transform: rotate(-10deg);
}}

.section {{
    padding: 45px 20px 70px;
}}

.section-title {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 25px;
}}

.grid {{
    display: grid;
    grid-template-columns:
        repeat(4, 1fr);
    gap: 20px;
}}

.card {{
    background: white;
    border-radius: 17px;
    overflow: hidden;
    border: 1px solid #eee;
    transition: .2s;
}}

.card:hover {{
    transform: translateY(-5px);
    box-shadow:
        0 15px 30px rgba(0,0,0,.1);
}}

.card img {{
    width: 100%;
    height: 230px;
    object-fit: cover;
}}

.card-body {{
    padding: 17px;
}}

.card-body small {{
    color: #888;
}}

.card-body h3 {{
    margin: 8px 0;
}}

.stars {{
    color: #f59e0b;
}}

.price {{
    font-size: 18px;
    font-weight: bold;
    margin: 15px 0;
}}

.card button {{
    width: 100%;
}}

.filters {{
    display: flex;
    gap: 10px;
    margin-bottom: 25px;
}}

input,
select,
textarea {{
    padding: 13px;
    border: 1px solid #ddd;
    border-radius: 9px;
    outline: none;
}}

.filters input {{
    flex: 1;
}}

.product {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 40px;
    padding-top: 50px;
    padding-bottom: 70px;
}}

.product-photo,
.product-info,
.box {{
    background: white;
    border-radius: 20px;
    padding: 30px;
}}

.product-photo img {{
    width: 100%;
    height: 500px;
    object-fit: contain;
}}

.big-price {{
    font-size: 28px;
    font-weight: bold;
    margin: 35px 0;
}}

.wide {{
    width: 100%;
}}

.cart-item,
.admin-item {{
    background: white;
    padding: 18px;
    margin-bottom: 10px;
    border-radius: 12px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 15px;
}}

.total {{
    font-size: 22px;
    margin: 25px 0;
}}

.form {{
    max-width: 600px;
}}

.form input,
.form textarea,
.form button {{
    width: 100%;
    margin-bottom: 12px;
}}

.auth {{
    max-width: 450px;
    margin: 70px auto;
}}

.box form {{
    display: flex;
    flex-direction: column;
    gap: 12px;
}}

.admin-grid {{
    display: grid;
    grid-template-columns: 1fr 1.5fr;
    gap: 20px;
}}

.empty {{
    background: white;
    border-radius: 15px;
    padding: 50px;
    text-align: center;
}}

footer {{
    margin-top: 30px;
    background: #191919;
    color: white;
    padding: 45px 20px;
}}

footer p {{
    color: #bbb;
}}

.center {{
    text-align: center;
}}

@media(max-width: 900px) {{

    .grid {{
        grid-template-columns:
            repeat(2, 1fr);
    }}

    .product,
    .admin-grid {{
        grid-template-columns: 1fr;
    }}

    .hero h1 {{
        font-size: 30px;
    }}

    .hero-phone {{
        font-size: 100px;
    }}

}}

@media(max-width: 600px) {{

    .grid {{
        grid-template-columns: 1fr;
    }}

    .hero {{
        padding: 30px;
    }}

    .hero-phone {{
        display: none;
    }}

    .top {{
        flex-wrap: wrap;
    }}

    .search {{
        flex-basis: 100%;
        order: 3;
    }}

    .filters {{
        flex-direction: column;
    }}

}}

</style>

</head>

<body>

<header>

<div class="container top">

<a
href="/"
class="logo"
>
ایران <span>تکنولوژی</span>
</a>

<form
class="search"
action="/products"
>

<input
name="q"
placeholder="جستجوی موبایل، برند یا مدل..."
>

<button>
🔍
</button>

</form>

<a
href="/login"
class="button outline"
>
👤 ورود
</a>

<a
href="/cart"
class="button primary"
>
🛒 سبد خرید
</a>

</div>

<div class="container nav">

<a href="/products">
📱 موبایل
</a>

<a href="/products?brand=Apple">
🍎 اپل
</a>

<a href="/products?brand=Samsung">
سامسونگ
</a>

<a href="/products?brand=Xiaomi">
شیائومی
</a>

<a href="/admin">
⚙️ مدیریت
</a>

</div>

</header>

{content}

<footer>

<div class="container">

<h2>
ایران تکنولوژی
</h2>

<p>
فروشگاه تخصصی موبایل
</p>

<p>
ارسال سریع • ضمانت اصالت کالا • پشتیبانی
</p>

</div>

</footer>

</body>

</html>
"""


# =========================================================
# HOME
# =========================================================

@app.route("/")
def home():

    db = get_db()

    products = db.execute("""
        SELECT *
        FROM products
        ORDER BY id DESC
    """).fetchall()

    db.close()

    cards = ""

    for p in products:

        cards += f"""

        <div class="card">

            <a href="/product/{p['id']}">

                <img
                src="{p['image']}"
                alt="{p['name']}"
                >

            </a>

            <div class="card-body">

                <small>
                    {p['brand']} • {p['storage']}
                </small>

                <h3>
                    {p['name']}
                </h3>

                <div class="stars">
                    ★★★★★
                </div>

                <div class="price">
                    {p['price']:,} تومان
                </div>

                <form
                method="post"
                action="/cart/add"
                >

                    <input
                    type="hidden"
                    name="product_id"
                    value="{p['id']}"
                    >

                    <button
                    class="button primary"
                    >
                    افزودن به سبد
                    </button>

                </form>

            </div>

        </div>

        """

    content = f"""

    <section class="container hero">

        <div>

            <h1>
                موبایل مورد علاقه‌ات
                <br>
                اینجاست 📱
            </h1>

            <p>
                خرید جدیدترین گوشی‌های بازار
                با قیمت مناسب
            </p>

            <br>

            <a
            class="button primary"
            href="/products"
            >
            مشاهده محصولات
            </a>

        </div>

        <div class="hero-phone">
            📱
        </div>

    </section>


    <section class="container section">

        <div class="section-title">

            <h2>
                جدیدترین محصولات
            </h2>

            <a href="/products">
                مشاهده همه ←
            </a>

        </div>

        <div class="grid">

            {cards}

        </div>

    </section>

    """

    return page(
        "ایران تکنولوژی",
        content
    )


# =========================================================
# PRODUCTS
# =========================================================

@app.route("/products")
def products():

    q = request.args.get(
        "q",
        ""
    )

    brand = request.args.get(
        "brand",
        ""
    )

    min_price = request.args.get(
        "min_price",
        ""
    )

    max_price = request.args.get(
        "max_price",
        ""
    )

    db = get_db()

    sql = """
        SELECT *
        FROM products
        WHERE 1=1
    """

    params = []

    if q:

        sql += """
            AND
            (
                name LIKE ?
                OR brand LIKE ?
            )
        """

        params.extend([
            f"%{q}%",
            f"%{q}%"
        ])

    if brand:

        sql += """
            AND brand = ?
        """

        params.append(brand)

    if min_price:

        sql += """
            AND price >= ?
        """

        params.append(
            int(min_price)
        )

    if max_price:

        sql += """
            AND price <= ?
        """

        params.append(
            int(max_price)
        )

    products = db.execute(
        sql,
        params
    ).fetchall()

    brands = db.execute("""
        SELECT DISTINCT brand
        FROM products
    """).fetchall()

    db.close()

    options = ""

    for b in brands:

        selected = (
            "selected"
            if b["brand"] == brand
            else ""
        )

        options += f"""
        <option
        value="{b['brand']}"
        {selected}
        >
        {b['brand']}
        </option>
        """

    cards = ""

    for p in products:

        cards += f"""

        <div class="card">

            <a href="/product/{p['id']}">

                <img
                src="{p['image']}"
                >

            </a>

            <div class="card-body">

                <small>
                    {p['brand']}
                    •
                    موجودی {p['stock']}
                </small>

                <h3>
                    {p['name']}
                </h3>

                <div class="stars">
                    ★★★★★
                </div>

                <div class="price">
                    {p['price']:,} تومان
                </div>

                <form
                method="post"
                action="/cart/add"
                >

                    <input
                    type="hidden"
                    name="product_id"
                    value="{p['id']}"
                    >

                    <button
                    class="button primary"
                    >
                    افزودن به سبد
                    </button>

                </form>

            </div>

        </div>

        """

    if not cards:

        cards = """
        <div class="empty">
            محصولی پیدا نشد.
        </div>
        """

    content = f"""

    <section class="container section">

        <div class="section-title">

            <h1>
                فروشگاه موبایل
            </h1>

            <span>
                {len(products)}
                محصول
            </span>

        </div>


        <form
        class="filters"
        method="get"
        >

            <input
            name="q"
            value="{q}"
            placeholder="جستجو..."
            >

            <select name="brand">

                <option value="">
                    همه برندها
                </option>

                {options}

            </select>

            <input
            type="number"
            name="min_price"
            placeholder="حداقل قیمت"
            >

            <input
            type="number"
            name="max_price"
            placeholder="حداکثر قیمت"
            >

            <button
            class="button primary"
            >
                فیلتر
            </button>

        </form>


        <div class="grid">

            {cards}

        </div>

    </section>

    """

    return page(
        "محصولات",
        content
    )


# =========================================================
# PRODUCT
# =========================================================

@app.route("/product/<int:product_id>")
def product(product_id):

    db = get_db()

    p = db.execute(
        "SELECT * FROM products WHERE id=?",
        (product_id,)
    ).fetchone()

    db.close()

    if not p:

        return "محصول پیدا نشد", 404

    content = f"""

    <section class="container product">

        <div class="product-photo">

            <img
            src="{p['image']}"
            alt="{p['name']}"
            >

        </div>


        <div class="product-info">

            <span>
                {p['brand']}
            </span>

            <h1>
                {p['name']}
            </h1>

            <div class="stars">
                ★★★★★ 4.8
            </div>

            <hr>

            <p>
                برند:
                <b>{p['brand']}</b>
            </p>

            <p>
                حافظه:
                <b>{p['storage']}</b>
            </p>

            <p>
                موجودی:
                <b>{p['stock']}</b>
            </p>

            <p>
                {p['description']}
            </p>

            <div class="big-price">
                {p['price']:,}
                تومان
            </div>

            <form
            method="post"
            action="/cart/add"
            >

                <input
                type="hidden"
                name="product_id"
                value="{p['id']}"
                >

                <button
                class="button primary wide"
                >
                🛒 افزودن به سبد خرید
                </button>

            </form>

        </div>

    </section>

    """

    return page(
        p["name"],
        content
    )


# =========================================================
# CART
# =========================================================

def get_cart():

    return session.get(
        "cart",
        []
    )


@app.post("/cart/add")
def add_cart():

    product_id = int(
        request.form["product_id"]
    )

    cart = get_cart()

    if product_id not in cart:

        cart.append(product_id)

    session["cart"] = cart

    return redirect(
        request.referrer or "/"
    )


@app.post("/cart/remove")
def remove_cart():

    product_id = int(
        request.form["product_id"]
    )

    cart = get_cart()

    if product_id in cart:

        cart.remove(product_id)

    session["cart"] = cart

    return redirect("/cart")


@app.route("/cart")
def cart():

    cart_ids = get_cart()

    products = []

    total = 0

    if cart_ids:

        db = get_db()

        placeholders = ",".join(
            "?" for _ in cart_ids
        )

        products = db.execute(
            f"""
            SELECT *
            FROM products
            WHERE id IN ({placeholders})
            """,
            cart_ids
        ).fetchall()

        db.close()

    items_html = ""

    for p in products:

        total += p["price"]

        items_html += f"""

        <div class="cart-item">

            <span>

                <b>
                    {p['name']}
                </b>

                <br>

                {p['price']:,}
                تومان

            </span>

            <form
            method="post"
            action="/cart/remove"
            >

                <input
                type="hidden"
                name="product_id"
                value="{p['id']}"
                >

                <button
                class="button outline"
                >
                حذف
                </button>

            </form>

        </div>

        """

    if not items_html:

        items_html = """

        <div class="empty">

            سبد خرید شما خالی است.

            <br><br>

            <a
            class="button primary"
            href="/products"
            >
            مشاهده محصولات
            </a>

        </div>

        """

    else:

        items_html += f"""

        <div class="total">

            مجموع:

            <b>
                {total:,}
            </b>

            تومان

        </div>


        <div class="box form">

            <h2>
                ثبت سفارش
            </h2>

            <form
            method="post"
            action="/checkout"
            >

                <input
                name="customer"
                placeholder="نام و نام خانوادگی"
                required
                >

                <input
                name="email"
                type="email"
                placeholder="ایمیل"
                required
                >

                <textarea
                name="address"
                placeholder="آدرس کامل"
                required
                ></textarea>

                <input
                type="hidden"
                name="items"
                value="{','.join(map(str, cart_ids))}"
                >

                <input
                type="hidden"
                name="total"
                value="{total}"
                >

                <button
                class="button primary"
                >
                ثبت سفارش
                </button>

            </form>

        </div>

        """

    content = f"""

    <section class="container section">

        <h1>
            🛒 سبد خرید
        </h1>

        {items_html}

    </section>

    """

    return page(
        "سبد خرید",
        content
    )


# =========================================================
# REGISTER
# =========================================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]

        email = request.form["email"]

        password = request.form["password"]

        db = get_db()

        try:

            db.execute(
                """
                INSERT INTO users
                (name,email,password)
                VALUES (?,?,?)
                """,
                (
                    name,
                    email,
                    password
                )
            )

            db.commit()

        except sqlite3.IntegrityError:

            db.close()

            return "این ایمیل قبلاً ثبت شده است."

        db.close()

        return redirect("/login")


    content = """

    <section class="container auth">

        <div class="box">

            <h1>
                ایجاد حساب
            </h1>

            <form
            method="post"
            >

                <input
                name="name"
                placeholder="نام و نام خانوادگی"
                required
                >

                <input
                name="email"
                type="email"
                placeholder="ایمیل"
                required
                >

                <input
                name="password"
                type="password"
                placeholder="رمز عبور"
                required
                >

                <button
                class="button primary"
                >
                ثبت نام
                </button>

            </form>

            <br>

            <a href="/login">
                حساب دارم
            </a>

        </div>

    </section>

    """

    return page(
        "ثبت نام",
        content
    )


# =========================================================
# LOGIN
# =========================================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]

        password = request.form["password"]

        db = get_db()

        user = db.execute(
            """
            SELECT *
            FROM users
            WHERE email=?
            AND password=?
            """,
            (
                email,
                password
            )
        ).fetchone()

        db.close()

        if not user:

            return "ایمیل یا رمز عبور اشتباه است."

        session["user_id"] = user["id"]

        session["user_name"] = user["name"]

        return redirect("/")


    content = """

    <section class="container auth">

        <div class="box">

            <h1>
                ورود
            </h1>

            <form
            method="post"
            >

                <input
                name="email"
                type="email"
                placeholder="ایمیل"
                required
                >

                <input
                name="password"
                type="password"
                placeholder="رمز عبور"
                required
                >

                <button
                class="button primary"
                >
                ورود
                </button>

            </form>

            <br>

            <a href="/register">
                ثبت نام
            </a>

        </div>

    </section>

    """

    return page(
        "ورود",
        content
    )


# =========================================================
# LOGOUT
# =========================================================

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")


# =========================================================
# CHECKOUT
# =========================================================

@app.post("/checkout")
def checkout():

    customer = request.form["customer"]

    email = request.form["email"]

    address = request.form["address"]

    items = request.form["items"]

    total = int(
        request.form["total"]
    )

    db = get_db()

    cursor = db.execute(
        """
        INSERT INTO orders
        (
            customer,
            email,
            address,
            items,
            total
        )
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            customer,
            email,
            address,
            items,
            total
        )
    )

    order_id = cursor.lastrowid

    db.commit()

    db.close()

    session["cart"] = []

    return redirect(
        f"/order-success/{order_id}"
    )


# =========================================================
# ORDER SUCCESS
# =========================================================

@app.route("/order-success/<int:order_id>")
def order_success(order_id):

    content = f"""

    <section class="container section center">

        <div class="box">

            <h1>
                ✅ سفارش ثبت شد
            </h1>

            <p>
                سفارش شما با موفقیت ثبت شد.
            </p>

            <h2>
                شماره سفارش:
                #{order_id}
            </h2>

            <a
            class="button primary"
            href="/"
            >
            بازگشت به فروشگاه
            </a>

        </div>

    </section>

    """

    return page(
        "سفارش ثبت شد",
        content
    )


# =========================================================
# ADMIN
# =========================================================

@app.route("/admin")
def admin():

    db = get_db()

    products = db.execute(
        "SELECT * FROM products"
    ).fetchall()

    orders = db.execute(
        """
        SELECT *
        FROM orders
        ORDER BY id DESC
        """
    ).fetchall()

    db.close()

    products_html = ""

    for p in products:

        products_html += f"""

        <div class="admin-item">

            <span>

                {p['name']}

                —

                موجودی:
                {p['stock']}

            </span>

            <form
            method="post"
            action="/admin/product/delete"
            >

                <input
                type="hidden"
                name="product_id"
                value="{p['id']}"
                >

                <button
                class="button outline"
                >
                حذف
                </button>

            </form>

        </div>

        """


    orders_html = ""

    for o in orders:

        orders_html += f"""

        <div class="admin-item">

            <span>

                سفارش #{o['id']}

                —

                {o['customer']}

                —

                {o['total']:,}

                تومان

                —

                {o['status']}

            </span>

            <form
            method="post"
            action="/admin/order/status"
            >

                <input
                type="hidden"
                name="order_id"
                value="{o['id']}"
                >

                <select name="status">

                    <option>
                        در انتظار بررسی
                    </option>

                    <option>
                        تایید شده
                    </option>

                    <option>
                        در حال ارسال
                    </option>

                    <option>
                        تحویل داده شد
                    </option>

                    <option>
                        لغو شده
                    </option>

                </select>

                <button
                class="button primary"
                >
                تغییر
                </button>

            </form>

        </div>

        """


    content = f"""

    <section class="container section">

        <h1>
            ⚙️ پنل مدیریت
        </h1>


        <div class="admin-grid">


            <div class="box">

                <h2>
                    ➕ افزودن محصول
                </h2>

                <form
                method="post"
                action="/admin/product/add"
                >

                    <input
                    name="name"
                    placeholder="نام محصول"
                    required
                    >

                    <input
                    name="brand"
                    placeholder="برند"
                    required
                    >

                    <input
                    name="price"
                    type="number"
                    placeholder="قیمت"
                    required
                    >

                    <input
                    name="old_price"
                    type="number"
                    placeholder="قیمت قبلی"
                    >

                    <input
                    name="storage"
                    placeholder="حافظه"
                    >

                    <input
                    name="stock"
                    type="number"
                    placeholder="موجودی"
                    >

                    <input
                    name="image"
                    placeholder="لینک تصویر"
                    >

                    <textarea
                    name="description"
                    placeholder="توضیحات"
                    ></textarea>

                    <button
                    class="button primary"
                    >
                    افزودن محصول
                    </button>

                </form>

            </div>


            <div class="box">

                <h2>
                    📱 محصولات
                </h2>

                {products_html}

            </div>

        </div>


        <div class="box">

            <h2>
                🧾 سفارش‌ها
            </h2>

            {orders_html}

        </div>

    </section>

    """

    return page(
        "پنل مدیریت",
        content
    )


# =========================================================
# ADD ADMIN PRODUCT
# =========================================================

@app.post("/admin/product/add")
def admin_add_product():

    name = request.form["name"]

    brand = request.form["brand"]

    price = int(
        request.form["price"]
    )

    old_price = int(
        request.form.get(
            "old_price",
            0
        ) or 0
    )

    storage = request.form.get(
        "storage",
        "128GB"
    )

    stock = int(
        request.form.get(
            "stock",
            10
        ) or 10
    )

    image = request.form.get(
        "image",
        ""
    )

    description = request.form.get(
        "description",
        ""
    )

    db = get_db()

    db.execute(
        """
        INSERT INTO products
        (
            name,
            brand,
            price,
            old_price,
            storage,
            stock,
            image,
            description
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            name,
            brand,
            price,
            old_price,
            storage,
            stock,
            image,
            description
        )
    )

    db.commit()

    db.close()

    return redirect("/admin")


# =========================================================
# DELETE PRODUCT
# =========================================================

@app.post("/admin/product/delete")
def admin_delete_product():

    product_id = int(
        request.form["product_id"]
    )

    db = get_db()

    db.execute(
        "DELETE FROM products WHERE id=?",
        (product_id,)
    )

    db.commit()

    db.close()

    return redirect("/admin")


# =========================================================
# UPDATE ORDER
# =========================================================

@app.post("/admin/order/status")
def admin_order_status():

    order_id = int(
        request.form["order_id"]
    )

    status = request.form["status"]

    db = get_db()

    db.execute(
        """
        UPDATE orders
        SET status=?
        WHERE id=?
        """,
        (
            status,
            order_id
        )
    )

    db.commit()

    db.close()

    return redirect("/admin")


# =========================================================
# API
# =========================================================

@app.route("/api/products")
def api_products():

    db = get_db()

    products = db.execute(
        "SELECT * FROM products"
    ).fetchall()

    db.close()

    return jsonify([
        dict(p)
        for p in products
    ])


@app.route("/api/products/<int:product_id>")
def api_product(product_id):

    db = get_db()

    product = db.execute(
        """
        SELECT *
        FROM products
        WHERE id=?
        """,
        (product_id,)
    ).fetchone()

    db.close()

    if not product:

        return jsonify({
            "error": "Product not found"
        }), 404

    return jsonify(
        dict(product)
    )


# =========================================================
# START
# =========================================================

if __name__ == "__main__":

    init_db()

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )