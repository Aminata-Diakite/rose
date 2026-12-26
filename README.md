# Rose

Rose est une application web qui accompagne les élèves de collège et de lycée,
filles et garçons, victimes de la diffusion de contenus intimes. Prototype
réalisé pour le hackathon DigiFemmes (Côte d'Ivoire).

## Ce que fait Rose

- **Signaler** : mène au formulaire officiel de chaque plateforme, avec un texte prêt à copier.
- **Supprimer** : oriente vers Take It Down (moins de 18 ans) ou StopNCII (18 ans et plus) et garde le numéro de dossier.
- **Suivre** : vérifie les liens et garde un historique daté. Prépare un dossier d'une page pour porter plainte.
- **Surveiller** : cherche les pseudos et mots-clés choisis et alerte si un contenu réapparaît.
- **Quitter** : ferme la session et ouvre un site neutre.

Rose ne demande jamais l'image. Les liens et les numéros de dossier sont chiffrés.

## Installer sur Windows

Il faut une version de Python compatible avec Django 6.1 (3.12 ou plus).

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.exemple .env
python manage.py creer_cle
```

Ouvre `.env`. Colle la clé affichée après `ENCRYPTION_KEY=` et mets une longue
phrase au hasard après `SECRET_KEY=`. Puis :

```
python manage.py migrate
python manage.py creer_demo
python manage.py runserver
```

Rose s'ouvre sur http://127.0.0.1:8000. Compte de démonstration :
`lune_violette` / `rose-demo-2026` (données fictives).

## Lancer les tests

```
python manage.py test
```

## À savoir

- Le fichier `.env` et la base `db.sqlite3` ne doivent jamais être mis sur GitHub.
- `DEBUG=True` sert seulement à la démonstration.
- Le mode d'emploi détaillé et les choix de sécurité sont dans [GUIDE_ROSE.md](GUIDE_ROSE.md).
