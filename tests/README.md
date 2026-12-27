# Тестирование (Tests)

В проекте используется фреймворк **Pytest** для модульного и интеграционного тестирования.

## Запуск тестов

Убедитесь, что у вас установлены зависимости для разработки:

```bash
pip install -r requirements-dev.txt
```

Для тестов должна быть запущена MongoDB (используется отдельная БД `gourmet_test_db`, она очищается до и после прогона). Запустите тесты из корневой директории:

```bash
pytest
```

Для более подробного вывода (с указанием каждого теста):

```bash
pytest -v
```

UI-тесты запускаются в offscreen-режиме (`QT_QPA_PLATFORM=offscreen` выставляется в `conftest.py`) и не требуют видимого окна.

## Структура тестов

- `conftest.py` — фикстуры (тестовая БД `gourmet_test_db`, индексы, очистка коллекций, `Session.logout()`, сброс сравнения, `qapp` для PyQt, моки пользователей/товаров/администратора).
- `test_*_model.py` — тесты CRUD-операций для всех коллекций.
- `test_auth_controller.py` / `test_profile_controller.py` / `test_product_controller.py` / `test_review_controller.py` / `test_admin_controller.py` / `test_cart_controller.py` / `test_compare_controller.py` / `test_price_controller.py` / `test_import_controller.py` — бизнес-логика контроллеров, права доступа, каскады, статистика, валидации.
- `test_session.py` — жизненный цикл сессии и `Session.refresh()`.
- `test_composition_analyzer.py` — парсер состава (E-добавки, аллергены).
- `test_openfoodfacts_parser.py` — парсер OpenFoodFacts (с использованием `unittest.mock` для эмуляции ответов сети).
- `test_image_utils.py` — сохранение/разрешение аватаров и путей к изображениям.
- `test_ui_widgets.py` — offscreen-тесты `PriceChart`, `ReviewWidget`, `ProductWindow`, `ProfileWindow`, `MainWindow`.
- `test_seed.py` — наполнение БД (категории, товары, история цен, очистка при re-seed).
- `test_docker_config.py` — контракт Docker-файлов и валидность `docker compose config`.
- `test_security.py` / `test_validators.py` — тесты утилит.

Всего **167 тестов**. Все они должны проходить перед отправкой Pull Request.
