# PyDomus
# Plateforme de supervision domotique — Projet INFO PRO 8501

Application web (basée sur python) de domotique permettant de superviser et piloter un domicile depuis une interface centralisée, à partir de capteurs et d'actionneurs **Zigbee**.

## Présentation

La plateforme permet à l'utilisateur de :

- visualiser **en temps réel** les mesures remontées par ses capteurs ;
- consulter l'**historique** des mesures ;
- être **alerté** en cas d'anomalie (dépassement de seuil ou capteur silencieux) ;
- **commander un actionneur** (prise électrique connectée) depuis l'interface.

Les grandeurs supervisées sont la **température**, le **taux d'humidité**, le **statut d'une prise connectée** etc.

## Fonctionnalités

| ID    | Fonction                                                                  |
|-------|---------------------------------------------------------------------------|
| BF-01 | Le système doit collecter les mesures de N capteurs (température, humidité, puissance, tension ... ) |
| BF-02 | Le système doit afficher l'état courant et l'historique sur une interface graphique rafraîchie en temps réel |
| BF-03 | Le système doit lever une alerte visuelle en cas de dépassement de seuil ou de silence d'un capteur |
| BF-04 | Le système doit permettre d'envoyer des notifications via Telegram à l'utilisateur |
| BF-05 | Le système doit permettre à l'utilisateur de commander un actionneur depuis l'interface (prise électrique dans notre cas) |
| BF-06 | Le système doit communiquer en réseau avec les capteurs et actionneurs |

**Hors périmètre :** application mobile, capteurs non compatibles Zigbee.

