from django.urls import path
from . import views

app_name = 'frontpage'

urlpatterns = [
    path("", views.index, name="index"),
    path("define/", views.define_word, name="define"),
    path("clear-history/", views.clear_history, name="clear_history"),
]