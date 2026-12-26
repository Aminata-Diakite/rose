"""Tests de Rose : python manage.py test"""
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db import connection
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from coffre.models import Alerte, Dossier, Evenement, Lien, Veille
from signaler.plateformes import detecter


class DansRose(TestCase):
    """Les clics dans Rose envoient l'adresse de la page d'avant (Referer)."""
    def _pre_setup(self, *a, **k):
        super()._pre_setup(*a, **k)
        self.client.defaults["HTTP_REFERER"] = "http://testserver/"


class RoseTests(DansRose):
    def setUp(self):
        self.u = get_user_model().objects.create_user("lune_test", password="un-code-tres-long")
        self.client.post(reverse("connexion"), {"pseudo": "lune_test", "code": "un-code-tres-long"})

    def test_detection_plateformes(self):
        self.assertEqual(detecter("https://www.tiktok.com/@a/video/1"), "tiktok")
        self.assertEqual(detecter("vm.tiktok.com/xyz"), "tiktok")
        self.assertEqual(detecter("instagram.com/p/abc"), "instagram")
        self.assertEqual(detecter("https://twitter.com/a/status/1"), "x")
        self.assertEqual(detecter("https://faketiktok.com/a"), "autre")
        self.assertEqual(detecter("exemple.net/t/1"), "autre")

    def test_pages_ouvrent(self):
        for nom in ["accueil", "signaler:accueil", "supprimer:accueil", "suivi:accueil", "veille:accueil", "effacer"]:
            r = self.client.get(reverse(nom))
            self.assertEqual(r.status_code, 200, nom)
            self.assertContains(r, "Quitter")

    def test_signaler_chiffre_le_lien(self):
        r = self.client.post(reverse("signaler:accueil"), {"url": "tiktok.com/@x/video/123456", "age": "moins18"})
        lien = Lien.objects.get()
        self.assertRedirects(r, reverse("signaler:fiche", args=[lien.pk]))
        r = self.client.get(reverse("signaler:fiche", args=[lien.pk]))
        self.assertContains(r, "TikTok")
        self.assertContains(r, "mineure")
        with connection.cursor() as c:
            c.execute("SELECT url FROM coffre_lien")
            brut = c.fetchone()[0]
        self.assertNotIn("tiktok", brut)  # illisible dans la base
        self.client.post(reverse("signaler:fait", args=[lien.pk]))
        lien.refresh_from_db()
        self.assertEqual(lien.statut, Lien.SIGNALE)

    def test_dossier_et_pin_chiffres(self):
        self.client.get(reverse("supprimer:accueil") + "?age=plus18")
        self.client.post(reverse("supprimer:dossier"), {"numero": "ab-1234", "pin": "9999"})
        d = Dossier.objects.get()
        self.assertEqual((d.numero, d.pin), ("AB-1234", "9999"))
        with connection.cursor() as c:
            c.execute("SELECT numero, pin FROM coffre_dossier")
            num, pin = c.fetchone()
        self.assertNotIn("1234", num)
        self.assertNotIn("9999", pin)

    def test_autre_utilisatrice_ne_voit_rien(self):
        autre = get_user_model().objects.create_user("autre", password="un-autre-code-long")
        l = Lien.objects.create(utilisatrice=autre, url="https://x.com/a", plateforme="x")
        r = self.client.get(reverse("signaler:fiche", args=[l.pk]))
        self.assertEqual(r.status_code, 404)

    def test_veille_et_simulation(self):
        self.client.post(reverse("veille:ajouter", args=["pseudo"]), {"valeur": "lune_test"})
        v = Veille.objects.get(utilisatrice=self.u)
        self.assertEqual(v.pseudos, ["lune_test"])
        call_command("veiller", "--simulation", "--pseudo", "lune_test", stdout=open("/dev/null", "w"))
        self.assertEqual(Alerte.objects.filter(utilisatrice=self.u).count(), 1)
        r = self.client.get(reverse("accueil"))
        self.assertContains(r, "alerte-fleur")

    def test_simulation_lien_retire(self):
        Lien.objects.create(utilisatrice=self.u, url="https://x.com/a/status/1", plateforme="x", statut=Lien.SIGNALE)
        call_command("verifier_liens", "--simulation", stdout=open("/dev/null", "w"))
        self.assertEqual(Lien.objects.get().statut, Lien.RETIRE)
        self.assertContains(self.client.get(reverse("suivi:accueil")), "Retiré")

    def test_tout_effacer(self):
        Lien.objects.create(utilisatrice=self.u, url="https://x.com/a", plateforme="x")
        self.client.post(reverse("effacer"), {"code": "mauvais"})
        self.assertTrue(get_user_model().objects.filter(pk=self.u.pk).exists())
        self.client.post(reverse("effacer"), {"code": "un-code-tres-long"})
        self.assertFalse(get_user_model().objects.filter(pk=self.u.pk).exists())
        self.assertEqual(Lien.objects.count(), 0)

    def test_quitter(self):
        r = self.client.get(reverse("quitter"))
        self.assertEqual(r.status_code, 302)
        self.assertIn("google.com", r["Location"])
        self.assertEqual(self.client.get(reverse("suivi:accueil")).status_code, 302)

    def test_entetes_securite(self):
        r = self.client.get(reverse("accueil"))
        self.assertIn("default-src 'self'", r["Content-Security-Policy"])
        self.assertIn("no-store", r["Cache-Control"])
        self.assertEqual(r["X-Frame-Options"], "DENY")

    def test_demo(self):
        call_command("creer_demo", stdout=open("/dev/null", "w"))
        self.client.post(reverse("quitter"))
        self.client.post(reverse("connexion"), {"pseudo": "lune_violette", "code": "rose-demo-2026"})
        r = self.client.get(reverse("suivi:accueil"))
        self.assertContains(r, "Liens retirés")
        self.assertContains(r, reverse("suivi:dossier"))
        self.assertContains(self.client.get(reverse("accueil")), "alerte-fleur")

    def test_parcours_supprimer(self):
        for nom in ["supprimer:accueil", "supprimer:service", "supprimer:dossier"]:
            self.assertEqual(self.client.get(reverse(nom)).status_code, 200, nom)
        self.assertContains(self.client.get(reverse("supprimer:service")), "Take It Down")
        self.client.get(reverse("supprimer:accueil") + "?age=plus18")
        self.assertContains(self.client.get(reverse("supprimer:service")), "StopNCII")

    def test_plus_d_empreinte(self):
        """13 déc : Rose ne calcule plus d'empreinte. Supprimer = 3 étapes."""
        from django.urls import NoReverseMatch
        with self.assertRaises(NoReverseMatch):
            reverse("supprimer:empreinte")
        r = self.client.get(reverse("supprimer:accueil") + "?age=moins18")
        self.assertRedirects(r, reverse("supprimer:service"))
        self.assertContains(self.client.get(reverse("supprimer:service")), "sur 3")
        with connection.cursor() as c:
            self.assertNotIn("coffre_empreinte", connection.introspection.table_names(c))

    def test_signaler_age_change_le_message(self):
        self.client.post(reverse("signaler:accueil"), {"url": "tiktok.com/@x/video/123456"})
        lien = Lien.objects.get()
        self.assertContains(self.client.get(reverse("signaler:fiche", args=[lien.pk])), "mineure")
        self.assertNotContains(self.client.get(reverse("signaler:fiche", args=[lien.pk]) + "?age=plus18"), "mineure")

    @override_settings(DEBUG=True)
    def test_reponses_simulees(self):
        from coffre.demo import remplir
        remplir(self.u)
        self.assertEqual(self.client.get(reverse("demo")).status_code, 200)
        self.client.post(reverse("demo_action", args=["retire"]))
        self.assertEqual(Lien.objects.filter(utilisatrice=self.u, statut=Lien.RETIRE).count(), 4)
        remplir(self.u)
        self.client.post(reverse("demo_action", args=["en_ligne"]))
        self.assertContains(self.client.get(reverse("suivi:accueil")), "toujours en ligne")
        self.client.post(reverse("demo_action", args=["rien"]))
        self.assertContains(self.client.get(reverse("veille:accueil")), "Dernière recherche")
        self.client.post(reverse("demo_action", args=["reapparition"]))
        self.assertContains(self.client.get(reverse("accueil")), "alerte-fleur")
        self.client.post(reverse("demo_action", args=["dossier_bloque"]))
        self.assertContains(self.client.get(reverse("supprimer:dossier")), "Image bloquée")
        self.client.post(reverse("demo_action", args=["zero"]))
        self.assertEqual(Alerte.objects.filter(utilisatrice=self.u).count(), 1)
        self.assertEqual(self.client.post(reverse("demo_action", args=["inconnue"])).status_code, 404)

    def test_demo_cachee_hors_debug(self):
        self.assertEqual(self.client.get(reverse("demo")).status_code, 404)

    def test_toutes_les_pages_au_nouveau_style(self):
        lien = Lien.objects.create(utilisatrice=self.u, url="https://www.tiktok.com/@a/video/1", plateforme="tiktok")
        alerte = Alerte.objects.create(utilisatrice=self.u, url="https://www.tiktok.com/@a/video/2")
        self.client.get(reverse("supprimer:accueil") + "?age=moins18")
        pages = [reverse(n) for n in ["accueil", "signaler:accueil", "signaler:applis", "supprimer:accueil",
                                       "supprimer:service", "supprimer:dossier", "suivi:accueil", "veille:accueil", "effacer"]]
        pages += [reverse("signaler:fiche", args=[lien.pk]), reverse("signaler:appli", args=["snapchat"]),
                  reverse("veille:alerte", args=[alerte.pk])]
        for page in pages:
            r = self.client.get(page)
            self.assertEqual(r.status_code, 200, page)
            self.assertContains(r, "rose-v3.css", msg_prefix=page)
            for mot in ("WhatsApp", "Telegram", "forum-xyz"):
                self.assertNotContains(r, mot, msg_prefix=page)

    def test_deconnexion(self):
        self.assertContains(self.client.get(reverse("accueil")), "Me déconnecter")
        r = self.client.post(reverse("deconnexion"))
        self.assertRedirects(r, reverse("connexion"))
        self.assertEqual(self.client.get(reverse("suivi:accueil")).status_code, 302)