## Contraintes techniques
* Python 3.13+
* Communication capteurs via Zigbee2MQTT
* Interface web, accessible sans installation côté client
* Mise à jour des données en temps réel (quelques secondes maximum entre la mesure et l'affichage)
* Configuration de seuils d'alertes personnalisable par l'utilisateur
* Envoi de notifications via un Bot Telegram pour avertir l'utilisateur si un seuil d'alerte est ateint.

## Matériel
* 2 capteurs Zigbee (température / humidité)
* 1 prise électrique Zigbee
* 1 adaptateur (dongle) Zigbee compatible Zigbee2MQTT
* 1 VM (avec containers Zigbee2MQTT and MQTT)

## Modèle de données

![Graphe des modèles](docs/models.png)

Le projet est découpé en deux applications Django :

* **account** : le modèle utilisateur personnalisé `Account` (hérité de `AbstractUser`) et `TelegramAccount`, qui lie un utilisateur à son compte Telegram.
* **dashboard** : les appareils (`Device`), leurs mesures (`SensorReading` pour les capteurs, `SwitchReading` pour les prises), les alertes des utilisateurs (`SensorAlert`) et l'état des services (`ServiceStatus`).

Les champs en gris sont facultatifs, ceux en gras sont les clés primaires et les relations, ceux en italique sont hérités de Django.

Le graphe est généré avec `graph_models` (django-extensions). Pour le mettre à jour après une modification des modèles :

```bash
podman exec pydomus-django python manage.py graph_models account dashboard -g > models.dot
dot -Tpng models.dot -o docs/models.png
```

## Installation depuis les sources

### Prérequis
* Git
* Podman et `podman compose` (ou Docker et `docker compose`)
* Un broker MQTT et Zigbee2MQTT déjà opérationnels et joignables depuis la machine
* Un bot Telegram (token et nom d'utilisateur fournis par [@BotFather](https://t.me/BotFather))

### 1. Cloner le dépôt
```bash
git clone https://github.com/nzziw/PyDomus.git
cd PyDomus
```

### 2. Configurer les variables d'environnement
```bash
cp .env.example .env
```
Renseignez ensuite le fichier `.env` :

| Variable | Description |
|----------|-------------|
| `DJANGO_SECRET_KEY` | Clé secrète Django, à générer avec `python3 -c "import secrets; print(secrets.token_urlsafe(50))"` |
| `DJANGO_DEBUG` | `True` uniquement en développement, `False` sinon |
| `DJANGO_ALLOWED_HOSTS` | IP et/ou noms de domaine utilisés pour accéder à l'application, séparés par des virgules |
| `CADDY_HOSTS` | Les mêmes adresses (avec `localhost`), séparées par des **espaces** : Caddy génère un certificat HTTPS pour chacune |
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | Identifiants de la base PostgreSQL (créée automatiquement au premier démarrage) |
| `POSTGRES_HOST`, `POSTGRES_PORT` | Laisser `db` et `5432` (nom du service dans `docker-compose.yml`) |
| `DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_PASSWORD`, `DJANGO_SUPERUSER_EMAIL`| Identifiants du compte administrateur, créé automatiquement par une migration au premier démarrage (si absentes, aucun compte n'est créé) |
| `BROKER_IP`, `BROKER_PORT` | Adresse et port du broker MQTT |
| `BROKER_USERNAME`, `BROKER_PASSWORD` | Identifiants du broker MQTT |
| `BROKER_TOPIC` | Topic de base de Zigbee2MQTT (ex. `home`, les équipements publiant sur `home/<equipement>`) |
| `TELEGRAM_BOT_TOKEN`, `TELEGRAM_BOT_USERNAME` | Token et nom d'utilisateur du bot Telegram |

### 3. Lancer la stack
```bash
podman compose up -d
```
L'image `ghcr.io/nzziw/pydomus:latest` est téléchargée automatiquement au premier lancement. Cette commande démarre les services suivants :

| Service | Rôle |
|---------|------|
| `db` | Base de données PostgreSQL 16 |
| `django` | Application web (Gunicorn) ; les migrations et `collectstatic` sont exécutés automatiquement au démarrage |
| `read_sensor` | Abonnement MQTT : lecture des capteurs et pilotage de la prise |
| `telegram_bot` | Bot Telegram d'envoi des notifications |
| `caddy` | Reverse proxy et service des fichiers statiques |
| `redis` | File de messages (channel layer) : transmet les nouvelles mesures de read_sensor au dashboard en temps réel via WebSocket |

Vérifiez que tous les conteneurs sont démarrés :
```bash
podman compose ps
```

### 4. Accéder à l'application
L'interface est disponible sur `https://<ip-ou-domaine>:8080`.

Le certificat est signé par Caddy lui-même : le navigateur affiche un avertissement à la première visite, il suffit de l'accepter.

### 5. Se connecter
Un compte administrateur est créé automatiquement au premier démarrage, avec les identifiants renseignés dans le `.env` (`DJANGO_SUPERUSER_USERNAME` et `DJANGO_SUPERUSER_PASSWORD`).
À la première connexion, il suffit d'enregistrer la double authentification (TOTP) en scannant le QR code avec une application d'authentification (Google Authenticator, Microsoft Authenticator, etc.).

### Mise à jour
```bash
podman compose pull
podman compose up -d
```

### Consulter les logs
```bash
podman compose logs -f django read_sensor telegram_bot
```

## Répartition des fonctionnalités

| Feature | Personne(s) | En quoi ça consiste |
| --- | --- | --- |
| Initialisation du projet | Corentin (nzziw), Maxime (semestersmighter), Chirine (chirineprjct) | Création du projet Django, du README et de la liste des dépendances |
| Base de données PostgreSQL | Corentin (nzziw) | Base PostgreSQL dans un conteneur, reliée à Django |
| Conteneurisation (Docker, Caddy) | Maxime (semestersmighter), Chirine (chirineprjct), Corentin (nzziw) | Image Docker de l'application, Caddy en reverse proxy, tous les services lancés par Docker Compose |
| Comptes utilisateurs | Corentin (nzziw), Maxime (semestersmighter) | Inscription et connexion des utilisateurs |
| Double authentification (TOTP) | Corentin (nzziw), Chirine (chirineprjct) | Code à 6 chiffres d'une appli d'authentification, QR code à la première connexion, codes de secours |
| Tableau de bord et interface | Maxime (semestersmighter) | Mise en page, barre de navigation et affichage des capteurs avec jauges |
| Collecte des capteurs (MQTT) | Corentin (nzziw), Maxime (semestersmighter) | Réception des mesures Zigbee par MQTT et enregistrement en base |
| Alertes et bot Telegram | Corentin (nzziw), Maxime (semestersmighter) | Seuils choisis par l'utilisateur et message Telegram quand un seuil est franchi |
| Intégration continue (GitHub Actions) | Corentin (nzziw), Maxime (semestersmighter) | Construction et publication automatiques de l'image Docker |
| Prise connectée | Chirine (chirineprjct), Corentin (nzziw), Maxime (semestersmighter) | État de la prise sur le tableau de bord et bouton marche/arrêt |
| Documentation | Corentin (nzziw), Maxime (semestersmighter) | README : installation, matériel, accès admin, schéma du modèle de données |
| Compte administrateur par défaut | Corentin (nzziw) | Compte admin créé automatiquement au premier lancement |
| Graphiques de l'historique | Corentin (nzziw) | Courbes des mesures sur une période choisie, avec Plotly |
| Temps réel (Channels, Redis, HTMX) | Corentin (nzziw) | Tableau de bord mis à jour sans recharger la page, par WebSocket |
| Déploiement sécurisé (HTTPS) | Maxime (semestersmighter) | Accès au site en HTTPS grâce à Caddy |
