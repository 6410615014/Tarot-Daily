from django.urls import path

from .views import card_input_view, quiz_mode_view, reading_result_view, select_spread_view, training_mode_view

urlpatterns = [
    path('start/', select_spread_view, name='select_spread'),
    path('new/<int:spread_id>/', card_input_view, name='card_input'),
    path('quiz/', quiz_mode_view, name='quiz_mode'),
    path('<int:reading_id>/training/', training_mode_view, name='training_mode'),
    path('<int:reading_id>/result/', reading_result_view, name='reading_result'),
]