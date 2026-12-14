# -*- coding: utf-8 -*-
"""
tourism/views.py — представления страниц приложения.

Реализованы основные пользовательские сценарии: каталог и карточка
достопримечательности, билеты и оформление заказа, оплата, проживание,
путеводители, избранное, профиль, вход и регистрация.
"""

from __future__ import annotations

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.core.exceptions import PermissionDenied
from django.db.models import Avg, F, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import (
    BookingForm, GuideForm, LoginForm, PaymentForm, ProfileForm, RegisterForm,
)
from .models import (
    Accommodation, Comment, Guide, GuideCollection, Order, Payment, Scenic,
    ScenicCategory, ScenicCollection, Ticket, User,
)


# ──────────────────────────────────────────────────────────────────────────
#  Главная и достопримечательности
# ──────────────────────────────────────────────────────────────────────────

def home(request):
    """Главная страница: витрина разделов и популярные объекты."""
    context = {
        'featured_scenics': (
            Scenic.objects.select_related('category')
            .order_by('-rating', 'id')[:4]
        ),
        'categories': ScenicCategory.objects.all()[:6],
        'guides': (
            Guide.objects.filter(status=Guide.Status.PUBLISHED)
            .select_related('user')
            .order_by('-created_at')[:3]
        ),
        'stats': {
            'scenics': Scenic.objects.count(),
            'guides': Guide.objects.filter(
                status=Guide.Status.PUBLISHED).count(),
            'accommodations': Accommodation.objects.count(),
            'tickets': Ticket.objects.filter(is_active=True).count(),
        },
    }
    return render(request, 'tourism/home.html', context)


def _scenic_filter_params(request):
    q = (request.GET.get('q') or '').strip()
    category_id = (request.GET.get('category') or '').strip()
    return q, category_id


def _filtered_scenics(request):
    q, category_id = _scenic_filter_params(request)
    scenics = Scenic.objects.select_related('category').order_by('id')
    if q:
        scenics = scenics.filter(
            Q(name__icontains=q)
            | Q(description__icontains=q)
            | Q(location__icontains=q)
        )
    if category_id:
        try:
            scenics = scenics.filter(category_id=int(category_id))
        except ValueError:
            category_id = ''
    return scenics, q, category_id


def scenic_list(request):
    """Каталог достопримечательностей с поиском и фильтром по категории."""
    scenics, q, category_id = _filtered_scenics(request)
    context = {
        'scenics': scenics,
        'q': q,
        'selected_category': category_id,
        'categories': ScenicCategory.objects.all(),
        'total': Scenic.objects.count(),
    }
    return render(request, 'tourism/scenic_list.html', context)


def scenic_by_category(request, category_id):
    """Достопримечательности выбранной категории."""
    category = get_object_or_404(ScenicCategory, pk=category_id)
    scenics = Scenic.objects.filter(category=category).select_related(
        'category').order_by('id')
    context = {
        'category': category,
        'scenics': scenics,
        'q': '',
        'selected_category': str(category.pk),
        'categories': ScenicCategory.objects.all(),
        'total': Scenic.objects.count(),
    }
    return render(request, 'tourism/scenic_list.html', context)


def scenic_detail(request, pk):
    """Карточка достопримечательности."""
    scenic = get_object_or_404(
        Scenic.objects.select_related('category'), pk=pk)
    is_favorite = (
        request.user.is_authenticated
        and ScenicCollection.objects.filter(
            user=request.user, scenic=scenic).exists()
    )
    context = {
        'scenic': scenic,
        'tickets': scenic.tickets.filter(is_active=True).order_by('price'),
        'accommodations': scenic.accommodations.all(),
        'comments': scenic.comments.select_related('user')[:8],
        'is_favorite': is_favorite,
    }
    return render(request, 'tourism/scenic_detail.html', context)


# ──────────────────────────────────────────────────────────────────────────
#  Билеты, заказы и оплата
# ──────────────────────────────────────────────────────────────────────────

def ticket_list(request):
    """Список билетов, доступных для покупки."""
    tickets = (
        Ticket.objects.filter(is_active=True)
        .select_related('scenic', 'scenic__category')
        .order_by('scenic__name', 'price')
    )
    return render(request, 'tourism/ticket_list.html', {
        'tickets': tickets,
    })


