# -*- coding: utf-8 -*-
"""
seed_demo — заполнение базы данных демонстрационными данными.

Создаются пользователи, категории, 9 достопримечательностей, билеты,
объекты проживания с отзывами, путеводители, комментарии, избранное и
один оплаченный заказ. Команда идемпотентна: повторный запуск обновляет
данные и не создаёт дубликаты.

Запуск:
    python manage.py seed_demo
"""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from tourism.models import (
    Accommodation, AccommodationReview, Comment, Guide, GuideCollection,
    Order, Payment, Scenic, ScenicCategory, ScenicCollection, Ticket,
)

User = get_user_model()

CATEGORIES = [
    ('Природные пейзажи', 'Горы, озёра, водопады и другие природные объекты'),
    ('История и культура', 'Памятники, музеи и исторические места'),
    ('Тематические парки', 'Парки развлечений и аттракционы'),
    ('Городские достопримечательности', 'Знаковые объекты города'),
    ('Деревенский фольклор', 'Сельская местность и традиции'),
]

SCENICS = [
    dict(
        name='Озеро Байкал',
        description='Самое глубокое озеро планеты с кристально чистой водой и '
                    'уникальной экосистемой.',
        location='Иркутская область', category='Природные пейзажи', price=0,
        opening_hours='08:00-20:00', longitude=107.600000, latitude=53.500000,
        image_url='/img/1748616033437.jpg', rating=4.9, review_count=1284,
    ),
    dict(
        name='Эрмитаж',
        description='Один из крупнейших художественных музеев мира, более трёх '
                    'миллионов экспонатов.',
        location='Санкт-Петербург', category='История и культура', price=500,
        opening_hours='10:30-18:00', longitude=30.314497, latitude=59.939800,
        image_url='/img/1748616061193.jpg', rating=4.8, review_count=967,
    ),
    dict(
        name='Запретный город',
        description='Дворцовый комплекс китайских императоров династий Мин и '
                    'Цин, объект всемирного наследия ЮНЕСКО.',
        location='Пекин', category='История и культура', price=60,
        opening_hours='08:30-17:00', longitude=116.397428, latitude=39.916527,
        image_url='/img/1748616086868.jpg', rating=4.9, review_count=2153,
    ),
    dict(
        name='Парк «Диснейленд»',
        description='Крупнейший тематический парк Азии: аттракционы, парады и '
                    'встречи со сказочными героями.',
        location='Шанхай', category='Тематические парки', price=399,
        opening_hours='09:00-20:30', longitude=121.669000, latitude=31.143400,
        image_url='/img/1748616133671.jpg', rating=4.7, review_count=1544,
    ),
    dict(
        name='Телебашня «Восточная жемчужина»',
        description='Символ современного Шанхая высотой 468 метров со смотровой '
                    'площадкой и стеклянным полом.',
        location='Шанхай', category='Городские достопримечательности',
        price=220, opening_hours='08:30-21:30', longitude=121.499700,
        latitude=31.239700, image_url='/img/1748616162313.jpg',
        rating=4.6, review_count=812,
    ),
    dict(
        name='Деревня Хунцунь',
        description='Старинная деревня эпохи Мин с белоснежными стенами, чёрной '
                    'черепицей и прудами.',
        location='Аньхой', category='Деревенский фольклор', price=80,
        opening_hours='07:30-17:30', longitude=117.990000, latitude=29.910000,
        image_url='/img/1748616200000.jpg', rating=4.7, review_count=436,
    ),
    dict(
        name='Гора Эльбрус',
        description='Высочайшая вершина Европы, популярное направление для '
                    'альпинистов и треккинга.',
        location='Кабардино-Балкария', category='Природные пейзажи', price=0,
        opening_hours='круглосуточно', longitude=42.439200, latitude=43.349900,
        image_url='/img/1748616250000.jpg', rating=4.8, review_count=657,
    ),
    dict(
        name='Парк «Океан»',
        description='Океанариум и морской парк развлечений на берегу Жёлтого '
                    'моря.',
        location='Циндао', category='Тематические парки', price=180,
        opening_hours='08:00-18:00', longitude=120.384400, latitude=36.066200,
        image_url='/img/1748616300000.jpg', rating=4.5, review_count=389,
    ),
    dict(
        name='Красная площадь',
        description='Главная площадь страны, собор Василия Блаженного и '
                    'Московский Кремль рядом.',
        location='Москва', category='Городские достопримечательности',
        price=0, opening_hours='круглосуточно', longitude=37.620800,
        latitude=55.753900, image_url='/img/1748616350000.jpg',
        rating=4.9, review_count=1876,
    ),
]

