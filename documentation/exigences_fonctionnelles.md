# Exigences fonctionnelles — Pousse

## Liens importants

- [Dossier Google Drive du projet](https://drive.google.com/drive/u/1/folders/1ra_aOinUYsP94G0czu8sHVF1TeXjjfa6)
- [Page Notion « Projet — Link important »](https://app.notion.com/p/Projet-Link-important-3ea81a9a2ae3806781cceb5b11109b18)

## Exigences fonctionnelles

| Nº | Exigence fonctionnelle | Capteur / actionneur concerné |
| --- | --- | --- |
| EF01 | Le système doit mesurer l’humidité du sol en pourcentage (%) toutes les 10 minutes. | STEMMA Soil Sensor (#4026) |
| EF02 | Le système doit mesurer la température du sol en degrés Celsius (°C) toutes les 10 minutes, au même moment que la mesure de l’humidité. | STEMMA Soil Sensor (#4026) |
| EF03 | Le système doit mesurer la luminosité ambiante en lux toutes les 1 minute. | BH1750 (#4681) |
| EF04 | Le système doit considérer qu’une période est suffisamment lumineuse lorsque le capteur mesure au moins 10 000 lux. Le système doit cumuler la durée pendant laquelle cette condition est respectée durant la journée. | BH1750 (#4681) |
| EF05 | Le système doit vérifier l’état du réservoir toutes les 10 minutes lors de la lecture du sol, immédiatement avant chaque activation de la pompe et après chaque activation de la pompe. L’état doit être enregistré comme « suffisant » ou « insuffisant ». | Interrupteur à flotteur SENS-112-200 |
| EF06 | Lorsque l’humidité du sol descend sous 30 %, le système doit effectuer un arrosage automatique de 3 secondes, à condition que le réservoir contienne suffisamment d’eau, que le mode automatique soit activé, que le délai minimal entre deux arrosages soit respecté et que la limite quotidienne d’arrosages ne soit pas atteinte. | STEMMA Soil Sensor + relais STEMMA (#4409) + pompe 3 V (#4547) |
| EF07 | Le système doit vérifier le niveau d’eau avant toute activation de la pompe. Si l’interrupteur à flotteur indique un niveau d’eau insuffisant, la pompe ne doit pas être activée. | Interrupteur à flotteur + relais + pompe |
| EF08 | Après un arrosage automatique, le système doit attendre au moins 30 minutes avant de permettre un nouvel arrosage automatique, même si l’humidité est encore sous 30 %. | Raspberry Pi 4 + relais + pompe |
| EF09 | Le système doit limiter le nombre d’arrosages automatiques à 6 arrosages de 3 secondes par période de 24 heures afin de réduire le risque de surarrosage en cas d’anomalie. | Raspberry Pi 4 + relais + pompe |
| EF10 | Le feu doit afficher vert lorsque l’humidité du sol est de 40 % ou plus, que la plante a reçu au moins 6 heures de lumière suffisante et que le réservoir contient suffisamment d’eau. | STEMMA Soil Sensor + BH1750 + flotteur + feu ARD-625 |
| EF11 | Le feu doit afficher jaune, lorsqu’aucune condition rouge n’est présente, lorsque l’humidité du sol est comprise entre 30 % et 39 %, ou lorsque la plante a reçu entre 3,6 heures et moins de 6 heures de lumière suffisante. | STEMMA Soil Sensor + BH1750 + feu ARD-625 |
| EF12 | Le feu doit afficher rouge lorsque l’humidité du sol descend sous 30 %, lorsque la plante a reçu moins de 3,6 heures de lumière suffisante, ou lorsque le réservoir contient une quantité d’eau insuffisante. | STEMMA Soil Sensor + BH1750 + flotteur + feu ARD-625 |
| EF13 | Lorsque les conditions d’alerte disparaissent, le feu doit automatiquement revenir à la couleur correspondant au nouvel état de la plante lors de la prochaine lecture des capteurs. | Feu tricolore ARD-625 |
| EF14 | L’application doit permettre à l’utilisateur de forcer manuellement un arrosage de 3 secondes à l’aide d’un bouton « Arroser maintenant ». L’arrosage manuel doit être refusé si le réservoir contient une quantité d’eau insuffisante. | Relais STEMMA + pompe + interrupteur à flotteur |
| EF15 | L’application doit permettre à l’utilisateur d’activer ou de désactiver le mode d’arrosage automatique. Lorsque le mode automatique est désactivé, aucune activation automatique de la pompe ne doit être effectuée. | Raspberry Pi 4 + relais + pompe |
| EF16 | *Retirée.* Le test de la pompe et du relais faisait double emploi avec « Arroser maintenant » (EF14), qui active le même relais pendant 3 secondes avec la même vérification du réservoir. | — |
| EF17 | L’application doit permettre à l’utilisateur de tester manuellement le feu tricolore en activant successivement les couleurs verte, jaune et rouge. | Feu tricolore ARD-625 |
| EF18 | L’application doit afficher la dernière valeur mesurée de l’humidité du sol (%), de la température du sol (°C), de la luminosité (lux) et de l’état du niveau d’eau du réservoir. L’heure de la dernière mise à jour doit également être affichée. | STEMMA Soil Sensor + BH1750 + interrupteur à flotteur |
| EF19 | L’application doit afficher sur un même graphique l’humidité du sol (%) et la température du sol (°C) en fonction du temps, en utilisant deux axes verticaux distincts. | STEMMA Soil Sensor |
| EF20 | L’application doit afficher un graphique de la luminosité ambiante (lux) en fonction du temps. | BH1750 |
| EF21 | L’application doit permettre à l’utilisateur de consulter le nombre d’heures de lumière suffisante reçues pour chacun des 7 derniers jours. | BH1750 |
| EF22 | L’application doit afficher le nombre total d’heures de lumière suffisante reçues durant la journée, avec un objectif quotidien compris entre 6 et 8 heures. | BH1750 |
| EF23 | L’application doit afficher la date et l’heure du dernier arrosage, le nombre d’arrosages effectués durant les dernières 24 heures ainsi que l’heure du prochain arrosage automatique possible lorsqu’un délai d’attente de 30 minutes est actif. | Raspberry Pi 4 + relais + pompe |
| EF24 | L’application doit permettre à l’utilisateur de modifier le seuil minimal d’humidité, le seuil de luminosité et la durée d’arrosage, puis d’enregistrer ces paramètres afin qu’ils soient utilisés par le système. | Raspberry Pi 4 + interface utilisateur |

## États du feu tricolore

| Couleur | État | Condition |
| --- | --- | --- |
| 🟢 Vert | Normal | Humidité ≥ 40 %, au moins 6 h de lumière suffisante et réservoir contenant suffisamment d’eau |
| 🟡 Jaune | À surveiller | Humidité entre 30 % et 39 %, ou entre 3,6 h et moins de 6 h de lumière suffisante, à condition qu’aucune condition rouge ne soit présente |
| 🔴 Rouge | Urgent | Humidité < 30 %, moins de 3,6 h de lumière suffisante ou réservoir contenant une quantité d’eau insuffisante |

Le seuil de 3,6 heures correspond à 60 % de l’objectif minimal de 6 heures de lumière par jour.

## Données affichées dans l’application

L’utilisateur pourra consulter :

- l’humidité actuelle du sol en % ;
- la température actuelle du sol en °C ;
- la luminosité actuelle en lux ;
- le nombre d’heures de lumière suffisante reçues durant la journée ;
- l’historique des heures de lumière suffisante des 7 derniers jours ;
- l’état du réservoir : suffisant / insuffisant ;
- l’état actuel du système : normal / à surveiller / urgent ;
- la date et l’heure du dernier arrosage ;
- le nombre d’arrosages effectués durant les dernières 24 heures ;
- l’heure du prochain arrosage automatique possible ;
- un graphique combinant l’humidité du sol et la température du sol ;
- un graphique de la luminosité.

## Contrôles manuels

L’utilisateur pourra :

- appuyer sur « Arroser maintenant » pour déclencher la pompe pendant 3 secondes ;
- activer ou désactiver l’arrosage automatique ;
- tester les trois couleurs du feu tricolore ;
- modifier les seuils et les paramètres du système.

Même en mode manuel, la pompe ne pourra jamais fonctionner lorsque l’interrupteur à flotteur indique que le niveau d’eau est insuffisant.


## Couverture actuelle

Le tableau décrit ce qui est en place dans le code du Pi, de l’ingestion, de l’API et du client NiceGUI au 8 décembre 2026. Les collections et les routes utilisées par les pages sont précisées dans le [schéma des données](README.md#schéma-des-données).

| Exigences | Implémentation actuelle | Écart ou point à vérifier |
| --- | --- | --- |
| EF01–EF02 | Sol acquis ensemble toutes les 600 s et envoyé sur `ferixu/sol` | `humidite_pct` vaut `null` tant que la calibration n’est pas configurée |
| EF03–EF04 | Lux toutes les 60 s dans `capteurs/acquisition.py`, cumul au seuil et répartition par jour dans `controleur.py` | Cumul estimé entre mesures valides, aucune durée ajoutée pendant une interruption > 90 s |
| EF05 | Eau lue avec le sol, avant/après l’arrosage et pendant la pompe (flotteur sur GPIO 26) | — |
| EF06–EF09 | Conditions automatiques, coupure ≤ 3 s, attente de 30 min après la fin, maximum de 6 sur 24 h glissantes | Mode automatique désactivé par défaut |
| EF10–EF13 | Priorité rouge, jaune, vert et retour à la couleur calculée | Données manquantes : état `inconnu` et feu éteint si aucun rouge connu |
| EF14–EF15 | Bouton « Arroser maintenant » et interrupteur du mode automatique dans NiceGUI; l’API publie la commande, le Pi vérifie le niveau d’eau | — |
| EF16 | Retirée (voir le tableau des exigences) | — |
| EF17 | Bouton « Tester le feu » : vert, jaune et rouge, puis retour à l’indication normale | — |
| EF18 | Accueil : humidité (%), température, lux, réservoir et heure de mise à jour, actualisés en direct par `ferixu/statut` | — |
| EF19–EF20 | Page Historique : graphique sol (deux axes) et graphique de luminosité, alimentés par l’API | — |
| EF21–EF22 | Le Pi publie le cumul du jour et des 7 derniers jours; l’accueil affiche le cumul du jour | L’historique des 7 jours et l’objectif de 6 à 8 h ne sont pas encore affichés |
| EF23 | Accueil : dernier arrosage, arrosages sur 24 h et prochain arrosage automatique, avec la raison s’il n’y en a pas | — |
| EF24 | Page Paramètres : formulaire validé, envoi à l’API, confirmation du Pi et configuration appliquée | — |

### Points restants pour la remise finale

- Envoyer un courriel par étudiant sur un événement de l’objet, avec un délai minimal entre deux envois.
- Historiser les alertes (changements de couleur du feu) et afficher l’historique des activités dans le client.
- Afficher les heures de lumière des 7 derniers jours et l’objectif quotidien (EF21–EF22).
- Ajouter des tests pour la logique du Pi.
- Laisser la collecte tourner au moins 48 h avant la présentation.

[Énoncé de la remise finale](Remise%20finale%20du%20projet.docx.pdf)

### Précisions des règles

- Le pourcentage d’humidité est un indice linéaire relatif à deux références mesurées (sec/humide), limité à 0–100 %. Il n’est pas calculé sans calibration.
- L’intervalle jaune d’humidité est **du seuil minimal inclus à 40 % exclus** (par défaut 30 ≤ humidité < 40), y compris les valeurs décimales. Le seuil minimal modifié par EF24 est utilisé pour le rouge et l’arrosage.
- La priorité est rouge, puis inconnu si les données requises sont indisponibles, puis vert ou jaune. Le mode de test du feu remplace temporairement l’indication pendant trois secondes.
- Un sol de plus de 660 s ou une lecture en erreur ne permet pas d’arrosage automatique. Avant toute activation, le flotteur est relu; une erreur interdit l’activation. L’humidité non calibrée n’empêche pas un arrosage manuel si l’eau est suffisante.
- Les paramètres modifiables sont `humidite_min` (0–100 %), `lux_min` (1–200 000 lux), `duree_arrosage` (0,1–3 s) et `automatique` (booléen). La limite de 3 s reste applicable aux commandes et tests.
- Les limites de 30 min et 6/24 h concernent l’arrosage automatique. Le compteur global affiché sur 24 h comprend aussi les activations manuelles et tests; les tentatives enregistrées avant activation sont comptées par prudence en cas de coupure.
- La journée lumineuse suit `America/Toronto`. Le dernier échantillon valide représente l’intervalle jusqu’au suivant si cet intervalle ne dépasse pas 90 s. Le seuil modifié ne recalcule pas le passé.
- `donnees/etat.json` conserve paramètres, cumuls et activations au redémarrage. Si son chargement ou son enregistrement échoue, le programme ne continue pas à commander la pompe.

### Exigences techniques nécessaires à ces règles

| Référence | Exigence |
| --- | --- |
| ET01 | Une erreur de capteur ne doit jamais devenir une mesure valide ou une autorisation d’arrosage. |
| ET02 | Le relais doit être inactif au démarrage, coupé à l’arrêt, et l’activation limitée dans le temps. |
| ET03 | Les données partagées entre acquisition et publication doivent être protégées par un verrou; les commandes matérielles sont exécutées par le thread principal. |
| ET04 | Les paramètres et compteurs nécessaires aux limites doivent être conservés au redémarrage. |
| ET05 | Toute commande doit recevoir un résultat corrélé à son identifiant. Les commandes expirées, retained ou déjà traitées récemment doivent être refusées/ignorées. |

Ces précisions sont des choix d’implémentation du projet, pas de nouvelles consignes attribuées au cours. Le pattern de threads vient de la [démo du cours](https://github.com/5P0-Integration-d-objets-connectes/demo-broker-thread).
