# Documentation du projet — Pousse / Ferixu

**Projet :** Système d’irrigation automatique pour plante en pot  
**Équipe :** Ferixu

- [Remise — Partie 1 (10 %), le 20 octobre 2026](remise_partie_1.md)
- [Inventaire du matériel : quantités, liens produits et statuts](inventaire_materiel.md)
- [Exigences fonctionnelles EF01 à EF24, états du feu et contrôles](exigences_fonctionnelles.md)
- [Service d’ingestion sur le Raspberry Pi](#service-dingestion-sur-le-raspberry-pi)
- [Déploiement de FastAPI sur Render](../../ferixuFastApi/README.md#déploiement-de-fastapi-sur-render)

Ces documents décrivent le système prévu. L’état actuel de l’implémentation est présenté dans le [README du dépôt](../README.md).

## Responsabilités selon le schéma de remise

| Composant | Exemple de la prof | Structure Ferixu | Responsabilité prévue |
| --- | --- | --- | --- |
| Raspberry Pi | `demo-broker-thread` | `ferixuBackend/main.py`, `capteurs/`, `controleur.py`, `actionneurs/`, `publication_donnees/`, `reception_donnees/` | Acquiert les mesures, décide des actions, commande la pompe et le feu, publie les mesures et reçoit la configuration via EMQX. |
| EMQX | `demo-broker-thread` | Configuration MQTT des applications | Relaie les messages entre le Pi, l’ingestion et NiceGUI. |
| Service d’ingestion | `demo-broker-thread/ingestion` | `ferixuBackend/ingestion/service_ingestion.py` | Tourne sur le Raspberry Pi avec systemd, reçoit les mesures et événements via EMQX et les enregistre dans MongoDB Atlas. |
| FastAPI | `api-iot` | [`ferixuFastApi`](../../ferixuFastApi/README.md), avec `main_api.py`, `models/`, `base_donnees/` et `publication_donnees/` | Lit dans Atlas les historiques écrits par l’ingestion et les fournit à NiceGUI. Publie sur EMQX les commandes et la configuration reçues de NiceGUI. Protégée par la clé `X-API-Key`. |
| NiceGUI | `client-iot` | [`ferixuFront`](../../ferixuFront/README.md), avec `main.py`, `layout.py`, `pages/`, `composants/` et `models/` | Page de connexion, historiques lus auprès de FastAPI, mises à jour en direct par EMQX (`ferixu/statut`, `ferixu/resultat`, `ferixu/configuration`). Envoie les commandes et la configuration à FastAPI. |

Comme dans `api-iot`, les commandes passent de NiceGUI à FastAPI, qui les publie sur EMQX. NiceGUI s’abonne directement à EMQX pour le temps réel et attend la réponse du Pi sur `ferixu/resultat`.

[Schéma de la remise finale, page 2](Remise%20finale%20du%20projet.docx.pdf)

## Service d’ingestion sur le Raspberry Pi

### 1. Préparer et tester l’ingestion

Sur le Pi, suis l’[installation du backend](../README.md#installation-sur-raspberry-pi-os)
pour créer le `.venv` et installer les dépendances. Dans `ferixuBackend/.env`,
renseigne les paramètres EMQX et MongoDB Atlas indiqués dans la
[configuration du fichier .env](../README.md#configuration-du-fichier-env).
Vérifie que `emqxsl-ca.crt` se trouve dans `ferixuBackend` et qu’Atlas autorise
l’adresse IP publique utilisée par le Pi.

Si une autre instance de l’ingestion tourne déjà, arrête-la avant l’essai.
Les deux instances utiliseraient le même identifiant MQTT.

Depuis le dossier `ferixuBackend`, exécute les commandes suivantes sur le Pi.
`whoami` et `pwd` donnent le compte et le chemin à utiliser à l’étape suivante.

```bash
whoami
pwd
.venv/bin/python -u -m ingestion.service_ingestion
```

Vérifie que le message « Connecté au broker MQTT » apparaît, puis arrête
l’essai avec Ctrl+C.

### 2. Installer le service systemd

Ouvre le fichier du service.

```bash
sudo nano /etc/systemd/system/ingestion-iot.service
```

Colle ce contenu. Remplace `TON_UTILISATEUR` par le résultat de `whoami`
et `/CHEMIN/ABSOLU/ferixuBackend` par le résultat de `pwd` aux deux endroits.
Le compte choisi doit pouvoir écrire dans `ferixuBackend/donnees`.

```ini
[Unit]
Description=Service d'ingestion Ferixu (MQTT vers MongoDB)
Wants=network-online.target
After=network-online.target

[Service]
User=TON_UTILISATEUR
WorkingDirectory=/CHEMIN/ABSOLU/ferixuBackend
ExecStart=/CHEMIN/ABSOLU/ferixuBackend/.venv/bin/python -m ingestion.service_ingestion
Environment=PYTHONUNBUFFERED=1
KillSignal=SIGINT
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enregistre avec Ctrl+O, confirme avec Entrée, puis quitte avec Ctrl+X.

### 3. Activer et vérifier le service

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now ingestion-iot
systemctl status ingestion-iot
journalctl -u ingestion-iot -f
```

Dans l’état du service, vérifie `enabled` et `active (running)`. Si la
connexion échoue, le journal affiche l’erreur. Quand le programme de collecte
tourne, vérifie que les messages `Lumière` ou `Sol` apparaissent et que de
nouvelles mesures arrivent dans les collections `Lumiere` ou
`Temperature_humidite` d’Atlas. Ctrl+C ferme le suivi du journal.

Après un redémarrage du Pi, vérifie de nouveau `systemctl status ingestion-iot`
pour confirmer le démarrage automatique. Après une modification du code ou du
`.env`, lance `sudo systemctl restart ingestion-iot`. Si tu modifies
`ingestion-iot.service`, lance d’abord `sudo systemctl daemon-reload`.

[Guide de déploiement du cours](https://cours-5.gitbook.io/420-5p0-integration-dobjets-connectes/service-dingestion-et-collecte-de-donnees)

## Composants et utilité

| Nº | Composant | Type | Utilité |
| --- | --- | --- | --- |
| 1 | STEMMA Soil Sensor (#4026) | Capteur | Mesure l’humidité et la température du sol |
| 2 | BH1750 (#4681) | Capteur | Mesure la luminosité ambiante en lux |
| 3 | Raspberry Pi 4 | Contrôleur | Lit les capteurs, applique les règles et contrôle les actionneurs |
| 4 | Feu tricolore ARD-625 | Actionneur / indicateur | Affiche l’état du système : vert, jaune ou rouge |
| 5 | Pompe submersible 3 V (#4547) | Actionneur | Arrose automatiquement la plante |
| 6 | Interrupteur à flotteur SENS-112-200 | Capteur | Détecte si le réservoir contient suffisamment d’eau |
| 7 | Relais STEMMA (#4409) | Actionneur / interface | Permet au Raspberry Pi d’allumer et d’éteindre la pompe |
| Optionnel | Buzzer passif | Actionneur | Produit une alerte sonore lorsque le réservoir est vide ou lorsqu’une intervention est nécessaire |

La différence de référence du flotteur est signalée dans l’[inventaire](inventaire_materiel.md).

## Plante et paramètres choisis

| Élément | Choix |
| --- | --- |
| Plante | Basilic |
| Besoin principal | Eau et lumière |
| Humidité minimale choisie | 30 % |
| Mesure de l’humidité | Toutes les 10 minutes |
| Arrosage automatique | Pompe activée pendant 3 secondes sous 30 %, sous réserve des conditions de sécurité EF06 à EF09 |
| Luminosité | Mesurée avec le BH1750 en lux |

Les tableaux peuvent être copiés depuis l’aperçu Markdown ou GitHub dans Google Docs.

## Schéma des données

MongoDB stocke les horodatages en dates BSON UTC. Les exemples JSON les représentent
en ISO 8601 avec le suffixe `Z`. Dans les historiques, `plante_id` correspond à
`Plante.id`. MongoDB ajoute automatiquement un champ `_id` à ses documents.

### Lumiere

Série temporelle des mesures en lux qui alimentent le graphique de luminosité.

```json
{
  "lux": 0,
  "horodatage": "2026-01-01T03:20:32Z",
  "plante_id": 1
}
```

### Temperature_humidite

Série temporelle des mesures du sol qui alimentent le graphique de température
et d’humidité. `temperature_c` est en degrés Celsius, `humidite_brut` est la
valeur brute du capteur et `humidite_pct` le pourcentage calibré par le Pi
(`null` sans calibration).

```json
{
  "temperature_c": 0,
  "humidite_brut": 0,
  "humidite_pct": 0,
  "horodatage": "2026-01-01T03:20:32Z",
  "plante_id": 1
}
```

### Arrosage

Collection classique qui conserve les démarrages de la pompe. `auto` vaut
`true` pour un arrosage automatique et `false` pour une commande manuelle;
`mode` précise `automatique` ou `manuel` (`test` peut rester dans les anciens
documents). L’API compte les arrosages de la plante sur les 24 dernières heures.

```json
{
  "auto": true,
  "mode": "automatique",
  "horodatage": "2026-01-01T03:20:32Z",
  "plante_id": 1
}
```

### Evenement

Collection classique de l’historique des activités. `type` vaut `configuration`
(paramètres appliqués par le Pi, reçus sur `ferixu/configuration`) ou `commande`
(résultat d’une commande manuelle, reçu sur `ferixu/resultat`).

```json
{
  "type": "configuration",
  "details": {"humidite_min": 30, "lux_min": 10000, "duree_arrosage": 3, "automatique": true},
  "horodatage": "2026-01-01T03:20:32Z",
  "plante_id": 1
}
```

### Utilisateur

Collection prévue dans la modélisation pour relier une plante à son propriétaire
(`Plante.utilisateur_id`). La connexion de NiceGUI vérifie les comptes du fichier
`utilisateurs.json` du client (empreintes argon2id), pas cette collection.

```json
{
  "id": 1,
  "nom": "Marc",
  "passwd": "<empreinte_du_mot_de_passe>"
}
```

### Plante

Collection classique qui conserve les dernières mesures, l’état du réservoir,
le dernier arrosage, les seuils et le propriétaire. `utilisateur_id` correspond à
`Utilisateur.id` et vaut `null` jusqu’à l’association. L’intervalle minimal de
l’arrosage automatique est exprimé en minutes, le seuil d’humidité en pourcentage
et le seuil de luminosité en lux.

L’exemple montre la réponse de l’API. L’API y ajoute `arrosages_en_24h` en
interrogeant `Arrosage` au moment de la lecture.

```json
{
  "id": 1,
  "nom": "Daniel",
  "temperature_c": 0,
  "humidite_brut": 0,
  "eau_vide": true,
  "lux": 0,
  "dernier_arrosage": "2026-01-01T03:20:32Z",
  "arrosages_en_24h": 3,
  "horodatage": "2026-01-01T03:20:32Z",
  "intervalle_arrosage": 30,
  "seuil_humidite": 30,
  "seuil_luminosite": 10000,
  "utilisateur_id": 1
}
```

### Sources des pages

| Page | Données | Route API |
| --- | --- | --- |
| Connexion | `utilisateurs.json` du client | — |
| Vue d’ensemble | `Plante`, puis `ferixu/statut` en direct | `GET /api/plantes/{id}`, `POST /api/commandes` |
| Historique | `Temperature_humidite` et `Lumiere` | `GET /api/plantes/{id}/temperature-humidite` et `GET /api/plantes/{id}/lumiere` |
| Paramètres | `Plante`, puis `ferixu/configuration` en direct | `GET /api/plantes/{id}`, `PUT /api/configuration` |

La [procédure de démarrage de l’ingestion](../mongodb/README.md) décrit la
configuration de MongoDB. Le [bilan des exigences](exigences_fonctionnelles.md#couverture-actuelle)
indique ce qui est en place et ce qui reste à vérifier ou à réaliser.
