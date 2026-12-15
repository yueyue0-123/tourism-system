# -*- coding: utf-8 -*-
"""
generate_presentation.py — формирование презентации проекта «Туристическая ИС».

Результат:
    presentation/Презентация_Туристическая_ИС.pptx
    presentation/Доклад_к_презентации.md

Запуск:
    python presentation/generate_presentation.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
SCREENSHOTS = HERE / 'screenshots'
PPTX_PATH = HERE / 'Презентация_Туристическая_ИС.pptx'
SPEECH_PATH = HERE / 'Доклад_к_презентации.md'

FONT = 'Arial'
NAVY = RGBColor(15, 23, 42)
PRIMARY = RGBColor(30, 58, 138)
BLUE = RGBColor(37, 99, 235)
LIGHT_BLUE = RGBColor(239, 246, 255)
BORDER = RGBColor(226, 232, 240)
TEXT = RGBColor(31, 41, 51)
MUTED = RGBColor(100, 116, 139)
WHITE = RGBColor(255, 255, 255)
ACCENT = RGBColor(245, 158, 11)
GREEN = RGBColor(22, 163, 74)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def textbox(slide, x, y, w, h, text, size=16, bold=False, color=TEXT,
            align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, italic=False,
            line_spacing=None):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    if line_spacing:
        p.line_spacing = line_spacing
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.name = FONT
    run.font.color.rgb = color
    return box


def bullets(slide, x, y, w, h, items, size=16, color=TEXT, spacing=10):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    for index, item in enumerate(items):
        p = tf.paragraphs[0] if index == 0 else tf.add_paragraph()
        p.space_after = Pt(spacing)
        p.line_spacing = 1.05
        run = p.add_run()
        run.text = f'•  {item}'
        run.font.size = Pt(size)
        run.font.name = FONT
        run.font.color.rgb = color
    return box


def rect(slide, x, y, w, h, fill, line=None, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    shp = slide.shapes.add_shape(
        shape, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(1)
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        try:
            shp.adjustments[0] = 0.08
        except Exception:
            pass
    return shp


def card(slide, x, y, w, h, title, body='', title_color=PRIMARY,
         fill=WHITE, title_size=15, body_size=11.5):
    shape = rect(slide, x, y, w, h, fill, BORDER)
    tf = shape.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = Inches(0.18)
    tf.margin_right = Inches(0.14)
    tf.margin_top = Inches(0.13)
    tf.margin_bottom = Inches(0.08)
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = title
    run.font.size = Pt(title_size)
    run.font.bold = True
    run.font.name = FONT
    run.font.color.rgb = title_color
    if body:
        p2 = tf.add_paragraph()
        p2.space_before = Pt(4)
        run2 = p2.add_run()
        run2.text = body
        run2.font.size = Pt(body_size)
        run2.font.name = FONT
        run2.font.color.rgb = TEXT
    return shape


def header(slide, title, subtitle=None):
    rect(slide, 0, 0, 13.333, 0.86, PRIMARY, shape=MSO_SHAPE.RECTANGLE)
    rect(slide, 0, 0.86, 13.333, 0.045, ACCENT, shape=MSO_SHAPE.RECTANGLE)
    textbox(slide, 0.55, 0.17, 11.5, 0.52, title, size=25, bold=True,
            color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
    if subtitle:
        textbox(slide, 0.55, 0.97, 12.2, 0.32, subtitle, size=12.5,
                color=MUTED)


def footer(slide, number):
    textbox(slide, 0.55, 7.15, 9.0, 0.22,
            'Туристическая информационная система · Django backend · 2026',
            size=9, color=MUTED)
    textbox(slide, 11.9, 7.15, 0.85, 0.22, str(number), size=9,
            color=MUTED, align=PP_ALIGN.RIGHT)


def screenshot(slide, name, x, y, w, h, caption=''):
    path = SCREENSHOTS / name
    if not path.exists():
        card(slide, x, y, w, h, 'Нет скриншота', name)
        return
    iw, ih = Image.open(path).size
    scale = min(w / iw, h / ih)
    pw, ph = iw * scale, ih * scale
    left = x + (w - pw) / 2
    top = y + (h - ph) / 2
    slide.shapes.add_picture(str(path), Inches(left), Inches(top),
                             width=Inches(pw), height=Inches(ph))
    if caption:
        textbox(slide, x, y + h + 0.06, w, 0.24, caption, size=10,
                color=MUTED, align=PP_ALIGN.CENTER)


def line(slide, x1, y1, x2, y2, color=BORDER, width=1.2):
    conn = slide.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1),
        Inches(x2), Inches(y2))
    conn.line.color.rgb = color
    conn.line.width = Pt(width)
    return conn


def ellipse(slide, x, y, w, h, text='', size=9.5, fill=WHITE,
            line_color=PRIMARY):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = line_color
    shape.line.width = Pt(1.1)
    if text:
        tf = shape.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = Inches(0.05)
        tf.margin_right = Inches(0.05)
        tf.margin_top = 0
        tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        run = p.add_run()
        run.text = text
        run.font.size = Pt(size)
        run.font.name = FONT
        run.font.color.rgb = TEXT
    return shape


def actor(slide, x, y, label, color=PRIMARY):
    head = slide.shapes.add_shape(
        MSO_SHAPE.OVAL, Inches(x + 0.18), Inches(y),
        Inches(0.26), Inches(0.26))
    head.fill.solid()
    head.fill.fore_color.rgb = WHITE
    head.line.color.rgb = color
    head.line.width = Pt(1.3)
    line(slide, x + 0.31, y + 0.26, x + 0.31, y + 0.60, color, 1.5)
    line(slide, x + 0.10, y + 0.40, x + 0.52, y + 0.40, color, 1.3)
    line(slide, x + 0.31, y + 0.60, x + 0.14, y + 0.84, color, 1.5)
    line(slide, x + 0.31, y + 0.60, x + 0.48, y + 0.84, color, 1.5)
    textbox(slide, x - 0.35, y + 0.87, 1.32, 0.5, label, size=9.5,
            bold=True, color=color, align=PP_ALIGN.CENTER)


def table(slide, x, y, w, h, headers, rows, font_size=10.5,
          col_widths=None):
    shape = slide.shapes.add_table(
        len(rows) + 1, len(headers), Inches(x), Inches(y),
        Inches(w), Inches(h))
    tbl = shape.table
    if col_widths:
        for idx, cw in enumerate(col_widths):
            tbl.columns[idx].width = Inches(cw)
    for j, head in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.text = ''
        cell.fill.solid()
        cell.fill.fore_color.rgb = PRIMARY
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        run = p.add_run()
        run.text = str(head)
        run.font.bold = True
        run.font.size = Pt(font_size)
        run.font.name = FONT
        run.font.color.rgb = WHITE
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    for i, row in enumerate(rows, 1):
        for j, value in enumerate(row):
            cell = tbl.cell(i, j)
            cell.text = ''
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE if i % 2 else LIGHT_BLUE
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            run = p.add_run()
            run.text = str(value)
            run.font.size = Pt(font_size)
            run.font.name = FONT
            run.font.color.rgb = TEXT
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.03)
            cell.margin_bottom = Inches(0.03)
    return tbl


def use_case_diagram(slide):
    """Рисует диаграмму вариантов использования на слайде."""
    rect(slide, 1.10, 1.35, 6.95, 5.4, LIGHT_BLUE, BORDER)
    textbox(slide, 1.28, 1.42, 6.6, 0.28,
            'Туристическая информационная система', size=10, bold=True,
            color=PRIMARY)

    visitor_center = (0.86, 3.60)
    admin_center = (8.45, 3.85)
    # связи «актор — вариант использования» рисуются до овалов
    visitor_targets = [
        (2.52, 2.11), (2.52, 2.91), (2.52, 3.71), (2.52, 4.51),
        (2.52, 5.31), (5.20, 2.11), (5.20, 2.91),
    ]
    for cx, cy in visitor_targets:
        line(slide, visitor_center[0], visitor_center[1], cx, cy,
             BORDER, 1.0)
    for cy in (3.71, 4.51, 5.31):
        line(slide, admin_center[0], admin_center[1], 5.20, cy,
             BORDER, 1.0)

    # варианты использования: посетитель
    for y, label in [
        (1.80, 'Просмотр каталога и поиск'),
        (2.60, 'Бронирование билетов'),
        (3.40, 'Оплата заказов'),
        (4.20, 'Личный кабинет и избранное'),
        (5.00, 'Регистрация и вход'),
    ]:
        ellipse(slide, 1.35, y, 2.35, 0.62, label, size=9)
    for y, label in [
        (1.80, 'Проживание рядом'),
        (2.60, 'Путеводители и отзывы'),
    ]:
        ellipse(slide, 4.05, y, 2.30, 0.62, label, size=9)

    # варианты использования: администратор
    for y, label in [
        (3.40, 'Управление справочниками'),
        (4.20, 'Управление пользователями'),
        (5.00, 'Управление заказами'),
    ]:
        ellipse(slide, 4.05, y, 2.30, 0.62, label, size=9)

    actor(slide, 0.55, 3.15, 'Гость /\nпользователь')
    actor(slide, 8.15, 3.40, 'Администратор')


def new_slide(title, subtitle=None, number=None):
    slide = prs.slides.add_slide(BLANK)
    header(slide, title, subtitle)
    if number is not None:
        footer(slide, number)
    return slide


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


# ──────────────────────────────────────────────────────────────────────────
#  Слайд 1 — титульный
# ──────────────────────────────────────────────────────────────────────────
slide = prs.slides.add_slide(BLANK)
bg = slide.background.fill
bg.solid()
bg.fore_color.rgb = NAVY
rect(slide, 0, 0, 0.16, 7.5, ACCENT, shape=MSO_SHAPE.RECTANGLE)
rect(slide, 9.8, 0, 3.533, 7.5, PRIMARY, shape=MSO_SHAPE.RECTANGLE)
textbox(slide, 0.8, 0.75, 8.5, 0.3, 'ПРОЕКТНАЯ ПРЕЗЕНТАЦИЯ',
        size=12, bold=True, color=ACCENT)
textbox(slide, 0.8, 1.25, 8.7, 1.75,
        'Туристическая\nинформационная система', size=40, bold=True,
        color=WHITE, line_spacing=1.0)
textbox(slide, 0.8, 3.05, 8.4, 0.8,
        'Django-приложение: модели, шаблоны, пользователи',
        size=18, color=RGBColor(191, 219, 254))
textbox(slide, 0.8, 6.45, 8.3, 0.5,
        'Выполнил: студент гр. ПРИ-223 Чэнь Гэ\nВладимир, 2026',
        size=12.5, color=RGBColor(203, 213, 225), line_spacing=1.25)
for index, (value, label) in enumerate([
    ('12', 'моделей'), ('21', 'страница'), ('13', 'тестов')]):
    x = 0.8 + index * 1.75
    card(slide, x, 4.55, 1.55, 1.05, value, label, title_color=PRIMARY,
         title_size=26, body_size=10.5)
textbox(slide, 10.45, 3.1, 2.2, 1.4,
        'godss\nbackend/', size=26, bold=True, color=WHITE)
textbox(slide, 10.45, 4.65, 2.2, 0.8,
        'Django 6.1\nSQLite · Templates · Auth',
        size=11.5, color=RGBColor(191, 219, 254), line_spacing=1.35)
notes(slide,
      'Добрый день! Представляю туристическую информационную систему — '
      'Django-приложение, в котором объединены наработки шести лабораторных '
      'работ: модели, шаблоны, аутентификация и пользователи.')

# ──────────────────────────────────────────────────────────────────────────
#  Слайд 2 — описание предметной области
# ──────────────────────────────────────────────────────────────────────────
slide = new_slide('Описание предметной области',
                  'Туристическая информационная система (godss)', 2)
card(slide, 0.55, 1.35, 6.0, 2.25, 'Назначение системы',
     'Единый сервис для поиска достопримечательностей, покупки билетов, '
     'подбора проживания и публикации личных путеводителей.',
     title_size=16, body_size=12.5)
card(slide, 6.8, 1.35, 5.98, 2.25, 'Роли пользователей',
     'Гость: просмотр каталога и путеводителей. Пользователь: заказы, '
     'оплата, избранное и личные путеводители. Администратор: управление '
     'данными и пользователями.', title_size=16, body_size=11.5)
card(slide, 0.55, 3.85, 6.0, 2.25, 'Основные процессы',
     'Каталог → билеты → заказ → оплата → проживание → отзывы → '
     'путеводители → личный кабинет.', title_size=16, body_size=12.5)
card(slide, 6.8, 3.85, 5.98, 2.25, 'Проект и данные',
     'Продолжение домена godss и сущности Scenic из лабораторных работ '
     '1–6: 9 достопримечательностей, 5 категорий, 12 моделей.',
     title_size=16, body_size=12)
rect(slide, 0.55, 6.32, 12.23, 0.5, LIGHT_BLUE, BORDER)
textbox(slide, 0.8, 6.43, 11.8, 0.28,
        'Предметная область: организация самостоятельного туризма и '
        'сопровождение поездки пользователя',
        size=12, bold=True, color=PRIMARY, align=PP_ALIGN.CENTER)
notes(slide,
      'Предметная область — организация самостоятельного туризма и '
      'сопровождение поездки пользователя. Система автоматизирует '
      'справочник достопримечательностей, продажу билетов, подбор '
      'проживания, путеводители, отзывы и личный кабинет. Проект '
      'продолжает домен godss и сущность Scenic из шести лабораторных работ.')

# ──────────────────────────────────────────────────────────────────────────
#  Слайд 3 — функции системы и диаграмма вариантов использования
# ──────────────────────────────────────────────────────────────────────────
slide = new_slide('Функции системы и диаграмма вариантов использования',
                  'Акторы: гость, зарегистрированный пользователь, '
                  'администратор', 3)
use_case_diagram(slide)
rect(slide, 9.25, 1.35, 3.55, 5.4, WHITE, BORDER)
textbox(slide, 9.48, 1.55, 3.1, 0.35, 'Функции системы', size=15,
        bold=True, color=PRIMARY)
bullets(slide, 9.48, 2.05, 3.1, 4.4, [
    'Каталог: поиск, категории, карточка',
    'Билеты: выбор, заказ, оплата и чек',
    'Проживание: каталог и отзывы',
    'Путеводители: чтение, создание, правка',
    'Личный кабинет: заказы и избранное',
    'Регистрация, вход и роли',
    'Администрирование данных',
], size=11, spacing=6)
notes(slide,
      'На диаграмме показаны акторы и основные варианты использования. '
      'Гость и зарегистрированный пользователь работают с каталогом, '
      'билетами, проживанием, путеводителями и личным кабинетом; '
      'администратор управляет справочниками, пользователями и заказами.')

# ──────────────────────────────────────────────────────────────────────────
#  Слайд 4 — архитектура
# ──────────────────────────────────────────────────────────────────────────
slide = new_slide('Архитектура и стек',
                  'Django 6.1.1 · SQLite · Django Templates · Django Auth · '
                  'Admin', 4)
items = [
    ('Клиент', 'Django-шаблоны, HTML/CSS, адаптивная вёрстка и общая '
               'навигация.', BLUE),
    ('Сервер', 'Маршруты, представления, формы, CSRF-защита и сообщения '
               'пользователю.', PRIMARY),
    ('Данные', '12 моделей, ORM Django, SQLite, миграции и ограничения '
               'целостности.', RGBColor(15, 118, 110)),
    ('Доступ', 'Регистрация, вход/выход, профиль, роли USER/ADMIN и '
               'Django Admin.', RGBColor(180, 83, 9)),
]
for index, (title, body, color) in enumerate(items):
    x = 0.55 + index * 3.1
    card(slide, x, 1.55, 2.85, 2.05, title, body, title_color=color,
         title_size=18, body_size=11.5)
card(slide, 0.55, 4.10, 12.23, 1.15, 'Поток данных',
     'Браузер → URL-маршрут → View → Form/Model → ORM → SQLite → шаблон → '
     'HTML-страница', title_size=16, body_size=14)
card(slide, 0.55, 5.55, 5.95, 1.15, 'Версионирование',
     'Git / GitHub: репозиторий tourism-system, каталог backend/.',
     title_color=GREEN, title_size=16, body_size=12)
card(slide, 6.83, 5.55, 5.95, 1.15, 'Проверка качества',
     'manage.py check, миграции, 13 автоматических тестов, smoke-проверка '
     'страниц.', title_color=GREEN, title_size=16, body_size=11.5)
notes(slide,
      'Архитектура классическая для Django: шаблоны отвечают за интерфейс, '
      'представления и формы — за обработку запросов, модели и ORM — за '
      'данные. Аутентификация и административная панель — встроенные '
      'механизмы Django.')

# ──────────────────────────────────────────────────────────────────────────
#  Слайд 5 — структура базы данных
# ──────────────────────────────────────────────────────────────────────────
slide = new_slide('Структура базы данных',
                  '12 моделей Django ORM · SQLite · миграция 0001_initial', 5)
models = [
    ('User', 'username, email, nickname, role'),
    ('ScenicCategory', 'name, parent, sort_order'),
    ('Scenic', 'name, location, category, price, rating'),
    ('Ticket', 'scenic, ticketName, price, stock'),
    ('Order', 'user, ticket, visitDate, total, status'),
    ('Payment', 'order, amount, method, status'),
    ('Accommodation', 'name, type, scenic, priceRange'),
    ('AccommodationReview', 'accommodation, user, rating'),
    ('Guide', 'user, title, content, views, status'),
    ('Comment', 'user, scenic, rating, likeCount'),
    ('ScenicCollection', 'user + scenic (unique)'),
    ('GuideCollection', 'user + guide (unique)'),
]
for index, (name, desc) in enumerate(models):
    row, col = divmod(index, 4)
    x = 0.55 + col * 3.10
    y = 1.38 + row * 1.42
    card(slide, x, y, 2.85, 1.17, name, desc, title_size=13.5,
         body_size=9.5)
rect(slide, 0.55, 5.95, 12.23, 0.72, LIGHT_BLUE, BORDER)
textbox(slide, 0.8, 6.08, 11.8, 0.42,
        'Связи: User → Order / Guide / Collection;  Scenic → Ticket / '
        'Accommodation / Comment;  Order → Payment',
        size=12.5, bold=True, color=PRIMARY)
notes(slide,
      'Структура базы данных включает 12 моделей. Для ключевых таблиц '
      'заданы индексы и ограничения целостности; связи между таблицами '
      'показаны на следующем слайде.')

# ──────────────────────────────────────────────────────────────────────────
#  Слайд 6 — связи таблиц и ограничения
# ──────────────────────────────────────────────────────────────────────────
slide = new_slide('Связи таблиц и ограничения',
                  'Внешние ключи, M:N-связи через промежуточные модели и '
                  'CHECK-ограничения', 6)
table(slide, 0.55, 1.35, 8.0, 4.9, ['Связь', 'Тип', 'Реализация'], [
    ['User → Order / Guide / Review', '1:N', 'ForeignKey'],
    ['ScenicCategory → Scenic', '1:N', 'ForeignKey'],
    ['Scenic → Ticket / Accommodation', '1:N', 'ForeignKey'],
    ['Scenic → Comment / Collection', '1:N / M:N', 'FK / UniqueConstraint'],
    ['Ticket → Order', '1:N', 'ForeignKey'],
    ['Order → Payment', '1:N', 'ForeignKey'],
    ['Accommodation → Review', '1:N', 'ForeignKey'],
    ['User ↔ Scenic / Guide', 'M:N', 'Collection + UniqueConstraint'],
], font_size=10, col_widths=[4.9, 1.1, 1.9])
rect(slide, 8.85, 1.35, 3.93, 5.2, LIGHT_BLUE, BORDER)
textbox(slide, 9.08, 1.55, 3.45, 0.35, 'Ограничения', size=15, bold=True,
        color=PRIMARY)
bullets(slide, 9.08, 2.05, 3.45, 4.2, [
    'CHECK: price >= 0, rating 0..5',
    'CHECK: quantity >= 1, total >= 0',
    'Unique (user, scenic) и (user, guide)',
    'Индексы: Scenic(name, category, price)',
    'PROTECT: Order → Ticket / Scenic',
    'CASCADE: платежи, отзывы, избранное',
], size=11, spacing=6)
notes(slide,
      'Показаны основные связи: один пользователь может иметь много '
      'заказов, путеводителей и комментариев; достопримечательность связана '
      'с билетами, проживанием и отзывами; избранное реализовано через '
      'промежуточные модели с уникальными парами. Для таблиц заданы '
      'индексы и CHECK-ограничения.')

# ──────────────────────────────────────────────────────────────────────────
#  Слайд 7 — страницы приложения
# ──────────────────────────────────────────────────────────────────────────
slide = new_slide('Страницы приложения',
                  '21 пользовательская страница: 13 общедоступных и 8 в '
                  'личном кабинете', 7)
card(slide, 0.55, 1.35, 6.0, 5.3, 'Общедоступные страницы', '',
     title_size=15)
bullets(slide, 0.85, 1.95, 5.4, 4.45, [
    'Главная — /',
    'Каталог — /scenic/, /scenic/<id>/, /scenic/category/<id>/',
    'Билеты — /tickets/',
    'Проживание — /accommodation/, /accommodation/<id>/',
    'Путеводители — /guide/, /guide/detail/<id>/',
    'Вход и регистрация — /login/, /register/',
    'Оплата — /payment/result/, /payment-failed/',
], size=11.5, spacing=7)
card(slide, 6.8, 1.35, 5.98, 2.35, 'Личный кабинет (вход)', '',
     title_size=15, title_color=BLUE)
bullets(slide, 7.1, 1.90, 5.4, 1.6, [
    'Личный кабинет — /profile/',
    'Мои заказы — /orders/',
    'Бронирование — /ticket/booking/<id>/',
    'Оплата заказа — /payment/alipay/<id>/',
], size=10.5, spacing=3)
card(slide, 6.8, 3.9, 5.98, 2.75, 'Путеводители и служебные маршруты', '',
     title_size=15, title_color=BLUE)
bullets(slide, 7.1, 4.45, 5.4, 1.95, [
    'Создание/редактирование — /guide/edit/',
    'Мои путеводители — /my-guide/',
    'Избранное — /collection/',
    'Выход — /logout/ (POST)',
    'Избранное — /collection/.../toggle/ (POST)',
    'Админ-панель — /admin/',
], size=10.5, spacing=3)
notes(slide,
      'Страницы разделены на общедоступные и личный кабинет. Для каждой '
      'страницы определён маршрут, шаблон и правила доступа; действия '
      'выхода и переключения избранного выполняются POST-запросами.')

# ──────────────────────────────────────────────────────────────────────────
#  Слайд 5 — каталог
# ──────────────────────────────────────────────────────────────────────────
slide = new_slide('Каталог достопримечательностей',
                  'Поиск, фильтр по категории и карточки объектов', 8)
screenshot(slide, '02_scenic_list.png', 0.55, 1.35, 7.0, 4.55,
           'Страница /scenic/')
bullets(slide, 7.95, 1.55, 4.8, 4.2, [
    'Поиск по названию, описанию и местоположению.',
    'Фильтр по категориям: природа, история, парки, город, деревня.',
    'Карточки с рейтингом, ценой и кратким описанием.',
    '9 демонстрационных объектов из данных godss.',
    'Переход к полной карточке — /scenic/<id>/.',
], size=15)
notes(slide,
      'Каталог использует реальные данные из базы. Поиск и фильтр работают '
      'через ORM-запросы, а список выводится общим шаблоном scenic_list.html.')

# ──────────────────────────────────────────────────────────────────────────
#  Слайд 6 — детальная страница
# ──────────────────────────────────────────────────────────────────────────
slide = new_slide('Карточка достопримечательности',
                  'Описание, билеты, проживание, отзывы и избранное', 9)
screenshot(slide, '03_scenic_detail.png', 0.55, 1.35, 6.2, 4.85,
           'Страница /scenic/2/ — Эрмитаж')
bullets(slide, 7.15, 1.55, 5.6, 4.3, [
    'Категория, рейтинг, количество отзывов и режим работы.',
    'Список билетов с ценами и остатком; кнопка бронирования.',
    'Объекты проживания рядом с переходом на карточку.',
    'Отзывы пользователей и кнопка добавления в избранное.',
    'Действия доступны только после входа (избранное, бронирование).',
], size=15)
notes(slide,
      'На карточке собраны связанные сущности: билеты, проживание и '
      'комментарии. Для авторизованного пользователя появляется кнопка '
      'избранного, а бронирование требует входа.')

# ──────────────────────────────────────────────────────────────────────────
#  Слайд 7 — билеты и оплата
# ──────────────────────────────────────────────────────────────────────────
slide = new_slide('Билеты, заказы и оплата',
                  'Полный пользовательский сценарий: выбор → заказ → '
                  'оплата → результат', 10)
screenshot(slide, '09_booking.png', 0.55, 1.35, 6.2, 4.3,
           'Форма бронирования /ticket/booking/3/')
bullets(slide, 7.15, 1.50, 5.6, 3.0, [
    'Остаток билетов проверяется формой и уменьшается при заказе.',
    'Order хранит снимок названия, цену и итоговую сумму.',
    'Статусы заказа: не оплачен, оплачен, завершён, отменён.',
    'Payment фиксирует способ оплаты, сумму и номер транзакции.',
    'Оплата демонстрационная: платёж подтверждается сразу.',
], size=14)
# Поток из четырёх шагов
flow = ['Билет', 'Заказ', 'Оплата', 'Чек']
for index, label in enumerate(flow):
    x = 0.55 + index * 3.1
    rect(slide, x, 6.0, 2.75, 0.62, LIGHT_BLUE, BORDER)
    textbox(slide, x, 6.12, 2.75, 0.35, label, size=15, bold=True,
            color=PRIMARY, align=PP_ALIGN.CENTER)
    if index < 3:
        textbox(slide, x + 2.78, 6.12, 0.32, 0.35, '→', size=17, bold=True,
                color=ACCENT, align=PP_ALIGN.CENTER)
notes(slide,
      'Билеты привязаны к достопримечательностям, заказ — к пользователю и '
      'билету. После оплаты создаётся запись платежа, а заказ получает статус '
      '«Оплачен». В реальном проекте здесь будет платёжный шлюз.')

# ──────────────────────────────────────────────────────────────────────────
#  Слайд 8 — путеводители
# ──────────────────────────────────────────────────────────────────────────
slide = new_slide('Путеводители пользователей',
                  'Пользовательский контент: чтение, создание и редактирование', 11)
screenshot(slide, '05_guides.png', 0.55, 1.35, 7.0, 4.55,
           'Страница /guide/')
bullets(slide, 7.95, 1.55, 4.8, 4.2, [
    'Каталог опубликованных путеводителей с поиском.',
    'Просмотр, счётчик просмотров и избранное.',
    'Создание и редактирование только для автора.',
    'Черновики видны автору и администратору.',
    'В демо-данных — три путеводителя пользователей.',
], size=15)
notes(slide,
      'Путеводители — пользовательский контент. Автор может создавать и '
      'редактировать свои записи; проверка владельца выполняется в '
      'представлении.')

# ──────────────────────────────────────────────────────────────────────────
#  Слайд 9 — пользователи
# ──────────────────────────────────────────────────────────────────────────
slide = new_slide('Пользователи и разграничение доступа',
                  'Регистрация, вход, профиль, роли USER и ADMIN', 12)
screenshot(slide, '06_login.png', 0.55, 1.30, 3.95, 2.55,
           'Вход /login/')
screenshot(slide, '07_profile.png', 4.75, 1.30, 3.95, 2.55,
           'Личный кабинет /profile/')
card(slide, 9.0, 1.30, 3.78, 2.55, 'Права доступа', '', title_size=15)
bullets(slide, 9.22, 1.85, 3.35, 1.85, [
    'login_required для личного кабинета',
    'автор — только свои путеводители',
    'заказ — только владелец',
    'администратор — Django Admin',
], size=11.5, spacing=5)
users = [
    ('admin', 'admin@example.com', 'ADMIN', 'все права, /admin/'),
    ('user', 'anna@example.com', 'USER', 'заказы, путеводители, избранное'),
    ('traveler', 'igor@example.com', 'USER', 'просмотр, заказы, путеводители'),
]
for index, (login, email, role, access) in enumerate(users):
    x = 0.55 + index * 4.10
    card(slide, x, 4.35, 3.85, 1.05, login,
         f'{email} · {role}\n{access}', title_size=14, body_size=10)
rect(slide, 0.55, 5.75, 12.23, 0.8, LIGHT_BLUE, BORDER)
textbox(slide, 0.8, 5.9, 11.8, 0.45,
        'Регистрация создаёт пользователя с ролью USER; пароли хранятся в '
        'хешированном виде средствами Django.',
        size=12.5, color=PRIMARY)
notes(slide,
      'Для демонстрации созданы три пользователя. Регистрация по умолчанию '
      'даёт роль USER. Доступ к личному кабинету и действиям защищён '
      'проверками входа и владельца объекта.')

# ──────────────────────────────────────────────────────────────────────────
#  Слайд 10 — тестирование
# ──────────────────────────────────────────────────────────────────────────
slide = new_slide('Тестирование и демонстрационные данные',
                  'Автоматические проверки и наполнение базы', 13)
metrics = [
    ('9', 'достопримечательностей'), ('12', 'типов билетов'),
    ('9', 'объектов проживания'), ('3', 'путеводителя'),
    ('5', 'категорий'), ('13', 'тестов'),
]
for index, (value, label) in enumerate(metrics):
    row, col = divmod(index, 3)
    x = 0.55 + col * 2.55
    y = 1.40 + row * 1.35
    card(slide, x, y, 2.35, 1.12, value, label, title_size=26,
         body_size=10.5, title_color=BLUE)
screenshot(slide, '08_orders.png', 8.35, 1.35, 4.4, 3.4,
           'Мои заказы /orders/')
rect(slide, 0.55, 4.45, 7.35, 2.15, WHITE, BORDER)
textbox(slide, 0.8, 4.6, 6.9, 0.3, 'Что проверяют тесты',
        size=14, bold=True, color=PRIMARY)
bullets(slide, 0.8, 5.0, 6.9, 1.4, [
    'доступность публичных страниц и редиректы защищённых;',
    'поиск, категории, карточка и счётчик просмотров;',
    'регистрация, вход/выход и права владельца;',
    'создание заказа, оплата, избранное и модели.',
], size=11.5, spacing=3)
textbox(slide, 8.35, 5.1, 4.4, 0.8,
        'python manage.py test tourism\n→ Ran 13 tests ... OK',
        size=12, bold=True, color=GREEN)
notes(slide,
      'Тесты покрывают модели, публичные страницы, аутентификацию, заказы и '
      'оплату, создание путеводителей и избранное. База наполняется '
      'командой seed_demo: 9 объектов, 12 билетов, 9 мест проживания.')

# ──────────────────────────────────────────────────────────────────────────
#  Слайд 14 — Git-репозиторий и запуск
# ──────────────────────────────────────────────────────────────────────────
slide = new_slide('Git-репозиторий и запуск',
                  'Ссылка на репозиторий и инструкция по запуску проекта', 14)
rect(slide, 0.55, 1.35, 5.95, 2.2, WHITE, BORDER)
textbox(slide, 0.8, 1.52, 5.4, 0.32, 'GitHub', size=17, bold=True,
        color=PRIMARY)
textbox(slide, 0.8, 1.98, 5.35, 0.28, 'Репозиторий:', size=12, bold=True,
        color=TEXT)
textbox(slide, 0.8, 2.28, 5.35, 0.3,
        'https://github.com/yueyue0-123/tourism-system',
        size=11.5, color=BLUE).text_frame.paragraphs[0].runs[0].hyperlink.address = (
            'https://github.com/yueyue0-123/tourism-system')
textbox(slide, 0.8, 2.65, 5.35, 0.28,
        'Каталог проекта: backend/  ·  ветка master',
        size=11.5, color=TEXT)
textbox(slide, 0.8, 3.0, 5.35, 0.28,
        'README: backend/README.md — команды запуска',
        size=10.5, color=MUTED)
rect(slide, 0.55, 3.85, 5.95, 1.7, WHITE, BORDER)
textbox(slide, 0.8, 4.0, 5.35, 0.32, 'Материалы в репозитории',
        size=15, bold=True, color=PRIMARY)
bullets(slide, 0.8, 4.42, 5.35, 1.05, [
    'Отчёты: backend/reports/',
    'Презентация и доклад: backend/presentation/',
    'Список страниц: backend/PAGES.md',
], size=11.5, spacing=3)
rect(slide, 6.75, 1.35, 6.03, 4.2, WHITE, BORDER)
textbox(slide, 6.98, 1.52, 5.5, 0.32, 'Запуск проекта', size=17,
        bold=True, color=PRIMARY)
textbox(slide, 6.98, 2.0, 5.55, 2.7,
        'cd backend\n'
        'python -m pip install -r requirements.txt\n'
        'python manage.py migrate\n'
        'python manage.py seed_demo\n'
        'python manage.py runserver\n'
        '# http://127.0.0.1:8000/\n'
        'python manage.py test tourism',
        size=12, color=TEXT, line_spacing=1.15)
rect(slide, 0.55, 5.9, 12.23, 0.85, LIGHT_BLUE, BORDER)
textbox(slide, 0.8, 6.02, 11.8, 0.32,
        'Демо-пользователи: admin / admin12345 · user / user12345 · '
        'traveler / traveler12345',
        size=12, bold=True, color=PRIMARY)
textbox(slide, 0.8, 6.38, 11.8, 0.28,
        'Инструкция по установке и запуску находится в файле '
        'backend/README.md репозитория.',
        size=10.5, color=MUTED)
notes(slide,
      'Проект размещён в GitHub-репозитории tourism-system в каталоге '
      'backend/. Инструкция по запуску находится в backend/README.md: '
      'установить зависимости, выполнить миграции, заполнить базу командой '
      'seed_demo и запустить сервер. Для демонстрации созданы пользователи '
      'admin, user и traveler.')

# ──────────────────────────────────────────────────────────────────────────
#  Слайд 15 — итоги и развитие
# ──────────────────────────────────────────────────────────────────────────
slide = new_slide('Итоги и направления развития',
                  'Что удалось сделать и какие шаги остаются', 15)
card(slide, 0.55, 1.45, 6.0, 4.7, 'Сделано', '', title_size=18,
     title_color=GREEN)
bullets(slide, 0.85, 2.05, 5.4, 3.85, [
    '12 моделей с индексами и ограничениями.',
    '21 пользовательская страница и полноценные шаблоны.',
    'Регистрация, вход/выход, профиль и разграничение доступа.',
    'Заказы, оплата, отзывы, путеводители и избранное.',
    '13 тестов, демо-данные, Django Admin и Git-репозиторий.',
    'Презентация и доклад для защиты проекта.',
], size=15)
card(slide, 6.95, 1.45, 5.83, 4.7, 'Дальше', '', title_size=18,
     title_color=BLUE)
bullets(slide, 7.25, 2.05, 5.25, 3.85, [
    'Интеграция реального платёжного шлюза.',
    'Загрузка изображений, обложек и аватаров.',
    'Модерация комментариев и путеводителей.',
    'Вспомогательные сущности: баннеры, файлы, коды.',
    'Расширенные административные страницы.',
    'Подготовка к развёртыванию на сервере.',
], size=15)
notes(slide,
      'Проект уже демонстрирует полный основной сценарий: каталог, билеты, '
      'заказ, оплата, личные путеводители и избранное. Дальше — '
      'интеграции, загрузка файлов, модерация и развёртывание.')

# ──────────────────────────────────────────────────────────────────────────
#  Слайд 12 — финал
# ──────────────────────────────────────────────────────────────────────────
slide = prs.slides.add_slide(BLANK)
bg = slide.background.fill
bg.solid()
bg.fore_color.rgb = NAVY
rect(slide, 0, 0, 0.16, 7.5, ACCENT, shape=MSO_SHAPE.RECTANGLE)
textbox(slide, 0.8, 1.6, 11.5, 1.2, 'Спасибо за внимание!',
        size=42, bold=True, color=WHITE)
textbox(slide, 0.8, 2.9, 11.0, 0.6, 'Вопросы и обсуждение',
        size=20, color=RGBColor(191, 219, 254))
rect(slide, 0.8, 4.15, 5.2, 1.25, RGBColor(30, 41, 59),
     RGBColor(51, 65, 85))
textbox(slide, 1.05, 4.35, 4.7, 0.9,
        'Репозиторий\nhttps://github.com/yueyue0-123/tourism-system',
        size=13, color=RGBColor(203, 213, 225), line_spacing=1.25)
textbox(slide, 0.8, 6.65, 11.0, 0.4,
        'Туристическая информационная система · Django backend · ВлГУ, 2026',
        size=11, color=RGBColor(148, 163, 184))
notes(slide,
      'Спасибо за внимание. Готов ответить на вопросы по моделям, страницам, '
      'пользователям и дальнейшему развитию проекта.')

prs.save(str(PPTX_PATH))
print(f'Презентация сохранена: {PPTX_PATH}')

# Доклад (тезисы для выступления)
speech = """# Доклад к презентации

