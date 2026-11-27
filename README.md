# Projet Airflow et HDFS

## Présentation

Ce projet a été réalisé par Fatima Zahra Bayouni dans le cadre de ma deuxième année en Intelligence Artificielle, option Big Data. Le but est de construire un petit pipeline d'ingénierie de données avec Apache Airflow et Hadoop HDFS, le tout lancé avec Docker Compose.

Deux DAGs tournent en continu. Le premier, `commandes_2min`, ajoute une commande aléatoire dans le fichier HDFS `/user/hadoop/commandes/commandes.csv` toutes les deux minutes. Le second, `relance_5min`, relance un petit traitement toutes les cinq minutes pour compter les commandes et calculer le chiffre d'affaires, puis vérifie que le NameNode et le DataNode répondent toujours.

## Technologies utilisées

1. Apache Airflow 2.9.3
2. Hadoop HDFS 3.2.1 avec les images `bde2020`
3. Docker Compose
4. Python et l'API WebHDFS

## Contenu du dépôt

1. `docker-compose.yml` et `hadoop.env` : configuration des services NameNode, DataNode et Airflow.
2. `dags/dag_commandes_hdfs.py` : définition des deux DAGs et de leurs tâches.
3. `dags/ajout_commandes.py` : fonctions Python qui écrivent dans HDFS avec WebHDFS, calculent le chiffre d'affaires et vérifient l'état du cluster.
4. `screenshots/` : captures numérotées utilisées dans le rapport.
5. `captures/` : captures brutes prises pendant les tests dans l'interface Airflow.
6. `rapport/` : rapport en version Word et PDF, version courte du rapport et captures finales.

## Lancement

Il faut Docker Desktop en cours d'exécution. Les images Hadoop sont prévues pour `linux/amd64`, donc il faut accepter cette plateforme sur une machine ARM.

```bash
docker compose up -d
docker compose ps
```

L'interface Airflow est disponible sur `http://localhost:8080` avec le compte `admin` et le mot de passe `admin`. L'interface HDFS est disponible sur `http://localhost:9870`.

Les deux DAGs sont créés sans pause grâce à la variable `DAGS_ARE_PAUSED_AT_CREATION=false`. Ils commencent à s'exécuter selon leur planning, toutes les deux minutes pour `commandes_2min` et toutes les cinq minutes pour `relance_5min`.

Pour vérifier le fichier créé dans HDFS :

```bash
docker exec namenode hdfs dfs -cat /user/hadoop/commandes/commandes.csv
```

Pour tout arrêter :

```bash
docker compose down
```

Pour tout arrêter et supprimer aussi les volumes HDFS :

```bash
docker compose down -v
```
