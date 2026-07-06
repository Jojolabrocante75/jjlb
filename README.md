# Bot de détection de bonnes affaires — Mobilier design (LeBonCoin)

Ce bot surveille des recherches LeBonCoin dans la catégorie Ameublement,
analyse les photos des annonces via l'IA vision de Claude pour reconnaître
des modèles de meubles design précis (liste fermée définie par toi), et
t'envoie un email quand le prix affiché est très inférieur au prix de
marché du modèle identifié.

**Ce guide ne demande aucune compétence technique.** Pas de terminal, pas
d'installation sur ton ordinateur : tout se passe dans ton navigateur, et
le bot tourne automatiquement sur les serveurs de GitHub, gratuitement.

## ⚠️ À lire avant de te lancer

- **Conditions d'utilisation** : LeBonCoin interdit explicitement le
  scraping automatisé dans ses CGU. Ce projet est fourni à titre éducatif
  pour un usage **personnel et raisonnable** (le bot est réglé pour
  chercher une fois par heure, pas plus souvent). Un usage intensif,
  massif, ou commercial peut entraîner un bannissement d'IP/compte, voire
  des poursuites.
- **Le dépôt GitHub doit être public** pour que ce soit gratuit et illimité
  (voir étape 1). Tes clés secrètes (mot de passe email, clé API) ne
  seront jamais visibles publiquement — elles sont stockées à part, dans
  un coffre-fort séparé de GitHub. Seul le code et ta config (liste de
  meubles, prix de référence) seront visibles par n'importe qui.
- **La structure de scraping peut casser** : LeBonCoin peut changer la
  structure de ses pages à tout moment, ce qui empêcherait le bot de
  trouver des annonces. Si ça arrive, reviens me voir, je pourrai corriger
  le fichier `scraper.py`.
- Aucune garantie sur la fiabilité de la détection (les photos ne
  suffisent pas toujours à identifier un modèle avec certitude).

---

## Guide d'installation (une seule fois, ~15 minutes)

### Étape 1 — Créer un compte GitHub (si tu n'en as pas)

