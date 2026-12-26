"""Fonction 11 : à lancer une fois par jour (Planificateur de tâches Windows).
    python manage.py verifier_liens
    python manage.py verifier_liens --simulation   (démo sans internet : un lien passe à « Retiré »)"""
from django.core.management.base import BaseCommand

from coffre.models import Lien
from suivi.verification import verifier


class Command(BaseCommand):
    help = "Vérifie chaque jour si les liens signalés sont encore en ligne."

    def add_arguments(self, parser):
        parser.add_argument("--simulation", action="store_true")

    def handle(self, *args, **opts):
        liens = Lien.objects.exclude(statut=Lien.A_FAIRE).exclude(statut=Lien.RETIRE) if opts["simulation"] \
            else Lien.objects.exclude(statut=Lien.A_FAIRE)
        retires = 0
        for lien in liens:
            if verifier(lien, simulation="retire" if opts["simulation"] else None) is False:
                retires += 1
            if opts["simulation"]:
                break
        self.stdout.write(self.style.SUCCESS(f"Vérification faite. Liens retirés trouvés : {retires}."))