class AccordParentsTests(DansRose):
    def setUp(self):
        u = get_user_model().objects.create_user(username="ado_test", password="code-test-123")
        self.client.force_login(u)

    def test_supprimer_moins18_avant_formulaire(self):
        self.client.get("/supprimer/?age=moins18")
        self.assertContains(self.client.get("/supprimer/service/"), "accord de tes parents")
        self.client.get("/supprimer/?age=plus18")
        self.assertNotContains(self.client.get("/supprimer/service/"), "accord de tes parents")

    def test_signaler_avant_formulaire(self):
        from coffre.models import Lien
        u = get_user_model().objects.get(username="ado_test")
        lien = Lien.objects.create(utilisatrice=u, url="https://exemple.com/x", plateforme="autre")
        self.assertContains(self.client.get(reverse("signaler:fiche", args=[lien.pk])), "accord de tes parents")


class InterfaceV3Tests(DansRose):
    """Nouvelle interface (13 déc) : connexion avec la fleur, accueil avec les mains, alerte qui monte."""

    def test_connexion_et_creation(self):
        r = self.client.get(reverse("connexion"))
        self.assertContains(r, "croquis-rose.svg")
        self.assertContains(r, "Mot de passe")
        self.assertContains(r, "Créer un compte")
        r = self.client.post(reverse("inscription"), {"pseudo": "soleil_test", "code": "un-mot-de-passe-long",
                                                      "confirmation": "un-mot-de-passe-long"})
        self.assertRedirects(r, reverse("accueil"))
        r = self.client.get(reverse("accueil"))
        self.assertContains(r, "mains.png")
        self.assertNotContains(r, "v3-feuille")

    def test_mauvais_mot_de_passe(self):
        get_user_model().objects.create_user("lune_v3", password="un-code-tres-long")
        r = self.client.post(reverse("connexion"), {"pseudo": "lune_v3", "code": "faux"})
        self.assertContains(r, "Pseudo ou mot de passe incorrect.")

    def test_alerte_panneau(self):
        u = get_user_model().objects.create_user("lune_v3", password="un-code-tres-long")
        self.client.force_login(u)
        Alerte.objects.create(utilisatrice=u, url="https://www.tiktok.com/@compte_x/video/7402")
        r = self.client.get(reverse("accueil"))
        self.assertContains(r, "v3-feuille")
        self.assertContains(r, "Voir et signaler")
        self.assertContains(r, "Plus tard")


