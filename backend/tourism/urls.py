# -*- coding: utf-8 -*-
"""
tourism/urls.py — маршруты страниц приложения.

Основные страницы: главная, каталог и карточка достопримечательности, билеты,
заказы, оплата, проживание, путеводители, избранное, профиль, вход и
регистрация. Действия избранного и выхода из системы выполняются POST-запросами.
"""

from django.urls import path

from . import views

urlpatterns = [
    # Главная страница. Доступ: все пользователи.
    path('', views.home, name='home'),

    # ── Достопримечательности ───────────────────────────────────────────
    path('scenic/', views.scenic_list, name='scenic_list'),
    path('scenic/category/<int:category_id>/', views.scenic_by_category,
         name='scenic_by_category'),
    path('scenic/<int:pk>/', views.scenic_detail, name='scenic_detail'),

    # ── Билеты, заказы и оплата ─────────────────────────────────────────
    path('tickets/', views.ticket_list, name='ticket_list'),
    path('ticket/booking/<int:scenic_id>/', views.ticket_booking,
         name='ticket_booking'),
    path('orders/', views.order_list, name='order_list'),
    path('payment/alipay/<int:order_id>/', views.payment, name='payment'),
    path('payment/result/', views.payment_result, name='payment_result'),
    path('payment-failed/', views.payment_failed, name='payment_failed'),

    # ── Проживание ──────────────────────────────────────────────────────
    path('accommodation/', views.accommodation_list,
         name='accommodation_list'),
    path('accommodation/<int:pk>/', views.accommodation_detail,
         name='accommodation_detail'),

    # ── Путеводители ────────────────────────────────────────────────────
    path('guide/', views.guide_list, name='guide_list'),
    path('guide/detail/<int:pk>/', views.guide_detail, name='guide_detail'),
    path('guide/edit/', views.guide_edit, name='guide_create'),
    path('guide/edit/<int:pk>/', views.guide_edit, name='guide_edit'),
    path('my-guide/', views.my_guide_list, name='my_guide_list'),

    # ── Личный кабинет и избранное ──────────────────────────────────────
    path('profile/', views.profile, name='profile'),
    path('collection/', views.collection, name='collection'),
    path('collection/scenic/<int:scenic_id>/toggle/',
         views.toggle_scenic_favorite, name='toggle_scenic_favorite'),
    path('collection/guide/<int:guide_id>/toggle/',
         views.toggle_guide_favorite, name='toggle_guide_favorite'),

    # ── Аутентификация ──────────────────────────────────────────────────
    path('login/', views.LoginPageView.as_view(), name='login'),
    path('logout/', views.LogoutPageView.as_view(), name='logout'),
    path('register/', views.register_page, name='register'),
]
