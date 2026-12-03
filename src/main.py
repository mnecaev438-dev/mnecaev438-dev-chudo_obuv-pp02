import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from config import APP_TITLE
from setup_db import init_database
from ui_main import MainApp


def main() -> None:
    init_database()
    app = MainApp(title=APP_TITLE)
    app.mainloop()


if __name__ == "__main__":
    main()