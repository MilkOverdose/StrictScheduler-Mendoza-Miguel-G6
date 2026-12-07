from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User
from django.utils import timezone
from .models import Goal, Routine

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'role', 'contact_number']

class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'contact_number']
class GoalForm(forms.ModelForm):
    class Meta:
        model = Goal
        fields = ['title', 'description', 'category', 'target_date', 'status']
        widgets = {
            'target_date': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 3}),
        }

    def clean_target_date(self):
        target_date = self.cleaned_data.get('target_date')
        if target_date and target_date < timezone.localdate():
            # Allow saving edits to existing goals if the target_date wasn't changed
            if not self.instance.pk or self.instance.target_date != target_date:
                raise forms.ValidationError("Target date cannot be in the past.")
        return target_date

    def clean_target_date(self):
        target_date = self.cleaned_data.get('target_date')
        if target_date and target_date < timezone.localdate():
            raise forms.ValidationError("Target date cannot be in the past.")
        return target_date


class RoutineForm(forms.ModelForm):
    class Meta:
        model = Routine
        fields = ['goal', 'title', 'frequency', 'start_time', 'end_time', 'notes', 'is_active']
        widgets = {
            'start_time': forms.TimeInput(attrs={'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'type': 'time'}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if self.user is not None:
            self.fields['goal'].queryset = Goal.objects.filter(user=self.user)

    def clean(self):
        cleaned_data = super().clean()
        start_time = cleaned_data.get('start_time')
        end_time = cleaned_data.get('end_time')
        is_active = cleaned_data.get('is_active')

        if start_time and end_time:
            if end_time <= start_time:
                self.add_error('end_time', "End time must be after start time.")
            elif self.user and is_active:
                # Check for overlapping active routines for this user
                overlapping = Routine.objects.filter(
                    user=self.user,
                    is_active=True,
                    start_time__lt=end_time,
                    end_time__gt=start_time,
                )
                if self.instance.pk:
                    overlapping = overlapping.exclude(pk=self.instance.pk)
                if overlapping.exists():
                    conflict = overlapping.first()
                    self.add_error(
                        'start_time',
                        f"Time conflict with '{conflict.title}' ({conflict.start_time.strftime('%I:%M %p')} – {conflict.end_time.strftime('%I:%M %p')})."
                    )
        return cleaned_data