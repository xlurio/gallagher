from django import forms


class HTML5DateInput(forms.DateInput):
    input_type = "date"

    def __init__(self, attrs=None, format="%Y-%m-%d") -> None:  # noqa: A002
        super().__init__(attrs, format)
