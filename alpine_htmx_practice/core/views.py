import logging
from functools import wraps
from typing import TYPE_CHECKING
from urllib.parse import urlencode

from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import redirect_to_login
from django.http import HttpResponse
from django.urls import reverse
from django.urls import reverse_lazy
from django.views.generic import CreateView
from django.views.generic.edit import FormMixin

if TYPE_CHECKING:
    from collections.abc import Callable

    from django.forms import BaseForm
    from django.http import HttpRequest


def htmx_unauthorized_response(request: HttpRequest) -> HttpResponse:
    """Tell htmx to navigate to the login page instead of swapping it in.

    Returning the login page as an htmx fragment would corrupt the DOM, so
    fragment requests get a 401 plus the ``HX-Redirect`` header, which makes
    htmx perform a normal full-page redirect.
    """
    response = HttpResponse(status=401)
    next_url = urlencode({"next": request.get_full_path()})
    response["HX-Redirect"] = f"{reverse('login')}?{next_url}"
    return response


class HtmxLoginRequiredMixin(LoginRequiredMixin):
    """Login-required mixin that plays nicely with htmx partial requests."""

    def handle_no_permission(self) -> HttpResponse:
        if self.request.headers.get("hx-request") == "true":
            return htmx_unauthorized_response(self.request)
        return super().handle_no_permission()


def htmx_login_required(
    view_func: Callable[..., HttpResponse],
) -> Callable[..., HttpResponse]:
    """Function-view equivalent of :class:`HtmxLoginRequiredMixin`."""

    @wraps(view_func)
    def wrapper(request: HttpRequest, *args, **kwargs) -> HttpResponse:
        if not request.user.is_authenticated:
            if request.headers.get("hx-request") == "true":
                return htmx_unauthorized_response(request)
            return redirect_to_login(request.get_full_path())
        return view_func(request, *args, **kwargs)

    return wrapper


class SignUpView(CreateView):
    """Register a new user with Django's built-in user creation form."""

    form_class = UserCreationForm
    template_name = "registration/signup.html"
    success_url = reverse_lazy("projects:list")

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        return response


class HtmxModalFormMixin(FormMixin):
    """Keep form validation errors inside the Bootstrap modal that owns the form.

    htmx submits the form from the modal but swaps a successful response into
    the list (new row) or the row (updated row). When the form is invalid we
    answer with 422 and retarget the swap at the modal content, so htmx treats
    the request as failed (the modal stays open) while still swapping the
    re-rendered form, errors included, back into the modal.
    """

    htmx_form_target: str

    def form_invalid(self, form: BaseForm) -> HttpResponse:
        response = super().form_invalid(form)
        response.status_code = 422
        response["HX-Retarget"] = self.htmx_form_target
        response["HX-Reswap"] = "innerHTML"
        return response


class ViewLoggerMixin:
    @property
    def _logger(self) -> logging.Logger:
        return logging.getLogger(self.__class__.__name__)