class DossierPLCCTests(DansRose):
    """« Préparer mon dossier » : tout est gardé, rien d'interdit n'y entre."""
    def setUp(self):
        call_command("creer_demo", stdout=open("/dev/null", "w"))
        self.client.post(reverse("connexion"), {"pseudo": "lune_violette", "code": "rose-demo-2026"})

    def test_dossier_complet_sans_image(self):
        r = self.client.get(reverse("suivi:dossier"))
        self.assertEqual(r.status_code, 200)
        self.assertIn("no-store", r["Cache-Control"])
        u = get_user_model().objects.get(username="lune_violette")
        for lien in Lien.objects.filter(utilisatrice=u).exclude(statut=Lien.A_FAIRE):
            self.assertContains(r, lien.url)
        for d in Dossier.objects.filter(utilisatrice=u):
            self.assertContains(r, d.numero)
        self.assertContains(r, "Aucune image dans ce document")
        self.assertEqual(r.content.decode().count("class=\"feuille\""), 1)
        self.assertContains(r, "data-imprimer")
        corps = r.content.decode()
        self.assertNotIn("<img", corps)
        self.assertNotIn("lune_violette", corps)
        self.assertNotIn("rose-demo-2026", corps)

    def test_lien_retire_reste_dans_le_dossier(self):
        u = get_user_model().objects.get(username="lune_violette")
        lien = Lien.objects.filter(utilisatrice=u).exclude(statut=Lien.A_FAIRE).first()
        lien.statut = Lien.RETIRE
        lien.retire_le = timezone.now()
        lien.save()
        r = self.client.get(reverse("suivi:dossier"))
        self.assertContains(r, lien.url)
        self.assertContains(r, timezone.localtime(lien.retire_le).strftime("%d/%m/%Y"))  # date du retrait gardée

    def test_dossier_prive(self):
        self.client.post(reverse("quitter"))
        self.assertEqual(self.client.get(reverse("suivi:dossier")).status_code, 302)
        get_user_model().objects.create_user("autre_test", password="un-code-tres-long")
        self.client.post(reverse("connexion"), {"pseudo": "autre_test", "code": "un-code-tres-long"})
        r = self.client.get(reverse("suivi:dossier"))
        self.assertEqual(r.status_code, 200)
        self.assertNotContains(r, "instagram.com/p/DA7kQ2xLm9")


