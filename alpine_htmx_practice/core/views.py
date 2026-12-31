import logging
from typing import TYPE_CHECKING

from django.views.generic.edit import FormMixin

if TYPE_CHECKING:
    from django.forms import BaseForm
    from django.http import HttpResponse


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