@login_required
def ticket_booking(request, scenic_id):
    """Оформление заказа билета для выбранной достопримечательности."""
    scenic = get_object_or_404(
        Scenic.objects.select_related('category'), pk=scenic_id)
    available = scenic.tickets.filter(is_active=True, stock__gt=0)

    if request.method == 'POST':
        form = BookingForm(request.POST, scenic=scenic)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user
            order.scenic = scenic
            order.scenic_name = scenic.name
            order.ticket = form.cleaned_data['ticket']
            order.ticket_name = order.ticket.ticket_name
            order.unit_price = order.ticket.current_price
            order.total_amount = order.unit_price * order.quantity
            order.status = Order.Status.PENDING
            order.save()

            # Остаток билетов уменьшается при оформлении заказа
            ticket = order.ticket
            ticket.stock = max(0, ticket.stock - order.quantity)
            ticket.save(update_fields=['stock', 'updated_at'])

            messages.success(
                request,
                f'Заказ {order.order_no} оформлен. Осталось оплатить его.',
            )
            return redirect('payment', order_id=order.pk)
    else:
        initial = {}
        if request.GET.get('ticket'):
            initial['ticket'] = request.GET.get('ticket')
        form = BookingForm(scenic=scenic, initial=initial)

    return render(request, 'tourism/ticket_booking.html', {
        'scenic': scenic,
        'form': form,
        'available_tickets': available,
    })


@login_required
def order_list(request):
    """Мои заказы."""
    orders = (
        Order.objects.filter(user=request.user)
        .select_related('scenic', 'ticket')
        .order_by('-created_at')
    )
    return render(request, 'tourism/order_list.html', {'orders': orders})


@login_required
def payment(request, order_id):
    """Оплата заказа (демонстрационный платёжный сценарий)."""
    order = get_object_or_404(
        Order.objects.select_related('scenic', 'ticket'),
        pk=order_id, user=request.user,
    )
    if order.status == Order.Status.PAID:
        return redirect(
            f"{reverse('payment_result')}?order={order.order_no}")

    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            method = form.cleaned_data['payment_method']
            pay_time = timezone.now()
            Payment.objects.create(
                order=order,
                order_no=order.order_no,
                user=request.user,
                amount=order.total_amount,
                payment_method=method,
                trade_no=f'DEMO-{order.order_no}',
                status=Payment.Status.SUCCESS,
                pay_time=pay_time,
            )
            order.status = Order.Status.PAID
            order.payment_method = method
            order.payment_time = pay_time
            order.save(update_fields=['status', 'payment_method',
                                      'payment_time', 'updated_at'])
            messages.success(request, 'Оплата прошла успешно.')
            return redirect(
                f"{reverse('payment_result')}?order={order.order_no}")
    else:
        form = PaymentForm(initial={
            'payment_method': order.payment_method
            or Order.PaymentMethod.ALIPAY,
        })

    return render(request, 'tourism/payment.html', {
        'order': order,
        'form': form,
    })


def payment_result(request):
    """Сообщение об успешной оплате."""
    order = None
    order_no = request.GET.get('order')
    if order_no and request.user.is_authenticated:
        order = Order.objects.filter(
            order_no=order_no, user=request.user).first()
    return render(request, 'tourism/payment_result.html', {
        'order': order,
        'order_no': order_no,
    })


def payment_failed(request):
    """Сообщение об ошибке оплаты."""
    return render(request, 'tourism/payment_failed.html')


# ──────────────────────────────────────────────────────────────────────────
#  Проживание
# ──────────────────────────────────────────────────────────────────────────

def accommodation_list(request):
    """Каталог объектов проживания."""
    q = (request.GET.get('q') or '').strip()
    accommodations = Accommodation.objects.select_related('scenic').all()
    if q:
        accommodations = accommodations.filter(
            Q(name__icontains=q) | Q(address__icontains=q)
            | Q(description__icontains=q)
        )
    return render(request, 'tourism/accommodation_list.html', {
        'accommodations': accommodations,
        'q': q,
    })


def accommodation_detail(request, pk):
    """Карточка объекта проживания."""
    accommodation = get_object_or_404(
        Accommodation.objects.select_related('scenic'), pk=pk)
    reviews = accommodation.reviews.select_related('user').all()
    avg_rating = reviews.aggregate(value=Avg('rating'))['value']
    return render(request, 'tourism/accommodation_detail.html', {
        'accommodation': accommodation,
        'reviews': reviews,
        'avg_rating': avg_rating,
    })


# ──────────────────────────────────────────────────────────────────────────
#  Путеводители
# ──────────────────────────────────────────────────────────────────────────

def guide_list(request):
    """Каталог опубликованных путеводителей."""
    q = (request.GET.get('q') or '').strip()
    guides = (
        Guide.objects.filter(status=Guide.Status.PUBLISHED)
        .select_related('user')
        .order_by('-created_at')
    )
    if q:
        guides = guides.filter(
            Q(title__icontains=q) | Q(content__icontains=q))
    return render(request, 'tourism/guide_list.html', {
        'guides': guides,
        'q': q,
    })


