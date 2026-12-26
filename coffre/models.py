"""Le coffre-fort de Rose : tout ce qui touche à la personne est chiffré.
Rose ne stocke JAMAIS d'image ni d'empreinte (hash) : seulement des liens et des numéros."""
from django.conf import settings
from django.db import models

from .chiffrement import ChampChiffre, ListeChiffree

Utilisatrice = settings.AUTH_USER_MODEL


class Lien(models.Model):
    A_FAIRE, SIGNALE, EN_LIGNE, RETIRE = "a_faire", "signale", "en_ligne", "retire"
    STATUTS = [(A_FAIRE, "À faire"), (SIGNALE, "Signalé"), (EN_LIGNE, "En ligne"), (RETIRE, "Retiré")]

    utilisatrice = models.ForeignKey(Utilisatrice, on_delete=models.CASCADE, related_name="liens")
    url = ChampChiffre()
    plateforme = models.CharField(max_length=30)  # identifiant technique (tiktok, instagram...)
    statut = models.CharField(max_length=10, choices=STATUTS, default=A_FAIRE)
    cree_le = models.DateTimeField(auto_now_add=True)
    signale_le = models.DateTimeField(null=True, blank=True)
    retire_le = models.DateTimeField(null=True, blank=True)
    verifie_le = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-cree_le"]


class Dossier(models.Model):
    """Numéro de dossier Take It Down ou StopNCII (chiffré)."""
    SERVICES = [("takeitdown", "Take It Down"), ("stopncii", "StopNCII")]
    utilisatrice = models.ForeignKey(Utilisatrice, on_delete=models.CASCADE, related_name="dossiers")
    ETATS = [("envoye", "Envoyé"), ("en_cours", "En cours"), ("bloque", "Image bloquée"), ("a_completer", "À compléter")]
    service = models.CharField(max_length=12, choices=SERVICES)
    etat = models.CharField(max_length=12, choices=ETATS, default="envoye")
    numero = ChampChiffre()
    pin = ChampChiffre(blank=True, default="")
    cree_le = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-cree_le"]


class Evenement(models.Model):
    """Une ligne de l'historique daté (fonction 12)."""
    utilisatrice = models.ForeignKey(Utilisatrice, on_delete=models.CASCADE, related_name="evenements")
    lien = models.ForeignKey(Lien, null=True, blank=True, on_delete=models.CASCADE)
    dossier = models.ForeignKey(Dossier, null=True, blank=True, on_delete=models.CASCADE)
    titre = ChampChiffre()
    detail = ChampChiffre(blank=True, default="")
    statut = models.CharField(max_length=10, blank=True)  # en_ligne, retire, en_cours, signale
    quand = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-quand", "-id"]


class Veille(models.Model):
    """Réglages de la veille de réputation (fonctions 13 à 15)."""
    utilisatrice = models.OneToOneField(Utilisatrice, on_delete=models.CASCADE, related_name="veille")
    active = models.BooleanField(default=True)
    pseudos = ListeChiffree(default=list)
    mots_cles = ListeChiffree(default=list)
    nom = ChampChiffre(blank=True, default="")          # facultatif
    alerte_connexion = models.BooleanField(default=True)
    email_actif = models.BooleanField(default=False)
    email = ChampChiffre(blank=True, default="")        # facultatif
    resultats_connus = ListeChiffree(default=list)      # adresses déjà vues (chiffrées)
    premiere_recherche_faite = models.BooleanField(default=False)
    derniere_recherche = models.DateTimeField(null=True, blank=True)
    dernier_nouveau = models.DateTimeField(null=True, blank=True)


class Alerte(models.Model):
    """Un lien qui réapparaît (fonction 15)."""
    utilisatrice = models.ForeignKey(Utilisatrice, on_delete=models.CASCADE, related_name="alertes")
    url = ChampChiffre()
    origine = ChampChiffre(blank=True, default="")  # ex. « trouvé avec le pseudo lune_violette »
    cree_le = models.DateTimeField(auto_now_add=True)
    traitee = models.BooleanField(default=False)

    class Meta:
        ordering = ["-cree_le"]
