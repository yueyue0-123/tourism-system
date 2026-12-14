# Django backend туристической информационной системы

Django-проект для разрабатываемого приложения **«Туристическая информационная
система»** (godss). На текущем этапе создан каркас проекта: список страниц,
описанные маршруты и прототипы представлений.

## Что уже сделано

- Django-проект `config` с приложением `tourism`;
- 20 прототипов представлений и 21 пользовательский маршрут (создание и
  редактирование путеводителя используют один прототип с двумя адресами);
- страницы сгруппированы на основные, личный кабинет и встроенную
  административную панель;
- описание маршрутов с комментариями — в `tourism/urls.py`;
- прототипы представлений — в `tourism/views.py`;
- общие шаблоны `base.html`, `home.html`, `placeholder.html` и стили;
- список страниц с адресами и описаниями — в **[PAGES.md](PAGES.md)**;
- базовые тесты маршрутов и шаблонов — в `tourism/tests.py`.

На этом этапе нет моделей предметной области, форм, реальной аутентификации
и бизнес-логики: страницы возвращают описание планируемой функциональности.
Ограничения доступа зафиксированы в списке страниц как план.

## Структура

```text
backend/
├── manage.py
├── requirements.txt
├── PAGES.md
├── README.md
├── config/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
└── tourism/
    ├── __init__.py
    ├── apps.py
    ├── urls.py
    ├── views.py
    ├── tests.py
    ├── static/tourism/style.css
    └── templates/tourism/
        ├── base.html
        ├── home.html
        └── placeholder.html
```

## Запуск

```bash
cd backend
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Приложение откроется по адресу <http://127.0.0.1:8000/>.
Страница списка страниц: [PAGES.md](PAGES.md).

## Проверка

```bash
python manage.py check
python manage.py test tourism
```

## Git

Проект выложен в репозиторий
[`yueyue0-123/tourism-system`](https://github.com/yueyue0-123/tourism-system)
в каталоге `backend/`.
