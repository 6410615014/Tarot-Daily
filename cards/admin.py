from django.contrib import admin

from .models import Card


@admin.register(Card)
class CardAdmin(admin.ModelAdmin):
	list_display = ('name', 'thai_pronunciation', 'arcana_type', 'suit', 'number')
	list_filter = ('arcana_type', 'suit')
	search_fields = ('name', 'thai_pronunciation', 'keywords')
