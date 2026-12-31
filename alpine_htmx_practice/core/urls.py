from django.urls import path

from alpine_htmx_practice.core.views import SignUpView

urlpatterns = [
    path("signup/", SignUpView.as_view(), name="signup"),
]
