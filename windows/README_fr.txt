MiBOX4 OPTIMIZER  -  version 1.5
Auteur : GAMUSINO
================================

Supprime les publicités, le suivi et les applications inutiles d'une Xiaomi Mi Box S /
"Mi Box 4" sous Android TV 9, via adb depuis un PC Windows 10/11. Rien à installer et la TV n'a
pas besoin d'être rootée. Tout ce que fait l'application peut être annulé, sauf indication
contraire.


*******************************************************************************
  AVERTISSEMENT DE SÉCURITÉ : VÉRIFIEZ VOTRE MODÈLE ET VOTRE VERSION D'ANDROID
*******************************************************************************

COMPATIBLE (conçue et testée pour celle-ci) :
  - Xiaomi Mi Box S, référence MDZ-22-AB ou MDZ-22-AG.
    Dans certains pays, elle est vendue sous le nom "Mi Box 4".
    Avec Android TV 9.
    Le système l'identifie comme modèle MIBOX4 (nom interne "oneday").

PARTIELLEMENT COMPATIBLE :
  - La même box sous Android TV 8.1 (non mise à jour).
    Tout fonctionne sauf le DNS privé AdGuard, qui n'existe pas dans Android 8.1 :
    l'application vérifie si les publicités sont vraiment bloquées et, sinon, annule
    automatiquement. Mieux vaut d'abord mettre à jour : Paramètres > Préférences de l'appareil >
    À propos > Mise à jour du système.

NON COMPATIBLE (ne l'utilisez pas) :
  - Mi Box 4 chinoise (MDZ-16-AA), avec firmware chinois et sans Google.
  - Xiaomi TV Box S de 2e et 3e génération, et toute box avec Google TV
    (Android 11 ou plus récent).
  - Tout autre modèle ou marque (TV Stick, téléviseurs, autres box Android).

COMMENT LE VÉRIFIER SUR LA TV :
  Paramètres > Préférences de l'appareil > À propos
    - "Modèle" doit indiquer :                MIBOX4
    - "Version d'Android TV" doit être :      9
  La référence (MDZ-22-AB / MDZ-22-AG) figure sur l'étiquette sous la box.

L'APPLICATION LE VÉRIFIE AUSSI :
  - À l'ouverture, elle affiche cet avertissement, qu'il faut accepter pour continuer.
  - À la connexion, elle lit le modèle (MIBOX4), le nom interne (oneday) et la version
    d'Android (9). Si quelque chose ne correspond pas, elle explique quoi et bloque les
    modifications, sauf si vous décidez de continuer sous votre responsabilité.

Utiliser l'application sur un modèle non compatible peut laisser la TV sans écran d'accueil ou
sans internet. L'application fait une sauvegarde avant toute modification et presque tout peut
être annulé, mais vous l'utilisez sous votre propre responsabilité.


LANGUES
-------
À l'ouverture, l'avertissement de sécurité permet de choisir la langue : il change immédiatement et l'application s'ouvre dans cette langue.

L'application est disponible en espagnol, anglais, allemand, français, italien, portugais,
roumain, polonais, turc, russe et arabe. Choisissez la langue dans la liste "Langue" en haut à
droite : elle change immédiatement et est mémorisée pour la prochaine fois. La première fois,
la langue de Windows est utilisée. "Ouvrir le manuel" (en haut à gauche) ouvre ce manuel dans
la langue choisie. Les boutons OK / Annuler des messages s'affichent dans la langue de Windows.


AVANT DE COMMENCER (sur la TV, avec la télécommande)
----------------------------------------------------
1. Vérifiez le modèle et la version d'Android (voir ci-dessus).
2. Paramètres > Préférences de l'appareil > À propos : appuyez 7 fois sur "Build" jusqu'à ce
   qu'il soit indiqué que vous êtes développeur.
3. Paramètres > Préférences de l'appareil > Options pour les développeurs : activez
   "Débogage USB".
4. Notez l'IP de la TV : Paramètres > Préférences de l'appareil > À propos > État.
5. Pour supprimer la bannière sponsorisée de l'écran d'accueil, installez
   "Projectivity Launcher" depuis Play Store (l'application a aussi un bouton qui ouvre sa page
   sur la TV).

Sur le PC : déconnectez tout VPN pendant l'utilisation (les VPN bloquent la connexion à la TV).


UTILISATION
-----------
1. Double-cliquez sur MiBOX4 Optimizer (.exe / .bat) et lisez l'avertissement de sécurité.
2. Si vous n'avez pas adb, cliquez sur "Télécharger adb de Google" (téléchargement officiel
   depuis dl.google.com, ~7 Mo).
3. Saisissez l'IP de la TV (ou cliquez sur "Rechercher") puis sur "Connecter".
   La première fois, la TV demande d'autoriser le débogage : cochez "Toujours autoriser" et
   acceptez.
