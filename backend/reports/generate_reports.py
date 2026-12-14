# -*- coding: utf-8 -*-
"""
generate_reports.py — формирование трёх отчётов по этапам проекта:

    reports/Отчет_Модели_приложения.docx
    reports/Отчет_Шаблоны_страниц.docx
    reports/Отчет_Пользователи_приложения.docx

Оформление повторяет ранее сданные отчёты: титульный лист, Times New Roman
14 pt, заголовки 16 pt, код Consolas с подсветкой в стиле VS Code, таблицы
Table Grid, нумерованные подписи рисунков.

Запуск (из каталога backend):
    python reports/generate_reports.py
"""

from __future__ import annotations

import re
import struct
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Emu, Pt, RGBColor

from pygments import lex
from pygments.lexers import JsonLexer, PythonLexer
from pygments.lexers.templates import HtmlDjangoLexer

BASE_DIR = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = BASE_DIR / 'tourism' / 'templates' / 'tourism'
IMAGES_DIR = BASE_DIR / 'presentation' / 'screenshots'
REPORTS_DIR = BASE_DIR / 'reports'

PAGE_W = 7560310
PAGE_H = 10692130
MARGIN_TOP = 720090
MARGIN_BOT = 720090
MARGIN_LEFT = 1080135
MARGIN_RIGHT = 540385

SIZE_TITLE = 16
SIZE_BODY = 14
SIZE_SMALL = 12
SIZE_TABLE = 10
SIZE_CODE = 9

FONT_NAME = 'Times New Roman'
FONT_CODE = 'Consolas'
CENTER = WD_ALIGN_PARAGRAPH.CENTER
LEFT = WD_ALIGN_PARAGRAPH.LEFT
JUSTIFY = WD_ALIGN_PARAGRAPH.JUSTIFY

TITLE_HEADER = [
    'Министерство науки и высшего образования Российской Федерации',
    'Федеральное государственное бюджетное образовательное учреждение',
    'высшего образования',
    '«Владимирский государственный университет',
    'имени Александра Григорьевича и Николая Григорьевича Столетовых»',
    '(ВлГУ)',
]
TITLE_CHAIR = 'Кафедра информационных систем и программной инженерии'
TITLE_DISCIPLINE = 'по дисциплине «Разработка веб-приложений на Python»'
TITLE_STUDENT = 'студент гр. ПРИ-223 Чэнь Гэ'
TITLE_CITY_YEAR = 'Владимир 2026'
PROJECT_LINE = 'Проект: «Туристическая информационная система» (godss)'

VSCODE_COLORS = [
    ('Token.Literal.String.Doc', RGBColor(0x00, 0x80, 0x00)),
    ('Token.Literal.String', RGBColor(0xA3, 0x15, 0x15)),
    ('Token.Comment', RGBColor(0x00, 0x80, 0x00)),
    ('Token.Keyword', RGBColor(0x00, 0x00, 0xFF)),
    ('Token.Name.Builtin', RGBColor(0x00, 0x00, 0xFF)),
    ('Token.Name.Function', RGBColor(0x79, 0x5E, 0x26)),
    ('Token.Name.Class', RGBColor(0x26, 0x7F, 0x99)),
    ('Token.Name.Decorator', RGBColor(0x79, 0x5E, 0x26)),
    ('Token.Name.Exception', RGBColor(0x26, 0x7F, 0x99)),
    ('Token.Name.Namespace', RGBColor(0x00, 0x00, 0xFF)),
    ('Token.Name.Attribute', RGBColor(0x00, 0x10, 0x80)),
    ('Token.Name.Variable', RGBColor(0x00, 0x10, 0x80)),
    ('Token.Name.Tag', RGBColor(0x80, 0x00, 0x00)),
    ('Token.Number', RGBColor(0x09, 0x86, 0x58)),
    ('Token.Operator.Word', RGBColor(0x00, 0x00, 0xFF)),
]


# ──────────────────────────────────────────────────────────────────────────
#  Оформление
# ──────────────────────────────────────────────────────────────────────────

def set_font(run, name=FONT_NAME, size=SIZE_BODY, bold=None):
    run.font.name = name
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.insert(0, rFonts)
    rFonts.set(qn('w:eastAsia'), name)


def mkp(doc, text, size=SIZE_BODY, bold=None, align=None):
    p = doc.add_paragraph()
    if align is not None:
        p.alignment = align
    set_font(p.add_run(text), size=size, bold=bold)
    return p


def blank(doc, n=1):
    for _ in range(n):
        doc.add_paragraph()


def bullet(doc, text, size=SIZE_BODY):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.75)
    p.paragraph_format.first_line_indent = Cm(-0.35)
    set_font(p.add_run('• ' + text), size=size)
    return p


def heading(doc, text):
    return mkp(doc, text, size=SIZE_TITLE, bold=True, align=JUSTIFY)


def subheading(doc, text):
    return mkp(doc, text, size=SIZE_BODY, bold=True, align=JUSTIFY)


def caption(doc, text):
    return mkp(doc, text, size=SIZE_SMALL, bold=True, align=LEFT)


def _token_color(token_type):
    name = str(token_type)
    for prefix, color in VSCODE_COLORS:
        if name == prefix or name.startswith(prefix + '.'):
            return color
    return None


def _highlighted_lines(text, language):
    lexer = {
        'python': PythonLexer(),
        'json': JsonLexer(),
        'html': HtmlDjangoLexer(),
    }.get(language)
    if lexer is None:
        return [[(None, line)] for line in (text.splitlines() or [''])]
    lines = [[]]
    for token_type, value in lex(str(text), lexer):
        parts = value.split('\n')
        for index, part in enumerate(parts):
            if index > 0:
                lines.append([])
            if part:
                lines[-1].append((token_type, part))
    while len(lines) > 1 and not lines[-1]:
        lines.pop()
    return lines


