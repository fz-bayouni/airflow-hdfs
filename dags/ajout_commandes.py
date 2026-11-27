"""Script Python (version Docker) : ajoute des commandes dans HDFS via WebHDFS.
Pas besoin de la commande `hdfs` : on parle directement au NameNode en HTTP."""
import csv
import io
import os
import random
from datetime import datetime
from urllib.parse import urlparse, urlunparse

import requests

NAMENODE_URL = os.getenv("NAMENODE_URL", "http://namenode:9870")
DATANODE_HOST = os.getenv("DATANODE_HOST", "datanode")
WEBHDFS = f"{NAMENODE_URL.rstrip('/')}/webhdfs/v1"
HDFS_USER = os.getenv("HDFS_USER", "root")
HDFS_DIR = "/user/hadoop/commandes"
HDFS_FILE = f"{HDFS_DIR}/commandes.csv"
TIMEOUT = 30

PRODUITS = ["Laptop", "Souris", "Clavier", "Ecran", "Casque"]


def _rewrite_datanode_url(location: str) -> str:
    """Remplace l'hôte interne Docker du DataNode par DATANODE_HOST si nécessaire."""
    parsed = urlparse(location)
    if parsed.hostname in ("datanode", None):
        netloc = f"{DATANODE_HOST}:{parsed.port}" if parsed.port else DATANODE_HOST
        return urlunparse(parsed._replace(netloc=netloc))
    return location


def webhdfs(method, path, op, data=None, **params):
    """Appel WebHDFS. Pour CREATE/APPEND/OPEN, le NameNode redirige vers le DataNode."""
    params = {"op": op, "user.name": HDFS_USER, **params}
    r = requests.request(
        method,
        f"{WEBHDFS}{path}",
        params=params,
        allow_redirects=False,
        timeout=TIMEOUT,
    )
    if r.status_code in (301, 302, 307):
        loc = _rewrite_datanode_url(r.headers["Location"])
        r = requests.request(
            method,
            loc,
            data=data,
            allow_redirects=False,
            timeout=TIMEOUT,
        )
    return r


def existe(path):
    return webhdfs("GET", path, "GETFILESTATUS").status_code == 200


def lire_fichier(path=HDFS_FILE):
    r = webhdfs("GET", path, "OPEN")
    r.raise_for_status()
    return r.content.decode("utf-8")


def ajouter_commande():
    """Génère une commande aléatoire et l'ajoute à la fin du fichier HDFS."""
    ligne = "{},{},{},{},{}\n".format(
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        random.randint(1000, 9999),   # id commande
        random.choice(PRODUITS),      # produit
        random.randint(1, 5),         # quantité
        random.randint(50, 5000),     # prix
    )
    r = webhdfs("PUT", HDFS_DIR, "MKDIRS")
    print("Status:", r.status_code)
    print("Response:", r.text)
    r.raise_for_status()

    data = ligne.encode("utf-8")
    if existe(HDFS_FILE):
        r = webhdfs("POST", HDFS_FILE, "APPEND", data=data)
    else:
        r = webhdfs("PUT", HDFS_FILE, "CREATE", data=data, overwrite="false")
    r.raise_for_status()
    print("Commande ajoutée :", ligne.strip())


def relancer_job():
    """Job relancé toutes les 5 min : calcule le nombre de commandes et le chiffre d'affaires.
    (Remplacez-le par votre vrai traitement si le prof en demande un autre.)"""
    if not existe(HDFS_FILE):
        print("Le fichier de commandes n'existe pas encore.")
        return
    lignes = list(csv.reader(io.StringIO(lire_fichier())))
    ca = sum(int(l[3]) * int(l[4]) for l in lignes)
    print(f"Job relancé : {len(lignes)} commandes, chiffre d'affaires = {ca}")


def verifier_hdfs():
    """Vérifie l'état de HDFS, liste le dossier et affiche les dernières commandes."""
    jmx = requests.get(
        f"{NAMENODE_URL.rstrip('/')}/jmx",
        params={"qry": "Hadoop:service=NameNode,name=FSNamesystemState"},
        timeout=TIMEOUT,
    ).json()["beans"][0]
    print("Etat HDFS :", jmx["FSState"], "| DataNodes vivants :", jmx["NumLiveDataNodes"])
    if jmx["NumLiveDataNodes"] < 1:
        raise RuntimeError("Aucun DataNode vivant")

    if not existe(HDFS_DIR):
        print("Dossier de commandes pas encore créé.")
        return
    r = webhdfs("GET", HDFS_DIR, "LISTSTATUS")
    r.raise_for_status()
    for f in r.json()["FileStatuses"]["FileStatus"]:
        print(f"  {f['pathSuffix']}  {f['length']} octets")

    if existe(HDFS_FILE):
        lignes = lire_fichier().strip().splitlines()
        print("Nombre de commandes :", len(lignes))
        print("Dernières lignes :", *lignes[-3:], sep="\n  ")


if __name__ == "__main__":
    ajouter_commande()
    verifier_hdfs()