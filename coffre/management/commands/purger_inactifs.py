"""Fonction 4 : effacement automatique des comptes inactifs (JOURS_INACTIVITE, 30 par défaut).
    python manage.py purger_inactifs"""
from django.core.management.base import BaseCommand

from coffre.services import purger_inactives


class Command(BaseCommand):
    help = "Efface les comptes sans connexion depuis trop longtemps."

    def handle(self, *args, **opts):
        self.stdout.write(self.style.SUCCESS(f"Comptes effacés : {purger_inactives()}."))