def code(doc, text, size=SIZE_CODE, language=None):
    for line_parts in _highlighted_lines(text, language):
        p = doc.add_paragraph()
        p.alignment = LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        if not line_parts:
            set_font(p.add_run(''), name=FONT_CODE, size=size)
            continue
        for token_type, part in line_parts:
            run = p.add_run(part)
            set_font(run, name=FONT_CODE, size=size)
            if language is not None:
                color = _token_color(token_type)
                if color is not None:
                    run.font.color.rgb = color
            for text_el in run._element.findall(qn('w:t')):
                text_el.set('{http://www.w3.org/XML/1998/namespace}space',
                            'preserve')
    return doc


def add_table(doc, headers, rows, widths=None, size=SIZE_TABLE):
    table = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for j, head in enumerate(headers):
        cell = table.rows[0].cells[j]
        cell.text = ''
        set_font(cell.paragraphs[0].add_run(head), size=size, bold=True)
    for i, row in enumerate(rows):
        for j, value in enumerate(row):
            cell = table.rows[i + 1].cells[j]
            cell.text = ''
            set_font(cell.paragraphs[0].add_run(str(value)), size=size)
    if widths:
        for j, width in enumerate(widths):
            for row in table.rows:
                row.cells[j].width = Cm(width)
    return table


def png_size(path):
    try:
        with open(path, 'rb') as fh:
            head = fh.read(24)
        if head[:8] == b'\x89PNG\r\n\x1a\n':
            return struct.unpack('>II', head[16:24])
    except OSError:
        pass
    return None


def add_figure(doc, name, caption_text, number, width_cm=15.5,
               max_height_cm=12.0):
    path = IMAGES_DIR / name
    caption(doc, f'Рисунок — {number}. {caption_text}')
    if path.exists():
        size = png_size(path)
        actual_width = width_cm
        if size and size[0] > 0:
            height_cm = width_cm * size[1] / size[0]
            if height_cm > max_height_cm:
                actual_width = max_height_cm * size[0] / size[1]
        p = doc.add_paragraph()
        p.alignment = CENTER
        p.add_run().add_picture(str(path), width=Cm(actual_width))
    else:
        mkp(doc, f'[ место для скриншота: {name} ]', size=SIZE_SMALL,
            align=CENTER)
    blank(doc, 1)


def read_text(path):
    p = Path(path)
    if not p.exists():
        return ''
    return p.read_text(encoding='utf-8', errors='replace')


def extract_between(text, start, end):
    i = text.find(start)
    if i < 0:
        return ''
    j = text.find(end, i + len(start))
    return text[i:j if j >= 0 else len(text)].rstrip()


def extract_top_level(text, name, kind='def'):
    match = re.search(rf'^{kind} {re.escape(name)}\b', text, re.M)
    if not match:
        return ''
    next_match = re.search(r'^(?:def |class )', text[match.end():], re.M)
    end = match.end() + next_match.start() if next_match else len(text)
    return text[match.start():end].rstrip()


def new_document():
    doc = Document()
    section = doc.sections[0]
    section.page_width = Emu(PAGE_W)
    section.page_height = Emu(PAGE_H)
    section.top_margin = Emu(MARGIN_TOP)
    section.bottom_margin = Emu(MARGIN_BOT)
    section.left_margin = Emu(MARGIN_LEFT)
    section.right_margin = Emu(MARGIN_RIGHT)
    return doc


def add_title_page(doc, topic):
    for line in TITLE_HEADER:
        mkp(doc, line, align=CENTER)
    mkp(doc, TITLE_CHAIR, bold=True, align=CENTER)
    blank(doc, 3)
    mkp(doc, TITLE_DISCIPLINE, bold=True, align=CENTER)
    mkp(doc, f'Тема:{topic}', bold=True, align=CENTER)
    mkp(doc, PROJECT_LINE, bold=True, align=CENTER)
    blank(doc, 3)
    mkp(doc, 'Выполнил:', bold=True)
    mkp(doc, TITLE_STUDENT)
    mkp(doc, 'Приняла:', bold=True)
    blank(doc, 3)
    mkp(doc, TITLE_CITY_YEAR, bold=True, align=CENTER)
    doc.add_page_break()


def add_heading_block(doc, title, subtitle):
    mkp(doc, title, size=SIZE_TITLE, bold=True, align=CENTER)
    mkp(doc, subtitle, size=SIZE_BODY, bold=True, align=CENTER)
    blank(doc, 1)


def add_commands(doc, commands):
    code(doc, '\n'.join(commands), size=10, language=None)
    blank(doc, 1)


# ──────────────────────────────────────────────────────────────────────────
#  Общие данные
# ──────────────────────────────────────────────────────────────────────────

DOMAIN_PARAGRAPH = (
    'Предметная область — организация самостоятельного туризма и '
    'сопровождение поездки пользователя: поиск информации о '
    'достопримечательностях, приобретение входных билетов, подбор проживания '
    'рядом с объектом посещения, публикация личных путеводителей и обмен '
    'впечатлениями в виде отзывов и оценок. Разрабатываемая система — '
    '«Туристическая информационная система» (godss) — веб-приложение, '
    'построенное по архитектуре «клиент — сервер».'
)
CONTINUITY_PARAGRAPH = (
    'Проект продолжает единую предметную область и основную сущность Scenic '
    'из шести предыдущих лабораторных работ: используются те же девять '
    'достопримечательностей, категории и туристическая тематика. Наработки '
    'шести работ (HTTP-запросы, FastAPI, Django API, ORM, шаблоны, '
    'аутентификация) объединены в один Django-backend и немного '
    'оптимизированы: общая схема данных, единые шаблоны, реальные '
    'пользователи, демонстрационные данные и автоматические тесты.'
)

