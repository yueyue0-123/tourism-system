# -*- coding: utf-8 -*-
"""tourism/apps.py — конфигурация приложения tourism."""

from django.apps import AppConfig


class TourismConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'tourism'
    verbose_name = 'Туристическая информационная система'
