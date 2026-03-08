from django.contrib import admin

from .models import JournalEntry


@admin.register(JournalEntry)
class JournalEntryAdmin(admin.ModelAdmin):
	list_display = ('id', 'user', 'reading', 'created_at')
	search_fields = ('user__username', 'reading__question')

# Register your models here.
