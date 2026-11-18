import os
from io import BytesIO

from django.core.files.base import ContentFile
from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from PIL import Image


class Categorie(models.Model):
    nom = models.CharField(max_length=80, unique=True)

    class Meta:
        ordering = ["nom"]

    def __str__(self):
        return self.nom


class Marque(models.Model):
    nom = models.CharField(max_length=80, unique=True)

    class Meta:
        ordering = ["nom"]

    def __str__(self):
        return self.nom


def convertir_en_webp(fichier, qualite=80):
    """Convertit une image téléversée en WebP (objectif : 30 à 50 % de poids en moins)."""
    image = Image.open(fichier).convert("RGB")
    image.thumbnail((1200, 1200))
    tampon = BytesIO()
    image.save(tampon, "WEBP", quality=qualite)
    nom = os.path.splitext(os.path.basename(fichier.name))[0] + ".webp"
    return ContentFile(tampon.getvalue(), name=nom)


class Produit(models.Model):
    ETATS = [("neuf", "Neuf"), ("reconditionne", "Reconditionné")]

    nom = models.CharField(max_length=150)
    slug = models.SlugField(max_length=170, unique=True, blank=True)
    description = models.TextField(blank=True)
    prix_actuel = models.PositiveIntegerField(help_text="Prix en FCFA")
    stock = models.PositiveIntegerField(default=0)
    etat = models.CharField(max_length=20, choices=ETATS, default="neuf")
    stockage_go = models.PositiveIntegerField(null=True, blank=True)
    image = models.ImageField(upload_to="produits/", blank=True)
    categorie = models.ForeignKey(Categorie, on_delete=models.PROTECT)
    marque = models.ForeignKey(Marque, on_delete=models.PROTECT)
    actif = models.BooleanField(default=True)
    date_ajout = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date_ajout"]

    def __str__(self):
        return self.nom

    def get_absolute_url(self):
        return reverse("catalogue:detail", args=[self.slug])

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.nom) or "produit"
            slug, i = base, 2
            while Produit.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug, i = f"{base}-{i}", i + 1
            self.slug = slug
        # Nouveau fichier téléversé : conversion en WebP
        if self.image and not self.image._committed:
            self.image = convertir_en_webp(self.image)
        super().save(*args, **kwargs)
