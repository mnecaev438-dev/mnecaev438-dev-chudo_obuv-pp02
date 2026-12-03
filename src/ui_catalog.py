import tkinter as tk
from tkinter import ttk
from services import add_to_cart, get_categories, get_products
from ui_helpers import show_error, show_info
from ui_product import ProductWindow


class CatalogFrame(ttk.Frame):
    def __init__(self, parent: tk.Misc, user: dict, on_cart_updated) -> None:
        super().__init__(parent, padding=12)
        self.user = user
        self.on_cart_updated = on_cart_updated
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        filter_bar = ttk.Frame(self)
        filter_bar.pack(fill="x", pady=(0, 10))

        ttk.Label(filter_bar, text="Категория:").pack(side="left")
        self.category_var = tk.StringVar(value="Все")
        self.category_combo = ttk.Combobox(
            filter_bar,
            textvariable=self.category_var,
            values=get_categories(),
            state="readonly",
            width=16,
        )
        self.category_combo.pack(side="left", padx=(6, 14))
        self.category_combo.bind("<<ComboboxSelected>>", lambda _e: self.refresh())

        ttk.Label(filter_bar, text="Поиск:").pack(side="left")
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(filter_bar, textvariable=self.search_var, width=24)
        search_entry.pack(side="left", padx=(6, 8))
        search_entry.bind("<Return>", lambda _e: self.refresh())

        ttk.Button(filter_bar, text="Найти", command=self.refresh).pack(side="left")

        columns = ("id", "title", "category", "brand", "size", "price", "stock")
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=13)
        headings = {
            "id": ("ID", 45),
            "title": ("Название", 190),
            "category": ("Категория", 110),
            "brand": ("Бренд", 100),
            "size": ("Размер", 65),
            "price": ("Цена, ₽", 90),
            "stock": ("Остаток", 75),
        }
        for col, (text, width) in headings.items():
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor="center" if col in ("id", "size", "stock") else "w")

        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", lambda _e: self._open_selected())

        actions = ttk.Frame(self)
        actions.pack(fill="x", pady=(10, 0))
        ttk.Button(actions, text="Открыть карточку", command=self._open_selected).pack(side="left")
        ttk.Button(actions, text="Быстро в корзину (+1)", command=self._quick_add).pack(side="left", padx=8)

    def refresh(self) -> None:
        self.category_combo["values"] = get_categories()
        for row_id in self.tree.get_children():
            self.tree.delete(row_id)

        products = get_products(self.category_var.get(), self.search_var.get())
        for p in products:
            self.tree.insert(
                "",
                "end",
                iid=str(p["id"]),
                values=(
                    p["id"],
                    p["title"],
                    p["category"],
                    p["brand"],
                    p["size"],
                    f"{p['price']:.2f}",
                    p["stock"],
                ),
            )

    def _selected_product_id(self) -> int | None:
        sel = self.tree.selection()
        if not sel:
            show_error("Внимание", "Выберите товар в списке.")
            return None
        return int(sel[0])

    def _open_selected(self) -> None:
        pid = self._selected_product_id()
        if pid is not None:
            ProductWindow(self, self.user, pid, self._after_cart_change)

    def _quick_add(self) -> None:
        pid = self._selected_product_id()
        if pid is None:
            return
        ok, msg = add_to_cart(self.user["id"], pid, 1)
        if ok:
            show_info("Корзина", msg)
            self._after_cart_change()
        else:
            show_error("Ошибка", msg)

    def _after_cart_change(self) -> None:
        self.refresh()
        self.on_cart_updated()