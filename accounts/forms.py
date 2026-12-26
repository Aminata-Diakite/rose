from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.validators import RegexValidator

pseudo_valide = RegexValidator(
    r"^[A-Za-z0-9_.-]{3,30}$",
    "3 à 30 caractères : lettres, chiffres, point, tiret ou _ (sans espace).",
)


class ConnexionForm(forms.Form):
    pseudo = forms.CharField(max_length=30, widget=forms.TextInput(attrs={
        "autocomplete": "off", "autocapitalize": "none", "placeholder": "Ton pseudo", "readonly": True, "data-sans-remplissage": "", "spellcheck": "false"}))
    code = forms.CharField(widget=forms.PasswordInput(attrs={
        "autocomplete": "off", "placeholder": "Ton mot de passe", "readonly": True, "data-sans-remplissage": ""}))


class InscriptionForm(forms.Form):
    pseudo = forms.CharField(max_length=30, validators=[pseudo_valide], widget=forms.TextInput(attrs={
        "autocomplete": "off", "autocapitalize": "none", "placeholder": "Ton pseudo (pas ton vrai nom)", "readonly": True, "data-sans-remplissage": "", "spellcheck": "false"}))
    code = forms.CharField(min_length=8, widget=forms.PasswordInput(attrs={
        "autocomplete": "new-password", "placeholder": "8 caractères ou plus", "readonly": True, "data-sans-remplissage": ""}))
    confirmation = forms.CharField(widget=forms.PasswordInput(attrs={
        "autocomplete": "new-password", "placeholder": "Le même mot de passe", "readonly": True, "data-sans-remplissage": ""}))

    def clean_pseudo(self):
        pseudo = self.cleaned_data["pseudo"]
        if get_user_model().objects.filter(username__iexact=pseudo).exists():
            raise forms.ValidationError("Ce pseudo est déjà pris. Choisis-en un autre.")
        return pseudo

    def clean(self):
        donnees = super().clean()
        code, conf = donnees.get("code"), donnees.get("confirmation")
        if code and conf and code != conf:
            self.add_error("confirmation", "Les deux mots de passe ne sont pas pareils.")
        if code:
            try:
                validate_password(code, get_user_model()(username=donnees.get("pseudo", "")))
            except forms.ValidationError as e:
                self.add_error("code", e)
        return donnees
