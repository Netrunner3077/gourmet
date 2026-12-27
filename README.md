# Гурман (Gourmet)

![Python](https://img.shields.io/badge/python-3.12%2B%20(tested%203.15)-3776AB?logo=python&logoColor=white)
![PyQt5](https://img.shields.io/badge/PyQt5-5.15.11-41CD52?logo=qt&logoColor=white)
![MongoDB](https://img.shields.io/badge/MongoDB-6.0-47A248?logo=mongodb&logoColor=white)
![Tests](https://img.shields.io/badge/tests-167%20passed-brightgreen)
![License](https://img.shields.io/badge/license-MIT-blue)

## Что это за проект?

**Гурман** — десктопное приложение для оценки продуктов питания, ведения независимых отзывов и выбора качественных товаров на Python (PyQt5) с подключением к базе данных MongoDB. Приложение помогает узнать состав продукта, прочитать реальные отзывы пользователей, отследить динамику цен и получить автоматический анализ на наличие вредных добавок и аллергенов, а не полагаться на маркетинг производителей.

## Зачем он нужен?

Пользователи часто сталкиваются с проблемой: в магазине много товаров, но непонятно, какие из них действительно качественные. Приложение решает эту проблему:

- Показывает **реальные отзывы** и оценки от других покупателей.
- Проводит **автоматический анализ состава** (выявляет вредные E-добавки и аллергены).
- Отображает **графики истории цен** с выбором периода и добавлением новых точек.
- Позволяет **сравнивать** товары по ключевым характеристикам.

## Основные возможности

- **Каталог продуктов**: поиск по названию/бренду, фильтрация по категориям, карточки товаров с рейтингом и бейджем риска.
- **Система рейтинга и отзывов**: оценка по 5-звёздочной шкале, лайки, дизлайки, комментарии к отзывам; удаление своих отзывов (и модерация администратором).
- **Анализ состава**: автоматическое определение вредных пищевых добавок (E-номера) и аллергенов на основе встроенных справочников `resources/data/additives.json` и `allergens.json`.
- **История цен**: график изменения цен (периоды 7 / 30 / 90 дней / всё время), статистика (минимум, максимум, средняя, динамика), добавление новой точки цены с магазином.
- **Избранное и корзина**: сохранение понравившихся товаров, список покупок с количеством и суммой.
- **Сравнение**: side-by-side сравнение от 2 до 4 товаров по ключевым характеристикам.
- **Личный кабинет**: смена аватара и логина, статистика активности, избранное, мои отзывы, мои комментарии, смена пароля.
- **Админ-панель**: управление товарами и категориями (с иерархией), пользователями, модерация отзывов.
- **Интеграция с OpenFoodFacts**: импорт товаров по названию или штрихкоду с загрузкой изображений.

## Скриншоты

| Каталог | Страница товара | Окно входа |
|---|---|---|
| ![Каталог](docs/screenshots/main.png) | ![Страница товара](docs/screenshots/product.png) | ![Окно входа](docs/screenshots/login.png) |

## Технологический стек

- **Язык**: Python 3.12+ (проект разрабатывается и тестируется на Python 3.15)
- **UI-фреймворк**: PyQt5 5.15.11
- **База данных**: MongoDB 6.0+ (NoSQL, документоориентированная)
- **Драйвер БД**: PyMongo
- **Безопасность**: Bcrypt (хеширование паролей)
- **Графики**: Matplotlib
- **Обработка изображений**: Pillow
- **HTTP/API**: Requests (OpenFoodFacts API)
- **Конфигурация**: python-dotenv
- **Тестирование**: Pytest (167 автотестов)

## Архитектура проекта

Проект построен по паттерну, близкому к **MVC (Model-View-Controller)**:

```text
gourmet/
├── main.py                       # Точка входа, AppCoordinator, загрузка QSS и иконки
├── config.py                     # Конфигурация, пути к ресурсам (включая frozen-режим)
├── seed.py                       # Наполнение БД: категории, товары, история цен
├── pytest.ini
├── requirements.txt
├── requirements-dev.txt
├── Dockerfile                    # Образ приложения (Python 3.15 + X11/XCB-библиотеки)
├── compose.yaml                  # app + MongoDB (healthcheck, volume)
├── .dockerignore
├── .env.example                  # Пример локальных настроек (MONGO_URI, DB_NAME)
├── .gitignore
├── LICENSE                       # MIT
├── README.md
├── CHANGELOG.md
├── Gourmet.spec                  # SPEC для сборки .exe через PyInstaller
├── docs/
│   └── screenshots/              # Скриншоты интерфейса для README
│
├── controllers/                  # Бизнес-логика (связующее звено)
│   ├── __init__.py
│   ├── admin_controller.py       # CRUD, модерация, права админа, каскады
│   ├── auth_controller.py        # Регистрация, вход, выход
│   ├── cart_controller.py
│   ├── compare_controller.py
│   ├── import_controller.py      # Импорт OpenFoodFacts
│   ├── price_controller.py
│   ├── product_controller.py
│   ├── profile_controller.py
│   ├── review_controller.py
│   ├── stats_helpers.py
│   └── README.md
│
├── models/                       # Работа с MongoDB (CRUD-операции)
│   ├── __init__.py
│   ├── database.py               # Singleton MongoClient, индексы
│   ├── user_model.py
│   ├── product_model.py
│   ├── category_model.py
│   ├── review_model.py
│   ├── cart_model.py
│   ├── favorite_model.py
│   ├── price_history_model.py
│   └── README.md
│
├── utils/                        # Вспомогательные утилиты
│   ├── __init__.py
│   ├── composition_analyzer.py   # Анализ состава (E-добавки, аллергены, риск)
│   ├── image_utils.py            # Аватары, разрешение путей к изображениям
│   ├── openfoodfacts_parser.py   # Клиент OpenFoodFacts API
│   ├── security.py               # bcrypt
│   ├── session.py                # Сессия текущего пользователя
│   ├── time_utils.py             # utcnow() (naive UTC)
│   ├── ui_helpers.py
│   ├── validators.py
│   └── README.md
│
├── views/                        # Интерфейс на PyQt5
│   ├── __init__.py
│   ├── admin_window.py           # Админ-панель (товары, категории, пользователи, отзывы, импорт)
│   ├── cart_window.py
│   ├── compare_window.py
│   ├── favorites_window.py
│   ├── login_window.py
│   ├── main_window.py
│   ├── price_chart.py            # Встроенный график matplotlib
│   ├── product_card.py
│   ├── product_window.py         # Страница товара (рейтинг, отзывы, анализ, история цен)
│   ├── profile_window.py
│   ├── register_window.py
│   ├── review_widget.py
│   ├── widgets/
│   │   ├── __init__.py
│   │   └── star_rating.py
│   └── README.md
│
├── resources/
│   ├── data/
│   │   ├── additives.json
│   │   └── allergens.json
│   ├── images/
│   │   ├── avatars/              # Пользовательские аватары (генерируются)
│   │   └── products/
│   │       ├── bitter.jpg
│   │       ├── cheese.jpg
│   │       ├── chicken.jpg
│   │       ├── cottage_cheese.jpg
│   │       ├── good_kola.jpg
│   │       ├── kvas.jpg
│   │       ├── milk.jpg
│   │       ├── sausage.jpg
│   │       └── schnitzel.jpg
│   ├── styles/
│   │   └── style.qss
│   ├── icon.ico
│   └── README.md
│
└── tests/                        # Модульные и интеграционные тесты (pytest)
    ├── __init__.py
    ├── conftest.py
    ├── test_admin_controller.py
    ├── test_auth_controller.py
    ├── test_cart_controller.py
    ├── test_cart_model.py
    ├── test_category_model.py
    ├── test_compare_controller.py
    ├── test_composition_analyzer.py
    ├── test_docker_config.py
    ├── test_favorite_model.py
    ├── test_image_utils.py
    ├── test_import_controller.py
    ├── test_openfoodfacts_parser.py
    ├── test_price_controller.py
    ├── test_price_history_model.py
    ├── test_product_controller.py
    ├── test_product_model.py
    ├── test_profile_controller.py
    ├── test_review_controller.py
    ├── test_review_model.py
    ├── test_security.py
    ├── test_seed.py
    ├── test_session.py
    ├── test_ui_widgets.py
    ├── test_user_model.py
    ├── test_validators.py
    └── README.md
```

## Установка и запуск

1. **Требования:**
   - Python 3.12+ (рекомендуется 3.15, как в проекте и Docker-образе)
   - Установленный и запущенный сервер MongoDB (по умолчанию `mongodb://localhost:27017/`)

2. **Клонирование репозитория:**

   ```bash
   git clone https://github.com/Netrunner3077/gourmet.git
   cd gourmet
   ```

3. **Настройка окружения:**

   ```bash
   python -m venv .venv

   # Windows:
   .venv\Scripts\activate

   # Linux/Mac:
   source .venv/bin/activate
   ```

4. **Настройка переменных окружения:** скопируйте `.env.example` в `.env` (по умолчанию там локальный адрес `mongodb://localhost:27017/` и база `gourmet_db`).

5. **Установка зависимостей:**

   ```bash
   pip install -r requirements.txt
   ```

6. **Наполнение базы данных (опционально):**

   ```bash
   python seed.py
   ```

   Скрипт создаёт 3 категории, 9 товаров с изображениями и историю цен (~45 дней на товар). Повторный запуск очищает `categories`, `products`, `reviews`, `price_history`, `carts`, `favorites` (пользователи не удаляются).

7. **Запуск приложения:**

   ```bash
   python main.py
   ```

   MongoDB должна быть запущена до старта приложения, иначе будет выведена ошибка подключения.

8. **Тестирование:**

   ```bash
   pip install -r requirements-dev.txt
   pytest
   ```

   Для тестов нужна запущенная MongoDB: используется отдельная тестовая БД `gourmet_test_db`, которая очищается до и после прогона. Ожидаемый результат: **167 passed**.

> **Python 3.12+**: код использует синтаксис `X | None` (Python 3.10+), а закреплённые версии зависимостей (numpy 2.5.4, matplotlib 3.11.2 и др.) требуют Python 3.12+.

## Запуск через Docker (альтернативный способ)

Можно запустить приложение и базу данных в изолированных контейнерах. Это избавляет от необходимости устанавливать MongoDB и системные библиотеки вручную.

**Требования:**
- Docker Desktop (WSL2)
- X-сервер (например, [VcXsrv](https://sourceforge.net/projects/vcxsrv/)), если вы работаете на Windows.

**Настройка VcXsrv (XLaunch) на Windows:**
- запускать с галочкой **Disable access control** (или параметром `-ac`);
- для переключения раскладки клавиатуры внутри окна приложения добавьте в поле «Additional parameters for VcXsrv»:
  ```text
  -xkblayout us,ru -xkbvariant winkeys -xkboptions grp:alt_shift_toggle
  ```

**Инструкция:**
1. Соберите и запустите контейнеры в фоновом режиме (сервис `app` дождётся healthcheck сервиса `db`):
   ```bash
   docker compose up --build -d
   ```
2. Наполните базу данных начальными товарами и историей цен (выполняется один раз):
   ```bash
   docker compose exec app python seed.py
   ```
3. Перезапустите контейнер с приложением, чтобы открылось окно:
   ```bash
   docker compose restart app
   ```
   Логи: `docker compose logs -f app`.
4. Для остановки и удаления контейнеров используйте:
   ```bash
   docker compose down
   # Или если хотите очистить БД (volume):
   docker compose down -v
   ```

Данные MongoDB хранятся в volume `mongo_data`; исходники монтируются в `/app`.

## Как им пользоваться?

1. Зарегистрируйте нового пользователя.
2. Изучайте каталог товаров, используя поиск и фильтры по категориям.
3. Кликните на товар, чтобы увидеть состав, анализ добавок/аллергенов, рейтинг, отзывы и график истории цен; там же можно добавить новую точку цены.
4. Оставляйте оценки и отзывы, лайкайте и комментируйте отзывы других.
5. Добавляйте товары в Избранное, Корзину или Сравнение (до 4 товаров).
6. В профиле можно сменить аватар, логин и пароль, посмотреть статистику, свои отзывы и комментарии.
7. **(Для администраторов):** чтобы получить доступ к админ-панели, откройте MongoDB Compass, найдите свою запись в коллекции `users` и установите поле `is_admin: true`. После перезапуска приложения в меню появится пункт «Админ-панель» (товары, категории с иерархией, пользователи, отзывы, импорт из OpenFoodFacts).

## Сборка .exe (опционально, PyInstaller)

В репозитории есть `Gourmet.spec`. Сборку выполняйте из пути без кириллицы (например, `D:\gourmet`):

```bash
pip install -r requirements-dev.txt
pyinstaller Gourmet.spec
```

Результат — папочная сборка `dist/Gourmet/Gourmet.exe`. В frozen-режиме ресурсы читаются из `_MEIPASS`, а пользовательские аватары и импортированные изображения сохраняются в `%APPDATA%\Gourmet\resources\images`. `.env` можно положить рядом с `.exe`.

## Лицензия

Автор: Виктор Токарев (Victor Tokarev, GitHub: [Netrunner3077](https://github.com/Netrunner3077)).

Проект распространяется под лицензией **MIT** — см. файл [LICENSE](LICENSE).
