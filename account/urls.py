from django.urls import path

from . import views

urlpatterns = [
    path("sign-up", views.SignUpView.as_view(), name="sign_up"),
    path("sign-in", views.SignInView.as_view(), name="login"),
    path("sign-out", views.LogoutView.as_view(), name="logout"),
    path(
        "email-confirmation",
        views.EmailConfirmationView.as_view(),
        name="email_confirmation_view",
    ),
]
