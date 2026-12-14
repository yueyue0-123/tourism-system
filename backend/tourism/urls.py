# -*- coding: utf-8 -*-
"""
tourism/urls.py — описания маршрутов страниц приложения.

Каждый маршрут снабжён комментарием: назначение страницы, прототип
представления в views.py и планируемый уровень доступа. На этом этапе
ограничения доступа не применяются: страницы-прототипы доступны без входа,
а требования к доступу зафиксированы в описании (см. PAGES.md).
"""

from django.urls import path

from . import views

urlpatterns = [
    # Главная страница. Адрес: /. Доступ: все. Прототип: views.home.
    path('', views.home, name='home'),

    # ── Достопримечательности ───────────────────────────────────────────
    # Каталог достопримечательностей. Адрес: /scenic/. Доступ: все.
    path('scenic/', views.scenic_list, name='scenic_list'),
    # Достопримечательности выбранной категории.
    # Адрес: /scenic/category/<category_id>/. Доступ: все.
    path('scenic/category/<int:category_id>/', views.scenic_by_category,
         name='scenic_by_category'),
    # Карточка достопримечательности. Адрес: /scenic/<pk>/. Доступ: все.
    path('scenic/<int:pk>/', views.scenic_detail, name='scenic_detail'),

    # ── Билеты, заказы и оплата ─────────────────────────────────────────
    # Выбор билета. Адрес: /tickets/. Доступ: все.
    path('tickets/', views.ticket_list, name='ticket_list'),
    # Оформление заказа билета. Адрес: /ticket/booking/<scenic_id>/.
    # Доступ: авторизованный пользователь.
    path('ticket/booking/<int:scenic_id>/', views.ticket_booking,
         name='ticket_booking'),
    # Мои заказы. Адрес: /orders/. Доступ: авторизованный пользователь.
    path('orders/', views.order_list, name='order_list'),
    # Оплата заказа. Адрес: /payment/alipay/<order_id>/.
    # Доступ: авторизованный пользователь (владелец заказа).
    path('payment/alipay/<int:order_id>/', views.payment, name='payment'),
    # Результат успешной оплаты. Адрес: /payment/result/. Доступ: все.
    path('payment/result/', views.payment_result, name='payment_result'),
    # Ошибка оплаты. Адрес: /payment-failed/. Доступ: все.
    path('payment-failed/', views.payment_failed, name='payment_failed'),

    # ── Проживание ──────────────────────────────────────────────────────
    # Список объектов проживания. Адрес: /accommodation/. Доступ: все.
    path('accommodation/', views.accommodation_list,
         name='accommodation_list'),
    # Карточка объекта проживания. Адрес: /accommodation/<pk>/. Доступ: все.
    path('accommodation/<int:pk>/', views.accommodation_detail,
         name='accommodation_detail'),

    # ── Путеводители ────────────────────────────────────────────────────
    # Список путеводителей. Адрес: /guide/. Доступ: все.
    path('guide/', views.guide_list, name='guide_list'),
    # Просмотр путеводителя. Адрес: /guide/detail/<pk>/. Доступ: все.
    path('guide/detail/<int:pk>/', views.guide_detail, name='guide_detail'),
    # Создание путеводителя. Адрес: /guide/edit/.
    # Доступ: авторизованный пользователь.
    path('guide/edit/', views.guide_edit, name='guide_create'),
    # Редактирование путеводителя. Адрес: /guide/edit/<pk>/.
    # Доступ: авторизованный пользователь (автор).
    path('guide/edit/<int:pk>/', views.guide_edit, name='guide_edit'),
    # Мои путеводители. Адрес: /my-guide/.
    # Доступ: авторизованный пользователь.
    path('my-guide/', views.my_guide_list, name='my_guide_list'),

    # ── Личный кабинет ──────────────────────────────────────────────────
    # Профиль пользователя. Адрес: /profile/.
    # Доступ: авторизованный пользователь.
    path('profile/', views.profile, name='profile'),
    # Избранное. Адрес: /collection/.
    # Доступ: авторизованный пользователь.
    path('collection/', views.collection, name='collection'),
    # Вход в систему. Адрес: /login/. Доступ: гость.
    path('login/', views.login_page, name='login'),
    # Регистрация. Адрес: /register/. Доступ: гость.
    path('register/', views.register_page, name='register'),
]
