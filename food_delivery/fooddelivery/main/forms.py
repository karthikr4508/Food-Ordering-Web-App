from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    name = forms.CharField(max_length=100)
    location = forms.CharField(max_length=255)

    class Meta:
        model = CustomUser
        fields = ['username', 'name', 'email', 'location', 'password1', 'password2']