MODEL_ROWS = [
    ('User', 'tourism_user',
     'Пользователь: логин, email, никнейм, телефон, аватар, роль USER/ADMIN; '
     'связан с заказами, путеводителями, отзывами и избранным.'),
    ('ScenicCategory', 'tourism_sceniccategory',
     'Категории достопримечательностей; поддерживают вложенность через parent '
     'и ручную сортировку.'),
    ('Scenic', 'tourism_scenic',
     'Центральная сущность: название, описание, место, категория, цена, '
     'координаты, рейтинг; индексы и check-ограничения.'),
    ('Ticket', 'tourism_ticket',
     'Тип билета: цена, скидка, срок действия, остаток, статус продажи.'),
    ('Order', 'tourism_order',
     'Заказ: пользователь, билет, объект, посетитель, дата, количество, '
     'сумма, статус.'),
    ('Payment', 'tourism_payment',
     'Платёж по заказу: сумма, способ, статус, номер транзакции.'),
    ('Accommodation', 'tourism_accommodation',
     'Объект проживания: тип, адрес, цена, расстояние, услуги, звёздность.'),
    ('AccommodationReview', 'tourism_accommodationreview',
     'Отзыв пользователя о проживании с оценкой 1–5.'),
    ('Guide', 'tourism_guide',
     'Путеводитель: автор, заголовок, текст, просмотры, статус публикации.'),
    ('Comment', 'tourism_comment',
     'Комментарий к достопримечательности с оценкой и количеством лайков.'),
    ('ScenicCollection', 'tourism_sceniccollection',
     'Избранные достопримечательности; уникальная пара пользователь-объект.'),
    ('GuideCollection', 'tourism_guidecollection',
     'Избранные путеводители; уникальная пара пользователь-путеводитель.'),
]

RELATION_ROWS = [
    ('User → Order', '1:N',
     'Order.user = ForeignKey(User, CASCADE, related_name="orders")'),
    ('User → Guide', '1:N',
     'Guide.user = ForeignKey(User, CASCADE, related_name="guides")'),
    ('User → Comment / AccommodationReview', '1:N',
     'ForeignKey(User, CASCADE)'),
    ('ScenicCategory → Scenic', '1:N',
     'Scenic.category = ForeignKey(ScenicCategory, SET_NULL)'),
    ('Scenic → Ticket', '1:N',
     'Ticket.scenic = ForeignKey(Scenic, CASCADE)'),
    ('Scenic → Accommodation', '1:N',
     'Accommodation.scenic = ForeignKey(Scenic, SET_NULL)'),
    ('Scenic → Comment', '1:N',
     'Comment.scenic = ForeignKey(Scenic, CASCADE)'),
    ('Ticket → Order', '1:N',
     'Order.ticket = ForeignKey(Ticket, PROTECT)'),
    ('Order → Payment', '1:N',
     'Payment.order = ForeignKey(Order, CASCADE)'),
    ('User ↔ Scenic', 'M:N через ScenicCollection',
     'UniqueConstraint(fields=["user", "scenic"])'),
    ('User ↔ Guide', 'M:N через GuideCollection',
     'UniqueConstraint(fields=["user", "guide"])'),
]

USER_FIELDS = [
    ('username', 'CharField', 'Логин пользователя, уникальный (AbstractUser)'),
    ('email', 'EmailField', 'Адрес электронной почты'),
    ('nickname', 'CharField(50)', 'Отображаемое имя'),
    ('phone', 'CharField(20)', 'Контактный телефон'),
    ('avatar', 'CharField(255)', 'Путь к аватару'),
    ('role', 'CharField(20)', 'Роль: USER или ADMIN'),
    ('password', 'CharField(128)', 'Хеш пароля (средства Django)'),
    ('is_active', 'BooleanField', 'Признак активной учётной записи'),
    ('date_joined', 'DateTimeField', 'Дата регистрации'),
]

DEMO_USERS = [
    ('admin', 'admin12345', 'ADMIN', 'все права, доступ к /admin/'),
    ('user', 'user12345', 'USER', 'заказы, путеводители, избранное'),
    ('traveler', 'traveler12345', 'USER', 'заказы, путеводители, отзывы'),
]

PAGES = [
    ('1', 'Главная', '/', 'Статистика, категории, популярные объекты и путеводители.', 'Все'),
    ('2', 'Достопримечательности', '/scenic/', 'Каталог, поиск и фильтр по категории.', 'Все'),
    ('3', 'Объекты категории', '/scenic/category/<int:category_id>/', 'Список достопримечательностей выбранной категории.', 'Все'),
    ('4', 'Карточка объекта', '/scenic/<int:pk>/', 'Описание, билеты, проживание, отзывы, избранное.', 'Все'),
    ('5', 'Билеты', '/tickets/', 'Список доступных типов билетов и остатков.', 'Все'),
    ('6', 'Проживание', '/accommodation/', 'Каталог объектов проживания с поиском.', 'Все'),
    ('7', 'Карточка проживания', '/accommodation/<int:pk>/', 'Описание объекта, удобства и отзывы.', 'Все'),
    ('8', 'Путеводители', '/guide/', 'Каталог опубликованных путеводителей.', 'Все'),
    ('9', 'Путеводитель', '/guide/detail/<int:pk>/', 'Просмотр материала и счётчик просмотров.', 'Все'),
    ('10', 'Вход', '/login/', 'Аутентификация пользователя.', 'Гость'),
    ('11', 'Регистрация', '/register/', 'Создание учётной записи с ролью USER.', 'Гость'),
    ('12', 'Результат оплаты', '/payment/result/', 'Сообщение об успешной оплате.', 'Все'),
    ('13', 'Ошибка оплаты', '/payment-failed/', 'Сообщение о неудачной оплате.', 'Все'),
    ('14', 'Личный кабинет', '/profile/', 'Профиль, статистика и изменение данных.', 'Вход'),
    ('15', 'Бронирование', '/ticket/booking/<int:scenic_id>/', 'Форма выбора билета, даты и посетителя.', 'Вход'),
    ('16', 'Мои заказы', '/orders/', 'Заказы пользователя и статусы оплаты.', 'Вход'),
    ('17', 'Оплата заказа', '/payment/alipay/<int:order_id>/', 'Демонстрационная оплата заказа.', 'Вход, владелец'),
    ('18', 'Создание путеводителя', '/guide/edit/', 'Форма нового путеводителя.', 'Вход'),
    ('19', 'Редактирование путеводителя', '/guide/edit/<int:pk>/', 'Изменение собственного путеводителя.', 'Вход, автор'),
    ('20', 'Мои путеводители', '/my-guide/', 'Список своих путеводителей.', 'Вход'),
    ('21', 'Избранное', '/collection/', 'Сохранённые объекты и путеводители.', 'Вход'),
]

