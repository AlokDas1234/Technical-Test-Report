
from django.contrib import admin
from django.urls import path
from . import views

urlpatterns = [
    path('', views.index),
    path("success/", views.success, name="success"),
    path("test/", views.test, name="test"),
]
