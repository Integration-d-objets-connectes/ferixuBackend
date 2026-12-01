# CLAUDE.md

Consignes pour Claude dans le backend Ferixu (Raspberry Pi et service d’ingestion).

## Projet

- Le Pi (`main.py`, `controleur.py`) lit le sol, la lumière et le réservoir,
  commande la pompe et le feu, et publie sur EMQX Cloud (MQTT TLS, port 8883).
- `ingestion/service_ingestion.py` enregistre les messages MQTT dans MongoDB Atlas.
- Dépôts liés : `ferixuFastApi` (API sur Render, publie `ferixu/commandes`) et
  `ferixuFront` (NiceGUI sur Render, branche `deploiement`).
- Sur le Pi, le programme tourne dans le service systemd `capteur-iot` :
  `sudo systemctl restart capteur-iot` après une mise à jour du code.

## Conventions

- Code, commentaires, docstrings et messages de commit en français.
- Docstrings au format Google (`Args:`, `Returns:`), comme dans le reste du code.
- Les règles fonctionnelles (EF01 à EF24) sont dans
  `documentation/exigences_fonctionnelles.md` : les citer quand une règle change.
- Les dates échangées sont en UTC avec fuseau (ISO 8601); l’affichage local
  utilise `America/Toronto`.
- Ne jamais commiter `.env` ni ses valeurs; `.env.example` contient seulement
  des exemples.

## Pièges connus

- Le Pi n’a pas de pile d’horloge et le réseau du cégep bloque NTP.
  `htpdate` garde l’heure juste. Une horloge fausse vide l’historique de
  l’API et fait refuser les commandes (`COMMANDE_AGE_MAX` et
  `COMMANDE_AVANCE_MAX` dans `config.py`).
- Les heures de lumière ne se cumulent qu’au-dessus de `lux_min`
  (10 000 lux par défaut) : à l’intérieur, elles restent à 0 et le feu est rouge.

## Diagnostic

Scripts en lecture seule dans `diagnostic/` (voir `diagnostic/README.md`) :
`diagnostic_pi` (à lancer sur le Pi), `diagnostic_commandes`,
`diagnostic_horloge_pi` et `diagnostic_mongodb`.