GUIDES = [
    dict(
        author='traveler',
        title='Выходные на Байкале: маршрут на два дня',
        content=(
            'Байкал — идеальное направление для короткой поездки. В первый '
            'день советую приехать в Листвянку, подняться на камень Черского '
            'и встретить закат на берегу.\n\n'
            'Во второй день можно отправиться на остров Ольхон: дорога '
            'займёт несколько часов, зато виды на скалу Шаманка остаются в '
            'памяти надолго. Не забудьте тёплую одежду — погода на Байкале '
            'меняется быстро.\n\n'
            'Совет: билеты на транспорт лучше бронировать заранее, '
            'особенно в высокий сезон.'
        ),
    ),
    dict(
        author='user',
        title='Петербург за три дня: музеи и набережные',
        content=(
            'Начните с Эрмитажа: на осмотр основных залов понадобится '
            'минимум полдня. Заранее купите билет онлайн, чтобы не стоять '
            'в очереди.\n\n'
            'Вечером прогуляйтесь по Дворцовой набережной и загляните на '
            'Невский проспект. На второй день стоит съездить в Петергоф, '
            'а на третий — посетить Исаакиевский собор и крышу с видом на '
            'город.\n\n'
            'Удобная обувь обязательна: город большой, а расстояния между '
            'музеями приличные.'
        ),
    ),
    dict(
        author='traveler',
        title='Шанхай с детьми: Диснейленд и телебашня',
        content=(
            'Если вы путешествуете с детьми, планируйте Диснейленд на целый '
            'день. Приходите к открытию, чтобы успеть на главные аттракционы '
            'до очередей.\n\n'
            'На следующий день отправляйтесь к телебашне «Восточная '
            'жемчужина»: смотровая площадка с стеклянным полом впечатляет и '
            'взрослых, и детей. Билеты лучше покупать на официальном сайте.\n\n'
            'Между объектами удобно перемещаться на метро — оно быстрое и '
            'понятное для туристов.'
        ),
    ),
]

COMMENTS = [
    ('user', 'Озеро Байкал', 'Невероятное место! Вода настолько прозрачная, '
     'что видно дно. Обязательно вернусь.', 5),
    ('traveler', 'Эрмитаж', 'Огромная коллекция, за один раз всё не обойти. '
     'Заложено минимум полдня, лучше брать билет онлайн.', 5),
    ('user', 'Красная площадь', 'Атмосферное место, особенно вечером. Рядом '
     'много интересных мест для прогулки.', 4),
]

ACCOMMODATIONS = [
    dict(scenic='Озеро Байкал', name='Гостиница «Байкал»', type='HOTEL',
         price='¥300–500 / сутки', distance='1,2 км',
         features='Завтрак, Wi-Fi, парковка', star=4,
         description='Уютная гостиница на берегу озера с видом на воду и '
                     'горы. Есть ресторан и парковка.'),
    dict(scenic='Эрмитаж', name='Отель «Невский»', type='HOTEL',
         price='¥450–700 / сутки', distance='900 м',
         features='Завтрак, Wi-Fi, консьерж', star=4,
         description='Отель в центре Санкт-Петербурга, в пешей доступности '
                     'от Эрмитажа и Дворцовой набережной.'),
    dict(scenic='Запретный город', name='Хостел «Пекин»', type='HOSTEL',
         price='¥120–200 / сутки', distance='2,0 км',
         features='Wi-Fi, общая кухня, прачечная', star=3,
         description='Демократичный хостел недалеко от центра Пекина. '
                     'Удобно для самостоятельных путешественников.'),
    dict(scenic='Парк «Диснейленд»', name='Гостевой дом «Шанхай»',
         type='GUESTHOUSE', price='¥250–400 / сутки', distance='1,5 км',
         features='Завтрак, Wi-Fi, трансфер', star=3,
         description='Гостевой дом рядом с парком развлечений. Организуется '
                     'трансфер до входа в Диснейленд.'),
    dict(scenic='Телебашня «Восточная жемчужина»',
         name='Апартаменты «Пудун»', type='APARTMENT',
         price='¥500–800 / сутки', distance='1,1 км',
         features='Wi-Fi, кухня, стиральная машина', star=4,
         description='Современные апартаменты с кухней и видом на город, '
                     'рядом с телебашней и набережной.'),
    dict(scenic='Деревня Хунцунь', name='Дом у пруда', type='GUESTHOUSE',
         price='¥180–300 / сутки', distance='400 м',
         features='Завтрак, Wi-Fi', star=3,
         description='Традиционный гостевой дом в деревне Хунцунь. '
                     'Тихий двор и домашняя кухня.'),
    dict(scenic='Гора Эльбрус', name='Горный приют «Эльбрус»',
         type='HOTEL', price='¥350–600 / сутки', distance='2,5 км',
         features='Завтрак, Wi-Fi, прокат снаряжения', star=3,
         description='Приют для горных походов и треккинга с видом на '
                     'вершины Кавказа.'),
    dict(scenic='Парк «Океан»', name='Отель «Морской бриз»', type='HOTEL',
         price='¥280–450 / сутки', distance='1,4 км',
         features='Завтрак, Wi-Fi, вид на море', star=4,
         description='Отель рядом с океанариумом и набережной Циндао. '
                     'Светлые номера и завтрак в стоимость.'),
    dict(scenic='Красная площадь', name='Хостел «Кремль»', type='HOSTEL',
         price='¥200–350 / сутки', distance='1,3 км',
         features='Wi-Fi, кухня, экскурсии', star=3,
         description='Хостел в центре Москвы, удобно добираться до Красной '
                     'площади и главных музеев.'),
]


