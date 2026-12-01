# Diagnostic

Scripts en lecture seule pour vérifier la chaîne Pi → MQTT → ingestion → MongoDB → API.
Les lancer depuis la racine du backend, avec le `.env` du backend.

| Commande | Vérifie |
| --- | --- |
| `python -m diagnostic.diagnostic_horloge_pi` | L'écart entre l'horloge du Pi et l'heure réelle, à partir des messages MQTT |
| `.venv/bin/python -m diagnostic.diagnostic_pi` (sur le Pi) | Horloge, programmes en double, commande de test directe et commandes du site |
| `python -m diagnostic.diagnostic_commandes` | Les commandes envoyées au Pi et chaque réponse, avec l'âge calculé |
| `python -m diagnostic.diagnostic_mongodb` | Les collections, la date des dernières mesures et les données lues par l'API |

## Horloge du Pi en retard

Le Raspberry Pi n'a pas de pile d'horloge. Sans synchronisation NTP, il
redémarre avec l'heure de son dernier arrêt. Conséquences dans Ferixu :

- « Dernière mise à jour » affiche une vieille date;
- l'historique (dernières 24 h selon l'heure réelle) est vide;
- le Pi répond « Commande expirée » aux commandes et aux paramètres, car
  il compare l'heure d'envoi de l'API à sa propre horloge (`controleur.py`, 0 à 30 s).

Sur le Pi :

```bash
timedatectl status                 # « System clock synchronized: no » ?
sudo timedatectl set-ntp true
sudo systemctl restart systemd-timesyncd
```

Si le réseau bloque NTP (port UDP 123, fréquent sur un réseau scolaire),
régler l'heure à partir d'un serveur HTTPS :

```bash
sudo date -u -s "$(curl -sI https://www.google.com | grep -i '^date:' | cut -d' ' -f2-)"
```

Redémarrer ensuite `python main.py` sur le Pi.
