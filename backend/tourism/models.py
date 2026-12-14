# -*- coding: utf-8 -*-
"""
tourism/models.py — модели предметной области туристической ИС.

Реализована основная часть сущностей, необходимая для работы с основными
страницами приложения: пользователи, достопримечательности и категории,
билеты, заказы и платежи, проживание и отзывы о нём, путеводители и
комментарии, избранное.

Модели соответствуют сущностям, описанным в проектной документации
(шаг 1); часть вспомогательных сущностей (баннеры, файлы, коды подтверждения)
будет добавлена на следующих этапах.
"""

from __future__ import annotations

import uuid

from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone


# ──────────────────────────────────────────────────────────────────────────
#  Пользователь
# ──────────────────────────────────────────────────────────────────────────

class User(AbstractUser):
    """Пользователь системы: гость после регистрации получает роль USER."""

    class Role(models.TextChoices):
        USER = 'USER', 'Пользователь'
        ADMIN = 'ADMIN', 'Администратор'

    nickname = models.CharField('Никнейм', max_length=50, blank=True)
    phone = models.CharField('Телефон', max_length=20, blank=True)
    avatar = models.CharField('Аватар (путь к файлу)', max_length=255, blank=True)
    role = models.CharField('Роль', max_length=20, choices=Role.choices,
                            default=Role.USER)

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self) -> str:
        return self.username

    @property
    def display_name(self) -> str:
        """Имя для отображения в интерфейсе."""
        return self.nickname or self.username

    @property
    def is_app_admin(self) -> bool:
        """Признак администратора приложения."""
        return self.role == self.Role.ADMIN or self.is_superuser


# ──────────────────────────────────────────────────────────────────────────
#  Достопримечательности
# ──────────────────────────────────────────────────────────────────────────

class ScenicCategory(models.Model):
    """Категория достопримечательностей (поддерживает вложенность)."""

    name = models.CharField('Название', max_length=100, unique=True)
    description = models.CharField('Описание', max_length=255, blank=True)
    parent = models.ForeignKey(
        'self', verbose_name='Родительская категория',
        null=True, blank=True, on_delete=models.SET_NULL,
        related_name='children',
    )
    sort_order = models.IntegerField('Порядок вывода', default=0)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)

    class Meta:
        verbose_name = 'Категория достопримечательностей'
        verbose_name_plural = 'Категории достопримечательностей'
        ordering = ['sort_order', 'name']

    def __str__(self) -> str:
        return self.name


class Scenic(models.Model):
    """Достопримечательность — центральная сущность предметной области."""

    name = models.CharField('Название', max_length=150)
    description = models.TextField('Описание', blank=True)
    location = models.CharField('Расположение', max_length=255)
    category = models.ForeignKey(
        ScenicCategory, verbose_name='Категория',
        null=True, blank=True, on_delete=models.SET_NULL,
        related_name='scenics',
    )
    price = models.DecimalField(
        'Стоимость посещения, ¥', max_digits=10, decimal_places=2, default=0,
        validators=[MinValueValidator(0)],
        help_text='0 — бесплатное посещение',
    )
    opening_hours = models.CharField('Режим работы', max_length=100, blank=True)
    longitude = models.DecimalField(
        'Долгота', max_digits=10, decimal_places=6, null=True, blank=True)
    latitude = models.DecimalField(
        'Широта', max_digits=10, decimal_places=6, null=True, blank=True)
    image_url = models.CharField('Изображение (путь)', max_length=255,
                                 blank=True)
    rating = models.DecimalField(
        'Рейтинг', max_digits=3, decimal_places=1, default=0,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
    )
    review_count = models.PositiveIntegerField('Количество отзывов',
                                               default=0)
    created_at = models.DateTimeField('Дата добавления', auto_now_add=True)
    updated_at = models.DateTimeField('Дата изменения', auto_now=True)

    class Meta:
        verbose_name = 'Достопримечательность'
        verbose_name_plural = 'Достопримечательности'
        ordering = ['id']
        indexes = [
            models.Index(fields=['name'], name='idx_scenic_name'),
            models.Index(fields=['category'], name='idx_scenic_category'),
            models.Index(fields=['price'], name='idx_scenic_price'),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(price__gte=0),
                name='chk_scenic_price_non_negative'),
            models.CheckConstraint(
                condition=models.Q(rating__gte=0) & models.Q(rating__lte=5),
                name='chk_scenic_rating_range'),
            models.CheckConstraint(
                condition=models.Q(review_count__gte=0),
                name='chk_scenic_review_count_non_negative'),
        ]

    def __str__(self) -> str:
        return self.name


