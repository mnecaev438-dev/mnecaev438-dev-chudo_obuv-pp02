import hashlib
from typing import Any
from db import get_connection


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def authenticate_user(username: str, password: str) -> dict[str, Any] | None:
    username_clean = username.strip()
    password_hash = hash_password(password)
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT id, username, full_name, role
            FROM users
            WHERE username = ? AND password_hash = ?
            """,
            (username_clean, password_hash),
        ).fetchone()
        return dict(row) if row else None


def get_categories() -> list[str]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT DISTINCT category FROM products ORDER BY category"
        ).fetchall()
        return ["Все"] + [r["category"] for r in rows]


def get_products(category: str = "Все", search: str = "") -> list[dict[str, Any]]:
    query = """
        SELECT id, title, category, brand, size, price, stock, description, image_path
        FROM products
        WHERE 1=1
    """
    params: list[Any] = []

    if category and category != "Все":
        query += " AND category = ?"
        params.append(category)

    if search.strip():
        query += " AND (LOWER(title) LIKE ? OR LOWER(brand) LIKE ?)"
        pattern = f"%{search.strip().lower()}%"
        params.extend([pattern, pattern])

    query += " ORDER BY id"

    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]


def get_product_by_id(product_id: int) -> dict[str, Any] | None:
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT id, title, category, brand, size, price, stock, description, image_path
            FROM products
            WHERE id = ?
            """,
            (product_id,),
        ).fetchone()
        return dict(row) if row else None


def add_to_cart(user_id: int, product_id: int, quantity: int = 1) -> tuple[bool, str]:
    if quantity <= 0:
        return False, "Количество должно быть больше нуля."

    with get_connection() as conn:
        product = conn.execute(
            "SELECT id, title, stock FROM products WHERE id = ?",
            (product_id,),
        ).fetchone()
        if not product:
            return False, "Товар не найден."

        cart_row = conn.execute(
            "SELECT id, quantity FROM cart_items WHERE user_id = ? AND product_id = ?",
            (user_id, product_id),
        ).fetchone()

        current_qty = cart_row["quantity"] if cart_row else 0
        new_qty = current_qty + quantity

        if new_qty > product["stock"]:
            return False, f"Недостаточно товара на складе (доступно: {product['stock']} шт.)."

        if cart_row:
            conn.execute(
                "UPDATE cart_items SET quantity = ? WHERE id = ?",
                (new_qty, cart_row["id"]),
            )
        else:
            conn.execute(
                "INSERT INTO cart_items (user_id, product_id, quantity) VALUES (?, ?, ?)",
                (user_id, product_id, quantity),
            )

        return True, f"Добавлено в корзину: {product['title']} ({quantity} шт.)."


def get_cart_items(user_id: int) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT
                ci.id AS cart_item_id,
                ci.product_id,
                ci.quantity,
                p.title,
                p.brand,
                p.size,
                p.price,
                p.stock,
                (ci.quantity * p.price) AS subtotal
            FROM cart_items ci
            JOIN products p ON p.id = ci.product_id
            WHERE ci.user_id = ?
            ORDER BY ci.id
            """,
            (user_id,),
        ).fetchall()
        return [dict(r) for r in rows]


def remove_from_cart(cart_item_id: int, user_id: int) -> None:
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM cart_items WHERE id = ? AND user_id = ?",
            (cart_item_id, user_id),
        )


def checkout_order(user_id: int) -> tuple[bool, str]:
    with get_connection() as conn:
        items = conn.execute(
            """
            SELECT
                ci.id AS cart_item_id,
                ci.product_id,
                ci.quantity,
                p.title,
                p.price,
                p.stock
            FROM cart_items ci
            JOIN products p ON p.id = ci.product_id
            WHERE ci.user_id = ?
            """,
            (user_id,),
        ).fetchall()

        if not items:
            return False, "Корзина пуста."

        for item in items:
            if item["quantity"] > item["stock"]:
                return False, f"Недостаточно остатков для «{item['title']}» (в наличии: {item['stock']})."

        total_amount = sum(item["quantity"] * item["price"] for item in items)

        cursor = conn.execute(
            "INSERT INTO orders (user_id, total_amount, status) VALUES (?, ?, 'Оформлен')",
            (user_id, total_amount),
        )
        order_id = cursor.lastrowid

        for item in items:
            conn.execute(
                """
                INSERT INTO order_items (order_id, product_id, title_snapshot, price_snapshot, quantity)
                VALUES (?, ?, ?, ?, ?)
                """,
                (order_id, item["product_id"], item["title"], item["price"], item["quantity"]),
            )
            conn.execute(
                "UPDATE products SET stock = stock - ? WHERE id = ?",
                (item["quantity"], item["product_id"]),
            )

        conn.execute("DELETE FROM cart_items WHERE user_id = ?", (user_id,))
        return True, f"Заказ №{order_id} оформлен на сумму {total_amount:.2f} ₽."


def get_orders(user_id: int) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, total_amount, status, created_at
            FROM orders
            WHERE user_id = ?
            ORDER BY id DESC
            """,
            (user_id,),
        ).fetchall()
        return [dict(r) for r in rows]


def get_order_items(order_id: int) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT title_snapshot, price_snapshot, quantity, (price_snapshot * quantity) AS subtotal
            FROM order_items
            WHERE order_id = ?
            ORDER BY id
            """,
            (order_id,),
        ).fetchall()
        return [dict(r) for r in rows]