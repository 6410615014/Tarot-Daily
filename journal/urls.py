from django.urls import path

from .views import journal_analytics_view, journal_list_view

urlpatterns = [
    path('', journal_list_view, name='journal'),
    path('analytics/', journal_analytics_view, name='journal_analytics'),
]