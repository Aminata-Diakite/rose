"""Démo du hackathon : données comme sur les maquettes + réponses simulées
(sans internet, sans attendre le lendemain). Actif seulement avec DEBUG=True."""
from datetime import timedelta

from django.utils import timezone

from .models import Alerte, Dossier, Evenement, Lien, Veille
from .services import noter, veille_de

DOSSIER_TEXTE = {"en_cours": "Le service traite ta demande", "bloque": "Image bloquée sur les réseaux partenaires",
                 "a_completer": "Le service demande une information"}


def remplir(u):
    """Efface les données de ce compte et remet celles des maquettes."""
    for m in (Alerte, Evenement, Dossier, Lien):
        m.objects.filter(utilisatrice=u).delete()
    Veille.objects.filter(utilisatrice=u).delete()
    maintenant = timezone.now()

    def jours(n, h=10):
        return (maintenant - timedelta(days=n)).replace(hour=h, minute=0, second=0)

    def lien(url, pf, statut, signale, retire=None):
        l = Lien.objects.create(utilisatrice=u, url=url, plateforme=pf, statut=statut, signale_le=jours(signale),
                                retire_le=jours(retire) if retire is not None else None, verifie_le=jours(0, 8))
        Lien.objects.filter(pk=l.pk).update(cree_le=jours(signale, 9))  # vu une heure avant le signalement
        return l

    def ev(titre, detail, statut, quand, **k):
        e = Evenement.objects.create(utilisatrice=u, titre=titre, detail=detail, statut=statut, **k)
        Evenement.objects.filter(pk=e.pk).update(quand=quand)

    x = lien("https://x.com/user/status/1866", "x", Lien.RETIRE, 10, 9)
    ev("x.com/user/status/…", "Signalé le " + jours(10).strftime("%d/%m"), "retire", jours(9), lien=x)
    d = Dossier.objects.create(utilisatrice=u, service="takeitdown", numero="TID-4F8K-21Q9", etat="en_cours")
    ev("Take It Down", "Dossier TID-4F8K-21Q9", "en_cours", jours(7), dossier=d)
    ig = lien("https://instagram.com/p/C9kQ2x", "instagram", Lien.RETIRE, 6, 4)
    ev("instagram.com/p/C9k…", "Signalé le " + jours(6).strftime("%d/%m"), "retire", jours(4), lien=ig)
    tt = lien("https://tiktok.com/@compte_x/video/7311", "tiktok", Lien.RETIRE, 5, 2)
    ev("tiktok.com/@compte_x/…", "Signalé le " + jours(5).strftime("%d/%m"), "retire", jours(2), lien=tt)
    fo = lien("https://instagram.com/p/DA7kQ2xLm9", "instagram", Lien.EN_LIGNE, 0)
    ev("instagram.com/p/DA7kQ…", "Signalé aujourd'hui", "en_ligne", jours(0, 8), lien=fo)
    # Comme sur la maquette : une alerte attend sur l'Accueil dès la connexion.
    Alerte.objects.create(utilisatrice=u, url="https://tiktok.com/@compte_x/video/7402", origine="Trouvé avec « lune_violette »")
    Veille.objects.create(utilisatrice=u, pseudos=["lune_violette", "lune.v"], mots_cles=["Mon lycée", "Lune V.", "2nde C"],
                          premiere_recherche_faite=True, derniere_recherche=maintenant - timedelta(hours=20),
                          dernier_nouveau=maintenant - timedelta(days=12))


def lien_suivi(u):
    return Lien.objects.filter(utilisatrice=u, statut__in=[Lien.SIGNALE, Lien.EN_LIGNE]).order_by("-signale_le").first()


def encore_en_ligne(u):
    from signaler.plateformes import court
    lien = lien_suivi(u)
    if lien:
        lien.statut, lien.verifie_le = Lien.EN_LIGNE, timezone.now()
        lien.save()
        noter(u, court(lien.url), "Vérifié : toujours en ligne. Rose revérifie demain.", "en_ligne", lien=lien)


def rien_de_nouveau(u):
    v = veille_de(u)
    v.derniere_recherche = timezone.now()
    v.save()


def etat_dossier(u, etat):
    d = Dossier.objects.filter(utilisatrice=u).first()
    if d and etat in DOSSIER_TEXTE:
        d.etat = etat
        d.save()
        nom = d.get_service_display()
        noter(u, nom, DOSSIER_TEXTE[etat], etat, dossier=d)
