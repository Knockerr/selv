
<h1 align="center">Selv</h1>
<p align="center">
  <img src="https://img.shields.io/badge/Open%20Source-111827?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Windows%20%26%20Linux-111827?style=for-the-badge" />
</p>


> **NOTE:**  Selv est en bêta et peut avoir des bugs.

Selv est un logiciel gratuit et open source qui rend la création et la gestion de serveurs Minecraft simple et accessible. Il vous permet d'héberger des serveurs directement sur votre propre ordinateur, ce qui vous donne un controle complet sur les fichiers et sur le serveur sans avoir à dépendre d'un hébergeur externe classique.

Selv vise à rendre la manipulation et la modification de serveurs accessibles à tous, que ce soit pour jouer avec quelques amis ou partager un serveur avec une communauté plus grande.  
Trouvez la documentation complète sur https://docs.selvmc.com

## Téléchargements
La dernière version du logiciel peut être téléchargée à https://selvmc.com/downloads pour Windows et Linux
Toutes les versions peuvent être trouvées à https://github.com/Knockerr/selv/releases.  

Selv est disponible via les installeurs suivants:

| **Installeur** | **OS**  | **Distros**           |
| ------------- | ------- | --------------------- |
| .exe (nsis)   | Windows | Toutes                |
| .msi (WiX)    | Windows | Toutes                |
| .deb          | Linux   | Debian-based distros  |
| .rpm          | Linux   | Red-hat-based distros |
| .appimage     | Linux   | Toutes                |

## Utilisation et politique à propos de l'IA
Selv est entièrement fait main ; Aucune partie du code n'a été générée par une intelligence artificielle et des chatbots ont uniquement été utilisés ponctuellement comme un outil pour avoir quelques conseils simples ou accélerer la recherche dans les documentations.
Aucune IA ne va être utilisée dans la suite du développement et toutes les suggestions ou contributions faites par IA seront rejetées.

## Fonctionnalité principales
### Simplicité d'utilisation
Selv cherche à rendre la création et la gestion de serveurs Minecraft simple et accessible. Dès lors, le logiciel fourni une interface simple où les paramètres des serveurs peuvent être changés en un clic et dans lequel tout le processus de création de serveur est automatique.

### Adresses de connexion personnalisées
Vous pouvez réclamer une adresse de connexion personnalisée gratuite pour chacun de vos serveurs. Les données du serveur vont, quand cette option est activée, être transférées via un tunnel vers nos serveurs et jusqu'à vos joueurs.  Ces derniers peuvent utiliser l'adresse pour se connnecter à votre serveur et vous n'aurez pas à ouvrir de ports sur votre réseau internet ou exposer votre adresse IP personnelle. L'adresse de connexion suivra le format : mon-serveur.selvmc.com

### Sécurité
L'hébergement classique de serveurs sur votre propre machine peut entrainer des problèmes de sécurité: Il nécessite généralement de partager son adresse IP publique et d'ouvrir des ports sur sa box internet. Cette porte ouverte sur votre réseau peut avoir des conséquences indésirables.
Les tunnels de Selv ajoutent une couche de sécurité et de confidentialité en cachant votre adresse IP réelle (intracable, seule l'adresse de nos serveurs peut être déterminée) et en faisant en sorte de ne pas à avoir à ouvrir de port sur votre box.

### Compatibilité
Selv vous permet de créer des serveurs dans toutes\* les versions de Minecraft et avec 4 moteurs différents:

| **Moteur** | **Description** |
| --- | --- |
| Vanilla | Version par **défaut** |
| Forge | Vous pouvez ajouter des **mods**, un type d'extensions qui ajoute de nouveaux blocks et mécanismes |
| Spigot |  Vous pouvez ajouter des **plugins**, un type d'extensions qui ajoute de nouvelles commandes et fonctionnalités serveur |
| Paper | Un équivalent léger de Spigot, avec une compatibilité de **plugins** équivalente |

Selv résoud également les problèmes de compatibilité de Java entre les différentes versions de Minecraft en téléchargeant des versions de Java différentes et en choisissant la bonne pour chaque serveur.

 _\*: Les versions commencent souvent à la 1.8, toutes ne sont pas disponibles en fonction de la source de téléchargement._


## Technologies

| Technologie               | Rôle                                           |
| ------------------------ | ---------------------------------------------- |
| Tauri v2                 | Moteur desktop et binaires de l'application    |
| Svelte 5 / SvelteKit     | Interface utilisateur                          |
| Python 3.14              | Backend local                                  |
| FastAPI                  | Couche API entre le frontend et le backend     |
| FRP (Fast Reverse Proxy) | Outil de tunnels                               |

## Mettre en place et build l'application localement
Des guides complet sur la mise en place de l'application, le test local et le build peuvent être trouvés dans la documentation : https://docs.selvmc.com/guides/setup/

## Ressources
Trouvez tous les liens liés au projet et le guide pour avoir de l'aide ou nous contacter sur https://docs.selvmc.com/overview/resources/

## Notes:
Selv n'est pas affilié à Mojang ou Microsoft.  
Tous les documents légaux peuvent être trouvés dans le bas de page de https://selvmc.com  

Le nom "Selv" vient de la combination des termes "Self" and "Server"!