4. Cochez les étapes voulues. En en sélectionnant une, vous voyez à droite les paquets
   concernés et les commandes utilisées. Pour tout voir sans rien modifier, activez le
   "Mode simulation".
5. Cliquez sur "Appliquer la sélection". Une sauvegarde automatique est faite d'abord.
   Dans le journal en bas, chaque commande est expliquée (# ...) avant d'être exécutée (> ...).


LES ÉTAPES
----------
Dans chaque étape, chaque application a sa propre case : celles recommandées sont cochées et vous pouvez décocher celles que vous voulez garder.

- Publicités et contenu sponsorisé : rangées de recommandations, PatchWall, Mi Channel et
  l'installation automatique d'applications promues. Les chaînes gratuites Mi TV+ et Pluto TV
  sont conservées.
- Suivi et statistiques : statistiques Xiaomi, Alphonso (reconnaît ce que vous regardez) et
  rapports à Google.
- Applications préinstallées : Play Films, Play Jeux, YouTube Music, lecteur vidéo Xiaomi,
  Appareil photo, impression, mode Ambiant, MiLink et TalkBack.
- Facultatif (décoché) : Chromecast et recherche vocale. À cocher seulement si vous ne les
  utilisez pas.
- Remplacer le launcher : ouvre Projectivity et vérifie qu'il fonctionne ; ensuite seulement
  il devient l'écran d'accueil et le launcher Google est désactivé. En cas d'échec, tout est
  annulé automatiquement.
- DNS privé AdGuard : bloque les domaines publicitaires sur toute la TV. Vérifie qu'internet
  fonctionne toujours et que les publicités sont vraiment bloquées ; sinon, tout est annulé
  automatiquement.
- Identifiant publicitaire : ouvre l'écran Annonces sur la TV et vous choisissez "Supprimer
  l'identifiant publicitaire".

L'application ne touche JAMAIS : interface système, Paramètres, entrées TV, Bluetooth et
télécommande, installateur de paquets, Play Store ni services Google Play. Si un paquet
n'existe pas sur votre TV, il est ignoré.


ANNULER
-------
- "Annuler la dernière" : annule seulement la dernière étape appliquée.
- "Tout annuler" : annule toutes les modifications faites avec l'application sur cette TV,
  dans l'ordre inverse.
Les modifications sont enregistrées par TV (par numéro de série), donc peu importe si l'IP
change. Impossible à annuler : l'identifiant publicitaire supprimé (vous pouvez en générer un
nouveau sur le même écran). En annulant le DNS, Android garde les réponses en cache : le
blocage peut durer encore quelques minutes (ou jusqu'au redémarrage de la TV) même si le
réglage est déjà supprimé.


OÙ TOUT EST ENREGISTRÉ
----------------------
Documents\MiBOX4 Optimizer\<MODÈLE>_<NUMÉRO DE SÉRIE>\
  diario.json   modifications faites (ce qu'utilise "Annuler")
  copias\       sauvegarde de chaque session : paquetes.csv, estado.txt, captura.png
Documents\MiBOX4 Optimizer\config.json   dernière IP et langue choisie


EN CAS DE PROBLÈME
------------------
- Windows bloque MiBOX4 Optimizer.exe ('Smart App Control') : le .exe n'est pas signé numériquement.
  Utilisez la version MiBOX4 Optimizer.bat (MiBOX4 Optimizer.zip), qui fait exactement la même chose.
- Pas de connexion : vérifiez l'IP, que la TV est allumée, que le débogage est activé et que
  le VPN est coupé. Si adb reste "offline", l'application redémarre elle-même son service.
- La TV n'a plus internet : cliquez sur "Annuler la dernière" si c'était le DNS, ou depuis un
  PC avec adb :
    adb shell settings delete global private_dns_mode
- Plus d'écran d'accueil : sur la TV, Paramètres > Applications > Voir toutes les applications >
  Afficher les applications système > Android TV Launcher > Activer. Ou "Tout annuler" depuis
  l'application.


FICHIERS
--------
  MiBOX4 Optimizer.bat     ouvre l'application
  MiBOX4Optimizer.ps1      la fenêtre
  MiBOX4Optimizer.Core.ps1 les étapes, les commandes adb et le journal d'annulation (lisible)
  lang\*.json              les textes de l'application dans chaque langue
  README_es.txt            le manuel en espagnol
  README_xx.txt            le manuel dans les autres langues (en, de, fr, it, pt, ro, pl, tr, ru, ar)
  MiBOX4 Optimizer.exe     version en un seul fichier (contient tout ce qui précède)


--
MiBOX4 Optimizer v1.5
Auteur : GAMUSINO
À utiliser sous votre propre responsabilité.
