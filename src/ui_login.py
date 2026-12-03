import tkinter as tk
from tkinter import ttk
from services import authenticate_user
from ui_helpers import show_error


class LoginFrame(ttk.Frame):
    def __init__(self, parent: tk.Misc, on_login_success) -> None:
        super().__init__(parent, padding=24)
        self.on_login_success = on_login_success
        self._build_ui()

    def _build_ui(self) -> None:
        ttk.Label(self, text="Вход в систему", font=("Segoe UI", 16, "bold")).pack(pady=(0, 16))

        ttk.Label(self, text="Логин:").pack(anchor="w")
        self.username_var = tk.StringVar(value="user1")
        ttk.Entry(self, textvariable=self.username_var, width=32).pack(pady=(0, 10))

        ttk.Label(self, text="Пароль:").pack(anchor="w")
        self.password_var = tk.StringVar(value="1234")
        ttk.Entry(self, textvariable=self.password_var, show="*", width=32).pack(pady=(0, 16))

        ttk.Button(self, text="Войти", command=self._handle_login).pack(fill="x")
        ttk.Label(
            self,
            text="Тестовый аккаунт: user1 / 1234 (или admin / 1234)",
            foreground="gray",
        ).pack(pady=(12, 0))

    def _handle_login(self) -> None:
        user = authenticate_user(self.username_var.get(), self.password_var.get())
        if not user:
            show_error("Ошибка входа", "Неверный логин или пароль.")
            return
        self.on_login_success(user)