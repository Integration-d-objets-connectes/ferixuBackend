# @author Félix Lachapelle
# @author Claude (coéquipier IA)

"""Affiche en direct les commandes envoyées au Pi et toutes les réponses reçues.

Lancer depuis la racine du backend, puis cliquer sur un bouton du site :
    python -m diagnostic.diagnostic_commandes

Pour chaque commande, on voit l'heure d'envoi de l'API, puis chaque réponse
sur ferixu/resultat avec l'heure du répondant. Deux réponses pour un même id
signifient que deux programmes Ferixu écoutent les commandes.
"""

import json
from collections import defaultdict
from datetime import datetime, timezone

import paho.mqtt.client as mqtt

import config

envois: dict[str, datetime] = {}
reponses: defaultdict[str, int] = defaultdict(int)


def heure(texte: str | None) -> datetime | None:
    try:
        return datetime.fromisoformat(texte).astimezone(timezone.utc)
    except (TypeError, ValueError):
        return None


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code.is_failure:
        print(f"Connexion refusée : {reason_code}")
        return
    client.subscribe(config.TOPIC_COMMANDES, qos=1)
    client.subscribe(config.TOPIC_RESULTAT, qos=1)
    client.subscribe(config.TOPIC_STATUT, qos=0)
    print("Connecté. Clique sur « Tester le feu » dans le site (Ctrl+C pour arrêter).\n")


def on_message(client, userdata, msg):
    recu = datetime.now(timezone.utc)
    try:
        donnees = json.loads(msg.payload)
    except ValueError:
        return
    date = heure(donnees.get("horodatage"))
    ecart = f"{(date - recu).total_seconds():+.1f} s" if date else "sans horodatage"
    identifiant = donnees.get("id")

    if msg.topic == config.TOPIC_STATUT:
        return print(f"[{recu:%H:%M:%S}] statut du Pi, horloge du Pi {ecart} par rapport à ce Mac")
    if msg.topic == config.TOPIC_COMMANDES:
        envois[identifiant] = date
        retenu = " (MESSAGE RETENU)" if msg.retain else ""
        return print(f"[{recu:%H:%M:%S}] COMMANDE {donnees.get('action')} id={identifiant} "
                     f"envoyée par l'API {ecart}{retenu}")

    reponses[identifiant] += 1
    print(f"[{recu:%H:%M:%S}]   réponse n° {reponses[identifiant]} id={identifiant} "
          f"succes={donnees.get('succes')} « {donnees.get('message')} » horloge du répondant {ecart}")
    if identifiant in envois and envois[identifiant] and date:
        age = (date - envois[identifiant]).total_seconds()
        print(f"             âge calculé par le répondant ≈ {age:+.1f} s (accepté seulement de 0 à 30 s)")
    if reponses[identifiant] > 1:
        print("  ⚠ Plusieurs réponses pour la même commande : un 2e programme Ferixu écoute les commandes.")


def main() -> None:
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="ferixu-diagnostic-commandes")
    client.username_pw_set(config.MQTT_UTILISATEUR, config.MQTT_MOT_DE_PASSE)
    client.tls_set(ca_certs=str(config.MQTT_CERTIFICAT_CA))
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(config.MQTT_HOTE, config.MQTT_PORT, 60)
    try:
        client.loop_forever()
    except KeyboardInterrupt:
        client.disconnect()


if __name__ == "__main__":
    main()
