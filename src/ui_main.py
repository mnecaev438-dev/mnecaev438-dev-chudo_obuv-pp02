import tkinter as tk
from tkinter import ttk
from ui_cart import CartFrame
from ui_catalog import CatalogFrame
from ui_login import LoginFrame
from ui_orders import OrdersFrame


class MainApp(tk.Tk):
    def __init__(self, title: str) -> None:
        super().__init__()
        self.title(title)
        self.geometry("760x520")
        self.user: dict | None = None
        self._show_login()

    def _clear_window(self) -> None:
        for widget in self.winfo_children():
            widget.destroy()

    def _show_login(self) -> None:
        self._clear_window()
        login_frame = LoginFrame(self, on_login_success=self._show_workspace)
        login_frame.pack(expand=True)

    def _show_workspace(self, user: dict) -> None:
        self.user = user
        self._clear_window()

        header = ttk.Frame(self, padding=(12, 8))
        header.pack(fill="x")
        ttk.Label(
            header,
            text=f"Пользователь: {user['full_name']} ({user['role']})",
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left")
        ttk.Button(header, text="Выйти", command=self._show_login).pack(side="right")

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        self.orders_tab = OrdersFrame(notebook, user)
        self.cart_tab = CartFrame(notebook, user, on_order_created=self._on_order_created)
        self.catalog_tab = CatalogFrame(notebook, user, on_cart_updated=self.cart_tab.refresh)

        notebook.add(self.catalog_tab, text="Каталог")
        notebook.add(self.cart_tab, text="Корзина")
        notebook.add(self.orders_tab, text="Заказы")

    def _on_order_created(self) -> None:
        self.catalog_tab.refresh()
        self.orders_tab.refresh()