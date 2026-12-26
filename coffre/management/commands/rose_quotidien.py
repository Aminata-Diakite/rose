"""Une seule commande pour la tâche planifiée du soir : vérifier, veiller, purger."""
from django.core.management import call_command
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Tâche quotidienne de Rose (à programmer à 20 h)."

    def handle(self, *args, **opts):
        call_command("verifier_liens")
        call_command("veiller")
        call_command("purger_inactifs")
