# -*- coding: utf-8 -*-
"""tourism/admin.py — регистрация моделей в административной панели."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import (
    Accommodation, AccommodationReview, Comment, Guide, GuideCollection,
    Order, Payment, Scenic, ScenicCategory, ScenicCollection, Ticket, User,
)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Профиль приложения', {
            'fields': ('nickname', 'phone', 'avatar', 'role'),
        }),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Профиль приложения', {
            'fields': ('nickname', 'phone', 'role'),
        }),
    )
    list_display = ('username', 'email', 'nickname', 'role',
                    'is_staff', 'is_active')
    list_filter = BaseUserAdmin.list_filter + ('role',)
    search_fields = ('username', 'email', 'nickname', 'phone')


@admin.register(ScenicCategory)
class ScenicCategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'parent', 'sort_order', 'created_at')
    list_filter = ('parent',)
    search_fields = ('name', 'description')
    ordering = ('sort_order', 'name')


@admin.register(Scenic)
class ScenicAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'location', 'category', 'price', 'rating',
                    'review_count')
    list_filter = ('category', 'rating')
    search_fields = ('name', 'location', 'description')
    list_editable = ('price', 'rating')
    ordering = ('id',)


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ('id', 'ticket_name', 'scenic', 'ticket_type', 'price',
                    'discount_price', 'stock', 'is_active')
    list_filter = ('scenic', 'ticket_type', 'is_active')
    search_fields = ('ticket_name', 'scenic__name')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_no', 'user', 'ticket_name', 'scenic_name',
                    'visit_date', 'quantity', 'total_amount', 'status',
                    'created_at')
    list_filter = ('status', 'payment_method', 'visit_date')
    search_fields = ('order_no', 'user__username', 'ticket_name',
                     'scenic_name', 'visitor_name', 'visitor_phone')
    readonly_fields = ('order_no', 'created_at', 'updated_at')
    date_hierarchy = 'created_at'


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('payment_no', 'order_no', 'user', 'amount',
                    'payment_method', 'status', 'pay_time', 'created_at')
    list_filter = ('status', 'payment_method')
    search_fields = ('payment_no', 'order_no', 'trade_no', 'user__username')
    readonly_fields = ('payment_no', 'created_at')


@admin.register(Accommodation)
class AccommodationAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'accommodation_type', 'scenic',
                    'price_range', 'star_level', 'distance')
    list_filter = ('accommodation_type', 'star_level', 'scenic')
    search_fields = ('name', 'address', 'description', 'features')


@admin.register(AccommodationReview)
class AccommodationReviewAdmin(admin.ModelAdmin):
    list_display = ('id', 'accommodation', 'user', 'rating', 'created_at')
    list_filter = ('rating',)
    search_fields = ('accommodation__name', 'user__username', 'content')


@admin.register(Guide)
class GuideAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'user', 'status', 'views', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('title', 'content', 'user__username')
    readonly_fields = ('views', 'created_at', 'updated_at')


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('id', 'scenic', 'user', 'rating', 'like_count',
                    'created_at')
    list_filter = ('rating', 'scenic')
    search_fields = ('content', 'user__username', 'scenic__name')


@admin.register(ScenicCollection)
class ScenicCollectionAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'scenic', 'created_at')
    search_fields = ('user__username', 'scenic__name')


@admin.register(GuideCollection)
class GuideCollectionAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'guide', 'created_at')
    search_fields = ('user__username', 'guide__title')
