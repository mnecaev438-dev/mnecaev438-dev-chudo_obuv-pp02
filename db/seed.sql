INSERT OR IGNORE INTO users (id, username, password_hash, full_name, role) VALUES
(1, 'user1', '03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4', 'Иван Петров', 'customer'),
(2, 'admin', '03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4', 'Администратор', 'admin');

INSERT OR IGNORE INTO products (id, title, category, brand, size, price, stock, description, image_path) VALUES
(1, 'Кроссовки Air Step', 'Кроссовки', 'StepPro', 42, 4590.00, 12, 'Лёгкие повседневные кроссовки с амортизирующей подошвой.', 'resources/picture.png'),
(2, 'Ботинки Chelsea Classic', 'Ботинки', 'NordWalk', 43, 6890.00, 7, 'Классические ботинки челси из гладкой экокожи для демисезона.', 'resources/picture.png'),
(3, 'Туфли Loafer Soft', 'Туфли', 'Elegance', 39, 3990.00, 9, 'Мягкие лоферы для офиса и прогулок.', 'resources/picture.png'),
(4, 'Сандалии Trek Sand', 'Сандалии', 'TerraGo', 41, 2790.00, 15, 'Открытые сандалии с регулируемыми ремешками.', 'resources/picture.png'),
(5, 'Кеды Street Low', 'Кеды', 'UrbanFit', 40, 3290.00, 5, 'Низкие текстильные кеды на резиновой подошве.', 'resources/picture.png');