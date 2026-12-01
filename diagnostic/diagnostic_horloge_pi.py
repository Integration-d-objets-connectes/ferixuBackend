# @author Félix Lachapelle
# @author Claude (coéquipier IA)

"""Compare l'horloge du Pi à l'heure réelle à partir de ferixu/statut.

Lancer depuis la racine du backend, pendant que le Pi tourne :
    python -m diagnostic.diagnostic_horloge_pi

Le Pi refuse une commande si (heure du Pi - heure d'envoi par l'API) n'est
pas entre 0 et 30 s. Un écart de plus de quelques secondes ici explique donc
« Commande expirée » dans l'interface et un historique vide.
"""

import json
import threading
from datetime import datetime, timezone

import paho.mqtt.client as mqtt

import config

TOPICS = ["ferixu/statut", "ferixu/lumiere", "ferixu/sol"]
NB_MESSAGES = 3
recus = []
fini = threading.Event()


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code.is_failure:
        print(f"Connexion refusée par le broker : {reason_code}")
        fini.set()
        return
    print(f"Connecté à {config.MQTT_HOTE}, en attente de {NB_MESSAGES} messages du Pi…")
    for topic in TOPICS:
        client.subscribe(topic, qos=1)


def on_message(client, userdata, msg):
    reception = datetime.now(timezone.utc)
    try:
        donnees = json.loads(msg.payload)
        date_pi = datetime.fromisoformat(donnees["horodatage"]).astimezone(timezone.utc)
    except (ValueError, KeyError, TypeError):
        return
    ecart = (date_pi - reception).total_seconds()
    recus.append(ecart)
    print(f"{msg.topic:16} Pi : {date_pi:%Y-%m-%d %H:%M:%S}Z  réel : {reception:%Y-%m-%d %H:%M:%S}Z"
          f"  écart : {ecart:+.0f} s ({ecart / 3600:+.2f} h)")
    if len(recus) >= NB_MESSAGES:
        fini.set()


def main() -> None:
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="ferixu-diagnostic-horloge")
    client.username_pw_set(config.MQTT_UTILISATEUR, config.MQTT_MOT_DE_PASSE)
    client.tls_set(ca_certs=str(config.MQTT_CERTIFICAT_CA))
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(config.MQTT_HOTE, config.MQTT_PORT, 60)
    client.loop_start()
    if not fini.wait(60):
        print("Aucun message du Pi en 60 s : le Pi ne publie pas (ou pas sur ce broker).")
    client.loop_stop()
    client.disconnect()

    if recus:
        ecart = sum(recus) / len(recus)
        if abs(ecart) <= 5:
            print("\n✓ L'horloge du Pi est à l'heure.")
        else:
            print(f"\n✗ L'horloge du Pi est décalée de {ecart / 3600:+.2f} h.")
            print("  Sur le Pi : timedatectl status  (« System clock synchronized: no » ?)")
            print("  Correction : sudo timedatectl set-ntp true, ou voir diagnostic/README.md.")


if __name__ == "__main__":
    main()