# ──────────────────────────────────────────────────────────────────────────
#  Билеты, заказы и платежи
# ──────────────────────────────────────────────────────────────────────────

class Ticket(models.Model):
    """Тип входного билета на достопримечательность."""

    class Type(models.TextChoices):
        ADULT = 'ADULT', 'Взрослый'
        CHILD = 'CHILD', 'Детский'
        STUDENT = 'STUDENT', 'Студенческий'
        GROUP = 'GROUP', 'Групповой'

    scenic = models.ForeignKey(
        Scenic, verbose_name='Достопримечательность',
        on_delete=models.CASCADE, related_name='tickets',
    )
    ticket_name = models.CharField('Название билета', max_length=100)
    ticket_type = models.CharField('Тип билета', max_length=20,
                                   choices=Type.choices, default=Type.ADULT)
    price = models.DecimalField('Цена, ¥', max_digits=10, decimal_places=2,
                                validators=[MinValueValidator(0)])
    discount_price = models.DecimalField(
        'Цена со скидкой, ¥', max_digits=10, decimal_places=2,
        null=True, blank=True, validators=[MinValueValidator(0)],
    )
    valid_period = models.CharField('Срок действия', max_length=100,
                                    blank=True)
    stock = models.PositiveIntegerField('Остаток билетов', default=0)
    is_active = models.BooleanField('В продаже', default=True)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата изменения', auto_now=True)

    class Meta:
        verbose_name = 'Билет'
        verbose_name_plural = 'Билеты'
        ordering = ['scenic_id', 'price']

    def __str__(self) -> str:
        return f'{self.ticket_name} — {self.scenic}'

    @property
    def current_price(self):
        """Цена продажи с учётом скидки."""
        return (self.discount_price
                if self.discount_price is not None else self.price)


class Order(models.Model):
    """Заказ пользователя на билеты."""

    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Не оплачен'
        PAID = 'PAID', 'Оплачен'
        CANCELLED = 'CANCELLED', 'Отменён'
        REFUND = 'REFUND', 'Возврат'
        COMPLETED = 'COMPLETED', 'Завершён'

    class PaymentMethod(models.TextChoices):
        ALIPAY = 'ALIPAY', 'Alipay'
        WECHAT = 'WECHAT', 'WeChat'
        BANK_CARD = 'BANK_CARD', 'Банковская карта'

    order_no = models.CharField('Номер заказа', max_length=32, unique=True,
                                blank=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name='Пользователь',
        on_delete=models.CASCADE, related_name='orders',
    )
    ticket = models.ForeignKey(
        Ticket, verbose_name='Билет', on_delete=models.PROTECT,
        related_name='orders',
    )
    ticket_name = models.CharField('Название билета', max_length=100)
    scenic = models.ForeignKey(
        Scenic, verbose_name='Достопримечательность',
        on_delete=models.PROTECT, related_name='orders',
    )
    scenic_name = models.CharField('Название достопримечательности',
                                   max_length=150, blank=True)
    visitor_name = models.CharField('ФИО посетителя', max_length=100)
    visitor_phone = models.CharField('Телефон посетителя', max_length=20)
    id_card = models.CharField('Документ', max_length=30, blank=True)
    visit_date = models.DateField('Дата посещения')
    quantity = models.PositiveIntegerField(
        'Количество билетов', validators=[MinValueValidator(1)], default=1)
    unit_price = models.DecimalField('Цена за билет, ¥', max_digits=10,
                                     decimal_places=2)
    total_amount = models.DecimalField('Итоговая сумма, ¥', max_digits=10,
                                       decimal_places=2)
    status = models.CharField('Статус', max_length=20,
                              choices=Status.choices, default=Status.PENDING)
    payment_method = models.CharField('Способ оплаты', max_length=20,
                                      choices=PaymentMethod.choices,
                                      blank=True)
    payment_time = models.DateTimeField('Время оплаты', null=True, blank=True)
    created_at = models.DateTimeField('Дата оформления', auto_now_add=True)
    updated_at = models.DateTimeField('Дата изменения', auto_now=True)

    class Meta:
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'
        ordering = ['-created_at']
        constraints = [
            models.CheckConstraint(
                condition=models.Q(quantity__gte=1),
                name='chk_order_quantity_positive'),
            models.CheckConstraint(
                condition=models.Q(total_amount__gte=0),
                name='chk_order_total_non_negative'),
        ]

    def save(self, *args, **kwargs):
        """Автоматически формирует номер заказа."""
        if not self.order_no:
            stamp = timezone.now().strftime('%Y%m%d%H%M%S')
            self.order_no = f'ORD{stamp}{uuid.uuid4().hex[:4].upper()}'
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f'{self.order_no} — {self.ticket_name}'