## Слайд 1. Титульный
Добрый день! Представляю туристическую информационную систему — Django-приложение,
в котором объединены наработки шести лабораторных работ: модели, шаблоны,
аутентификация и пользователи.

## Слайд 2. Описание предметной области
Предметная область — организация самостоятельного туризма и сопровождение
поездки пользователя: поиск достопримечательностей, покупка билетов, подбор
проживания, путеводители, отзывы и личный кабинет. Гость просматривает каталог,
пользователь оформляет заказы и публикует материалы, администратор управляет
данными. Проект продолжает домен godss и сущность Scenic из лабораторных работ
1–6.

## Слайд 3. Функции системы и диаграмма вариантов использования
На диаграмме показаны акторы и основные варианты использования. Посетитель
работает с каталогом, билетами, проживанием, путеводителями и личным
кабинетом, администратор — с управлением справочниками, пользователями и
заказами.

## Слайд 4. Архитектура и стек
Архитектура классическая для Django. Страницы строятся шаблонами, запросы
обрабатывают представления и формы, данные хранятся в SQLite и доступны через
ORM. Аутентификация, роли и административная панель — встроенные механизмы
Django. Проект размещён в Git-репозитории.

## Слайд 5. Структура базы данных
В проекте 12 моделей: пользователь, категории, достопримечательности, билеты,
заказы, платежи, проживание и отзывы о нём, путеводители, комментарии и
избранное. Для ключевых таблиц заданы индексы и ограничения целостности.

