# Apprendre à coder en Python pour l’intelligence artificielle

[Série vidéo d’Anis Ayari](https://www.youtube.com/defendintelligence-tech) · Des premières variables à l’évaluation d’une forêt aléatoire sur les ventes immobilières de Marseille.

![Couverture de la série](utils/cover-serie.png)

## Démarrer en local

Téléchargez ou clonez le dépôt complet, car les carnets utilisent les fichiers voisins. Dans un terminal à la racine, avec Python 3.11 ou 3.12, créez un environnement virtuel. Sous Windows, remplacez la ligne `source` par `.venv\Scripts\activate`.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt jupyterlab
python -m unittest discover -s tests -v
python -m jupyter lab
```

Sélectionnez le noyau de cet environnement et exécutez les cellules dans l’ordre. Le parcours ci-dessous fonctionne hors ligne une fois les dépendances installées. Les vidéos datent de la première version du cours. Les exemples ont été adaptés aux versions récentes de Python et des bibliothèques.

## Parcours en dix chapitres

| Chapitre | Carnet | Travail proposé |
|---|---|---|
| 1 | [Variables et fonctions](%231%20-%20Introduction%20-%20variables%2C%20structures%20et%20fonctions/1_Variables_structures_et_fonctions.ipynb) · [Vidéo](https://youtu.be/8fCtWNnBNFc) | Écrire et tester une fonction de moyenne. |
| 2 | [Fonctions et objets](%232%20-%20Programmation%20Objet%20et%20Fonctionnelle/2_Programmation_Objet_et_Fonctionelle.ipynb) · [Vidéo](https://www.youtube.com/watch?v=z0OjljQrKC4) | Associer les noms des planètes à leurs mesures et tracer les orbites. |
| 3 | [Premier projet hors ligne](%233%20-%201er%20Projet%20-%20Construire%20un%20Test%20ADN/3_Comparer_des_collections.ipynb) | Comparer des collections fictives, y compris les collections vides. |
| 4 | [Programmation objet avancée](%234%20-%20Programmation%20objet%20avanc%C3%A9e/4_Programmation_objet_avanc%C3%A9e.ipynb) · [Vidéo](https://youtu.be/_J80GQoVT-4) | Construire une savane avec des instances, des propriétés et des classes filles. |
| 5 | [Expressions régulières et exceptions](%235%20-%20Regex%2C%20exceptions%2C%20modules%20et%20astuces/5_Regex%2C_exceptions%2C_modules_et_astuces.ipynb) · [Vidéo](https://youtu.be/eeyS0SpiEns) | Lire une commande et traiter les saisies invalides. |
| 6 | [Exercices NumPy et pandas](%236%20-%20Les%20libraries%20Numpy%20et%20Pandas/6_Les_libraries_Numpy_et_Pandas_starter_notebook.ipynb) · [Corrigé](%236%20-%20Les%20libraries%20Numpy%20et%20Pandas/6_Les_libraries_Numpy_et_Pandas_FINAL_NOTEBOOK.ipynb) · [Vidéo](https://www.youtube.com/watch?v=qMGjh6rKIgw) | Compléter les réponses laissées à `None` et vérifier chaque résultat. |
| 7 | [Manipulation de données](%237%20-%20Data%20Manipulation/7_Data_Manipulation.ipynb) | Regrouper, transformer et joindre des tableaux par date. |
| 8 | [Seaborn et Plotly](%238%20-%20Data%20Visualisation%20%28Seaborn%2C%20Plotly%29/8_Data_Manipulation.ipynb) | Interpréter une matrice de corrélation et explorer un nuage de points. |
| 9 | [Exploration des céréales](%239%20-%20Data%20Exploration/9_Exploration_des_cereales.ipynb) | Repérer les valeurs manquantes et comparer des portions de masses différentes. |
| 10 | [Préparation DVF](%2310%20-%202eme%20Projet%20-%20Ventes%20immobili%C3%A8res/get_sample_data.ipynb) · [Projet immobilier](%2310%20-%202eme%20Projet%20-%20Ventes%20immobili%C3%A8res/10_2eme_projet_Ventes_immobili%C3%A8res.ipynb) · [Vidéo](https://www.youtube.com/watch?v=ymfTklOJyo0) | Évaluer sur une année postérieure à la période d’apprentissage. |

Le [chapitre 3 historique](https://www.youtube.com/watch?v=n4q5tvxnNlU) et son [carnet Colab original](%233%20-%201er%20Projet%20-%20Construire%20un%20Test%20ADN/3_1er_Projet_Construire_un_Test_ADN.ipynb) sont conservés comme archives. Leur exemple fictif n’a aucune validité scientifique ou médicale. Ce carnet historique comporte une installation en ligne et ne fait pas partie du parcours hors ligne.

## Données et limites

- Les chapitres 6 et 7 utilisent [48 lignes fictives](donnees/prets.csv) de prêts mensuels dans quatre bibliothèques. Elles remplacent les téléchargements de rapports sanitaires des anciennes vidéos.
- Les chapitres 8 et 9 utilisent les CSV déjà livrés avec le cours. Pour les deux figures interactives du chapitre 8, ouvrez le carnet dans un environnement compatible avec le rendu Plotly. Vous pouvez aussi enregistrer une figure autonome avec `nuage.write_html('nuage.html', include_plotlyjs=True)` puis ouvrir le fichier local.
- Le chapitre 10 utilise l’extrait historique des [Demandes de valeurs foncières](https://www.data.gouv.fr/fr/datasets/demandes-de-valeurs-foncieres/) de Marseille, de 2015 à 2019. Le fichier est séparé par `|`. Les filtres et la limite des ventes portant sur plusieurs logements sont expliqués dans le projet. Les montants estimés ne constituent pas une expertise immobilière.

## Préparer un autre extrait immobilier

Le fichier du chapitre 10 suffit pour les exercices. Pour extraire les lignes des seize arrondissements depuis plusieurs fichiers DVF historiques locaux, utilisez par exemple cette commande à la racine du dépôt.

```bash
python -m cours.extraction valeursfoncieres-2018.txt valeursfoncieres-2019.txt --sortie sorties/marseille_local.csv --taille-bloc 50000
python -m cours.ventes sorties/marseille_local.csv
```

Les fichiers sources doivent avoir les mêmes colonnes, même si leur ordre varie. Le format attendu est du texte UTF-8 séparé par `|`. La commune est mise en majuscules et les espaces extérieurs sont supprimés. Les zéros initiaux des références cadastrales et la section `NA` sont conservés.

Le programme écrit au fil des blocs. Le nom de sortie apparaît seulement une fois le CSV complet et doit être disponible. Utilisez un répertoire local prenant en charge les liens physiques. Gardez cet extrait privé, car il conserve toutes les colonnes d’origine, y compris les adresses. L’évaluation charge ensuite l’extrait complet en mémoire.

## Exécuter le projet immobilier sans Jupyter

```bash
python -m cours.ventes
```

Cette commande lit le CSV fourni, affiche le nombre de lignes retenues et compare la forêt à la médiane des ventes d’apprentissage. Les erreurs MAE et RMSE sont exprimées en euros. La dernière année disponible est réservée au test. Pour utiliser un autre extrait compatible couvrant au moins deux années, passez son chemin local en argument.

Les [tests](tests) vérifient la structure des carnets, les liens locaux, les données fictives et le prétraitement sur de petites données de contrôle. Ils ne réentraînent pas la forêt sur le fichier complet.

## Authors

* **Anis Ayari** - *Lead Data Scientist* - [MyLinkedIn](https://www.linkedin.com/in/anis-ayari/)

## License

Please be aware that this code is under the GPL3 license. You must report each utilisation of this code to the author of this code (anisayari). Please push your code using this API on a forked Github repo public.- see the [LICENSE](LICENSE) file for details
