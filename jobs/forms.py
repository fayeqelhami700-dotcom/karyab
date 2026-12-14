from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Application, Job, Profile

class RegisterForm(UserCreationForm):
    role = forms.ChoiceField(label="من هستم", choices=Profile.ROLES)
    first_name = forms.CharField(label="نام", max_length=150)
    email = forms.EmailField(label="ایمیل")

    class Meta:
        model = User
        fields = ["username", "first_name", "email"]

    def save(self):
        user = super().save()
        Profile.objects.create(user=user, role=self.cleaned_data["role"])
        return user

class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        exclude = ["posted_by", "is_active"]

class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ["cover_letter", "cv"]

    def clean_cv(self):
        cv = self.cleaned_data["cv"]
        if cv.size > 2 * 1024 * 1024:
            raise forms.ValidationError("اندازه فایل باید کمتر از ۲ مگابایت باشد.")
        return cv
