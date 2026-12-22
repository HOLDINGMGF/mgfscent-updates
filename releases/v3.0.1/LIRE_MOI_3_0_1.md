# MGF SCENT 3.0.1 — carte V1 R3 / XIAO ESP32-C5

## Mise à jour depuis la version 3.0.0

1. Dans l’interface du diffuseur, se connecter comme administrateur.
2. Ouvrir **Mises à jour**, sélectionner **MGF_SCENT_C5_V3_0_1_upgrade_app.bin** et lancer l’installation.
3. Garder le diffuseur alimenté jusqu’au redémarrage, puis rouvrir l’interface et vérifier **3.0.1**.

La mise à jour applicative conserve les réglages, le modèle, les accès et le planning. Le dépôt de mise à jour est HOLDINGMGF/mgfscent-updates. Le fichier fourni permet également une installation manuelle.

## Arrêt des ventilateurs

Sur les SCENT 25, SCENT 50 et configurations anciennes : diminution linéaire de la commande PWM depuis la puissance appliquée jusqu’à zéro en **5 secondes**. Cela concerne STOP dans l’interface, l’appui court sur le bouton, la fin d’un test, la fin d’une phase de soufflage et la fin d’une plage du planning. L’interface indique **Arrêt progressif** et le temps restant. Des STOP répétés ne prolongent pas la rampe.

La rampe commence à la fin de la durée de soufflage. En cycle, elle occupe les cinq premières secondes de la pause ; une pause plus courte est prolongée jusqu’à la fin de la rampe. Un nouveau départ demandé explicitement peut interrompre cette rampe. Le fonctionnement continu reste continu. Les profils de démarrage de 3.0.0 sont conservés.

Les inhibitions de mise à jour, les défauts de mémoire/PWM, les réinitialisations et les reconfigurations matérielles/réseau restent des coupures immédiates. Les cinq secondes décrivent la commande PWM ; la rotation réelle dépend du ventilateur et doit être vérifiée sur l’appareil.

## Changer le Wi-Fi ou l’IP

Dans **Réseau et accès**, modifier le SSID et son mot de passe, ou sélectionner **IPv4 fixe** et renseigner IP, masque, passerelle et DNS. Cliquer sur **Enregistrer**.

Pour un appareil déjà configuré, les paramètres sont validés et enregistrés sur la connexion actuelle, puis appliqués après la réponse de confirmation. Le test radio qui changeait temporairement de réseau avant l’enregistrement est supprimé de ce parcours. L’assistant de première installation conserve sa vérification préalable.

Après confirmation, utiliser **Ouvrir l’interface** : le lien pointe vers la nouvelle IP fixe ou vers le nom local en DHCP. Pour un autre Wi-Fi, connecter aussi le téléphone/PC à ce réseau. Si le routeur n’est pas joignable, retrouver le diffuseur sur son Wi-Fi de secours personnel à **http://192.168.4.1**, avec le mot de passe existant, puis corriger les paramètres. Les nouveaux paramètres restent mémorisés. Le changement de réseau met le planning en pause ; utiliser **Reprendre le planning** après vérification.

Les sessions administrateur, validations IPv4, contrôles de révision et erreurs d’écriture mémoire sont conservés.

## Autre fichier fourni

**installation_complete.bin** est une image USB complète à l’adresse 0x0, pour ESP32-C5 et flash 8 Mo. Elle efface les réglages : ne pas l’utiliser dans le formulaire de mise à jour. Pour l’installation USB sur R3, couper le 9 V puis retirer le XIAO ou le cavalier JP1 avant de brancher l’USB, conformément au dossier matériel R3.

## Vérifications

Compilation réussie avec Arduino CLI 1.6.0 et Arduino-ESP32 3.3.12. Contrôle du format ESP32-C5, du marqueur 3.0.1/30001, des partitions, des tailles et de la correspondance application/image complète. Tests hôtes sur les vrais handlers et le contrôle PWM avec matériel simulé : arrêt progressif, passage de millis à zéro, STOP répétés, fin de planning, changement d’IP/Wi-Fi, sauvegarde/relecture, secours, validation, sessions et installation initiale. Tests Chromium du HTML embarqué : nouvelle IP, nouveau SSID/mot de passe, affichage de l’arrêt et saisie IPv4.

Aucun flash ni essai sur un XIAO physique n’a été effectué. La correction traite le parcours logiciel identifié ; le défaut signalé n’a pas été reproduit sur ton appareil.
