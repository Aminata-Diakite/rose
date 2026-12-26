"""Chiffrement Fernet (bibliothèque cryptography).
La clé est dans .env (ENCRYPTION_KEY), jamais dans la base ni dans le code.
Dans la base et dans l'admin, on ne voit que du texte illisible."""
import json

from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.db import models


def _fernet():
    cle = settings.ROSE_CLE_CHIFFREMENT
    if not cle:
        raise ImproperlyConfigured("ENCRYPTION_KEY manque dans le fichier .env")
    return Fernet(cle.encode())


def chiffrer(texte: str) -> str:
    return _fernet().encrypt(texte.encode("utf-8")).decode("ascii")


def dechiffrer(jeton: str) -> str:
    try:
        return _fernet().decrypt(jeton.encode("ascii")).decode("utf-8")
    except (InvalidToken, ValueError):
        return ""


class ChampChiffre(models.TextField):
    """Champ texte chiffré automatiquement à l'enregistrement,
    déchiffré automatiquement à la lecture."""

    def get_prep_value(self, value):
        if value is None or value == "":
            return value
        return chiffrer(str(value))

    def from_db_value(self, value, expression, connection):
        if value is None or value == "":
            return value
        return dechiffrer(value)


class ListeChiffree(models.TextField):
    """Liste de textes (pseudos, mots-clés...) chiffrée en un seul bloc."""

    def get_prep_value(self, value):
        return chiffrer(json.dumps(list(value or []), ensure_ascii=False))

    def from_db_value(self, value, expression, connection):
        if not value:
            return []
        try:
            return json.loads(dechiffrer(value) or "[]")
        except ValueError:
            return []

    def to_python(self, value):
        if isinstance(value, list):
            return value
        return [] if not value else json.loads(value)
