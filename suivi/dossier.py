"""« Préparer mon dossier » : rassemble ce que Rose a noté pour une plainte à la PLCC.
Aucune image, aucun mot de passe, aucun pseudo Rose. Rose n'envoie rien :
la page s'enregistre en PDF sur l'appareil de la personne."""
from django.utils import timezone

from coffre.models import Alerte, Dossier, Evenement, Lien
from signaler.plateformes import compte, detecter, fiche


def _service(cle):
    return dict(Dossier.SERVICES).get(cle, cle)


def preparer(u):
    liens = list(Lien.objects.filter(utilisatrice=u).exclude(statut=Lien.A_FAIRE).order_by("cree_le"))
    evenements = list(Evenement.objects.filter(utilisatrice=u).order_by("quand", "id"))
    alertes = list(Alerte.objects.filter(utilisatrice=u).order_by("cree_le"))
    dossiers = list(Dossier.objects.filter(utilisatrice=u).order_by("cree_le"))
    urls_liens = {l.url for l in liens}

    lignes = []
    for l in liens:
        reapparitions = [e.quand for e in evenements if e.lien_id == l.pk and e.statut == "en_ligne" and "Réapparu" in (e.detail or "")]
        lignes.append({
            "url": l.url, "reseau": fiche(l.plateforme)["nom"], "compte": compte(l.url),
            "vu_le": l.cree_le, "signale_le": l.signale_le, "retire_le": l.retire_le,
            "reapparu": reapparitions, "etat": l.get_statut_display(),
        })
    # Liens trouvés par la veille et pas encore signalés : on les garde aussi.
    trouves = [{"url": a.url, "reseau": fiche(detecter(a.url))["nom"],
                "compte": compte(a.url), "vu_le": a.cree_le, "origine": a.origine}
               for a in alertes if a.url not in urls_liens]

    dates = [l["vu_le"] for l in lignes] + [t["vu_le"] for t in trouves]
    services = {d.service for d in dossiers}
    if "takeitdown" in services and "stopncii" not in services:
        mineure = "Oui (moins de 18 ans sur l'image)"
    elif "stopncii" in services and "takeitdown" not in services:
        mineure = "Non (18 ans ou plus sur l'image)"
    else:
        mineure = "Non précisé"

    histoire = [{"quand": l.cree_le, "quoi": "Lien noté dans Rose", "detail": l.url} for l in liens]
    histoire += [{"quand": a.cree_le, "quoi": "Lien trouvé par la veille de Rose", "detail": a.url} for a in alertes]
    for e in evenements:
        detail = e.detail or ""
        lien = next((l for l in liens if l.pk == e.lien_id), None)
        if e.statut == "retire":
            quoi = "Retrait constaté par Rose (la page n'existe plus)"
        elif e.statut == "en_ligne" and "Réapparu" in detail:
            quoi = "Réapparu en ligne"
        elif e.statut == "en_ligne":
            quoi = "Vérifié : toujours en ligne"
        elif e.statut == "signale":
            quoi = "Signalé au réseau"
        elif e.dossier_id:
            quoi = f"Démarche {e.titre}"
            detail = f"Dossier {next((d.numero for d in dossiers if d.pk == e.dossier_id), '')}"
        else:
            quoi = e.titre
        histoire.append({"quand": e.quand, "quoi": quoi, "detail": lien.url if lien else detail})
    histoire.sort(key=lambda h: h["quand"])

    return {
        "prepare_le": timezone.localtime(),
        "premier_vu": min(dates) if dates else None,
        "nb_liens": len(lignes) + len(trouves),
        "reseaux": sorted({l["reseau"] for l in lignes} | {t["reseau"] for t in trouves}),
        "comptes": sorted({l["compte"] for l in lignes + trouves if l["compte"]}),
        "mineure": mineure,
        "lignes": lignes, "trouves": trouves,
        "signalements": [l for l in lignes if l["signale_le"]],
        "dossiers": [{"service": _service(d.service), "numero": d.numero, "le": d.cree_le, "etat": d.get_etat_display()} for d in dossiers],
        "histoire": histoire,
    }
