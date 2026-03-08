from django.contrib import admin

from .models import Reading, ReadingCard


class ReadingCardInline(admin.TabularInline):
	model = ReadingCard
	extra = 0


@admin.register(Reading)
class ReadingAdmin(admin.ModelAdmin):
	list_display = ('id', 'user', 'spread', 'created_at')
	list_filter = ('spread', 'created_at')
	search_fields = ('user__username', 'question')
	inlines = [ReadingCardInline]


@admin.register(ReadingCard)
class ReadingCardAdmin(admin.ModelAdmin):
	list_display = ('reading', 'position', 'card', 'orientation')
	list_filter = ('orientation',)

# Register your models here.
