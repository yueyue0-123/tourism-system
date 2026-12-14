# -*- coding: utf-8 -*-
"""tourism/tests.py — тесты моделей, страниц, пользователей и заказов."""

from __future__ import annotations

from datetime import timedelta
from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import (
    Accommodation, Guide, GuideCollection, Order, Payment, Scenic,
    ScenicCategory, ScenicCollection, Ticket,
)

User = get_user_model()


class TourismAppTests(TestCase):
    """Проверка страниц, моделей, аутентификации и основных действий."""

    @classmethod
    def setUpTestData(cls):
        call_command('seed_demo', stdout=StringIO())

    # ── Страницы ────────────────────────────────────────────────────────
    def test_public_pages(self):
        scenic = Scenic.objects.first()
        category = ScenicCategory.objects.first()
        guide = Guide.objects.first()
        accommodation = Accommodation.objects.first()
        urls = [
            reverse('home'),
            reverse('scenic_list'),
            reverse('scenic_by_category', args=[category.pk]),
            reverse('scenic_detail', args=[scenic.pk]),
            reverse('ticket_list'),
            reverse('accommodation_list'),
            reverse('accommodation_detail', args=[accommodation.pk]),
            reverse('guide_list'),
            reverse('guide_detail', args=[guide.pk]),
            reverse('login'),
            reverse('register'),
            reverse('payment_result'),
            reverse('payment_failed'),
        ]
        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)

    def test_protected_pages_redirect_to_login(self):
        scenic = Scenic.objects.first()
        guide = Guide.objects.first()
        order = Order.objects.first()
        urls = [
            reverse('profile'),
            reverse('order_list'),
            reverse('collection'),
            reverse('ticket_booking', args=[scenic.pk]),
            reverse('guide_create'),
            reverse('guide_edit', args=[guide.pk]),
            reverse('my_guide_list'),
            reverse('payment', args=[order.pk]),
        ]
        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 302)
                self.assertIn('/login/', response['Location'])

    def test_scenic_search_and_category_filter(self):
        response = self.client.get(reverse('scenic_list'),
                                   {'q': 'Байкал'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Озеро Байкал')
        self.assertNotContains(response, 'Эрмитаж')

        category = ScenicCategory.objects.get(name='История и культура')
        response = self.client.get(
            reverse('scenic_by_category', args=[category.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Эрмитаж')
        self.assertContains(response, 'Запретный город')

    def test_guide_views_increment(self):
        guide = Guide.objects.first()
        old_views = guide.views
        self.client.get(reverse('guide_detail', args=[guide.pk]))
        guide.refresh_from_db()
        self.assertEqual(guide.views, old_views + 1)

    # ── Пользователи ────────────────────────────────────────────────────
    def test_authenticated_user_pages(self):
        self.client.login(username='user', password='user12345')
        user = User.objects.get(username='user')
        scenic = Scenic.objects.get(name='Запретный город')
        ticket = scenic.tickets.first()
        guide = Guide.objects.filter(user=user).first()
        pending = Order.objects.create(
            user=user,
            ticket=ticket,
            ticket_name=ticket.ticket_name,
            scenic=scenic,
            scenic_name=scenic.name,
            visitor_name='Анна Иванова',
            visitor_phone='+7 900 123-45-67',
            visit_date=timezone.localdate() + timedelta(days=10),
            quantity=1,
            unit_price=ticket.current_price,
            total_amount=ticket.current_price,
            status=Order.Status.PENDING,
        )
        urls = [
            reverse('ticket_booking', args=[scenic.pk]),
            reverse('order_list'),
            reverse('collection'),
            reverse('guide_create'),
            reverse('guide_edit', args=[guide.pk]),
            reverse('my_guide_list'),
            reverse('profile'),
            reverse('payment', args=[pending.pk]),
        ]
        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)

    def test_login_and_logout(self):
        response = self.client.post(
            reverse('login'),
            {'username': 'user', 'password': 'user12345'},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.get(reverse('profile')).status_code, 200)

        response = self.client.post(reverse('logout'))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            self.client.get(reverse('profile')).status_code, 302)

    def test_registration_creates_user(self):
        response = self.client.post(reverse('register'), {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'nickname': 'Новый пользователь',
            'phone': '+7 900 555-55-55',
            'password1': 'Testpass123!',
            'password2': 'Testpass123!',
        })
        self.assertEqual(response.status_code, 302)
        user = User.objects.get(username='newuser')
        self.assertEqual(user.role, User.Role.USER)
        self.assertEqual(user.email, 'newuser@example.com')
        self.assertEqual(user.groups.count(), 0)

    # ── Заказы и оплата ────────────────────────────────────────────────
    def test_booking_creates_order_and_payment(self):
        self.client.login(username='user', password='user12345')
        ticket = Ticket.objects.filter(
            scenic__name='Запретный город',
            ticket_type=Ticket.Type.ADULT,
        ).first()
        stock_before = ticket.stock
        visit_date = (timezone.localdate()
                      + timedelta(days=7)).isoformat()

        response = self.client.post(
            reverse('ticket_booking', args=[ticket.scenic.pk]),
            {
                'ticket': ticket.pk,
                'visit_date': visit_date,
                'quantity': 1,
                'visitor_name': 'Анна Иванова',
                'visitor_phone': '+7 900 123-45-67',
                'id_card': '4500 123456',
            },
        )
        self.assertEqual(response.status_code, 302)
        order = Order.objects.filter(
            user__username='user', ticket=ticket).first()
        self.assertIsNotNone(order)
        self.assertEqual(order.status, Order.Status.PENDING)
        self.assertEqual(order.total_amount, ticket.current_price)
        ticket.refresh_from_db()
        self.assertEqual(ticket.stock, stock_before - 1)

        response = self.client.post(
            reverse('payment', args=[order.pk]),
            {'payment_method': Payment.Method.ALIPAY},
        )
        self.assertEqual(response.status_code, 302)
        order.refresh_from_db()
        self.assertEqual(order.status, Order.Status.PAID)
        self.assertTrue(
            Payment.objects.filter(order=order,
                                   status=Payment.Status.SUCCESS).exists())

    def test_payment_for_other_user_is_not_available(self):
        self.client.login(username='traveler', password='traveler12345')
        order = Order.objects.filter(user__username='user').first()
        response = self.client.get(
            reverse('payment', args=[order.pk]))
        self.assertEqual(response.status_code, 404)

    # ── Путеводители ────────────────────────────────────────────────────
    def test_guide_create_and_edit_ownership(self):
        self.client.login(username='user', password='user12345')
        response = self.client.post(reverse('guide_create'), {
            'title': 'Новый маршрут',
            'cover_image': '',
            'content': 'Текст нового путеводителя.',
            'status': Guide.Status.PUBLISHED,
        })
        self.assertEqual(response.status_code, 302)
        guide = Guide.objects.get(title='Новый маршрут')
        self.assertEqual(guide.user.username, 'user')

        self.client.logout()
        self.client.login(username='traveler', password='traveler12345')
        response = self.client.get(
            reverse('guide_edit', args=[guide.pk]))
        self.assertEqual(response.status_code, 403)

    # ── Избранное ───────────────────────────────────────────────────────
    def test_scenic_favorite_toggle(self):
        self.client.login(username='user', password='user12345')
        scenic = Scenic.objects.get(name='Красная площадь')
        response = self.client.post(
            reverse('toggle_scenic_favorite', args=[scenic.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(ScenicCollection.objects.filter(
            user__username='user', scenic=scenic).exists())

        self.client.post(reverse('toggle_scenic_favorite', args=[scenic.pk]))
        self.assertFalse(ScenicCollection.objects.filter(
            user__username='user', scenic=scenic).exists())

    def test_guide_favorite_toggle(self):
        self.client.login(username='user', password='user12345')
        guide = Guide.objects.first()
        existed = GuideCollection.objects.filter(
            user__username='user', guide=guide).exists()
        self.client.post(reverse('toggle_guide_favorite', args=[guide.pk]))
        self.assertEqual(
            GuideCollection.objects.filter(
                user__username='user', guide=guide).exists(),
            not existed,
        )

    # ── Модели ──────────────────────────────────────────────────────────
    def test_seed_data_and_model_relations(self):
        self.assertEqual(ScenicCategory.objects.count(), 5)
        self.assertEqual(Scenic.objects.count(), 9)
        self.assertGreater(Ticket.objects.count(), 0)
        self.assertGreater(Accommodation.objects.count(), 0)
        self.assertGreater(Guide.objects.count(), 0)
        self.assertGreater(Order.objects.count(), 0)

        scenic = Scenic.objects.get(name='Эрмитаж')
        self.assertEqual(scenic.category.name, 'История и культура')
        self.assertTrue(scenic.tickets.exists())
        self.assertTrue(scenic.accommodations.exists())

        order = Order.objects.filter(user__username='user').first()
        self.assertTrue(order.order_no.startswith('ORD'))
        self.assertEqual(order.total_amount,
                         order.unit_price * order.quantity)