class Command(BaseCommand):
    help = 'Заполнить базу демонстрационными данными туристической ИС'

    def handle(self, *args, **options):
        # ── Пользователи ────────────────────────────────────────────────
        admin, _ = User.objects.update_or_create(
            username='admin',
            defaults={
                'email': 'admin@example.com',
                'nickname': 'Администратор',
                'role': User.Role.ADMIN,
                'is_staff': True,
                'is_superuser': True,
                'is_active': True,
            },
        )
        admin.set_password('admin12345')
        admin.save()

        user, _ = User.objects.update_or_create(
            username='user',
            defaults={
                'email': 'anna@example.com',
                'nickname': 'Анна',
                'phone': '+7 900 123-45-67',
                'role': User.Role.USER,
                'is_staff': False,
                'is_superuser': False,
                'is_active': True,
            },
        )
        user.set_password('user12345')
        user.save()

        traveler, _ = User.objects.update_or_create(
            username='traveler',
            defaults={
                'email': 'igor@example.com',
                'nickname': 'Игорь',
                'phone': '+7 900 765-43-21',
                'role': User.Role.USER,
                'is_staff': False,
                'is_superuser': False,
                'is_active': True,
            },
        )
        traveler.set_password('traveler12345')
        traveler.save()

        # ── Категории ───────────────────────────────────────────────────
        categories = {}
        for sort_order, (name, description) in enumerate(CATEGORIES, 1):
            category, _ = ScenicCategory.objects.update_or_create(
                name=name,
                defaults={'description': description,
                          'sort_order': sort_order},
            )
            categories[name] = category

        # ── Достопримечательности ──────────────────────────────────────
        scenics = {}
        for item in SCENICS:
            data = dict(item)
            category_name = data.pop('category')
            scenic, _ = Scenic.objects.update_or_create(
                name=data['name'],
                defaults={**data, 'category': categories[category_name]},
            )
            scenics[scenic.name] = scenic

        # ── Билеты ─────────────────────────────────────────────────────
        for scenic in scenics.values():
            if scenic.price <= 0:
                continue
            adult, _ = Ticket.objects.update_or_create(
                scenic=scenic,
                ticket_name='Входной билет (взрослый)',
                defaults={
                    'ticket_type': Ticket.Type.ADULT,
                    'price': scenic.price,
                    'discount_price': None,
                    'valid_period': 'Действителен в день посещения',
                    'stock': 100,
                    'is_active': True,
                },
            )
            Ticket.objects.update_or_create(
                scenic=scenic,
                ticket_name='Входной билет (детский)',
                defaults={
                    'ticket_type': Ticket.Type.CHILD,
                    'price': scenic.price,
                    'discount_price': (scenic.price * Decimal('0.5')),
                    'valid_period': 'Для детей до 14 лет',
                    'stock': 50,
                    'is_active': True,
                },
            )

        # ── Проживание и отзывы ────────────────────────────────────────
        for index, item in enumerate(ACCOMMODATIONS, 1):
            data = dict(item)
            scenic = scenics[data.pop('scenic')]
            accommodation, _ = Accommodation.objects.update_or_create(
                name=data['name'],
                defaults={
                    'accommodation_type': data['type'],
                    'scenic': scenic,
                    'price_range': data['price'],
                    'address': f'{scenic.location}, ул. Центральная, {index}',
                    'contact_phone': f'+7 900 000-00-{index:02d}',
                    'distance': data['distance'],
                    'features': data['features'],
                    'star_level': data['star'],
                    'description': data['description'],
                },
            )
            if index <= 4:
                review, _ = AccommodationReview.objects.get_or_create(
                    accommodation=accommodation, user=user,
                    defaults={
                        'rating': 5,
                        'content': 'Отличное расположение и уютные номера. '
                                   'Всё понравилось, рекомендуем!',
                    },
                )
                AccommodationReview.objects.get_or_create(
                    accommodation=accommodation, user=traveler,
                    defaults={
                        'rating': 4,
                        'content': 'Чисто, удобно, персонал приветливый. '
                                   'Завтрак вкусный.',
                    },
                )

        # ── Путеводители ───────────────────────────────────────────────
        guides = []
        for item in GUIDES:
            author = User.objects.get(username=item['author'])
            guide, _ = Guide.objects.get_or_create(
                title=item['title'],
                defaults={'user': author, 'content': item['content'],
                          'status': Guide.Status.PUBLISHED},
            )
            if guide.user_id != author.pk or guide.content != item['content']:
                guide.user = author
                guide.content = item['content']
                guide.status = Guide.Status.PUBLISHED
                guide.save()
            guides.append(guide)

        # ── Комментарии ────────────────────────────────────────────────
        for username, scenic_name, text, rating in COMMENTS:
            Comment.objects.get_or_create(
                user=User.objects.get(username=username),
                scenic=scenics[scenic_name],
                content=text,
                defaults={'rating': rating},
            )

        # ── Избранное ──────────────────────────────────────────────────
        ScenicCollection.objects.get_or_create(
            user=user, scenic=scenics['Озеро Байкал'])
        ScenicCollection.objects.get_or_create(
            user=user, scenic=scenics['Эрмитаж'])
        if guides:
            GuideCollection.objects.get_or_create(
                user=user, guide=guides[0])

        # ── Демонстрационный оплаченный заказ ─────────────────────────
        paid_ticket = Ticket.objects.filter(
            scenic=scenics['Эрмитаж'],
            ticket_type=Ticket.Type.ADULT,
        ).first()
        if paid_ticket and not Order.objects.filter(user=user,
                                                    ticket=paid_ticket).exists():
            visit_date = timezone.localdate() + timedelta(days=14)
            order = Order.objects.create(
                user=user,
                ticket=paid_ticket,
                ticket_name=paid_ticket.ticket_name,
                scenic=paid_ticket.scenic,
                scenic_name=paid_ticket.scenic.name,
                visitor_name='Анна Иванова',
                visitor_phone='+7 900 123-45-67',
                id_card='4500 123456',
                visit_date=visit_date,
                quantity=2,
                unit_price=paid_ticket.price,
                total_amount=paid_ticket.price * 2,
                status=Order.Status.PAID,
                payment_method=Order.PaymentMethod.ALIPAY,
                payment_time=timezone.now(),
            )
            Payment.objects.create(
                order=order,
                order_no=order.order_no,
                user=user,
                amount=order.total_amount,
                payment_method=Payment.Method.ALIPAY,
                trade_no=f'DEMO-{order.order_no}',
                status=Payment.Status.SUCCESS,
                pay_time=timezone.now(),
            )

        self.stdout.write(self.style.SUCCESS(
            'Демонстрационные данные созданы/обновлены.'))
        self.stdout.write(
            f'  Пользователи: admin / admin12345 (администратор), '
            f'user / user12345, traveler / traveler12345')
        self.stdout.write(
            f'  Категорий: {ScenicCategory.objects.count()}, '
            f'достопримечательностей: {Scenic.objects.count()}, '
            f'билетов: {Ticket.objects.count()}')
        self.stdout.write(
            f'  Проживания: {Accommodation.objects.count()}, '
            f'путеводителей: {Guide.objects.count()}, '
            f'комментариев: {Comment.objects.count()}')
