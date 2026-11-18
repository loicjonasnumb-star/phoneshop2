from django.conf import settings
from django.db import models


class Profil(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profil")
    telephone = models.CharField(max_length=20, blank=True)
    consentement = models.BooleanField(default=False)  # Loi 2024/017
    date_inscription = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Profil de {self.user}"


class Adresse(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="adresses")
    ville = models.CharField(max_length=80)
    quartier = models.CharField(max_length=100, blank=True)
    details = models.TextField(blank=True)

    def __str__(self):
        return f"{self.ville} - {self.quartier}"
