import tkinter as tk
from tkinter import ttk
from services import get_order_items, get_orders


class OrdersFrame(ttk.Frame):
    def __init__(self, parent: tk.Misc, user: dict) -> None:
        super().__init__(parent, padding=12)
        self.user = user
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        ttk.Label(self, text="Мои заказы", font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 6))

        order_cols = ("id", "created_at", "status", "total")
        self.orders_tree = ttk.Treeview(self, columns=order_cols, show="headings", height=6)
        for col, text, w in [
            ("id", "№ заказа", 80),
            ("created_at", "Дата создания", 180),
            ("status", "Статус", 120),
            ("total", "Сумма, ₽", 110),
        ]:
            self.orders_tree.heading(col, text=text)
            self.orders_tree.column(col, width=w, anchor="center")
        self.orders_tree.pack(fill="x")
        self.orders_tree.bind("<<TreeviewSelect>>", lambda _e: self._load_items())

        ttk.Label(self, text="Состав заказа", font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(12, 6))

        item_cols = ("title", "price", "qty", "subtotal")
        self.items_tree = ttk.Treeview(self, columns=item_cols, show="headings", height=6)
        for col, text, w in [
            ("title", "Товар", 240),
            ("price", "Цена, ₽", 90),
            ("qty", "Кол-во", 70),
            ("subtotal", "Сумма, ₽", 100),
        ]:
            self.items_tree.heading(col, text=text)
            self.items_tree.column(col, width=w, anchor="center" if col != "title" else "w")
        self.items_tree.pack(fill="both", expand=True)

    def refresh(self) -> None:
        for row_id in self.orders_tree.get_children():
            self.orders_tree.delete(row_id)
        for row_id in self.items_tree.get_children():
            self.items_tree.delete(row_id)

        for order in get_orders(self.user["id"]):
            self.orders_tree.insert(
                "",
                "end",
                iid=str(order["id"]),
                values=(
                    order["id"],
                    order["created_at"],
                    order["status"],
                    f"{order['total_amount']:.2f}",
                ),
            )

    def _load_items(self) -> None:
        for row_id in self.items_tree.get_children():
            self.items_tree.delete(row_id)
        sel = self.orders_tree.selection()
        if not sel:
            return
        for item in get_order_items(int(sel[0])):
            self.items_tree.insert(
                "",
                "end",
                values=(
                    item["title_snapshot"],
                    f"{item['price_snapshot']:.2f}",
                    item["quantity"],
                    f"{item['subtotal']:.2f}",
                ),
            )