def guide_detail(request, pk):
    """Просмотр путеводителя."""
    guide = get_object_or_404(
        Guide.objects.select_related('user'), pk=pk)
    is_author = (
        request.user.is_authenticated
        and (guide.user_id == request.user.pk or request.user.is_staff)
    )
    if guide.status != Guide.Status.PUBLISHED and not is_author:
        raise Http404('Путеводитель не опубликован')

    Guide.objects.filter(pk=pk).update(views=F('views') + 1)
    guide.refresh_from_db(fields=['views'])
    is_favorite = (
        request.user.is_authenticated
        and GuideCollection.objects.filter(
            user=request.user, guide=guide).exists()
    )
    return render(request, 'tourism/guide_detail.html', {
        'guide': guide,
        'is_favorite': is_favorite,
        'is_author': is_author,
    })


@login_required
def guide_edit(request, pk=None):
    """Создание или редактирование путеводителя."""
    guide = None
    if pk is not None:
        guide = get_object_or_404(Guide, pk=pk)
        if guide.user_id != request.user.pk and not request.user.is_staff:
            raise PermissionDenied('Редактировать можно только свои путеводители')

    if request.method == 'POST':
        form = GuideForm(request.POST, instance=guide)
        if form.is_valid():
            guide = form.save(commit=False)
            if guide.pk is None:
                guide.user = request.user
            guide.save()
            messages.success(
                request, 'Путеводитель сохранён.')
            return redirect('guide_detail', pk=guide.pk)
    else:
        form = GuideForm(instance=guide)

    return render(request, 'tourism/guide_form.html', {
        'form': form,
        'guide': guide,
    })


@login_required
def my_guide_list(request):
    """Мои путеводители."""
    guides = request.user.guides.select_related('user').all()
    return render(request, 'tourism/my_guide_list.html', {'guides': guides})


# ──────────────────────────────────────────────────────────────────────────
#  Избранное, профиль, вход и регистрация
# ──────────────────────────────────────────────────────────────────────────

@login_required
def collection(request):
    """Избранные достопримечательности и путеводители."""
    scenic_items = (
        ScenicCollection.objects.filter(user=request.user)
        .select_related('scenic', 'scenic__category')
    )
    guide_items = (
        GuideCollection.objects.filter(user=request.user)
        .select_related('guide', 'guide__user')
    )
    return render(request, 'tourism/collection.html', {
        'scenic_items': scenic_items,
        'guide_items': guide_items,
    })


@login_required
@require_POST
def toggle_scenic_favorite(request, scenic_id):
    """Добавляет или удаляет достопримечательность из избранного."""
    scenic = get_object_or_404(Scenic, pk=scenic_id)
    obj, created = ScenicCollection.objects.get_or_create(
        user=request.user, scenic=scenic)
    if not created:
        obj.delete()
        messages.success(request, 'Достопримечательность удалена из избранного.')
    else:
        messages.success(request, 'Достопримечательность добавлена в избранное.')
    return redirect('scenic_detail', pk=scenic_id)


@login_required
@require_POST
def toggle_guide_favorite(request, guide_id):
    """Добавляет или удаляет путеводитель из избранного."""
    guide = get_object_or_404(Guide, pk=guide_id)
    obj, created = GuideCollection.objects.get_or_create(
        user=request.user, guide=guide)
    if not created:
        obj.delete()
        messages.success(request, 'Путеводитель удалён из избранного.')
    else:
        messages.success(request, 'Путеводитель добавлен в избранное.')
    return redirect('guide_detail', pk=guide_id)


@login_required
def profile(request):
    """Личный кабинет пользователя."""
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Профиль сохранён.')
            return redirect('profile')
    else:
        form = ProfileForm(instance=request.user)

    context = {
        'form': form,
        'orders_count': request.user.orders.count(),
        'guides_count': request.user.guides.count(),
        'scenic_favorites': request.user.scenic_collection.count(),
        'guide_favorites': request.user.guide_collection.count(),
    }
    return render(request, 'tourism/profile.html', context)


class LoginPageView(LoginView):
    """Страница входа (встроенное представление Django)."""

    template_name = 'tourism/login.html'
    authentication_form = LoginForm
    redirect_authenticated_user = True


class LogoutPageView(LogoutView):
    """Выход из системы (POST-форма в шапке сайта)."""

    next_page = 'home'


def register_page(request):
    """Регистрация нового пользователя."""
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(
                request, 'Регистрация выполнена. Добро пожаловать!')
            return redirect('home')
    else:
        form = RegisterForm()

    return render(request, 'tourism/register.html', {'form': form})
