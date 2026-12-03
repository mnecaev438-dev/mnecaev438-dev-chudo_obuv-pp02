import tkinter as tk
from tkinter import ttk
from services import add_to_cart, get_product_by_id
from ui_helpers import load_photo, show_error, show_info


class ProductWindow(tk.Toplevel):
    def __init__(self, parent: tk.Misc, user: dict, product_id: int, on_cart_updated) -> None:
        super().__init__(parent)
        self.user = user
        self.product_id = product_id
        self.on_cart_updated = on_cart_updated
        self.photo: tk.PhotoImage | None = None

        self.title("Карточка товара")
        self.geometry("440x360")
        self.resizable(False, False)

        product = get_product_by_id(product_id)
        if not product:
            show_error("Ошибка", "Товар не найден.")
            self.destroy()
            return

        self._build_ui(product)

    def _build_ui(self, product: dict) -> None:
        container = ttk.Frame(self, padding=16)
        container.pack(fill="both", expand=True)

        top_row = ttk.Frame(container)
        top_row.pack(fill="x")

        self.photo = load_photo(product.get("image_path", ""), 120, 120)
        if self.photo:
            ttk.Label(top_row, image=self.photo).pack(side="left", padx=(0, 14))

        info = ttk.Frame(top_row)
        info.pack(side="left", fill="both", expand=True)
        ttk.Label(info, text=product["title"], font=("Segoe UI", 14, "bold")).pack(anchor="w")
        ttk.Label(info, text=f"Бренд: {product['brand']}").pack(anchor="w", pady=(4, 0))
        ttk.Label(info, text=f"Категория: {product['category']}").pack(anchor="w")
        ttk.Label(info, text=f"Размер: {product['size']}").pack(anchor="w")
        ttk.Label(info, text=f"Цена: {product['price']:.2f} ₽", font=("Segoe UI", 11, "bold")).pack(
            anchor="w", pady=(6, 0)
        )
        ttk.Label(info, text=f"В наличии: {product['stock']} шт.").pack(anchor="w")

        ttk.Label(container, text="Описание:", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(14, 4))
        ttk.Label(container, text=product["description"], wraplength=400).pack(anchor="w")

        qty_row = ttk.Frame(container)
        qty_row.pack(fill="x", pady=(18, 0))
        ttk.Label(qty_row, text="Количество:").pack(side="left")

        self.qty_var = tk.IntVar(value=1)
        ttk.Spinbox(
            qty_row,
            from_=1,
            to=max(1, product["stock"]),
            textvariable=self.qty_var,
            width=6,
        ).pack(side="left", padx=8)

        ttk.Button(qty_row, text="В корзину", command=self._add).pack(side="right")

    def _add(self) -> None:
        ok, msg = add_to_cart(self.user["id"], self.product_id, int(self.qty_var.get()))
        if ok:
            show_info("Корзина", msg)
            self.on_cart_updated()
            self.destroy()
        else:
            show_error("Не удалось добавить", msg)