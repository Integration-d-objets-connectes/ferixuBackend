# @author Félix Lachapelle
# @author Claude (coéquipier IA)

"""Diagnostic en lecture seule de la base MongoDB Atlas de Ferixu.

Lancer depuis la racine du backend :
    python -m diagnostic.diagnostic_mongodb

Le script n'écrit rien dans la base. Il affiche, pour chaque collection,
le nombre de documents, la date du plus récent et un exemple, puis vérifie
ce dont l'API a besoin pour l'accueil, l'historique et les paramètres.
"""

from datetime import datetime, timedelta, timezone
from os import getenv
from pathlib import Path
from pprint import pformat
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
from pymongo import MongoClient

RACINE = Path(__file__).resolve().parent.parent
load_dotenv(RACINE / ".env")

URI = getenv("MONGODB_URI", "").strip('"')
BASE = getenv("MONGODB_BASE", "")
PLANTE_ID = int(getenv("PLANTE_ID", "1"))
FUSEAU = ZoneInfo("America/Toronto")
COLLECTIONS = ["Plante", "Lumiere", "Temperature_humidite", "Arrosage", "Evenement", "evenements"]


def local(date) -> str:
    """Affiche une date UTC à l'heure de Montréal, avec son âge."""
    if not isinstance(date, datetime):
        return repr(date)
    if date.tzinfo is None:
        date = date.replace(tzinfo=timezone.utc)
    age = datetime.now(timezone.utc) - date
    return f"{date.astimezone(FUSEAU):%Y-%m-%d %H:%M:%S} (il y a {age})"


def main() -> None:
    if not URI or not BASE:
        raise SystemExit("MONGODB_URI et MONGODB_BASE doivent être définis dans .env")

    client = MongoClient(URI, serverSelectionTimeoutMS=8000, tz_aware=True)
    client.admin.command("ping")
    print(f"Connexion OK. Bases : {client.list_database_names()}")
    db = client[BASE]
    noms = db.list_collection_names()
    print(f"Base « {BASE} », collections : {sorted(noms)}\n")

    for nom in COLLECTIONS:
        print(f"===== {nom}")
        if nom not in noms:
            print("  (collection absente)\n")
            continue
        col = db[nom]
        print(f"  total : {col.estimated_document_count()} documents")
        ids = col.distinct("plante_id") if nom != "Plante" else col.distinct("id")
        print(f"  plantes présentes : {ids}")
        champ_date = "horodatage"
        dernier = col.find_one({}, {"_id": 0}, sort=[(champ_date, -1)])
        if dernier:
            print(f"  plus récent : {local(dernier.get(champ_date))}")
            print("  exemple :", pformat(dernier, width=100).replace("\n", "\n    "))
        if nom != "Plante":
            depuis = datetime.now(timezone.utc) - timedelta(hours=24)
            n24 = col.count_documents({"plante_id": PLANTE_ID, champ_date: {"$gte": depuis}})
            types = {type(d.get(champ_date)).__name__ for d in col.find({}, {champ_date: 1}).limit(50)}
            print(f"  plante {PLANTE_ID}, dernières 24 h : {n24} (types de horodatage : {types})")
        print()

    # Ce que lit GET /api/plantes/{id}
    plante = db.Plante.find_one({"id": PLANTE_ID}, {"_id": 0})
    print("===== Vérifications pour l'API")
    if plante is None:
        print(f"  ✗ Plante id={PLANTE_ID} absente : l'API répond 404 partout.")
        client.close()
        return
    for champ in ("seuil_humidite", "seuil_luminosite", "duree_arrosage", "automatique"):
        print(f"  Plante.{champ} = {plante.get(champ)!r}")
    print(f"  Plante.dernier_arrosage = {local(plante.get('dernier_arrosage'))}")
    print(f"  Plante.horodatage = {local(plante.get('horodatage'))}")

    # L'historique de l'API ne demande que les dernières 24 h (heure réelle).
    # Si les dates écrites viennent d'un Pi dont l'horloge est fausse, il est vide.
    date = plante.get("horodatage")
    if isinstance(date, datetime):
        if date.tzinfo is None:
            date = date.replace(tzinfo=timezone.utc)
        ecart = datetime.now(timezone.utc) - date
        if ecart > timedelta(minutes=15):
            print(f"\n  ⚠ La dernière mesure date de {ecart} avant maintenant.")
            print("    Si le Pi tourne en ce moment, son horloge est en retard :")
            print("    l'historique des 24 h reste vide et le Pi refuse les commandes (« Commande expirée »).")
            print("    Lancer python -m diagnostic.diagnostic_horloge_pi pour le confirmer.")
        elif ecart < -timedelta(minutes=2):
            print(f"\n  ⚠ La dernière mesure est dans le futur ({-ecart}) : horloge du Pi en avance.")
        else:
            print("\n  ✓ Les dates de la base suivent l'heure réelle.")
    client.close()


if __name__ == "__main__":
    main()