class OuvertureTests(DansRose):
    """Ouvrir Rose = toujours la connexion. Pas de pseudo de démo dans les champs."""
    def setUp(self):
        get_user_model().objects.create_user("lune_test", password="un-code-tres-long")
        self.client.post(reverse("connexion"), {"pseudo": "lune_test", "code": "un-code-tres-long"})

    def test_ouvrir_rose_demande_la_connexion(self):
        self.assertContains(self.client.get(reverse("accueil")), "Salut")  # clic dans Rose
        r = self.client.get(reverse("accueil"), HTTP_REFERER="")  # adresse tapée
        self.assertContains(r, "Se connecter")
        self.assertNotContains(r, "Salut")
        self.assertEqual(self.client.get(reverse("suivi:accueil")).status_code, 302)

    def test_autre_site_ne_garde_pas_la_session(self):
        r = self.client.get(reverse("accueil"), HTTP_REFERER="https://exemple.net/")
        self.assertContains(r, "Se connecter")

    def test_pas_de_pseudo_de_demo(self):
        self.client.post(reverse("quitter"))
        for nom in ("connexion", "inscription"):
            r = self.client.get(reverse(nom))
            self.assertNotContains(r, "lune_violette")
            self.assertContains(r, "data-sans-remplissage")
            self.assertContains(r, "Ton pseudo")


class VideoTests(TestCase):
    def test_video_sur_la_connexion(self):
        r = self.client.get(reverse("connexion"))
        self.assertContains(r, "Comment marche Rose ?")
        self.assertContains(r, "video/rose-video.mp4")

    def test_fichier_video_present(self):
        from pathlib import Path
        from django.conf import settings
        dossier = Path(settings.BASE_DIR) / "static" / "video"
        self.assertTrue((dossier / "rose-video.mp4").exists())
        self.assertTrue((dossier / "rose-video-affiche.jpg").exists())