## Слайд 6. Связи таблиц и ограничения
Показаны основные связи: пользователь — заказы, путеводители и отзывы;
достопримечательность — билеты, проживание и комментарии; заказ — платёж.
Избранное реализовано через промежуточные модели с уникальными парами.
Для таблиц заданы CHECK-ограничения и индексы.

## Слайд 7. Страницы приложения
В приложении 21 пользовательская страница: 13 общедоступных и 8 страниц личного
кабинета. Определены маршруты, шаблоны и правила доступа; служебные действия
выхода и избранного выполняются POST-запросами.

## Слайд 8. Каталог
Каталог достопримечательностей поддерживает поиск по названию, описанию и
местоположению, а также фильтр по категориям. Карточки показывают рейтинг,
цену и краткое описание. В демо-базе девять объектов.

## Слайд 9. Карточка достопримечательности
На детальной странице собраны связанные данные: билеты, проживание рядом,
отзывы и информация об объекте. Авторизованный пользователь может добавить
объект в избранное; для бронирования билета также требуется вход.

## Слайд 10. Билеты, заказы и оплата
Сценарий покупки: выбираем билет и дату, проверяем остаток, создаём заказ.
Заказ хранит снимок названия, цены и итоговую сумму. После оплаты создаётся
запись платежа, а заказ переходит в статус «Оплачен». Оплата демонстрационная:
платёж подтверждается сразу, но структура данных готова к подключению реального
платёжного шлюза.

