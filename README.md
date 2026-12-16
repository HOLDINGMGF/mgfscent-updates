# MGF SCENT - mises à jour ESP32-C5

**Dépôt officiel : [HOLDINGMGF/mgfscent-updates](https://github.com/HOLDINGMGF/mgfscent-updates).**

Ce dépôt public distribue les **applications de mise à jour** pour la carte
**MGF SCENT C5 R3**, équipée du **Seeed Studio XIAO ESP32-C5**. Il ne contient
ni les mots de passe, ni le Wi-Fi, ni les réglages ou plannings des diffuseurs.
Le propriétaire du dépôt contrôle les versions proposées à son parc.

## Sur chaque diffuseur

Installer une première fois le firmware V2.3 par USB. Dans l'interface locale,
ouvrir **Mises à jour**, saisir exactement `HOLDINGMGF/mgfscent-updates`
dans le champ **Dépôt GitHub**, enregistrer
et laisser **Installer automatiquement** activée. La vérification se fait
toutes les six heures par défaut ; 12 et 24 heures sont également proposées.

Les appareils doivent avoir accès à Internet et disposer d'une heure mise à
jour par NTP ou depuis le navigateur. Le planning peut fonctionner avec une
heure estimée après coupure ; une mise à jour HTTPS attend une heure remise
à l'heure. Un appareil en Wi-Fi direct seul utilise l'import manuel local.

La dernière version est décrite par l'asset `manifest.json` de la publication
**Latest**. Une version au numéro inférieur ou égal à celui installé ne déclenche
pas une réinstallation automatique.

La publication initiale est **v2.3.0**. Un diffuseur déjà en V2.3.0 indique donc
qu'il est à jour ; l'installation automatique sera proposée lorsqu'une version
supérieure aura été publiée ici.

### Option manuelle locale

Dans **Mises à jour**, choisir l'installation depuis un fichier et sélectionner
le fichier **`*_upgrade_app.bin`** prévu pour ce matériel. Cette option fonctionne
sur le réseau local ou en Wi-Fi direct, sans connexion Internet du diffuseur.
Les réglages et le planning enregistrés sont conservés. Le fichier
**`*_merged.bin`** n'est pas un fichier de mise à jour OTA.

## Publier une nouvelle version, depuis le navigateur GitHub

1. Obtenir le fichier compilé `*_upgrade_app.bin` de la nouvelle version, pour
   **XIAO ESP32-C5 / MGF SCENT C5 R3**. Ne pas utiliser `*_merged.bin`.
2. Vérifier la nouvelle version sur un appareil avant le déploiement du parc.
3. Dans **Releases**, cliquer **Draft a new release**.
4. Choisir le tag de version, par exemple `v2.3.1`, renseigner le titre et les
   corrections, joindre exactement un fichier `*_upgrade_app.bin`.
5. Cliquer **Save draft**. Ne pas publier ce brouillon à ce stade.
6. Dans **Actions**, ouvrir **Publier une mise à jour MGF SCENT**, puis
   **Run workflow**. Saisir le même tag et démarrer.
7. Le workflow télécharge le brouillon, contrôle la puce, le produit, la version,
   la structure de l'image, sa taille, son checksum et son SHA-256 interne.
   Il génère et joint le manifeste, puis publie l'ensemble en **Latest**.
8. Vérifier la réussite de l'action et la présence des deux assets dans la
   publication. Le bouton **Rechercher maintenant** d'un diffuseur permet
   de tester le flux sans attendre la prochaine vérification.

Un échec de validation laisse le brouillon non publié. Le workflow ne remplace
pas une publication déjà publiée ; créer un nouveau numéro de version pour
une correction. Il requiert les droits GitHub permettant de lancer une action
et d'écrire les Releases de ce dépôt. Aucun jeton GitHub n'est embarqué dans
les diffuseurs.

## Versionnement technique

Le marqueur contenu dans l'application est :

```
MGF-SCENT-C5-R3|OTA1|2.3.0|20300|END
```

Le numéro entier est `majeure*10000 + mineure*100 + correctif`, chaque partie
allant de 0 à 99. Dans les sources du firmware, modifier uniquement
`MGF_OTA_VERSION` et `MGF_OTA_VERSION_CODE` dans `ota_validation.h` avant
compilation. Le marqueur et la version affichée en sont dérivés automatiquement. Une interface ou un fichier
renommé ne change pas la version réellement contenue dans le binaire.

Le fichier conserve le partitionnement 8 Mo de la version V2.3 : deux partitions
d'application de 0x330000 octets, plus la partition OTA et les réglages NVS.
Un changement de partitionnement ou de microcontrôleur requiert une procédure
spécifique ; il ne doit pas être publié comme une simple mise à jour V2.3.

## Générer le manifeste sur un ordinateur

Python 3 suffit, sans bibliothèque supplémentaire :

```bash
python3 tools/prepare_release.py MGF_SCENT_C5_V2_3_upgrade_app.bin --repository HOLDINGMGF/mgfscent-updates --tag v2.3.0 --output manifest.json
```

Cette commande **ne publie rien**. Elle contrôle l'image et crée le manifeste
qui doit être joint au même brouillon GitHub que le fichier BIN, puis publié
en **Latest**, sans cocher **pre-release**. Ne modifier ni le fichier BIN ni
son nom après génération du manifeste.

Pour publier un brouillon avec GitHub CLI déjà connecté :

```bash
python3 tools/publish_release.py --repository HOLDINGMGF/mgfscent-updates --tag v2.3.0
```

Cette deuxième commande valide puis **publie effectivement** le brouillon.

## Ce que fait le diffuseur

- Téléchargement HTTPS avec validation du certificat et du nom de domaine.
- Source limitée aux assets de ce dépôt sur les serveurs officiels GitHub.
- Contrôle produit, puce, numéro de version, longueur et SHA-256 du fichier.
- Écriture dans la partition d'application inactive, réglages conservés.
- Arrêt temporaire des ventilateurs, LED bleue rapide, puis redémarrage.
- Trois clignotements rouges en cas d'erreur, puis retour au fonctionnement normal.
- Vérification de démarrage avant confirmation de la nouvelle application.

Le checksum SHA-256 n'est pas une signature numérique d'éditeur. Ce modèle
de confiance repose sur HTTPS et sur la maîtrise du dépôt GitHub. Aucun
effacement des réglages n'est prévu par le mécanisme de mise à jour.

## Portée de la validation

Les fichiers de V2.3 sont compilés pour l'ESP32-C5 et vérifiés par des tests
logiciels. Les essais physiques sur les cartes et ventilateurs de l'installation
doivent être effectués avant un déploiement de l'ensemble du parc. Le retour
automatique à l'ancienne application couvre les échecs de démarrage détectés,
pas tous les défauts de fonctionnement possibles.

Références :

- https://docs.espressif.com/projects/esp-idf/en/v5.5.1/esp32c5/api-reference/system/ota.html
- https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository
- https://github.com/espressif/arduino-esp32/tree/3.3.5

Protection des tentatives : une version concernée par une installation non confirmée n’est pas réinstallée automatiquement en boucle. Une version supérieure à celles écartées reste admissible ; une relance volontaire par « Installer maintenant » ou un fichier local est possible. Le bouton « Rechercher maintenant » vérifie seulement la disponibilité ; l’installation est effectuée par la cadence automatique ou par une commande volontaire.
