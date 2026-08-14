adjust the style everything after the tree is in weird writing : # Security Dashboard

## Développement d'un tableau de bord de supervision de la sécurité d'une application web

Projet réalisé dans le cadre d'un stage au sein de **PATH TO SEUCRE**, par **Rania Chorbène**, étudiante en Sciences de l'Informatique — spécialité Big Data à l'ISAMM.

---

## 1. Présentation du projet

Ce projet consiste à développer une application web permettant de centraliser et de visualiser les journaux d'authentification d'une application afin de suivre les activités des utilisateurs et de détecter les tentatives de connexion suspectes.

L'application permet notamment de :

- authentifier les utilisateurs ;
- hacher les mots de passe ;
- enregistrer les tentatives de connexion réussies et échouées ;
- conserver l'adresse IP et le User-Agent associés aux tentatives ;
- afficher des statistiques de sécurité ;
- visualiser l'évolution des tentatives de connexion ;
- consulter et filtrer les journaux d'authentification ;
- détecter une activité suspecte lorsqu'une même adresse IP génère au moins 5 échecs dans les 10 dernières minutes ;
- limiter les tentatives répétées de connexion ;
- protéger les formulaires contre les attaques CSRF ;
- gérer les accès selon le rôle de l'utilisateur.

---

## 2. Technologies utilisées

### Backend

- Python
- Flask
- Flask-SQLAlchemy / SQLAlchemy
- Flask-Login

### Base de données

- PostgreSQL

### Sécurité

- bcrypt
- Flask-WTF / CSRFProtect
- Flask-Limiter
- Contrôle d'accès basé sur les rôles
- Validation des entrées

### Frontend

- HTML
- CSS
- Jinja2
- Bootstrap
- JavaScript
- Chart.js

---

## 3. Structure du projet

```text
security-dashboard/
│
├── app/
│   ├── __init__.py
│   ├── models.py
│   ├── routes.py
│   │
│   ├── static/
│   │   ├── css/
│   │   └── js/
│   │
│   └── templates/
│       ├── csrf_error.html
│       ├── dashboard.html
│       ├── login.html
│       ├── logs.html
│       └── rate_limit.html
│
├── templates/
│   └── csrf_error.html
│
├── create_user.py
├── seed_logs.py
├── requirements.txt
├── run.py
├── .gitignore
└── README.md
```

## 4. Modèle de données

L'application utilise principalement deux tables :

### users

Cette table contient les informations relatives aux utilisateurs.

Les principales informations sont :

id
username
email
password_hash
role
created_at

Les mots de passe ne sont jamais enregistrés en clair. Seul leur hash bcrypt est conservé.

### login_logs

Cette table permet de conserver les événements d'authentification.

Les principales informations sont :

id
user_id
username_attempted
success
ip_address
user_agent
timestamp

Les tentatives échouées sont également enregistrées, y compris lorsqu'un utilisateur inexistant est utilisé.

## 5. Installation
Prérequis

Avant de lancer l'application, il faut disposer de :

Python 3.x
PostgreSQL
Git
5.1 Cloner le projet
git clone https://github.com/rania-237/security-dashboard.git
cd security-dashboard
5.2 Créer l'environnement virtuel

### Sous Windows :

python -m venv venv

Activer l'environnement :

.\venv\Scripts\Activate.ps1
5.3 Installer les dépendances
pip install -r requirements.txt
## 6. Configuration de la base de données

Une base de données PostgreSQL doit être créée avant le lancement de l'application.

La configuration de connexion à la base de données doit être renseignée dans les variables d'environnement utilisées par l'application.

### Exemple :

DATABASE_URL=postgresql://username:password@localhost/security_dashboard
SECRET_KEY=your_secret_key

Les informations sensibles ne doivent pas être publiées dans le dépôt GitHub.

Le fichier .env est volontairement exclu du dépôt grâce au fichier .gitignore.

## 7. Création d'un utilisateur

Le script create_user.py permet de créer un utilisateur dans la base de données.

python create_user.py

Les utilisateurs peuvent avoir différents rôles, notamment :

### admin
### user

Le rôle admin permet d'accéder aux fonctionnalités de supervision et aux journaux.

## 8. Lancement de l'application

Après avoir activé l'environnement virtuel et configuré PostgreSQL :

python run.py

L'application est ensuite accessible localement à l'adresse :

http://127.0.0.1:5000
## 9. Comptes de test
Administrateur

Le compte administrateur utilisé pour les tests permet d'accéder au tableau de bord et aux journaux.

Les identifiants sont communiqués séparément afin d'éviter de publier un mot de passe directement dans le dépôt GitHub.

Utilisateur de test

Un compte utilisateur de test a également été utilisé pour vérifier le contrôle d'accès basé sur les rôles.

## 10. Fonctionnalités principales
### Authentification

La page /login permet aux utilisateurs de se connecter.

