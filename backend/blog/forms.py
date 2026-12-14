from django import forms
from django.contrib.auth.forms import ReadOnlyPasswordHashField
from django.contrib.auth.password_validation import validate_password
from .models import User
class UserCreationForm(forms.ModelForm):
    password1=forms.CharField(label='Password',widget=forms.PasswordInput)
    password2=forms.CharField(label='Confirm password',widget=forms.PasswordInput)
    class Meta: model=User; fields=('email','name')
    def clean_password2(self):
        p1=self.cleaned_data.get('password1');p2=self.cleaned_data.get('password2')
        if p1 and p2 and p1!=p2: raise forms.ValidationError('Passwords do not match')
        if p2: validate_password(p2)
        return p2
    def save(self,commit=True):
        u=super().save(commit=False);u.set_password(self.cleaned_data['password1'])
        if commit:u.save()
        return u
class UserChangeForm(forms.ModelForm):
    password=ReadOnlyPasswordHashField()
    class Meta: model=User; fields='__all__'
