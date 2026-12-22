# MGF SCENT 3.0.2 — carte V1 R3 / XIAO ESP32-C5

- SCENT 50 : démarrage progressif en 3,5 secondes pour les puissances de 20 à 50 %. Au-delà, durée proportionnelle : 51 % = 3,57 s, 75 % = 5,25 s, 100 % = 7 s. La commande part de 10 % et atteint la puissance demandée sans dépassement. Le SCENT 25 conserve son impulsion de démarrage de 0,7 s.
- Tous les modèles : arrêt progressif en **3 secondes**, lors de STOP, de la fin d’un test, d’un soufflage ou d’une plage du planning. Les coupures de sécurité et de reconfiguration restent immédiates. Une pause plus courte que la rampe est prolongée jusqu’à son terme ; STOP répété ne la prolonge pas.
- **50 Hz** ajouté aux réglages manuels et aux programmes, aux côtés de 100, 250, 1 000 et 25 000 Hz. La fréquence existante est conservée à la mise à jour ; choisir 50 Hz explicitement pour l’essayer.
- Corrections IP/Wi-Fi de la 3.0.1 conservées.

## Installation

Utiliser la recherche de mise à jour dans l’interface ou installer **MGF_SCENT_C5_V3_0_2_upgrade_app.bin**. Garder l’appareil alimenté jusqu’au redémarrage, puis vérifier la version **3.0.2**. La mise à jour applicative conserve les réglages, accès et programmes.

L’archive contient les sources, tests, outils et l’image USB complète. Le fichier **installation_complete.bin** est réservé à une installation USB à l’adresse 0x0 : il efface les réglages et ne doit pas être envoyé dans le formulaire OTA. Pour l’USB sur R3, couper le 9 V puis retirer le XIAO ou le cavalier JP1 avant de brancher l’USB, conformément au dossier matériel R3.

## Vérifications et limites

Tests du vrai code avec entrées/sorties simulées : rampes sur toutes les puissances de 20 à 100 %, passage de millis à zéro, STOP répété, fin de test/cycle, pause courte, fréquences et sauvegarde/relecture des réglages et programmes. Suites réseau, scan, sessions et installation initiale. Test Chromium : 50 Hz disponible et envoyé pour les réglages manuels et les programmes ; sauvegarde IP/Wi-Fi et affichage de l’arrêt.

Compilation Arduino-ESP32 3.3.12 et vérification des images ESP32-C5, partitions, version et intégrité. Aucun flash ni essai acoustique sur appareil physique. Les durées décrivent la commande PWM ; la disparition du bruit et la rotation réelle restent à vérifier sur l’appareil.
