"""Fonction 8 : texte de signalement.
Avec une clé Gemini (gratuite) : texte rédigé par l'IA.
Sans clé ou sans internet : modèle déjà prêt.
On n'envoie JAMAIS le lien ni le pseudo à l'IA : on insère le lien après."""
import logging

import requests
from django.conf import settings

log = logging.getLogger("rose")
MARQUE = "[LIEN]"

MODELE = {
    True: ("Bonjour, ce contenu montre une personne mineure dans une image intime publiée sans son accord. "
           "C'est illégal. Je demande son retrait immédiat et le blocage de toute nouvelle publication. "
           "Lien : [LIEN]"),
    False: ("Bonjour, ce contenu montre une image intime de moi publiée sans mon accord. "
            "Je demande son retrait immédiat, conformément à vos règles sur les images intimes non consenties. "
            "Lien : [LIEN]"),
}


def _demander_gemini(plateforme: str, mineure: bool) -> str:
    consigne = (
        f"Écris en français un message de signalement court (4 phrases maximum) à envoyer à {plateforme}. "
        f"Situation : une image intime d'une personne {'mineure' if mineure else 'adulte'} a été publiée sans son accord. "
        "Ton poli, ferme, factuel. Demande le retrait immédiat. "
        f"Termine par « Lien : {MARQUE} ». N'invente aucun nom, aucun détail. Réponds seulement avec le message."
    )
    r = requests.post(
        f"https://generativelanguage.googleapis.com/v1beta/models/{settings.GEMINI_MODELE}:generateContent",
        headers={"x-goog-api-key": settings.GEMINI_API_KEY, "Content-Type": "application/json"},
        json={"contents": [{"parts": [{"text": consigne}]}],
              "generationConfig": {"temperature": 0.4, "maxOutputTokens": 300}},
        timeout=8,
    )
    r.raise_for_status()
    texte = r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
    if MARQUE not in texte:
        texte += f"\nLien : {MARQUE}"
    return texte


def rediger(plateforme_nom: str, url: str, mineure: bool = True) -> tuple[str, bool]:
    """Renvoie (texte, ecrit_par_ia)."""
    texte, ia = MODELE[mineure], False
    if settings.GEMINI_API_KEY:
        try:
            texte, ia = _demander_gemini(plateforme_nom, mineure), True
        except Exception:  # pas d'internet, quota dépassé... on garde le modèle
            log.info("Gemini indisponible : modèle prérempli utilisé.")
    if not url:  # signalement dans une appli : pas de lien à coller
        texte = texte.replace(f"Lien : {MARQUE}", "").replace(MARQUE, "").strip()
    return texte.replace(MARQUE, url), ia
