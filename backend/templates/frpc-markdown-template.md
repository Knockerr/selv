# Dossier selv

Dans un principe de transparence, l'utilité de ce dossier et des fichiers qu'il contient sera détaillé ici.

Ce dossier est en effet généré par selv pour son bon fonctionnement et les fonctionnalités que le logiciel propose.

## Structure:
```
selv/
├── frpc/
│   └── frpc.toml
└── README.md
```

## Détail du contenu:

---


### Frpc
Ce dossier permet le bon fonctionnement du système de *tunnel* de vos serveurs.
C'est ce principe même qui vous permet à vos joueurs de se connecter à votre serveur de manière sécurisée en passant par une adresse IP.

**Fonctionnement:**

Ce système repose sur le projet open-source reconnu [Fast Reverse Proxy (ou frp)](https://github.com/fatedier/frp).

Un fichier est présent dans le dossier: frpc.toml

Le fichier frpc.toml contient la configuration de la connexion au serveur distant.
Ce dernier contient également un jeton d'authentification privé lié à ton compte. Ne partage pas son contenu (capture d'écran, forum, etc...).

Ce fichier est régénéré automatiquement à chaque démarrage de ton serveur.

---