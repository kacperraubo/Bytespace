from django.urls import path

from . import views

urlpatterns = [
    path("authorization", views.Auth.as_view(), name="auth"),
    path("webtop", views.Webtop.as_view(), name="webtop"),
]
