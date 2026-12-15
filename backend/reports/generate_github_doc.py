# -*- coding: utf-8 -*-
"""
generate_github_doc.py — документ о размещении проекта в GitHub-репозитории.

Содержит:
    * расположение проекта в репозитории и ссылки;
    * краткое описание проекта;
    * перечень материалов в репозитории;
    * скриншоты страниц приложения;
    * команды запуска и демонстрационных пользователей.

Результат: reports/Описание_проекта_GitHub.docx

Запуск (из каталога backend):
    python reports/generate_github_doc.py
"""

from __future__ import annotations

from docx.oxml import OxmlElement
from docx.oxml.ns import qn

from generate_reports import (
    CENTER, JUSTIFY, REPORTS_DIR, SIZE_BODY, SIZE_SMALL, SIZE_TABLE,
    add_commands, add_figure, add_heading_block, add_table, add_title_page,
    blank, bullet, caption, heading, mkp, new_document, set_font,
)

REPO_URL = 'https://github.com/yueyue0-123/tourism-system'
FOLDER_URL = (
    'https://github.com/yueyue0-123/tourism-system/tree/master/backend')

SHOTS = [
    ('01_home.png', 'Главная страница'),
    ('02_scenic_list.png', 'Каталог достопримечательностей'),
    ('03_scenic_detail.png', 'Карточка достопримечательности'),
    ('04_tickets.png', 'Страница билетов'),
    ('09_booking.png', 'Бронирование билета'),
    ('05_guides.png', 'Каталог путеводителей'),
    ('12_guide_detail.png', 'Страница путеводителя'),
    ('06_login.png', 'Страница входа'),
    ('11_register.png', 'Страница регистрации'),
    ('07_profile.png', 'Личный кабинет'),
    ('08_orders.png', 'Мои заказы'),
    ('10_collection.png', 'Избранное'),
    ('13_admin.png', 'Административная панель Django'),
    ('14_admin_scenic.png', 'Достопримечательности в административной панели'),
]


