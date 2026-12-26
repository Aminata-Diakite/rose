from django import template
from django.utils.safestring import mark_safe

from coffre.icones import ICONES
from signaler.plateformes import court as _court

register = template.Library()


@register.simple_tag
def icone(nom, taille=20, trait=1.8):
    """{% icone 'flag' 22 %} : petite icône SVG des maquettes."""
    dessin = ICONES.get(nom, "")
    return mark_safe(
        f'<svg class="ic" width="{int(taille)}" height="{int(taille)}" viewBox="0 0 24 24" fill="none" '
        f'stroke="currentColor" stroke-width="{float(trait)}" stroke-linecap="round" stroke-linejoin="round" '
        f'aria-hidden="true">{dessin}</svg>'
    )


@register.filter
def court(url, n=34):
    return _court(url, int(n))


@register.simple_tag
def anneau(pourcent, rayon=19):
    """Anneau de progression (écran Accueil)."""
    import math
    tour = 2 * math.pi * rayon
    plein = tour * max(0, min(100, int(pourcent))) / 100
    c = rayon + 4
    return mark_safe(
        f'<svg width="{2*c}" height="{2*c}" viewBox="0 0 {2*c} {2*c}" aria-hidden="true">'
        f'<circle cx="{c}" cy="{c}" r="{rayon}" fill="none" stroke="#F1DDE3" stroke-width="6"/>'
        f'<circle cx="{c}" cy="{c}" r="{rayon}" fill="none" stroke="#D6336C" stroke-width="6" stroke-linecap="round" '
        f'stroke-dasharray="{plein:.1f} {tour:.1f}" transform="rotate(-90 {c} {c})"/></svg>'
    )


@register.filter
def prenom(pseudo):
    """« lune_violette » → « Lune » (comme sur la maquette)."""
    import re
    morceau = re.split(r"[_.\-0-9]", pseudo or "", maxsplit=1)[0] or pseudo
    return morceau[:1].upper() + morceau[1:]
