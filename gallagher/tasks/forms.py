from django import forms

from gallagher.core.forms.widgets import HTML5DateInput
from gallagher.tasks.models import Task


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ["title", "description", "status", "priority", "due_date"]
        widgets = {"due_date": HTML5DateInput()}


class TaskStatusForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ["status"]
