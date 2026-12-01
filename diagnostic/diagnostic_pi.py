# @author Félix Lachapelle
# @author Claude (coéquipier IA)

"""Diagnostic à lancer sur le Raspberry Pi, pendant que main.py tourne.

Depuis la racine du backend sur le Pi :
    .venv/bin/python -m diagnostic.diagnostic_pi

1. Compare l'horloge du Pi à l'heure d'un serveur HTTPS.
2. Compte les programmes Ferixu qui tournent sur le Pi.
3. Publie une commande « tester_feu » horodatée par le Pi lui-même :
   si le Pi l'accepte, le Pi fonctionne et le problème vient de l'API.
4. Écoute 60 s les commandes venant du site (cliquer « Tester le feu ») et
   affiche l'âge que le Pi calcule, ainsi que chaque réponse reçue.

Effet visible : le feu tricolore fait son test une fois à l'étape 3.
"""

import json
import subprocess
import threading
import time
from collections import defaultdict
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.request import Request, urlopen
from uuid import uuid4

import paho.mqtt.client as mqtt

import config

DUREE_ECOUTE = 60
verrou = threading.Lock()
reponses: defaultdict[str, list[dict]] = defaultdict(list)
commandes_api: dict[str, dict] = {}
id_test = f"diagnostic-{uuid4().hex[:8]}"
connecte = threading.Event()


def titre(texte: str) -> None:
    print(f"\n===== {texte}")


def utc() -> datetime:
    return datetime.now(timezone.utc)


def verifier_horloge() -> float | None:
    titre("1. Horloge du Pi")
    try:
        sortie = subprocess.run(["timedatectl", "status"], capture_output=True, text=True).stdout
        for ligne in sortie.splitlines():
            if "synchronized" in ligne or "Universal" in ligne:
                print(" ", ligne.strip())
    except FileNotFoundError:
        pass
    try:
        reponse = urlopen(Request("https://www.google.com", method="HEAD"), timeout=10)
        reference = parsedate_to_datetime(reponse.headers["Date"])
        ecart = (utc() - reference).total_seconds()
        print(f"  Pi : {utc():%H:%M:%S}Z   serveur HTTPS : {reference:%H:%M:%S}Z   écart : {ecart:+.0f} s")
        print("  ✓ Horloge correcte" if abs(ecart) <= 3 else "  ✗ Horloge décalée : corriger avant le reste")
        return ecart
    except OSError as erreur:
        print(f"  (impossible de joindre un serveur HTTPS : {erreur})")
        return None


def verifier_processus() -> None:
    titre("2. Programmes Ferixu sur ce Pi")
    sortie = subprocess.run(["pgrep", "-af", "python"], capture_output=True, text=True).stdout
    lignes = [l for l in sortie.splitlines() if "diagnostic" not in l]
    for ligne in lignes:
        print(" ", ligne)
    nb_main = sum(1 for l in lignes if "-m main" in l or "main.py" in l)
    if nb_main == 1:
        print("  ✓ Un seul main.py")
    else:
        print(f"  ✗ {nb_main} main.py : il en faut exactement un "
              "(deux instances partagent le client MQTT « ferixu-abonne » et se déconnectent).")


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code.is_failure:
        print(f"  ✗ Connexion MQTT refusée : {reason_code}")
        return
    client.subscribe(config.TOPIC_COMMANDES, qos=1)
    client.subscribe(config.TOPIC_RESULTAT, qos=1)
    connecte.set()


