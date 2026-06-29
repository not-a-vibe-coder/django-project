"""Root URL configuration. Delegates everything to the shortener app."""
from django.urls import include, path

urlpatterns = [
    path("", include("shortener.urls")),
]
