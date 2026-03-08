from django.contrib import admin

from .models import Spread, SpreadPosition


class SpreadPositionInline(admin.TabularInline):
	model = SpreadPosition
	extra = 1


@admin.register(Spread)
class SpreadAdmin(admin.ModelAdmin):
	list_display = ('name', 'number_of_cards')
	inlines = [SpreadPositionInline]


@admin.register(SpreadPosition)
class SpreadPositionAdmin(admin.ModelAdmin):
	list_display = ('spread', 'position_number', 'position_name')
	list_filter = ('spread',)

# Register your models here.
