from django import forms

from alpine_htmx_practice.tasks.models import Task


class HTML5DateInput(forms.DateInput):
    input_type = "date"

    def __init__(self, attrs=None, format="%Y-%m-%d") -> None:  # noqa: A002
        super().__init__(attrs, format)


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ["title", "description", "status", "priority", "due_date"]
        widgets = {"due_date": HTML5DateInput()}
