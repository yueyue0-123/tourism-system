# -*- coding: utf-8 -*-
"""tourism/forms.py — формы приложения."""

from __future__ import annotations

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.utils import timezone

from .models import Guide, Order, Payment, Ticket

User = get_user_model()


class LoginForm(AuthenticationForm):
    """Форма входа с единым CSS-классом для полей."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Имя пользователя',
            'autofocus': True,
        })
        self.fields['password'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Пароль',
        })


class RegisterForm(UserCreationForm):
    """Форма регистрации нового пользователя."""

    class Meta:
        model = User
        fields = ('username', 'email', 'nickname', 'phone')
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Логин для входа'}),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'name@example.com'}),
            'nickname': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Имя для отображения'}),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+7 ...'}),
        }
        labels = {
            'username': 'Логин',
            'email': 'Email',
            'nickname': 'Никнейм',
            'phone': 'Телефон',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['email'].required = True
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email and User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                'Пользователь с таким email уже зарегистрирован.')
        return email


class ProfileForm(forms.ModelForm):
    """Редактирование профиля пользователя."""

    class Meta:
        model = User
        fields = ('nickname', 'phone', 'email', 'avatar')
        widgets = {
            'nickname': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'avatar': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '/media/avatars/avatar.jpg'}),
        }


class GuideForm(forms.ModelForm):
    """Создание и редактирование путеводителя."""

    class Meta:
        model = Guide
        fields = ('title', 'cover_image', 'content', 'status')
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Например: Выходные на Байкале'}),
            'cover_image': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '/media/guides/cover.jpg'}),
            'content': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 14,
                'placeholder': 'Текст путеводителя...'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
        }
        labels = {
            'title': 'Заголовок',
            'cover_image': 'Обложка (путь к файлу)',
            'content': 'Содержимое',
            'status': 'Статус публикации',
        }


class BookingForm(forms.ModelForm):
    """Форма бронирования билета для выбранной достопримечательности."""

    ticket = forms.ModelChoiceField(
        queryset=Ticket.objects.none(),
        label='Тип билета',
        empty_label=None,
        widget=forms.Select(attrs={'class': 'form-control'}),
    )

    class Meta:
        model = Order
        fields = ('ticket', 'visit_date', 'quantity', 'visitor_name',
                  'visitor_phone', 'id_card')
        widgets = {
            'visit_date': forms.DateInput(attrs={
                'class': 'form-control', 'type': 'date'}),
            'quantity': forms.NumberInput(attrs={
                'class': 'form-control', 'min': 1, 'value': 1}),
            'visitor_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Фамилия Имя Отчество'}),
            'visitor_phone': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': '+7 ...'}),
            'id_card': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Серия и номер документа'}),
        }
        labels = {
            'visit_date': 'Дата посещения',
            'quantity': 'Количество билетов',
            'visitor_name': 'ФИО посетителя',
            'visitor_phone': 'Телефон',
            'id_card': 'Документ',
        }

    def __init__(self, *args, scenic=None, **kwargs):
        super().__init__(*args, **kwargs)
        if scenic is not None:
            self.fields['ticket'].queryset = Ticket.objects.filter(
                scenic=scenic, is_active=True, stock__gt=0,
            ).order_by('price')
        self.fields['visit_date'].initial = timezone.localdate()
        self.fields['quantity'].initial = 1

    def clean(self):
        cleaned = super().clean()
        ticket = cleaned.get('ticket')
        quantity = cleaned.get('quantity')
        visit_date = cleaned.get('visit_date')

        if visit_date and visit_date < timezone.localdate():
            self.add_error(
                'visit_date', 'Дата посещения не может быть в прошлом.')
        if ticket and quantity:
            if ticket.stock <= 0:
                self.add_error(
                    'ticket', 'Билеты этого типа закончились.')
            elif quantity > ticket.stock:
                self.add_error(
                    'quantity',
                    f'Доступно только {ticket.stock} билетов.')
        return cleaned


class PaymentForm(forms.Form):
    """Выбор способа оплаты заказа."""

    payment_method = forms.ChoiceField(
        label='Способ оплаты',
        choices=Payment.Method.choices,
        widget=forms.Select(attrs={'class': 'form-control'}),
    )
