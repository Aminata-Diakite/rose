# Rose : installer le nouveau prototype (pas à pas)

## 1. Arrêter le serveur
Dans le terminal où Rose tourne, appuie sur **Ctrl + C**.

## 2. Copier les fichiers
1. Fais un clic droit sur `rose-accompagnement.zip`, puis **Extraire tout**.
2. Ouvre le dossier extrait. Sélectionne **tout** ce qu'il contient (Ctrl + A), puis **Copier**.
3. Va dans `C:\Users\HP\Desktop\Rose` et **Colle**.
4. Windows demande : clique sur **Remplacer les fichiers**.

Ton fichier `.env`, ton dossier `venv` et ta base `db.sqlite3` ne sont pas dans le zip : rien n'est écrasé.

Les dossiers `contact` et `chat` ne servent plus. Tu peux les supprimer.

## 3. Taper ces commandes (une par une)
Dans le terminal, dans le dossier Rose :

```
venv\Scripts\activate
python manage.py migrate
python manage.py creer_demo
python manage.py runserver
```

## 4. Ouvrir Rose
Va sur **http://127.0.0.1:8000**

- Pseudo : `lune_violette`
- Code secret : `rose-demo-2026`

Astuce : dans le navigateur, appuie sur F12 puis sur l'icône téléphone pour voir Rose comme sur un portable.

## 4 bis. Le nouveau parcours (plus simple)
- Accueil : une question, trois gros boutons.
- Supprimer : 3 étapes, une seule action par page (« Étape 2 sur 3 ») : âge, Take It Down / StopNCII, n° de dossier.
- Signaler : coller le lien, puis « Trois gestes » : copier, envoyer, dire à Rose.

Pour préparer le dossier de plainte : Suivi → « Préparer mon dossier » → « Enregistrer en PDF ». Le dossier tient sur 1 page (liens, réseau, compte, dates, n° de dossier), sans aucune image. Rose n'envoie rien.

## 5. Simuler des réponses pendant la démo
Rose ne peut pas attendre demain ni les vrais sites pendant la démo. Alors tu simules les réponses.

1. Connecte-toi avec `lune_violette`.
2. Appuie **3 fois sur la touche D** (ou va dans Veille, tout en bas : « Réponses simulées »).
3. Touche une réponse. Rose t'emmène sur l'écran qui change :
   - **Le lien a été retiré** : le compteur de Mon suivi monte.
   - **Le lien est encore en ligne** : une ligne « toujours en ligne » apparaît dans Mon suivi.
   - **Un lien réapparaît** : l'alerte prune avec la fleur s'affiche sur l'Accueil.
   - **Recherche : rien de nouveau** : la Veille affiche l'heure de la dernière recherche.
   - **Dossier : en cours / image bloquée / il manque une information** : l'état change dans « Tes dossiers ».
4. Pour recommencer : **Remettre la démo comme au début**.

Ces réponses simulées n'existent que quand `DEBUG=True` dans `.env`. En vrai (DEBUG=False), la page n'existe pas.

## 6. Lancer les tests
```
python manage.py test
```
Résultat attendu : `OK` (16 tests).

## 7. Facultatif : l'IA et la recherche
Ouvre `.env` et ajoute :
- `GEMINI_API_KEY=ta_clé` (gratuite sur aistudio.google.com) : le texte de signalement est écrit par l'IA.
- `SEARCH_PROVIDER=brave` et `SEARCH_API_KEY=ta_clé` (Brave Search API ou Serper, offre gratuite limitée) : la veille cherche vraiment sur le web.

Sans clé, Rose marche quand même : texte modèle et mode démo.

## 8. Facultatif : la tâche de tous les soirs
Dans le terminal (une seule fois) :
```
schtasks /create /tn "Rose quotidien" /tr "C:\Users\HP\Desktop\Rose\rose_quotidien.bat" /sc daily /st 20:00
```
Chaque soir à 20 h : vérification des liens, veille, effacement des comptes inactifs (30 jours).

## Qui fait quoi dans le code
| Dossier | Fonctions |
|---|---|
| `accounts` | 1 Quitter, 2 compte anonyme, 4 Tout effacer |
| `coffre` | 3 chiffrement Fernet (liens, n° de dossier, PIN, nom, pseudos, mots-clés, e-mail) |
| `signaler` | 5 détection, 6 fiche + formulaire officiel, 7 dans l'appli (Snapchat, messages Instagram/Messenger/TikTok, seulement des partenaires), 8 texte + Copier |
| `supprimer` | 3 étapes : âge, Take It Down / StopNCII, n° de dossier |
| `suivi` | 11 vérification quotidienne, 12 historique daté, dossier de plainte pour la PLCC (PDF, sans image) |
| `veille` | 13 pseudos/mots-clés, 14 recherche quotidienne, 15 alerte + e-mail neutre, 16 signaler depuis l'alerte |

## Pour la revue sécurité
- Aucun nom, aucun numéro : pseudo + code secret (haché par Django).
- Données chiffrées avec Fernet, clé dans `.env`. L'admin ne voit que du texte illisible.
- Plus d'empreinte dans Rose (retirée le 13 déc.) : Rose ne touche jamais l'image. Take It Down et StopNCII calculent eux-mêmes l'empreinte sur l'appareil.
- « Préparer mon dossier » (Suivi) : 1 page avec les liens complets, réseau, compte, dates (vu, retiré, réapparu) et n° de dossier Take It Down / StopNCII. Les liens retirés restent dans la liste. Pas d'image, pas de pseudo Rose, pas de mot de passe.
- La vérification des liens lit seulement l'en-tête de la page (HEAD), jamais le contenu.
- L'IA ne reçoit ni le lien ni le pseudo : Rose ajoute le lien après.
- 5 essais ratés = pseudo bloqué 15 min (django-axes). Aucune adresse IP gardée.
- Session coupée après 15 min sans rien faire. Pages jamais gardées en cache.
- Quitter (ou Échap deux fois) : session fermée, départ vers un site neutre, le bouton Retour ne revient pas.
- En-têtes : CSP stricte (aucun script externe), anti-iframe, pas de Referer vers les autres sites.
- Effacement total à la demande, et automatique après 30 jours sans connexion.

## À vérifier par l'équipe avant la démo
Les adresses des formulaires officiels (fichier `signaler/plateformes.py`) et des services (`supprimer/views.py`).
