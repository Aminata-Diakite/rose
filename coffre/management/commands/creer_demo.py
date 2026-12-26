"""Crée le compte de démo « lune_violette » avec des données comme sur les maquettes.
    python manage.py creer_demo
Pseudo : lune_violette    Code secret : rose-demo-2026"""
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from coffre.demo import remplir

PSEUDO, CODE = "lune_violette", "rose-demo-2026"


class Command(BaseCommand):
    help = "Crée (ou recrée) le compte de démonstration."

    def handle(self, *args, **opts):
        User = get_user_model()
        User.objects.filter(username=PSEUDO).delete()
        u = User.objects.create_user(username=PSEUDO, password=CODE)
        u.date_joined = timezone.now() - timedelta(days=12)
        u.save()
        remplir(u)
        self.stdout.write(self.style.SUCCESS(f"Compte de démo prêt. Pseudo : {PSEUDO}   Code secret : {CODE}"))