Va sur [github.com](https://github.com) → "Sign up" → suis les instructions
(email + mot de passe). C'est gratuit.

### Étape 2 — Créer un nouveau dépôt ("repository")

1. Une fois connecté, clique sur le **+** en haut à droite → **"New repository"**
2. Donne-lui un nom, par exemple `lbc-bot`
3. Laisse-le en **Public** (important, voir avertissement ci-dessus)
4. Ne coche aucune case (pas de README, pas de .gitignore)
5. Clique sur **"Create repository"**

### Étape 3 — Envoyer tous les fichiers du bot

1. Sur la page de ton nouveau dépôt vide, clique sur **"uploading an existing file"**
   (lien qui apparaît au milieu de la page)
2. Dézippe le fichier `lbc_bot.zip` que je t'ai donné, sur ton ordinateur
3. Glisse-dépose **tout le contenu** du dossier `lbc_bot` (les fichiers ET
   le dossier `.github`) dans la zone de dépôt de la page GitHub
   — attention : c'est le *contenu* du dossier qu'il faut glisser, pas le
   dossier `lbc_bot` lui-même

   ⚠️ Le dossier `.github` est un dossier "caché" (son nom commence par un
   point) : sur certains ordinateurs il n'apparaît pas par défaut dans
   l'explorateur de fichiers. Si tu ne le vois pas :
   - **Windows** : dans l'explorateur de fichiers, onglet "Affichage" →
     coche "Éléments masqués"
   - **Mac** : dans le Finder, appuie sur `Cmd + Maj + .` (point)

   C'est important de bien l'envoyer : sans lui, le bot ne pourra pas
   se lancer automatiquement.
4. Descends en bas de page, clique sur **"Commit changes"**

### Étape 4 — Renommer et remplir ta config

1. Dans la liste des fichiers, clique sur `config.example.yaml`
2. Clique sur l'icône crayon (✏️) en haut à droite pour l'éditer
3. Modifie la liste des `models` avec tes meubles réels et leurs prix de référence
4. En haut de la page, dans la case du nom de fichier, renomme-le en
   `config.yaml` (enlève `.example`)
5. Clique sur **"Commit changes"** en bas de page

### Étape 5 — Ajouter tes clés secrètes

1. Sur la page du dépôt, va dans **Settings** (onglet en haut)
2. Dans le menu de gauche : **Secrets and variables** → **Actions**
3. Clique sur **"New repository secret"**, crée ces deux secrets un par un :

   | Nom exact du secret | Valeur |
   |---|---|
   | `ANTHROPIC_API_KEY` | Ta clé API, récupérée sur [console.anthropic.com](https://console.anthropic.com) (Settings → API keys) |
   | `EMAIL_APP_PASSWORD` | Un mot de passe d'application Gmail (voir ci-dessous) |

**Pour créer le mot de passe d'application Gmail** : va dans ton Compte
Google → Sécurité → active la validation en 2 étapes si ce n'est pas fait
→ cherche "Mots de passe des applications" → génère-en un → copie-le tel
quel dans le secret `EMAIL_APP_PASSWORD`.

### Étape 6 — Autoriser le bot à sauvegarder sa mémoire

1. Toujours dans **Settings** → menu de gauche → **Actions** → **General**
2. Descends jusqu'à **"Workflow permissions"**
3. Sélectionne **"Read and write permissions"**
4. Clique sur **Save**

### Étape 7 — Lancer le bot une première fois (test)

1. Va dans l'onglet **Actions** en haut de la page du dépôt
2. Clique sur **"Bot LeBonCoin"** dans la liste à gauche
3. Clique sur **"Run workflow"** → **"Run workflow"** (bouton vert)
4. Attends 2-3 minutes, rafraîchis la page : un rond jaune (en cours) doit
   devenir vert ✅ (réussi) ou rouge ❌ (erreur)
5. Clique sur le run pour voir le détail de ce qui s'est passé (utile en
   cas d'erreur — copie-moi le message si besoin)

Une fois que le premier test est vert, **c'est terminé** : le bot tournera
tout seul, toutes les heures, pour toujours. Tu recevras un email
uniquement quand une bonne affaire est détectée.

---

## Et après ?

- Pour changer tes critères (meubles, prix, seuil de bonne affaire) :
  reviens dans le fichier `config.yaml` sur GitHub, clique sur le crayon
  ✏️, modifie, puis "Commit changes". Le prochain passage du bot utilisera
  la nouvelle config automatiquement.
- Pour voir l'historique des passages du bot : onglet **Actions** du dépôt.
- Pour arrêter le bot : Settings → Actions → General → "Disable actions".

## Variantes orthographiques

Beaucoup de vendeurs orthographient mal les noms de designers/marques
("Eames" → "Imes", "Knoll" → "Knol", "Ligne Roset" → "Lign Rozet"...) —
et ce sont souvent ces annonces-là, mal référencées, qui cachent les
meilleures affaires.

Le bot recherche automatiquement :
1. Les mots-clés génériques de `config.search.keywords`
2. Le nom exact de chaque modèle
3. Les variantes orthographiques que tu renseignes toi-même dans le champ
   `misspellings` de chaque modèle, dans `config.yaml` (recommandé, tu
   connais mieux que quiconque les fautes fréquentes sur tes modèles)
4. Des variantes générées automatiquement (accents, lettres doublées,
   substitutions phonétiques comme ph/f, c/k, s/z, y/i...)

Tu n'as rien à faire de particulier pour activer ça — c'est automatique
à chaque passage du bot.

## Dépannage

**Le scraper ne trouve aucune annonce, ou le run est rouge ❌ dans l'onglet Actions** :
1. Clique sur le run échoué dans l'onglet **Actions**, puis sur l'étape
   "Lancer le bot" pour voir le message d'erreur exact
2. Copie-moi ce message, je pourrai corriger le fichier `scraper.py`
   directement (la structure des pages LeBonCoin change parfois)

**Aucun email ne s'envoie même quand le run est vert** :
- Vérifie que les deux secrets (`ANTHROPIC_API_KEY` et
  `EMAIL_APP_PASSWORD`) sont bien créés dans Settings → Secrets and
  variables → Actions (les noms doivent être exactement identiques,
  majuscules comprises)
- Vérifie ton dossier spam
- C'est normal de ne rien recevoir si aucune bonne affaire n'a été
  trouvée à ce passage — regarde les logs du run dans l'onglet Actions
  pour voir ce qui a été analysé

**Trop de faux positifs sur l'identification des modèles** :
Augmente `confidence_threshold` dans `config.yaml`, et affine les
`description` de chaque modèle (plus la description visuelle est précise,
meilleure est la détection).

## Architecture des fichiers

```
lbc_bot/
├── .github/workflows/run_bot.yml   # Fait tourner le bot automatiquement (GitHub Actions)
├── config.example.yaml             # Config à renommer en config.yaml et adapter
├── scraper.py                      # Scraping des résultats de recherche
├── misspellings.py                 # Génération de variantes orthographiques
├── vision.py                       # Analyse des photos via Claude
├── notifier.py                     # Envoi de l'email d'alerte
├── state.py                        # Persistance des annonces déjà vues
├── main.py                         # Orchestration
├── seen_ads.json                   # Mémoire des annonces déjà vues (mise à jour automatiquement)
└── requirements.txt
```
