from django import forms
from User_Master.models import UserRegister,UserQuery

class UserRegisterForm(forms.ModelForm):
    class Meta:
        model=UserRegister
        exclude=['usermname']

class UserQueryForm(forms.ModelForm):
    class Meta:
        model=UserQuery
        fields='__all__'
    