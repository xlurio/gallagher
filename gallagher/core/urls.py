from django.urls import path

from gallagher.core.views import SignUpView

urlpatterns = [
    path("signup/", SignUpView.as_view(), name="signup"),
]
