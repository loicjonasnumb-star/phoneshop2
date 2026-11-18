from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

from .models import Adresse, Profil

User = get_user_model()


class InscriptionForm(forms.Form):
    nom = forms.CharField(max_length=120, label="Nom complet")
    email = forms.EmailField(label="Email")
    telephone = forms.CharField(max_length=20, required=False, label="Téléphone")
    password1 = forms.CharField(widget=forms.PasswordInput, label="Mot de passe")
    password2 = forms.CharField(widget=forms.PasswordInput, label="Confirmer le mot de passe")
    consentement = forms.BooleanField(
        required=True,
        label="J'accepte la politique de confidentialité et le traitement de mes données personnelles",
    )

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(username=email).exists():
            raise forms.ValidationError("Cet email est déjà utilisé.")
        return email

    def clean(self):
        data = super().clean()
        if data.get("password1") and data.get("password1") != data.get("password2"):
            self.add_error("password2", "Les mots de passe ne correspondent pas.")
        elif data.get("password1"):
            validate_password(data["password1"])
        return data

    def save(self):
        d = self.cleaned_data
        user = User.objects.create_user(username=d["email"], email=d["email"], password=d["password1"], first_name=d["nom"])
        Profil.objects.create(user=user, telephone=d["telephone"], consentement=True)
        return user


class AdresseForm(forms.ModelForm):
    class Meta:
        model = Adresse
        fields = ["ville", "quartier", "details"]