ACTIONS = [
    ('Выход', '/logout/', 'POST-запрос, завершает сессию'),
    ('Добавить/убрать объект из избранного',
     '/collection/scenic/<int:scenic_id>/toggle/', 'POST-запрос'),
    ('Добавить/убрать путеводитель из избранного',
     '/collection/guide/<int:guide_id>/toggle/', 'POST-запрос'),
    ('Администрирование', '/admin/', 'Встроенная панель Django'),
]

TEMPLATE_INFO = [
    ('base.html', 'Общая разметка: шапка, навигация, меню пользователя, сообщения, подвал и подключение CSS.'),
    ('_form_fields.html', 'Единый вывод полей формы: подписи, подсказки, ошибки; подключается через include.'),
    ('home.html', 'Главная: hero, статистика, категории, популярные объекты, путеводители и призыв к регистрации.'),
    ('scenic_list.html', 'Каталог карточек, форма поиска и фильтр по категории.'),
    ('scenic_detail.html', 'Карточка объекта, билеты, проживание, отзывы и избранное.'),
    ('ticket_list.html', 'Список билетов с ценой и остатком.'),
    ('ticket_booking.html', 'Форма бронирования и сводка по выбранному объекту.'),
    ('order_list.html', 'Таблица заказов пользователя со статусами.'),
    ('payment.html', 'Форма оплаты и сводка по заказу.'),
    ('payment_result.html', 'Сообщение об успешной оплате и данные заказа.'),
    ('payment_failed.html', 'Сообщение об ошибке оплаты.'),
    ('accommodation_list.html', 'Каталог проживания и поиск по названию/адресу.'),
    ('accommodation_detail.html', 'Карточка проживания и отзывы.'),
    ('guide_list.html', 'Каталог путеводителей и поиск.'),
    ('guide_detail.html', 'Чтение путеводителя, автор, просмотры, избранное.'),
    ('guide_form.html', 'Форма создания и редактирования путеводителя.'),
    ('my_guide_list.html', 'Список путеводителей текущего пользователя.'),
    ('collection.html', 'Избранные объекты и путеводители с удалением.'),
    ('profile.html', 'Личный кабинет: профиль, статистика и форма редактирования.'),
    ('login.html', 'Страница входа с формой и сообщением об ошибке.'),
    ('register.html', 'Страница регистрации нового пользователя.'),
]

TEMPLATE_SCREENSHOTS = [
    ('01_home.png', 'Главная страница'),
    ('02_scenic_list.png', 'Каталог достопримечательностей'),
    ('03_scenic_detail.png', 'Карточка достопримечательности'),
    ('04_tickets.png', 'Страница билетов'),
    ('09_booking.png', 'Форма бронирования билета'),
    ('05_guides.png', 'Каталог путеводителей'),
    ('12_guide_detail.png', 'Страница путеводителя'),
    ('06_login.png', 'Страница входа'),
    ('07_profile.png', 'Личный кабинет'),
]

USER_SCREENSHOTS = [
    ('06_login.png', 'Страница входа'),
    ('11_register.png', 'Страница регистрации'),
    ('07_profile.png', 'Личный кабинет пользователя'),
    ('08_orders.png', 'Мои заказы'),
    ('10_collection.png', 'Избранное'),
    ('13_admin.png', 'Административная панель Django'),
]


# ──────────────────────────────────────────────────────────────────────────
#  Отчёт 1 — Модели приложения
# ──────────────────────────────────────────────────────────────────────────

