"""Petites fonctions partagées par les pages de Rose."""
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.utils import timezone

from .models import Alerte, Dossier, Evenement, Lien, Veille


def noter(utilisatrice, titre, detail="", statut="", lien=None, dossier=None):
    """Ajoute une ligne datée à l'historique."""
    return Evenement.objects.create(utilisatrice=utilisatrice, titre=titre, detail=detail,
                                    statut=statut, lien=lien, dossier=dossier)


def resume(utilisatrice):
    liens = Lien.objects.filter(utilisatrice=utilisatrice).exclude(statut=Lien.A_FAIRE)
    total = liens.count()
    retires = liens.filter(statut=Lien.RETIRE).count()
    en_ligne = liens.filter(statut__in=[Lien.EN_LIGNE, Lien.SIGNALE]).count()
    derniere = liens.exclude(verifie_le=None).order_by("-verifie_le").values_list("verifie_le", flat=True).first()
    return {
        "total": total, "retires": retires, "en_ligne": en_ligne,
        "dossiers": Dossier.objects.filter(utilisatrice=utilisatrice).exclude(etat="bloque").count(),
        "derniere_verif": derniere,
        "pourcent": round(100 * retires / total) if total else 0,
    }


def veille_de(utilisatrice):
    veille, _ = Veille.objects.get_or_create(utilisatrice=utilisatrice)
    return veille


def alertes_ouvertes(utilisatrice):
    return Alerte.objects.filter(utilisatrice=utilisatrice, traitee=False)


def tout_effacer(utilisatrice):
    """Fonction 4 : efface le compte et TOUT ce qu'il contient (cascade)."""
    utilisatrice.delete()


def purger_inactives(jours=None):
    """Efface les comptes sans connexion depuis X jours (réglage JOURS_INACTIVITE)."""
    jours = jours or settings.ROSE_JOURS_INACTIVITE
    limite = timezone.now() - timedelta(days=jours)
    Utilisatrice = get_user_model()
    vieux = Utilisatrice.objects.filter(is_staff=False, is_superuser=False)
    a_effacer = vieux.filter(last_login__lt=limite) | vieux.filter(last_login=None, date_joined__lt=limite)
    nombre = a_effacer.count()
    a_effacer.delete()
    return nombre
