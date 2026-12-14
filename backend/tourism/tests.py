# -*- coding: utf-8 -*-
"""tourism/tests.py — проверка прототипов страниц и маршрутов."""

from django.test import TestCase
from django.urls import reverse

from . import views


PUBLIC_URLS = [
    '/',
    '/scenic/',
    '/scenic/category/1/',
    '/scenic/1/',
    '/tickets/',
    '/accommodation/',
    '/accommodation/1/',
    '/guide/',
    '/guide/detail/1/',
    '/login/',
    '/register/',
    '/payment/result/',
    '/payment-failed/',
]

USER_URLS = [
    '/profile/',
    '/ticket/booking/1/',
    '/orders/',
    '/payment/alipay/1/',
    '/guide/edit/',
    '/guide/edit/1/',
    '/my-guide/',
    '/collection/',
]


class PagePrototypeTests(TestCase):
    """Все страницы-прототипы должны открываться и использовать шаблоны."""

    def test_home_page(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Туристическая информационная система')
        self.assertTemplateUsed(response, 'tourism/home.html')

    def test_public_pages(self):
        for url in PUBLIC_URLS:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)

    def test_user_pages(self):
        for url in USER_URLS:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)

    def test_placeholder_template_used(self):
        response = self.client.get('/scenic/')
        self.assertTemplateUsed(response,
                                'tourism/placeholder.html')
        self.assertContains(response, 'Страница-прототип')
        self.assertContains(response, 'Планируемая функциональность')

    def test_dynamic_route_parameters(self):
        response = self.client.get('/scenic/42/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'pk')
        self.assertContains(response, '42')

        response = self.client.get('/accommodation/7/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '7')

    def test_guide_edit_routes(self):
        create = self.client.get('/guide/edit/')
        self.assertEqual(create.status_code, 200)
        self.assertContains(create, 'Создание путеводителя')

        edit = self.client.get('/guide/edit/5/')
        self.assertEqual(edit.status_code, 200)
        self.assertContains(edit, 'Редактирование путеводителя')
        self.assertContains(edit, '5')

    def test_url_names(self):
        self.assertEqual(reverse('home'), '/')
        self.assertEqual(reverse('scenic_list'), '/scenic/')
        self.assertEqual(reverse('scenic_detail', args=[3]),
                         '/scenic/3/')
        self.assertEqual(
            reverse('scenic_by_category', args=[2]),
            '/scenic/category/2/')
        self.assertEqual(reverse('ticket_booking', args=[1]),
                         '/ticket/booking/1/')
        self.assertEqual(reverse('payment', args=[9]),
                         '/payment/alipay/9/')
        self.assertEqual(reverse('guide_create'), '/guide/edit/')
        self.assertEqual(reverse('guide_edit', args=[4]),
                         '/guide/edit/4/')

    def test_views_are_prototypes(self):
        for name in ('home', 'scenic_list', 'scenic_by_category',
                     'scenic_detail', 'ticket_list', 'ticket_booking',
                     'order_list', 'payment', 'payment_result',
                     'payment_failed', 'accommodation_list',
                     'accommodation_detail', 'guide_list', 'guide_detail',
                     'guide_edit', 'my_guide_list', 'profile', 'collection',
                     'login_page', 'register_page'):
            with self.subTest(view=name):
                self.assertTrue(callable(getattr(views, name)))