def add_hyperlink(paragraph, url, text):
    """Добавляет кликабельную гиперссылку в абзац Word."""
    part = paragraph.part
    r_id = part.relate_to(
        url,
        'http://schemas.openxmlformats.org/officeDocument/2006/relationships/'
        'hyperlink',
        is_external=True,
    )
    hyperlink = OxmlElement('w:hyperlink')
    hyperlink.set(qn('r:id'), r_id)
    run = OxmlElement('w:r')
    rPr = OxmlElement('w:rPr')
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:ascii'), 'Times New Roman')
    rFonts.set(qn('w:hAnsi'), 'Times New Roman')
    rFonts.set(qn('w:eastAsia'), 'Times New Roman')
    rPr.append(rFonts)
    size = OxmlElement('w:sz')
    size.set(qn('w:val'), '28')
    rPr.append(size)
    color = OxmlElement('w:color')
    color.set(qn('w:val'), '0563C1')
    rPr.append(color)
    underline = OxmlElement('w:u')
    underline.set(qn('w:val'), 'single')
    rPr.append(underline)
    run.append(rPr)
    t = OxmlElement('w:t')
    t.text = text
    run.append(t)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def build_document():
    doc = new_document()
    add_title_page(doc, '«Проект в GitHub-репозитории»')
    add_heading_block(
        doc,
        'Проект в GitHub-репозитории',
        'Туристическая информационная система · Django backend',
    )

    heading(doc, '1. Расположение проекта и ссылки')
    blank(doc, 1)
    mkp(doc, 'Проект размещён в репозитории tourism-system (ветка master) в '
             'каталоге backend/. Ниже приведены его расположение и ссылки на '
             'репозиторий и каталог проекта.', align=JUSTIFY)
    blank(doc, 1)
    caption(doc, 'Таблица 1.1 — Расположение проекта в репозитории')
    add_table(doc, ['Параметр', 'Значение'], [
        ['Репозиторий', 'yueyue0-123/tourism-system'],
        ['GitHub', REPO_URL],
        ['Каталог проекта', 'backend/'],
        ['Ссылка на каталог', FOLDER_URL],
        ['Ветка', 'master'],
        ['Стек', 'Django 6.1.1, SQLite, Django Templates, Django Auth'],
        ['Документация', 'backend/README.md, backend/PAGES.md'],
        ['Материалы', 'backend/reports/, backend/presentation/'],
    ], widths=[3.8, 12.7], size=9)
    blank(doc, 1)

    p = doc.add_paragraph()
    set_font(p.add_run('Ссылка на репозиторий: '), size=SIZE_BODY, bold=True)
    add_hyperlink(p, REPO_URL, REPO_URL)
    p = doc.add_paragraph()
    set_font(p.add_run('Ссылка на каталог backend: '), size=SIZE_BODY,
             bold=True)
    add_hyperlink(p, FOLDER_URL, FOLDER_URL)
    p = doc.add_paragraph()
    set_font(p.add_run('Документация проекта: '), size=SIZE_BODY, bold=True)
    set_font(p.add_run('backend/README.md · backend/PAGES.md'),
             size=SIZE_BODY)
    blank(doc, 1)

    heading(doc, '2. Краткое описание проекта')
    blank(doc, 1)
    mkp(doc, 'Проект продолжает единую предметную область godss и основную '
             'сущность Scenic из шести предыдущих лабораторных работ. '
             'Настройки, модели, формы, представления, шаблоны и тесты '
             'объединены в одном Django-backend.', align=JUSTIFY)
    blank(doc, 1)
    for item in [
        '12 моделей: пользователь, категории и достопримечательности, билеты, '
        'заказы, платежи, проживание, отзывы, путеводители, комментарии и '
        'избранное.',
        '21 пользовательская страница и 3 POST-действия: каталог, карточка '
        'объекта, билеты, бронирование, заказы, оплата, проживание, '
        'путеводители, избранное, профиль, вход и регистрация.',
        'Пользователи: собственная модель User, роли USER/ADMIN, регистрация, '
        'вход, выход, личный кабинет и разграничение доступа.',
        'Django Admin для управления данными, демо-данные и 13 '
        'автоматических тестов.',
        'Отдельные материалы: три отчёта (модели, шаблоны, пользователи), '
        'презентация, доклад и 14 скриншотов.',
    ]:
        bullet(doc, item)
    blank(doc, 1)

    heading(doc, '3. Состав репозитория')
    blank(doc, 1)
    caption(doc, 'Таблица 3.1 — Где находятся материалы проекта')
    add_table(doc, ['Материал', 'Расположение в репозитории', 'Содержание'], [
        ['Django-проект', 'backend/config/',
         'настройки, корневые маршруты, WSGI/ASGI'],
        ['Приложение', 'backend/tourism/',
         'модели, формы, представления, шаблоны, тесты'],
        ['Админ-панель', 'backend/tourism/admin.py',
         'регистрация моделей, фильтры и поиск'],
        ['Документация', 'backend/README.md, backend/PAGES.md',
         'описание проекта и список страниц'],
        ['Отчёты', 'backend/reports/',
         'модели приложения, шаблоны страниц, пользователи приложения'],
        ['Презентация', 'backend/presentation/',
         'Презентация_Туристическая_ИС.pptx, доклад'],
        ['Скриншоты', 'backend/presentation/screenshots/',
         '14 изображений страниц приложения'],
        ['Тесты', 'backend/tourism/tests.py',
         '13 автоматических проверок'],
    ], widths=[3.4, 6.8, 6.3], size=9)
    blank(doc, 1)

    heading(doc, '4. Скриншоты приложения')
    blank(doc, 1)
    mkp(doc, 'Ниже приведены скриншоты работающего приложения. Оригиналы '
             'изображений находятся в каталоге '
             'backend/presentation/screenshots/ репозитория.', align=JUSTIFY)
    blank(doc, 1)
    for number, (name, description) in enumerate(SHOTS, 1):
        add_figure(doc, name, f'{description} ({name})', number)

    heading(doc, '5. Запуск и демонстрационные пользователи')
    blank(doc, 1)
    add_commands(doc, [
        'cd backend',
        'python -m pip install -r requirements.txt',
        'python manage.py migrate',
        'python manage.py seed_demo',
        'python manage.py runserver',
        '# http://127.0.0.1:8000/',
        'python manage.py test tourism',
    ])
    caption(doc, 'Таблица 5.1 — Демонстрационные пользователи')
    add_table(doc, ['Логин', 'Пароль', 'Роль', 'Возможности'], [
        ['admin', 'admin12345', 'ADMIN', 'все права, /admin/'],
        ['user', 'user12345', 'USER', 'заказы, путеводители, избранное'],
        ['traveler', 'traveler12345', 'USER', 'заказы, путеводители, отзывы'],
    ], widths=[2.7, 3.0, 2.0, 8.8], size=9)
    blank(doc, 1)

    heading(doc, '6. Заключение')
    blank(doc, 1)
    mkp(doc, 'Документ фиксирует расположение Django-проекта в '
             'GitHub-репозитории tourism-system, ссылки на репозиторий и '
             'каталог backend/, перечень материалов и скриншоты основных '
             'страниц приложения. Проект готов к просмотру и запуску по '
             'инструкции из README.', align=JUSTIFY)

    path = REPORTS_DIR / 'Описание_проекта_GitHub.docx'
    doc.save(str(path))
    return path


if __name__ == '__main__':
    REPORTS_DIR.mkdir(exist_ok=True)
    print(f'Сформирован: {build_document()}')
