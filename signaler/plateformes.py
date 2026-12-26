"""Fonction 5 et 6 : reconnaître la plateforme et donner la bonne marche à suivre.
Les liens des formulaires officiels sont à revérifier par l'équipe avant la démo."""
from urllib.parse import urlparse

META = "https://www.meta.com/help/policies/1437976901029950/"

PLATEFORMES = {
    "tiktok": {
        "nom": "TikTok", "sigle": "Tt", "domaines": ["tiktok.com"],
        "formulaire": "https://www.tiktok.com/legal/report/feedback",
        "etapes": ["Copie le texte ci-dessous", "Ouvre le formulaire TikTok et colle-le",
                   "Reviens ici, Rose suit le lien chaque jour"],
    },
    "instagram": {
        "nom": "Instagram", "sigle": "Ig", "domaines": ["instagram.com", "instagr.am"],
        "formulaire": META,
        "etapes": ["Copie le texte ci-dessous", "Ouvre la page Meta « images intimes » et suis-la",
                   "Reviens ici, Rose suit le lien chaque jour"],
    },
    "facebook": {
        "nom": "Facebook", "sigle": "Fb", "domaines": ["facebook.com", "fb.com", "fb.watch", "m.facebook.com"],
        "formulaire": META,
        "etapes": ["Copie le texte ci-dessous", "Ouvre la page Meta « images intimes » et suis-la",
                   "Reviens ici, Rose suit le lien chaque jour"],
    },
    "x": {
        "nom": "X (Twitter)", "sigle": "X", "domaines": ["x.com", "twitter.com"],
        "formulaire": "https://help.x.com/forms/safety-and-sensitive-content",
        "etapes": ["Copie le texte ci-dessous", "Ouvre le formulaire X, choisis « contenu intime sans accord »",
                   "Reviens ici, Rose suit le lien chaque jour"],
    },
    "youtube": {
        "nom": "YouTube", "sigle": "Yt", "domaines": ["youtube.com", "youtu.be"],
        "formulaire": "https://support.google.com/youtube/answer/142443",
        "etapes": ["Copie le texte ci-dessous", "Ouvre la page YouTube « atteinte à la vie privée »",
                   "Reviens ici, Rose suit le lien chaque jour"],
    },
    "reddit": {
        "nom": "Reddit", "sigle": "Rd", "domaines": ["reddit.com", "redd.it"],
        "formulaire": "https://www.reddit.com/report",
        "etapes": ["Copie le texte ci-dessous", "Ouvre le formulaire Reddit, choisis « contenu intime »",
                   "Reviens ici, Rose suit le lien chaque jour"],
    },
    "snapchat": {
        "nom": "Snapchat", "sigle": "Sc", "domaines": ["snapchat.com"],
        "formulaire": "https://help.snapchat.com/hc/fr-fr/requests/new",
        "etapes": ["Appuie longtemps sur le Snap ou la Story",
                   "Appuie sur « Signaler le Snap »",
                   "Choisis « Nudité ou contenu sexuel », puis « Ça me concerne »",
                   "Tu peux aussi bloquer la personne depuis son profil"],
        "dans_appli": True,
    },
    "instagram_dm": {
        "nom": "Instagram", "sous": "Messages privés", "sigle": "Ig", "domaines": [],
        "formulaire": META,
        "etapes": ["Ouvre la discussion où l'image a été envoyée",
                   "Appuie longtemps sur le message, puis sur « Signaler »",
                   "Tu peux aussi bloquer la personne. Ne transfère pas l'image."],
        "dans_appli": True,
    },
    "messenger": {
        "nom": "Facebook", "sous": "Messenger", "sigle": "Fb", "domaines": [],
        "formulaire": META,
        "etapes": ["Ouvre la discussion où l'image a été envoyée",
                   "Appuie longtemps sur le message, puis sur « Signaler »",
                   "Tu peux aussi bloquer la personne. Ne transfère pas l'image."],
        "dans_appli": True,
    },
    "tiktok_dm": {
        "nom": "TikTok", "sous": "Messages privés", "sigle": "Tt", "domaines": [],
        "formulaire": "https://www.tiktok.com/legal/report/feedback",
        "etapes": ["Ouvre la discussion où l'image a été envoyée",
                   "Appuie longtemps sur le message, puis sur « Signaler »",
                   "Tu peux aussi bloquer la personne. Ne transfère pas l'image."],
        "dans_appli": True,
    },
    "autre": {
        "nom": "Autre site", "sigle": "W", "domaines": [],
        "formulaire": "https://support.google.com/websearch/answer/6302812",
        "etapes": ["Cherche « Contact » ou « Signaler » en bas du site et envoie le texte",
                   "Demande aussi à Google de cacher la page dans ses résultats",
                   "Reviens ici, Rose suit le lien chaque jour"],
    },
}

# Seulement des réseaux partenaires de Take It Down ou StopNCII (listes officielles, 13 déc. 2026).
SANS_LIEN = ["snapchat", "instagram_dm", "messenger", "tiktok_dm"]


def normaliser(url: str) -> str:
    url = (url or "").strip()
    if url and "://" not in url:
        url = "https://" + url
    return url


def detecter(url: str) -> str:
    """Renvoie l'identifiant de la plateforme (ex. 'tiktok'), ou 'autre'."""
    try:
        hote = (urlparse(normaliser(url)).hostname or "").lower()
    except ValueError:
        return "autre"
    hote = hote.removeprefix("www.")
    for cle, info in PLATEFORMES.items():
        for domaine in info["domaines"]:
            if hote == domaine or hote.endswith("." + domaine):
                return cle
    return "autre"


def fiche(cle: str) -> dict:
    info = dict(PLATEFORMES.get(cle, PLATEFORMES["autre"]))
    info["cle"] = cle
    return info


def court(url: str, n=34) -> str:
    """Affichage court d'un lien : sans https:// ni www."""
    u = (url or "").split("://", 1)[-1].removeprefix("www.")
    return u if len(u) <= n else u[: n - 1] + "…"


def compte(url: str) -> str:
    """Nom du compte qui publie, lu dans le lien quand le lien le contient (sinon "").
    Exemples : tiktok.com/@nom/video/1 → @nom ; x.com/nom/status/1 → @nom ; instagram.com/nom → nom."""
    p = urlparse(normaliser(url))
    hote = (p.hostname or "").lower().removeprefix("www.").removeprefix("m.")
    morceaux = [m for m in p.path.split("/") if m]
    if not morceaux:
        return ""
    premier = morceaux[0]
    reserves = {"p", "reel", "reels", "tv", "stories", "watch", "share", "status", "i", "video", "videos",
                "photo", "photos", "permalink.php", "story.php", "shorts", "embed", "t", "groups", "add"}
    if hote.endswith("tiktok.com") and premier.startswith("@"):
        return premier
    if hote.endswith("youtube.com") and premier.startswith("@"):
        return premier
    if hote in ("x.com", "twitter.com") and premier.lower() not in reserves:
        return "@" + premier
    if hote.endswith("instagram.com") and premier.lower() not in reserves:
        return premier
    if hote.endswith("facebook.com") and premier.lower() not in reserves:
        return premier
    if hote.endswith("snapchat.com") and premier == "add" and len(morceaux) > 1:
        return morceaux[1]
    if hote.endswith("reddit.com") and premier in ("user", "u") and len(morceaux) > 1:
        return "u/" + morceaux[1]
    return ""
