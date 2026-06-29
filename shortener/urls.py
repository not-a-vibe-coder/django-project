from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("short-links", views.create_short_link, name="create_short_link"),
    path("short-links/<slug:slug>", views.follow_short_link, name="follow_short_link"),
    path("stats/<slug:slug>", views.stats, name="stats"),
]
