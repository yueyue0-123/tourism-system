# Django backend туристической информационной системы

Django-проект для разрабатываемого приложения **«Туристическая информационная
система»** (godss). Реализованы модели предметной области, страницы с
настоящими шаблонами, регистрация, вход и разграничение доступа к личному
кабинету.

## Расположение проекта в репозитории

| Параметр | Значение |
| --- | --- |
| Репозиторий | [yueyue0-123/tourism-system](https://github.com/yueyue0-123/tourism-system) |
| Каталог проекта | `backend/` |
| Ссылка на каталог | https://github.com/yueyue0-123/tourism-system/tree/master/backend |
| Ветка | `master` |
| Документ о проекте | [`reports/Описание_проекта_GitHub.docx`](reports/Описание_проекта_GitHub.docx) |

Проект находится в каталоге `backend/` репозитория `tourism-system`.
Отдельный документ с описанием расположения, ссылками и скриншотами —
[`reports/Описание_проекта_GitHub.docx`](reports/Описание_проекта_GitHub.docx).

## Связь с предыдущими шестью лабораторными работами

Проект продолжает единую предметную область и основную сущность **Scenic** из
лабораторных работ 1–6: используются те же 9 достопримечательностей, категории
и туристическая тематика. Наработки шести работ (HTTP-запросы, FastAPI,
Django API, ORM, шаблоны, аутентификация) собраны в один развиваемый
Django-backend и немного оптимизированы: общая схема данных, единые шаблоны и
навигация, реальные пользователи, демо-данные, тесты и Git.

## Что реализовано

- Django-проект `config` и приложение `tourism`;
- модели: пользователь, категории и достопримечательности, билеты, заказы,
  платежи, проживание и отзывы, путеводители, комментарии, избранное;
- формы: регистрация, вход, профиль, создание/редактирование путеводителя,
  бронирование билета, оплата;
- страницы: главная, каталог и карточка достопримечательности, билеты,
  бронирование, заказы, оплата, проживание, путеводители, избранное, профиль;
- аутентификация: регистрация, вход, выход, защита страниц личного кабинета;
- роли: USER и ADMIN, административная панель Django для управления данными;
- демонстрационные данные и пользователи;
- список страниц с адресами и описаниями — в **[PAGES.md](PAGES.md)**;
- презентация и доклад — в [`presentation/`](presentation/);
- три отчёта — в [`reports/`](reports/);
- тесты — в `tourism/tests.py` (13 проверок).

## Материалы для сдачи

| Материал | Файл |
| --- | --- |
| Отчёт «Модели приложения» | [`reports/Отчет_Модели_приложения.docx`](reports/Отчет_Модели_приложения.docx) |
| Отчёт «Шаблоны страниц приложения» | [`reports/Отчет_Шаблоны_страниц.docx`](reports/Отчет_Шаблоны_страниц.docx) |
| Отчёт «Пользователи приложения» | [`reports/Отчет_Пользователи_приложения.docx`](reports/Отчет_Пользователи_приложения.docx) |
| Презентация | [`presentation/Презентация_Туристическая_ИС.pptx`](presentation/Презентация_Туристическая_ИС.pptx) |
| Доклад к презентации | [`presentation/Доклад_к_презентации.md`](presentation/Доклад_к_презентации.md) |
| Документ о проекте в GitHub | [`reports/Описание_проекта_GitHub.docx`](reports/Описание_проекта_GitHub.docx) |

## Скриншоты приложения

Все 14 скриншотов находятся в каталоге
[`presentation/screenshots/`](presentation/screenshots/). Ниже показаны
страницы работающего приложения.

| Главная | Достопримечательности |
| --- | --- |
| ![Главная](presentation/screenshots/01_home.png) | ![Каталог достопримечательностей](presentation/screenshots/02_scenic_list.png) |

| Карточка объекта | Билеты |
| --- | --- |
| ![Карточка достопримечательности](presentation/screenshots/03_scenic_detail.png) | ![Билеты](presentation/screenshots/04_tickets.png) |

| Бронирование билета | Путеводители |
| --- | --- |
| ![Бронирование билета](presentation/screenshots/09_booking.png) | ![Путеводители](presentation/screenshots/05_guides.png) |

| Страница путеводителя | Вход |
| --- | --- |
| ![Страница путеводителя](presentation/screenshots/12_guide_detail.png) | ![Вход](presentation/screenshots/06_login.png) |

| Регистрация | Личный кабинет |
| --- | --- |
| ![Регистрация](presentation/screenshots/11_register.png) | ![Личный кабинет](presentation/screenshots/07_profile.png) |

| Мои заказы | Избранное |
| --- | --- |
| ![Мои заказы](presentation/screenshots/08_orders.png) | ![Избранное](presentation/screenshots/10_collection.png) |

| Административная панель | Достопримечательности в админке |
| --- | --- |
| ![Административная панель](presentation/screenshots/13_admin.png) | ![Достопримечательности в админке](presentation/screenshots/14_admin_scenic.png) |

## Демонстрационные пользователи

| Логин | Пароль | Роль |
| --- | --- | --- |
| `admin` | `admin12345` | администратор, доступ к `/admin/` |
| `user` | `user12345` | пользователь (заказы, путеводители, избранное) |
| `traveler` | `traveler12345` | пользователь |

После запуска доступны: каталог из 9 достопримечательностей, 12 билетов,
9 объектов проживания, 3 путеводителя, комментарии и один оплаченный заказ.

## Структура

```text
backend/
├── manage.py
├── requirements.txt
├── README.md
├── PAGES.md
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
└── tourism/
    ├── admin.py
    ├── models.py
    ├── forms.py
    ├── views.py
    ├── urls.py
    ├── tests.py
    ├── management/commands/seed_demo.py
    ├── migrations/
    ├── static/tourism/style.css
    └── templates/tourism/
        ├── base.html
        ├── home.html
        ├── scenic_list.html
        ├── scenic_detail.html
        ├── ticket_list.html
        ├── ticket_booking.html
        ├── order_list.html
        ├── payment.html
        ├── payment_result.html
        ├── payment_failed.html
        ├── accommodation_list.html
        ├── accommodation_detail.html
        ├── guide_list.html
        ├── guide_detail.html
        ├── guide_form.html
        ├── my_guide_list.html
        ├── collection.html
        ├── profile.html
        ├── login.html
        └── register.html
```

## Запуск

```bash
cd backend
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Приложение откроется по адресу <http://127.0.0.1:8000/>.
Список страниц: [PAGES.md](PAGES.md). Презентация:
[`presentation/Презентация_Туристическая_ИС.pptx`](presentation/Презентация_Туристическая_ИС.pptx).

## Проверка

```bash
python manage.py check
python manage.py test tourism
```

## Git

Проект выложен в репозиторий
[`yueyue0-123/tourism-system`](https://github.com/yueyue0-123/tourism-system)
в каталоге `backend/`.