## Слайд 11. Путеводители
Путеводители — пользовательский контент. Опубликованные материалы доступны
всем, а создавать и редактировать их может только автор. Ведётся счётчик
просмотров, работает добавление в избранное.

## Слайд 12. Пользователи и права
Реализованы регистрация, вход и выход. Пароли хранятся в хешированном виде.
Новый пользователь получает роль USER; администратор имеет доступ к Django
Admin. Защита страниц личного кабинета и проверка владельца объектов
выполняются в представлениях. Для демонстрации созданы пользователи admin,
user и traveler.

## Слайд 13. Тестирование
Тесты проверяют модели, страницы, поиск, аутентификацию, заказы, оплату,
путеводители и избранное. Все 13 тестов проходят. Демо-данные создаются
командой seed_demo.

## Слайд 14. Git-репозиторий и запуск
Проект размещён в GitHub-репозитории tourism-system в каталоге backend/.
Инструкция по запуску находится в backend/README.md: установить зависимости,
выполнить миграции, заполнить базу командой seed_demo и запустить сервер.
Для демонстрации созданы пользователи admin, user и traveler.

## Слайд 15. Итоги и развитие
Основной сценарий уже работает: каталог, билеты, заказ, оплата, пользователи,
путеводители и избранное. В дальнейшем можно добавить реальный платёжный шлюз,
загрузку изображений, модерацию, вспомогательные сущности и развёртывание.

## Слайд 16. Финал
Спасибо за внимание. Готов ответить на вопросы.
"""
SPEECH_PATH.write_text(speech, encoding='utf-8')
print(f'Доклад сохранён: {SPEECH_PATH}')
