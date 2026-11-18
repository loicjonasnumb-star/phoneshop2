import re

from django import forms


class CommandeForm(forms.Form):
    OPERATEURS = [("MTN", "MTN MoMo"), ("ORANGE", "Orange Money")]
    ville = forms.CharField(max_length=80)
    quartier = forms.CharField(max_length=100, required=False)
    details = forms.CharField(widget=forms.Textarea(attrs={"rows": 2}), required=False, label="Précisions de livraison")
    operateur = forms.ChoiceField(choices=OPERATEURS, widget=forms.RadioSelect, label="Opérateur")
    numero_mobile = forms.CharField(max_length=20, label="Numéro Mobile Money")
    cgv = forms.BooleanField(
        required=True, label="J'accepte les conditions générales de vente et la politique de retour de 7 jours")

    def clean_numero_mobile(self):
        # Hypothèse : numéro camerounais à 9 chiffres commençant par 6, avec ou sans indicatif 237
        numero = re.sub(r"[\s.-]", "", self.cleaned_data["numero_mobile"])
        if not re.fullmatch(r"(?:\+?237)?6\d{8}", numero):
            raise forms.ValidationError("Numéro invalide. Exemple : 6XXXXXXXX")
        return numero[-9:]
