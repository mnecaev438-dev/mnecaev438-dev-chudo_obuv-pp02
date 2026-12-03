import tkinter as tk
from tkinter import ttk
from services import checkout_order, get_cart_items, remove_from_cart
from ui_helpers import show_error, show_info


class CartFrame(ttk.Frame):
    def __init__(self, parent: tk.Misc, user: dict, on_order_created) -> None:
        super().__init__(parent, padding=12)
        self.user = user
        self.on_order_created = on_order_created
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        columns = ("id", "title", "brand", "size", "price", "qty", "subtotal")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=12)
        headers = {
            "id": ("№", 45),
            "title": ("Товар", 200),
            "brand": ("Бренд", 100),
            "size": ("Размер", 65),
            "price": ("Цена, ₽", 85),
            "qty": ("Кол-во", 65),
            "subtotal": ("Сумма, ₽", 95),
        }
        for col, (text, width) in headers.items():
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor="center" if col in ("id", "size", "qty") else "w")
        self.tree.pack(fill="both", expand=True)

        bottom = ttk.Frame(self)
        bottom.pack(fill="x", pady=(10, 0))

        self.total_label = ttk.Label(bottom, text="Итого: 0.00 ₽", font=("Segoe UI", 12, "bold"))
        self.total_label.pack(side="left")

        ttk.Button(bottom, text="Оформить заказ", command=self._checkout).pack(side="right")
        ttk.Button(bottom, text="Удалить позицию", command=self._remove).pack(side="right", padx=(0, 8))

    def refresh(self) -> None:
        for row_id in self.tree.get_children():
            self.tree.delete(row_id)

        items = get_cart_items(self.user["id"])
        total = 0.0
        for item in items:
            total += float(item["subtotal"])
            self.tree.insert(
                "",
                "end",
                iid=str(item["cart_item_id"]),
                values=(
                    item["cart_item_id"],
                    item["title"],
                    item["brand"],
                    item["size"],
                    f"{item['price']:.2f}",
                    item["quantity"],
                    f"{item['subtotal']:.2f}",
                ),
            )
        self.total_label.config(text=f"Итого: {total:.2f} ₽")

    def _remove(self) -> None:
        sel = self.tree.selection()
        if not sel:
            show_error("Внимание", "Выберите позицию в корзине.")
            return
        remove_from_cart(int(sel[0]), self.user["id"])
        self.refresh()

    def _checkout(self) -> None:
        ok, msg = checkout_order(self.user["id"])
        if ok:
            show_info("Заказ оформлен", msg)
            self.refresh()
            self.on_order_created()
        else:
            show_error("Ошибка оформления", msg)