def build_models_report():
    doc = new_document()
    add_title_page(doc, '«Модели приложения»')
    add_heading_block(doc, 'Модели приложения',
                      'Проект «Туристическая информационная система» · Django 6.1')

    heading(doc, '1. Цель работы')
    blank(doc, 1)
    mkp(doc, 'Цель работы:', bold=True, align=JUSTIFY)
    for item in [
        'изучить основы моделирования данных в Django и работу ORM;',
        'спроектировать и реализовать модели предметной области туристической '
        'информационной системы;',
        'настроить связи, ограничения, индексы, миграции и административную '
        'панель;',
        'подготовить демонстрационные данные и проверить модели '
        'автоматическими тестами.',
    ]:
        bullet(doc, item)
    blank(doc, 1)

    heading(doc, '2. Предметная область и связь с предыдущими работами')
    blank(doc, 1)
    mkp(doc, DOMAIN_PARAGRAPH, align=JUSTIFY)
    blank(doc, 1)
    mkp(doc, CONTINUITY_PARAGRAPH, align=JUSTIFY)
    blank(doc, 1)

    heading(doc, '3. Модели предметной области')
    blank(doc, 1)
    mkp(doc, 'В приложении tourism реализовано 12 моделей, покрывающих '
             'основные сущности проектного шага 1: пользователей, '
             'достопримечательности и категории, билеты, заказы, платежи, '
             'проживание, отзывы, путеводители, комментарии и избранное. '
             'Состав моделей приведён в таблице 3.1, основные связи — в '
             'таблице 3.2.', align=JUSTIFY)
    blank(doc, 1)
    caption(doc, 'Таблица 3.1 — Модели приложения')
    add_table(doc, ['Модель', 'Таблица БД', 'Назначение'],
              [list(row) for row in MODEL_ROWS],
              widths=[3.3, 4.1, 9.1], size=9)
    blank(doc, 1)
    caption(doc, 'Таблица 3.2 — Основные связи между моделями')
    add_table(doc, ['Связь', 'Тип', 'Реализация'],
              [list(row) for row in RELATION_ROWS],
              widths=[4.8, 3.3, 8.4], size=9)
    blank(doc, 1)

    heading(doc, '4. Пользовательская модель')
    blank(doc, 1)
    mkp(doc, 'Пользователь описан собственной моделью User, наследующей '
             'AbstractUser. Дополнительно добавлены никнейм, телефон, аватар и '
             'роль USER/ADMIN; в настройках проекта указан '
             'AUTH_USER_MODEL = "tourism.User". Пароли хранятся в '
             'хешированном виде средствами Django. Описание полей приведено в '
             'таблице 4.1.', align=JUSTIFY)
    blank(doc, 1)
    caption(doc, 'Таблица 4.1 — Поля пользовательской модели User')
    add_table(doc, ['Поле', 'Тип', 'Назначение'],
              [list(row) for row in USER_FIELDS],
              widths=[3.2, 3.6, 9.7], size=9)
    blank(doc, 1)

    heading(doc, '5. Реализация моделей')
    blank(doc, 1)
    mkp(doc, 'Код моделей находится в файле tourism/models.py. Для модели '
             'Scenic заданы индексы по названию, категории и цене, а также '
             'check-ограничения на неотрицательную цену, диапазон рейтинга '
             '0..5 и неотрицательное количество отзывов. Для избранного '
             'используются составные уникальные ограничения. Ниже приведён '
             'полный код моделей.', align=JUSTIFY)
    blank(doc, 1)
    subheading(doc, '5.1. Файл tourism/models.py')
    blank(doc, 1)
    code(doc, read_text(BASE_DIR / 'tourism' / 'models.py'),
         size=SIZE_CODE, language='python')
    blank(doc, 1)

    heading(doc, '6. Миграции и административная панель')
    blank(doc, 1)
    mkp(doc, 'Для создания таблиц выполнены команды makemigrations и '
             'migrate; сформирована начальная миграция 0001_initial.py. '
             'Модели зарегистрированы в административной панели Django '
             '(файл tourism/admin.py): для пользователей используется '
             'встроенный UserAdmin с дополнительными полями профиля, для '
             'остальных моделей — настроенные списки, фильтры и поиск. '
             'Доступ к панели имеют пользователи со статусом staff; '
             'демонстрационный администратор — admin / admin12345.',
        align=JUSTIFY)
    blank(doc, 1)
    subheading(doc, '6.1. Файл tourism/admin.py')
    blank(doc, 1)
    code(doc, read_text(BASE_DIR / 'tourism' / 'admin.py'),
         size=SIZE_CODE, language='python')
    blank(doc, 1)
    add_figure(doc, '13_admin.png',
               'Главная страница административной панели Django', 1)
    add_figure(doc, '14_admin_scenic.png',
               'Список достопримечательностей в административной панели', 2)

    heading(doc, '7. Демонстрационные данные')
    blank(doc, 1)
    mkp(doc, 'Команда seed_demo заполняет базу данных демонстрационными '
             'данными и является идемпотентной: повторный запуск обновляет '
             'записи, не создавая дубликаты. Состав данных приведён в '
             'таблице 7.1.', align=JUSTIFY)
    blank(doc, 1)
    caption(doc, 'Таблица 7.1 — Состав демонстрационных данных')
    add_table(doc, ['Данные', 'Количество', 'Примечание'], [
        ['Пользователи', '3', 'admin, user, traveler'],
        ['Категории', '5', 'природные, исторические, парки, городские, деревенские'],
        ['Достопримечательности', '9', 'данные godss'],
        ['Типы билетов', '12', 'взрослый и детский для платных объектов'],
        ['Объекты проживания', '9', 'по одному рядом с каждым объектом'],
        ['Отзывы о проживании', '8', 'для первых четырёх объектов'],
        ['Путеводители', '3', 'опубликованы пользователями'],
        ['Комментарии', '3', 'к избранным достопримечательностям'],
        ['Оплаченный заказ', '1', 'с платежом Alipay'],
    ], widths=[5.2, 3.0, 8.3], size=9)
    blank(doc, 1)

    heading(doc, '8. Тестирование')
    blank(doc, 1)
    mkp(doc, 'Выполнены системная проверка manage.py check и 13 '
             'автоматических тестов (python manage.py test tourism). Все '
             'проверки проходят; проверяются модели и демо-данные, публичные '
             'страницы, аутентификация, заказы, оплата, путеводители и '
             'избранное. Для моделей проверены связи, номера заказов, состав '
             'данных и ограничения.', align=JUSTIFY)
    blank(doc, 1)
    caption(doc, 'Таблица 8.1 — Результаты проверок')
    add_table(doc, ['Проверка', 'Результат'], [
        ['manage.py check', 'Системных ошибок нет'],
        ['manage.py makemigrations --check', 'Изменений нет'],
        ['python manage.py test tourism', 'Ran 13 tests — OK'],
        ['Проверка страниц и прав', '13/13 тестов пройдено'],
    ], widths=[8.5, 8.0], size=9)
    blank(doc, 1)

    heading(doc, '9. Выводы')
    blank(doc, 1)
    for item in [
        'Спроектированы и реализованы 12 моделей предметной области; '
        'использованы внешние ключи, M:N-связи через промежуточные модели, '
        'индексы и ограничения целостности.',
        'Настроены миграции, собственная модель пользователя и '
        'административная панель; подготовлена команда заполнения базы '
        'демонстрационными данными.',
        'Модели проверены автоматическими тестами и используются '
        'страницами приложения; проект продолжает единый домен '
        'лабораторных работ 1–6.',
    ]:
        bullet(doc, item)
    blank(doc, 1)

    heading(doc, '10. Запуск и проверка')
    blank(doc, 1)
    add_commands(doc, [
        'python -m pip install -r requirements.txt',
        'python manage.py migrate',
        'python manage.py seed_demo',
        'python manage.py runserver',
        '# http://127.0.0.1:8000/   admin / admin12345',
        'python manage.py test tourism',
    ])
    path = REPORTS_DIR / 'Отчет_Модели_приложения.docx'
    doc.save(str(path))
    return path


