from django import forms
from django.contrib.auth.models import User
from .models import Item
from django.contrib.auth.forms import AuthenticationForm

#  ***********************
class UserRegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'autocomplete': 'off'}))
    password_confirm = forms.CharField(widget=forms.PasswordInput(attrs={'autocomplete': 'off'}))
    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password_confirm']
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        password_confirm = cleaned_data.get("password_confirm")

        if password and password_confirm and password != password_confirm:
            raise forms.ValidationError("Пароли не совпадают.")

#  ***********************
class CustomLoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={'autocomplete': 'off'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}))

#  ***********************
class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = ['title', 'description', 'category']

#  ***********************
class DeleteItemForm(forms.Form):
    item_id = forms.IntegerField(label='ID товара')

#  ***********************
class ExchangeOfferForm(forms.Form):
    offered_item_id = forms.IntegerField(label='Введите ID Вашего предмета для обмена')
    target_item = forms.ModelChoiceField(queryset=Item.objects.none(), label='Выберите предмет для обмена')

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user')
        super().__init__(*args, **kwargs)
        self.fields['target_item'].queryset = Item.objects.exclude(owner=user)
#  ***********************

class OfferIdForm(forms.Form):
    offer_id = forms.IntegerField(label='ID предложения')