class Payment(models.Model):
    """Платёж по заказу (результат обращения к платёжному сервису)."""

    class Method(models.TextChoices):
        ALIPAY = 'ALIPAY', 'Alipay'
        WECHAT = 'WECHAT', 'WeChat'
        BANK_CARD = 'BANK_CARD', 'Банковская карта'

    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Ожидает'
        SUCCESS = 'SUCCESS', 'Успешно'
        FAILED = 'FAILED', 'Ошибка'
        REFUND = 'REFUND', 'Возврат'

    payment_no = models.CharField('Номер платежа', max_length=64,
                                 unique=True, blank=True)
    order = models.ForeignKey(
        Order, verbose_name='Заказ', on_delete=models.CASCADE,
        related_name='payments',
    )
    order_no = models.CharField('Номер заказа', max_length=32)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name='Плательщик',
        on_delete=models.CASCADE, related_name='payments',
    )
    amount = models.DecimalField('Сумма, ¥', max_digits=10, decimal_places=2,
                                 validators=[MinValueValidator(0)])
    payment_method = models.CharField('Способ оплаты', max_length=20,
                                      choices=Method.choices,
                                      default=Method.ALIPAY)
    trade_no = models.CharField('Номер транзакции', max_length=64,
                                blank=True)
    status = models.CharField('Статус', max_length=20,
                              choices=Status.choices, default=Status.PENDING)
    pay_time = models.DateTimeField('Время оплаты', null=True, blank=True)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)

    class Meta:
        verbose_name = 'Платёж'
        verbose_name_plural = 'Платежи'
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        """Автоматически формирует номер платежа."""
        if not self.payment_no:
            stamp = timezone.now().strftime('%Y%m%d%H%M%S')
            self.payment_no = (
                f'PAY{stamp}{uuid.uuid4().hex[:6].upper()}')
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f'{self.payment_no} — {self.order_no}'


# ──────────────────────────────────────────────────────────────────────────
#  Проживание
# ──────────────────────────────────────────────────────────────────────────

class Accommodation(models.Model):
    """Объект проживания рядом с достопримечательностью."""

    class Type(models.TextChoices):
        HOTEL = 'HOTEL', 'Гостиница'
        HOSTEL = 'HOSTEL', 'Хостел'
        GUESTHOUSE = 'GUESTHOUSE', 'Гостевой дом'
        APARTMENT = 'APARTMENT', 'Апартаменты'

    name = models.CharField('Название', max_length=150)
    accommodation_type = models.CharField('Тип размещения', max_length=20,
                                          choices=Type.choices,
                                          default=Type.HOTEL)
    scenic = models.ForeignKey(
        Scenic, verbose_name='Ближайшая достопримечательность',
        null=True, blank=True, on_delete=models.SET_NULL,
        related_name='accommodations',
    )
    price_range = models.CharField('Диапазон цен', max_length=50, blank=True)
    address = models.CharField('Адрес', max_length=255)
    contact_phone = models.CharField('Телефон', max_length=20, blank=True)
    distance = models.CharField('Расстояние до объекта', max_length=50,
                                blank=True)
    features = models.CharField('Особенности и услуги', max_length=255,
                                blank=True)
    star_level = models.PositiveSmallIntegerField(
        'Звёздность', default=0,
        validators=[MinValueValidator(0), MaxValueValidator(5)],
    )
    description = models.TextField('Описание', blank=True)
    image_url = models.CharField('Изображение (путь)', max_length=255,
                                 blank=True)
    created_at = models.DateTimeField('Дата добавления', auto_now_add=True)
    updated_at = models.DateTimeField('Дата изменения', auto_now=True)

    class Meta:
        verbose_name = 'Объект проживания'
        verbose_name_plural = 'Объекты проживания'
        ordering = ['id']

    def __str__(self) -> str:
        return self.name


