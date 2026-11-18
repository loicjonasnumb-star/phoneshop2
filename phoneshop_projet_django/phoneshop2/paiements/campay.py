"""Client de l'API Campay (https://campay.net), agrégateur MTN Mobile Money et Orange Money.

Principe : POST /collect/ envoie un message (Push USSD) sur le téléphone du client, qui saisit son
code PIN pour confirmer. Le résultat arrive ensuite par webhook, et on peut aussi interroger
GET /transaction/<reference>/.

Les URL, noms de champs et formats ci-dessous suivent la documentation publique de Campay au
moment de l'écriture ; vérifie-les dans la documentation officielle avant la soutenance.
"""
import base64
import hashlib
import hmac
import json
import logging
import time

import requests
from django.conf import settings

logger = logging.getLogger("paiements")
_token = {"valeur": None, "expire": 0.0}


class CampayErreur(Exception):
    pass


def _base():
    return settings.CAMPAY_BASE_URL.rstrip("/")


def _extraire_erreur(reponse):
    try:
        return str(reponse.json())
    except ValueError:
        return reponse.text[:300]


def obtenir_token():
    """POST /token/ : jeton d'accès, mis en cache jusqu'à son expiration."""
    if _token["valeur"] and time.time() < _token["expire"]:
        return _token["valeur"]
    reponse = requests.post(
        f"{_base()}/token/",
        json={"username": settings.CAMPAY_APP_USERNAME, "password": settings.CAMPAY_APP_PASSWORD},
        timeout=15,
    )
    if not reponse.ok:
        raise CampayErreur(f"Authentification Campay refusée : {_extraire_erreur(reponse)}")
    data = reponse.json()
    _token["valeur"] = data["token"]
    _token["expire"] = time.time() + max(int(data.get("expires_in", 3600)) - 60, 60)
    return _token["valeur"]


def _entetes():
    # Campay attend « Authorization: Token <jeton> » (à vérifier dans la documentation)
    return {"Authorization": f"Token {obtenir_token()}", "Content-Type": "application/json"}


def collect(montant, numero, description, reference_externe):
    """POST /collect/ : déclenche le Push USSD. Renvoie {"reference", "ussd_code", "operator"}."""
    reponse = requests.post(
        f"{_base()}/collect/",
        json={
            "amount": str(montant),
            "currency": "XAF",
            "from": f"237{numero}",
            "description": description,
            "external_reference": reference_externe,
        },
        headers=_entetes(),
        timeout=20,
    )
    if not reponse.ok:
        raise CampayErreur(f"Demande de paiement refusée ({reponse.status_code}) : {_extraire_erreur(reponse)}")
    return reponse.json()


def statut_transaction(reference):
    """GET /transaction/<reference>/ : statut réel (PENDING, SUCCESSFUL ou FAILED)."""
    reponse = requests.get(f"{_base()}/transaction/{reference}/", headers=_entetes(), timeout=15)
    if not reponse.ok:
        raise CampayErreur(f"Statut introuvable ({reponse.status_code}) : {_extraire_erreur(reponse)}")
    return reponse.json()


def _b64url_decode(texte):
    return base64.urlsafe_b64decode(texte + "=" * (-len(texte) % 4))


def verifier_signature(signature):
    """Vérifie la signature du webhook : jeton JWT signé en HS256 avec la clé de webhook de l'application."""
    cle = settings.CAMPAY_WEBHOOK_KEY
    if not cle or not signature:
        return False
    try:
        entete, charge, sig = signature.split(".")
        if json.loads(_b64url_decode(entete)).get("alg") != "HS256":
            return False
    except (ValueError, TypeError):
        return False
    attendue = base64.urlsafe_b64encode(
        hmac.new(cle.encode(), f"{entete}.{charge}".encode(), hashlib.sha256).digest()).rstrip(b"=")
    return hmac.compare_digest(attendue, sig.encode())