# ──────────────────────────────────────────────────────────────────────────
#  Отчёт 2 — Шаблоны страниц
# ──────────────────────────────────────────────────────────────────────────

def build_templates_report():
    doc = new_document()
    add_title_page(doc, '«Шаблоны страниц приложения»')
    add_heading_block(doc, 'Шаблоны страниц приложения',
                      'Проект «Туристическая информационная система» · Django 6.1')

    heading(doc, '1. Цель работы')
    blank(doc, 1)
    mkp(doc, 'Цель работы:', bold=True, align=JUSTIFY)
    for item in [
        'освоить работу с шаблонами Django: наследование, включения и '
        'встроенные теги;',
        'реализовать шаблоны страниц списка, детальной информации, форм и '
        'личного кабинета;',
        'связать шаблоны с моделями и представлениями, настроить общую '
        'навигацию и стили;',
        'проверить отображение страниц и передачу данных из базы.',
    ]:
        bullet(doc, item)
    blank(doc, 1)

    heading(doc, '2. Страницы и маршруты')
    blank(doc, 1)
    mkp(doc, 'В приложении 21 пользовательская страница, модуль POST-действий '
             '(выход и переключение избранного) и встроенная административная '
             'панель. Список страниц, адресов и планируемого доступа приведён '
             'в таблице 2.1.', align=JUSTIFY)
    blank(doc, 1)
    caption(doc, 'Таблица 2.1 — Страницы приложения')
    add_table(doc, ['№', 'Страница', 'Адрес', 'Описание', 'Доступ'],
              [list(row) for row in PAGES],
              widths=[0.8, 3.6, 4.1, 5.7, 2.3], size=8)
    blank(doc, 1)
    caption(doc, 'Таблица 2.2 — Действия и служебные маршруты')
    add_table(doc, ['Действие', 'Адрес', 'Описание'],
              [list(row) for row in ACTIONS],
              widths=[5.6, 6.4, 4.5], size=9)
    blank(doc, 1)

    heading(doc, '3. Архитектура шаблонов')
    blank(doc, 1)
    mkp(doc, 'Шаблоны размещены в каталоге tourism/templates/tourism. Базовый '
             'шаблон base.html задаёт шапку, навигацию, блок сообщений, '
             'подвал и подключает статический CSS. Дочерние шаблоны '
             'наследуются от него и переопределяют блок content. Общие '
             'элементы форм вынесены в _form_fields.html и подключаются '
             'тегом include. В шаблонах использованы теги extends, block, '
             'include, url, for, if, csrf_token, load static и фильтры date, '
             'truncatechars, default, linebreaks, striptags, floatformat.',
        align=JUSTIFY)
    blank(doc, 1)
    caption(doc, 'Таблица 3.1 — Шаблоны и их назначение')
    add_table(doc, ['Шаблон', 'Назначение'],
              [[name, desc] for name, desc in TEMPLATE_INFO],
              widths=[5.0, 11.5], size=9)
    blank(doc, 1)

    heading(doc, '4. Реализация шаблонов')
    blank(doc, 1)
    mkp(doc, 'Ниже приведены шаблоны страниц приложения. Каждый шаблон '
             'получает данные из контекста представления; сообщения, '
             'пользователь и навигация доступны через базовый шаблон и '
             'контекстные процессоры.', align=JUSTIFY)
    blank(doc, 1)
    for index, (name, _desc) in enumerate(TEMPLATE_INFO, 1):
        subheading(doc, f'4.{index}. tourism/templates/tourism/{name}')
        blank(doc, 1)
        code(doc, read_text(TEMPLATES_DIR / name), size=8.5, language='html')
        blank(doc, 1)

    heading(doc, '5. Маршруты и передача данных')
    blank(doc, 1)
    mkp(doc, 'Маршруты страниц описаны в tourism/urls.py. Представления '
             'формируют контекст для шаблонов, обращаются к моделям через '
             'ORM и выполняют проверки доступа. Ниже приведён код маршрутов '
             'и несколько характерных представлений (каталог, карточка '
             'объекта, страница путеводителя).', align=JUSTIFY)
    blank(doc, 1)
    subheading(doc, '5.1. Файл tourism/urls.py')
    blank(doc, 1)
    code(doc, read_text(BASE_DIR / 'tourism' / 'urls.py'),
         size=SIZE_CODE, language='python')
    blank(doc, 1)
    views_text = read_text(BASE_DIR / 'tourism' / 'views.py')
    for name in ('scenic_list', 'scenic_detail', 'guide_detail'):
        subheading(doc, f'5.2. Представление {name}()')
        blank(doc, 1)
        code(doc, extract_top_level(views_text, name),
             size=SIZE_CODE, language='python')
        blank(doc, 1)

    heading(doc, '6. Скриншоты страниц')
    blank(doc, 1)
    mkp(doc, 'Скриншоты получены на локальном сервере с демонстрационными '
             'данными. Оформление страниц и навигация используют общий '
             'файл tourism/static/tourism/style.css.', align=JUSTIFY)
    blank(doc, 1)
    for number, (name, description) in enumerate(TEMPLATE_SCREENSHOTS, 1):
        add_figure(doc, name, description, number)

    heading(doc, '7. Тестирование')
    blank(doc, 1)
    mkp(doc, 'Проверены публичные страницы (ответ 200), поиск и фильтр по '
             'категории, карточка объекта, счётчик просмотров '
             'путеводителей, формы входа и регистрации, защищённые '
             'страницы (редирект на вход), личный кабинет и оформление '
             'заказа. Выполнено 13 автоматических тестов, все успешны.',
        align=JUSTIFY)
    blank(doc, 1)
    caption(doc, 'Таблица 7.1 — Основные проверки шаблонов и страниц')
    add_table(doc, ['Группа', 'Что проверяется', 'Результат'], [
        ['Публичные страницы', 'главная, каталог, карточка, билеты, проживание, путеводители', '200 OK'],
        ['Поиск и фильтры', 'поиск по строке, фильтр по категории', 'найдены ожидаемые объекты'],
        ['Пользователи', 'вход, выход, регистрация, личный кабинет', '13/13 тестов'],
        ['Заказы и оплата', 'бронирование, уменьшение остатка, оплата', '13/13 тестов'],
        ['Избранное', 'добавление и удаление объектов и путеводителей', '13/13 тестов'],
    ], widths=[3.4, 8.8, 4.3], size=9)
    blank(doc, 1)

    heading(doc, '8. Выводы')
    blank(doc, 1)
    for item in [
        'Реализованы 21 шаблон страницы, общий базовый шаблон и '
        'подключаемые части; настроены навигация, формы, сообщения и '
        'стили.',
        'Шаблоны связаны с моделями и представлениями: каталог и карточка '
        'показывают данные из ORM, формы принимают и сохраняют данные, '
        'доступ к личному кабинету ограничен.',
        'Проект продолжает единый домен лабораторных работ 1–6 и '
        'оптимизирован за счёт единых шаблонов и общих элементов '
        'интерфейса.',
    ]:
        bullet(doc, item)
    blank(doc, 1)

    heading(doc, '9. Запуск и проверка')
    blank(doc, 1)
    add_commands(doc, [
        'python -m pip install -r requirements.txt',
        'python manage.py migrate',
        'python manage.py seed_demo',
        'python manage.py runserver',
        '# http://127.0.0.1:8000/scenic/',
        'python manage.py test tourism',
    ])
    path = REPORTS_DIR / 'Отчет_Шаблоны_страниц.docx'
    doc.save(str(path))
    return path


