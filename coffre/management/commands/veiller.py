"""Fonctions 14 et 15 : recherche quotidienne (Planificateur de tâches Windows).
    python manage.py veiller
    python manage.py veiller --simulation --pseudo lune_violette   (démo : une alerte apparaît)"""
from django.core.management.base import BaseCommand

from coffre.models import Veille
from veille.recherche import veiller


class Command(BaseCommand):
    help = "Cherche les pseudos et mots-clés sur le web, alerte seulement si nouveau."

    def add_arguments(self, parser):
        parser.add_argument("--simulation", action="store_true")
        parser.add_argument("--pseudo", help="Seulement ce compte Rose")

    def handle(self, *args, **opts):
        veilles = Veille.objects.filter(active=True)
        if opts["pseudo"]:
            veilles = veilles.filter(utilisatrice__username=opts["pseudo"])
        total = sum(veiller(v, simulation=opts["simulation"]) for v in veilles)
        self.stdout.write(self.style.SUCCESS(f"Veille faite. Nouvelles alertes : {total}."))
