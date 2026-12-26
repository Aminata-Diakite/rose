"""Affiche une nouvelle clé de chiffrement à coller dans .env (ENCRYPTION_KEY=...).
ATTENTION : changer de clé rend illisibles les données déjà enregistrées."""
from cryptography.fernet import Fernet
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Génère une clé Fernet."

    def handle(self, *args, **opts):
        self.stdout.write(Fernet.generate_key().decode())