Les mots de passe sont vérifiés à partir de leur hash bcrypt.

Une tentative réussie ou échouée est automatiquement enregistrée dans login_logs.

### Tableau de bord

Le tableau de bord présente notamment :

le nombre total de tentatives ;
les connexions réussies ;
les connexions échouées ;
le taux d'échec ;
les échecs des dernières 24 heures ;
le nombre d'adresses IP uniques ;
les tentatives récentes ;
l'évolution des tentatives dans le temps ;
les adresses IP générant le plus de tentatives ;
le statut de sécurité.

Les données sont visualisées à l'aide de graphiques Chart.js.

### Journaux d'authentification

La page /logs permet à un administrateur de consulter les tentatives de connexion.

Les journaux peuvent être filtrés selon :

le statut ;
le nom d'utilisateur ;
l'adresse IP.
Détection d'activité suspecte

Une adresse IP est considérée comme suspecte lorsqu'elle génère au moins :

5 échecs de connexion
dans les 10 dernières minutes

Lorsqu'un tel comportement est détecté, le tableau de bord affiche une alerte dans la section Security Status.

### Rate limiting

La route de connexion est protégée par Flask-Limiter.

La limite configurée pour les requêtes POST de connexion est :

5 requêtes par minute

Lorsque cette limite est dépassée, l'application bloque temporairement les nouvelles tentatives et affiche une page dédiée.

### Protection CSRF

Les formulaires sont protégés par Flask-WTF / CSRFProtect.

Une requête POST ne contenant pas de jeton CSRF valide est bloquée par l'application.

### Contrôle d'accès

Les fonctionnalités de supervision sont protégées par un contrôle d'accès basé sur les rôles.

L'accès aux journaux est réservé aux utilisateurs possédant le rôle admin.

## 11. Tests réalisés

Plusieurs tests fonctionnels et de sécurité ont été réalisés :

### Test 1 — Connexion normale

Vérification d'une authentification avec des identifiants valides.

Résultat : connexion réussie et événement enregistré dans les journaux.

### Test 2 — Tentatives échouées

Plusieurs mots de passe incorrects ont été utilisés.

Résultat : chaque tentative a été enregistrée avec son statut, son adresse IP, son User-Agent et son horodatage.

### Test 3 — Détection d'activité suspecte

Plusieurs échecs ont été générés depuis la même adresse IP.

Résultat observé :

127.0.0.1 — 5 failed attempts in the last 10 minutes

Le tableau de bord affiche alors :

Suspicious Activity Detected
### Test 4 — Connexion réussie après plusieurs échecs

Une connexion correcte a été effectuée après plusieurs tentatives échouées.

Résultat : les événements sont correctement différenciés dans les journaux.

### Test 5 — Protection CSRF

Une requête POST sans jeton CSRF a été envoyée afin de vérifier le mécanisme de protection.

Résultat :

Request blocked — The CSRF token is missing.
### Test 6 — Rate limiting

Plusieurs requêtes de connexion ont été envoyées afin de dépasser la limite configurée.

Résultat : l'accès a été temporairement bloqué et la page de limitation a été affichée.

### Test 7 — Contrôle d'accès

L'accès à /logs a été testé avec un utilisateur ne possédant pas le rôle administrateur.

Résultat : l'accès aux journaux est refusé.

## 12. Scripts complémentaires
create_user.py

Permet de créer des utilisateurs dans la base de données.

seed_logs.py

Permet de générer des données de journaux pour faciliter les tests et la démonstration du tableau de bord.

## 13. Sécurité et bonnes pratiques

Le projet met en œuvre plusieurs mécanismes de sécurité :

hachage bcrypt des mots de passe ;
authentification par session avec Flask-Login ;
protection CSRF ;
limitation du nombre de requêtes ;
validation des données entrées ;
contrôle d'accès selon les rôles ;
utilisation d'un ORM SQLAlchemy afin de limiter les risques liés aux requêtes SQL ;
absence de stockage des mots de passe en clair ;
exclusion des fichiers contenant des informations sensibles du dépôt Git.
## 14. Limites du prototype

Le projet constitue un prototype développé dans le cadre d'un stage.

Certaines fonctionnalités peuvent être améliorées dans une version future :

déploiement sur un serveur ;
utilisation de HTTPS en production ;
détection d'anomalies plus avancée ;
système de scoring des adresses IP ;
notifications automatiques ;
intégration avec une solution SIEM ;
intégration avec Elasticsearch / Logstash / Kibana ;
gestion plus avancée des comptes utilisateurs ;
amélioration des mécanismes de recherche et de pagination des journaux.
## 15. Auteur

Rania Chorbène

ISAMM — Institut Supérieur des Arts Multimédia de la Manouba

Filière Sciences de l'Informatique — Spécialité Big Data

Stage réalisé chez PATH TO SEUCRE

Juillet – Août 2026