class AccommodationReview(models.Model):
    """Отзыв пользователя об объекте проживания."""

    accommodation = models.ForeignKey(
        Accommodation, verbose_name='Объект проживания',
        on_delete=models.CASCADE, related_name='reviews',
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name='Автор',
        on_delete=models.CASCADE, related_name='accommodation_reviews',
    )
    rating = models.PositiveSmallIntegerField(
        'Оценка', validators=[MinValueValidator(1), MaxValueValidator(5)])
    content = models.CharField('Текст отзыва', max_length=1000)
    created_at = models.DateTimeField('Дата публикации', auto_now_add=True)

    class Meta:
        verbose_name = 'Отзыв о проживании'
        verbose_name_plural = 'Отзывы о проживании'
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f'{self.user} — {self.accommodation} ({self.rating})'


# ──────────────────────────────────────────────────────────────────────────
#  Путеводители и комментарии
# ──────────────────────────────────────────────────────────────────────────

class Guide(models.Model):
    """Пользовательский путеводитель (travel-заметка)."""

    class Status(models.TextChoices):
        DRAFT = 'DRAFT', 'Черновик'
        PUBLISHED = 'PUBLISHED', 'Опубликован'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name='Автор',
        on_delete=models.CASCADE, related_name='guides',
    )
    title = models.CharField('Заголовок', max_length=150)
    cover_image = models.CharField('Обложка (путь)', max_length=255,
                                   blank=True)
    content = models.TextField('Содержимое')
    views = models.PositiveIntegerField('Просмотры', default=0)
    status = models.CharField('Статус', max_length=20,
                              choices=Status.choices,
                              default=Status.PUBLISHED)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата изменения', auto_now=True)

    class Meta:
        verbose_name = 'Путеводитель'
        verbose_name_plural = 'Путеводители'
        ordering = ['-created_at']

    def __str__(self) -> str:
        return self.title

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('guide_detail', args=[self.pk])


class Comment(models.Model):
    """Комментарий и оценка достопримечательности."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name='Автор',
        on_delete=models.CASCADE, related_name='comments',
    )
    scenic = models.ForeignKey(
        Scenic, verbose_name='Достопримечательность',
        on_delete=models.CASCADE, related_name='comments',
    )
    content = models.TextField('Текст комментария')
    rating = models.DecimalField(
        'Оценка', max_digits=3, decimal_places=1, null=True, blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )
    like_count = models.PositiveIntegerField('Нравится', default=0)
    created_at = models.DateTimeField('Дата публикации', auto_now_add=True)

    class Meta:
        verbose_name = 'Комментарий'
        verbose_name_plural = 'Комментарии'
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f'{self.user} → {self.scenic}: {self.content[:30]}'


# ──────────────────────────────────────────────────────────────────────────
#  Избранное
# ──────────────────────────────────────────────────────────────────────────

class ScenicCollection(models.Model):
    """Избранная достопримечательность пользователя."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name='Пользователь',
        on_delete=models.CASCADE, related_name='scenic_collection',
    )
    scenic = models.ForeignKey(
        Scenic, verbose_name='Достопримечательность',
        on_delete=models.CASCADE, related_name='collections',
    )
    created_at = models.DateTimeField('Дата добавления', auto_now_add=True)

    class Meta:
        verbose_name = 'Избранная достопримечательность'
        verbose_name_plural = 'Избранные достопримечательности'
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'scenic'],
                name='uniq_scenic_collection_user_scenic'),
        ]

    def __str__(self) -> str:
        return f'{self.user} — {self.scenic}'


class GuideCollection(models.Model):
    """Избранный путеводитель пользователя."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, verbose_name='Пользователь',
        on_delete=models.CASCADE, related_name='guide_collection',
    )
    guide = models.ForeignKey(
        Guide, verbose_name='Путеводитель',
        on_delete=models.CASCADE, related_name='collections',
    )
    created_at = models.DateTimeField('Дата добавления', auto_now_add=True)

    class Meta:
        verbose_name = 'Избранный путеводитель'
        verbose_name_plural = 'Избранные путеводители'
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'guide'],
                name='uniq_guide_collection_user_guide'),
        ]

    def __str__(self) -> str:
        return f'{self.user} — {self.guide}'
