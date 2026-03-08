from django.urls import path

from .views import card_detail_view, card_library_view, daily_card_view, self_reading_view

urlpatterns = [
    path('library/', card_library_view, name='card_library'),
    path('library/<int:card_id>/', card_detail_view, name='card_detail'),
    path('daily/', daily_card_view, name='daily_card'),
    path('self-reading/', self_reading_view, name='self_reading'),
]