def on_message(client, userdata, msg):
    recu = utc()
    try:
        donnees = json.loads(msg.payload)
    except ValueError:
        return
    identifiant = donnees.get("id")
    try:
        date = datetime.fromisoformat(donnees["horodatage"])
    except (KeyError, TypeError, ValueError) as erreur:
        date = None
        print(f"  ⚠ horodatage illisible dans {msg.topic} : {donnees.get('horodatage')!r} ({erreur})")

    with verrou:
        if msg.topic == config.TOPIC_COMMANDES:
            if identifiant == id_test:
                return
            commandes_api[identifiant] = donnees
            if date is not None and date.tzinfo is None:
                print(f"  ✗ COMMANDE de l'API sans fuseau horaire : {donnees['horodatage']!r}")
                return
            age = (recu - date).total_seconds() if date else None
            print(f"[{recu:%H:%M:%S}] COMMANDE {donnees.get('action')} reçue de l'API "
                  f"id={str(identifiant)[:8]}…  horodatage={donnees.get('horodatage')}  "
                  f"âge selon le Pi : {age:+.1f} s" + ("  ✗ hors de 0–30 s" if age is not None and not 0 <= age <= 30 else "  ✓"))
            if msg.retain:
                print("  ✗ Commande RETENUE par le broker (retain=True)")
        else:
            reponses[identifiant].append(donnees)
            n = len(reponses[identifiant])
            source = "test du Pi" if identifiant == id_test else "commande du site"
            print(f"[{recu:%H:%M:%S}]   réponse n° {n} ({source}) succes={donnees.get('succes')} "
                  f"« {donnees.get('message')} »  heure du répondant={donnees.get('horodatage')}")
            if n > 1:
                print("  ✗ Plusieurs réponses pour la même commande : un autre programme Ferixu "
                      "écoute aussi ferixu/commandes (autre ordi, autre Pi, coéquipier).")


def main() -> None:
    verifier_horloge()
    verifier_processus()

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"ferixu-diagnostic-{uuid4().hex[:6]}")
    client.username_pw_set(config.MQTT_UTILISATEUR, config.MQTT_MOT_DE_PASSE)
    client.tls_set(ca_certs=str(config.MQTT_CERTIFICAT_CA))
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(config.MQTT_HOTE, config.MQTT_PORT, 60)
    client.loop_start()
    if not connecte.wait(15):
        print("  ✗ Pas de connexion au broker en 15 s.")
        return

    titre("3. Commande envoyée directement par le Pi (sans l'API)")
    commande = {"id": id_test, "action": "tester_feu", "horodatage": utc().isoformat()}
    client.publish(config.TOPIC_COMMANDES, json.dumps(commande), qos=1)
    print(f"  Publiée : {commande}")
    for _ in range(150):
        with verrou:
            if reponses.get(id_test):
                break
        time.sleep(0.1)
    with verrou:
        test = reponses.get(id_test, [])
    if not test:
        print("  ✗ Aucune réponse en 15 s : main.py ne reçoit pas les commandes, ou le compte MQTT du Pi n’a pas le droit de publier sur ferixu/commandes (règles d’accès EMQX).")
    elif test[0].get("succes"):
        print("  ✓ Le Pi accepte une commande bien horodatée : le Pi et MQTT fonctionnent.")
    else:
        print(f"  ✗ Le Pi refuse même sa propre commande : « {test[0].get('message')} »")

    titre(f"4. Écoute des commandes du site pendant {DUREE_ECOUTE} s")
    print("  → Clique maintenant sur « Tester le feu » dans le site.")
    time.sleep(DUREE_ECOUTE)
    client.loop_stop()
    client.disconnect()

    titre("Verdict")
    with verrou:
        if not commandes_api:
            print("  ✗ Aucune commande reçue du site : l'API sur Render ne publie pas sur ferixu/commandes "
                  "(autre broker, autre topic ou ancienne version déployée).")
        for identifiant, donnees in commandes_api.items():
            liste = reponses.get(identifiant, [])
            print(f"  Commande {donnees.get('action')} ({str(identifiant)[:8]}…) : {len(liste)} réponse(s) "
                  + ", ".join(f"« {r.get('message')} »" for r in liste))
        if test and test[0].get("succes") and commandes_api and all(
            not any(r.get("succes") for r in reponses.get(i, [])) for i in commandes_api
        ):
            print("  → Le Pi accepte sa propre commande mais refuse celles du site.")
            print("    Âge négatif : l'horloge du Pi retarde sur celle de l'API (voir l'étape 1).")
            print("    Âge très grand ou absurde : l'API sur Render envoie une mauvaise heure.")

if __name__ == "__main__":
    main()
