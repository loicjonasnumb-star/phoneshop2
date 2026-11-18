import hashlib
import hmac
import json
import logging

from django.conf import settings
from django.db.models import Q
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods, require_POST

from . import campay
from .services import appliquer_resultat

logger = logging.getLogger("paiements")


@csrf_exempt  # appel serveur à serveur : authentifié par la signature HMAC, pas par un jeton CSRF
@require_POST
def webhook(request):
    """Webhook générique signé en HMAC-SHA256 (simulateur et tests)."""
    corps = request.body  # corps brut, lu avant tout traitement JSON
    recue = request.headers.get(settings.PAYMENT_SIGNATURE_HEADER, "")
    attendue = hmac.new(settings.PAYMENT_SECRET_KEY.encode(), corps, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(recue.encode(), attendue.encode()):
        logger.warning("Webhook rejeté : signature invalide (IP %s)", request.META.get("REMOTE_ADDR"))
        return HttpResponse(status=401)
    try:
        data = json.loads(corps)
        reference, statut = data["reference"], data["status"]
    except (ValueError, KeyError, TypeError):
        return HttpResponse(status=400)
    code, _ = appliquer_resultat(Q(reference_transaction=reference), statut == "SUCCESS", data.get("amount"))
    return HttpResponse(status=code)


@csrf_exempt
@require_http_methods(["GET", "POST"])
def webhook_campay(request):
    """Notification envoyée par Campay quand le client a confirmé (ou refusé) le paiement.

    Deux contrôles : 1) la signature (JWT signé avec la clé de webhook de l'application) ;
    2) le statut réel est relu auprès de l'API Campay, qui fait foi.
    """
    if request.method == "GET":
        data = request.GET.dict()
    else:
        try:
            data = json.loads(request.body) if request.body else request.POST.dict()
        except ValueError:
            return HttpResponse(status=400)

    if not campay.verifier_signature(data.get("signature", "")):
        logger.warning("Webhook Campay rejeté : signature invalide (IP %s)", request.META.get("REMOTE_ADDR"))
        return HttpResponse(status=401)

    reference = data.get("reference", "")
    externe = data.get("external_reference", "")
    if not reference and not externe:
        return HttpResponse(status=400)
    filtre = Q(reference_agregateur=reference) if reference else Q(pk__isnull=True)
    if externe:
        filtre |= Q(reference_transaction=externe)

    try:
        tx = campay.statut_transaction(reference) if reference else {"status": data.get("status", ""), "amount": data.get("amount")}
    except Exception:
        logger.exception("Webhook Campay : impossible de confirmer la transaction %s", reference)
        return HttpResponse(status=503)  # Campay pourra renvoyer la notification

    statut = str(tx.get("status", "")).upper()
    if statut == "SUCCESSFUL":
        code, _ = appliquer_resultat(filtre, True, tx.get("amount"))
    elif statut == "FAILED":
        code, _ = appliquer_resultat(filtre, False)
    else:
        code = 200  # encore PENDING : rien à faire
    return HttpResponse(status=code)