# ──────────────────────────────────────────────────────────────────────────
#  Отчёт 3 — Пользователи приложения
# ──────────────────────────────────────────────────────────────────────────

def build_users_report():
    doc = new_document()
    add_title_page(doc, '«Пользователи приложения»')
    add_heading_block(doc, 'Пользователи приложения',
                      'Проект «Туристическая информационная система» · Django 6.1')

    heading(doc, '1. Цель работы')
    blank(doc, 1)
    mkp(doc, 'Цель работы:', bold=True, align=JUSTIFY)
    for item in [
        'освоить механизмы аутентификации и авторизации Django;',
        'реализовать регистрацию, вход, выход и личный кабинет пользователя;',
        'обеспечить разграничение доступа к личному кабинету, заказам, '
        'избранному и редактированию путеводителей;',
        'проверить сценарии для пользователей с разными правами.',
    ]:
        bullet(doc, item)
    blank(doc, 1)

    heading(doc, '2. Пользовательская модель и роли')
    blank(doc, 1)
    mkp(doc, 'Пользователь описан собственной моделью User, наследующей '
             'AbstractUser. В настройках указан AUTH_USER_MODEL = '
             '"tourism.User". Дополнительные поля: никнейм, телефон, аватар и '
             'роль USER/ADMIN. Новые пользователи получают роль USER; '
             'администратор создаётся суперпользователем и получает доступ '
             'к /admin/. Пароли хранятся в хешированном виде.',
        align=JUSTIFY)
    blank(doc, 1)
    models_text = read_text(BASE_DIR / 'tourism' / 'models.py')
    subheading(doc, '2.1. Фрагмент tourism/models.py — модель User')
    blank(doc, 1)
    code(doc, extract_between(models_text, 'class User(AbstractUser):',
                              'class ScenicCategory(models.Model):'),
         size=SIZE_CODE, language='python')
    blank(doc, 1)
    caption(doc, 'Таблица 2.1 — Демонстрационные пользователи')
    add_table(doc, ['Логин', 'Пароль', 'Роль', 'Возможности'],
              [list(row) for row in DEMO_USERS],
              widths=[2.7, 3.0, 2.0, 8.8], size=9)
    blank(doc, 1)

    heading(doc, '3. Регистрация, вход и выход')
    blank(doc, 1)
    mkp(doc, 'Вход и выход выполняются встроенными представлениями Django '
             'LoginView и LogoutView; для входа используется форма '
             'AuthenticationForm с добавленными CSS-классами, для выхода — '
             'POST-форма в шапке сайта с CSRF-токеном. Регистрация построена '
             'на UserCreationForm: проверяются совпадение паролей, '
             'уникальность email и логина. После успешной регистрации '
             'пользователь автоматически входит в систему. Профиль '
             'редактируется через ModelForm (никнейм, телефон, email, '
             'аватар).', align=JUSTIFY)
    blank(doc, 1)
    subheading(doc, '3.1. Формы приложения — tourism/forms.py')
    blank(doc, 1)
    code(doc, read_text(BASE_DIR / 'tourism' / 'forms.py'),
         size=SIZE_CODE, language='python')
    blank(doc, 1)
    for index, name, description in [
        (1, 'base.html',
         'Шапка сайта: имя пользователя, ссылка на профиль, избранное и '
         'POST-форма выхода; для гостя — ссылки на вход и регистрацию.'),
        (2, 'login.html', 'Форма входа с сообщением об ошибке.'),
        (3, 'register.html', 'Форма регистрации нового пользователя.'),
    ]:
        subheading(doc, f'3.{index + 1}. Шаблон {name}')
        mkp(doc, description, align=JUSTIFY)
        blank(doc, 1)
        code(doc, read_text(TEMPLATES_DIR / name), size=8.5, language='html')
        blank(doc, 1)

    heading(doc, '4. Представления и разграничение доступа')
    blank(doc, 1)
    mkp(doc, 'Доступ к страницам ограничен декоратором login_required; '
             'дополнительно в представлениях проверяется владелец заказа '
             'или путеводителя. Анонимный пользователь перенаправляется на '
             'страницу входа, а пользователь без прав на чужой объект '
             'получает 404 при обращении к чужому заказу и 403 при попытке '
             'редактирования чужого путеводителя. Ниже приведена матрица '
             'доступа и код представлений.', align=JUSTIFY)
    blank(doc, 1)
    caption(doc, 'Таблица 4.1 — Требования к доступу')
    add_table(doc, ['Страница / действие', 'Требование'], [
        ['Главная, каталог, карточка, билеты, проживание, путеводители',
         'Доступно всем'],
        ['Вход и регистрация', 'Только гость (авторизованный перенаправляется)'],
        ['Личный кабинет, заказы, избранное, бронирование, оплата',
         'Требуется вход (login_required)'],
        ['Редактирование путеводителя', 'Требуется вход и авторство (или staff)'],
        ['Оплата заказа', 'Требуется вход и владелец заказа'],
        ['Административная панель /admin/', 'Только staff-пользователь'],
    ], widths=[8.6, 7.9], size=9)
    blank(doc, 1)
    subheading(doc, '4.1. Представления — tourism/views.py')
    blank(doc, 1)
    code(doc, read_text(BASE_DIR / 'tourism' / 'views.py'),
         size=8.5, language='python')
    blank(doc, 1)
    subheading(doc, '4.2. Маршруты аутентификации и личного кабинета')
    blank(doc, 1)
    urls_text = read_text(BASE_DIR / 'tourism' / 'urls.py')
    code(doc, urls_text, size=SIZE_CODE, language='python')
    blank(doc, 1)

    heading(doc, '5. Личный кабинет и пользовательские сценарии')
    blank(doc, 1)
    mkp(doc, 'После входа пользователь видит личный кабинет со статистикой '
             '(количество заказов, путеводителей и избранного), может менять '
             'профиль, просматривать заказы, оплачивать неоплаченные заказы, '
             'создавать путеводители и управлять избранным. Для '
             'демонстрации созданы пользователи admin, user и traveler.',
        align=JUSTIFY)
    blank(doc, 1)
    for number, (name, description) in enumerate(USER_SCREENSHOTS, 1):
        add_figure(doc, name, description, number)

    heading(doc, '6. Тестирование')
    blank(doc, 1)
    mkp(doc, 'Проверены вход и выход, регистрация, редиректы защищённых '
             'страниц, доступ к личному кабинету и заказам, попытка чужого '
             'пользователя открыть оплату заказа (404), запрет '
             'редактирования чужого путеводителя (403), избранное и '
             'административная панель. Все 13 тестов проходят; '
             'дополнительно проверено, что администратор открывает /admin/ '
             'и список достопримечательностей (код 200).', align=JUSTIFY)
    blank(doc, 1)
    caption(doc, 'Таблица 6.1 — Проверки пользовательских сценариев')
    add_table(doc, ['Сценарий', 'Ожидаемый результат', 'Статус'], [
        ['Аноним открывает /profile/', 'Редирект на /login/', 'OK'],
        ['Вход user / user12345', 'Успешный вход, профиль доступен', 'OK'],
        ['Регистрация нового пользователя', 'Создан с ролью USER', 'OK'],
        ['Чужой заказ в /payment/<id>/', '404 Not Found', 'OK'],
        ['Чужой путеводитель в /guide/edit/<id>/', '403 Forbidden', 'OK'],
        ['Доступ к /admin/ под admin', '200 OK', 'OK'],
        ['Выход из системы', 'Сессия завершена, защищённые страницы недоступны', 'OK'],
    ], widths=[6.1, 7.6, 2.8], size=9)
    blank(doc, 1)

    heading(doc, '7. Выводы')
    blank(doc, 1)
    for item in [
        'Реализованы регистрация, вход, выход, личный кабинет и '
        'редактирование профиля; пароли хранятся в хешированном виде.',
        'Настроено разграничение доступа: декоратор login_required, '
        'проверка владельца заказа и авторства путеводителя, доступ к '
        'административной панели только для staff.',
        'Созданы пользователи с разными правами и проверены сценарии '
        'входа и ограничений; проект продолжает единый домен '
        'лабораторных работ 1–6 и объединяет их наработки.',
    ]:
        bullet(doc, item)
    blank(doc, 1)

    heading(doc, '8. Запуск и демо-учётные записи')
    blank(doc, 1)
    add_commands(doc, [
        'python -m pip install -r requirements.txt',
        'python manage.py migrate',
        'python manage.py seed_demo',
        'python manage.py runserver',
        '# http://127.0.0.1:8000/login/',
        '# admin / admin12345 — администратор',
        '# user / user12345 — пользователь',
        '# traveler / traveler12345 — пользователь',
    ])
    path = REPORTS_DIR / 'Отчет_Пользователи_приложения.docx'
    doc.save(str(path))
    return path


def main():
    REPORTS_DIR.mkdir(exist_ok=True)
    for builder in (build_models_report, build_templates_report,
                    build_users_report):
        path = builder()
        print(f'Сформирован: {path}')


if __name__ == '__main__':
    main()
