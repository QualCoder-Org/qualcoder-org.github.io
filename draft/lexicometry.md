# Statistiques textuelles (lexicométrie) dans QualCoder

QualCoder possède une fonctionnalité de **statistiques textuelles** fondée sur l'analyse **lexicométrique**, inspirée du logiciel et de la méthode [IRaMuTeQ](https://iramuteq.org/).

L'analyse textuelle est une forme d'analyse quantitative d'un corpus de textes. Lorsqu'elle s'applique au lexique, on parle d'analyse « lexicométrique ». Concrètement, elle mène différentes statistiques fondées sur la **fréquence des mots** et leurs **co-occurrences**.

QualCoder reprend l'approche développée par IRaMuTeQ, notamment la [méthode de classification de Max Reinert](http://www.numdam.org/item/CAD_1990__15_1_21_0/). Cette méthode découpe le corpus en segments (les « unités de contexte ») puis applique divers traitements pour comprendre la fréquence et la répartition des mots dans le corpus.

**Accès** : menu **Analysis → Lexicometry (text statistics)** — la fenêtre s'ouvre dans l'onglet **Reports** et comporte 5 onglets : **Corpus, Statistics, Graphs, Reinert classification, Topics**.

## Vocabulaire

| Terme | Définition |
|---|---|
| Corpus | Ensemble des textes analysés |
| Segment | Unité de texte analysée (texte codé, document entier, ou unité de contexte initiale) |
| Occurrence | Nombre total de mots ; un segment contient plusieurs occurrences |
| Forme | Mot distinct après normalisation (les « types ») |
| Forme active | Forme dont la fréquence ≥ le seuil « fréquence minimale des formes actives » — **seules les formes actives participent aux analyses multivariées** (AFC, graphe de similarités, Reinert) |
| Forme supplémentaire | Forme sous ce seuil : affichée dans les rapports, exclue de ces analyses |
| Hapax | Forme n'apparaissant qu'une seule fois |
| Variable de partition | Variable catégorielle (code, cas, document, attribut) découpant le corpus en catégories |

## Corpus

Premier onglet : il définit **ce qui est analysé**. La granularité se règle par la sélection de codes :
- **tous les codes sélectionnés** (aucun filtre) → le corpus est constitué des **documents entiers** ;
- **codes précis sélectionnés** → seuls **leurs textes codés** sont analysés.

On y choisit aussi la **langue** (listes de stopwords intégrées), la **racinisation légère** optionnelle (tronque les suffixes : « courir / courant » → « cour »), on prévisualise les segments, et l'on peut **exporter le corpus au format IRaMuTeQ** (`.txt`).

## Statistics

Un seul bouton **Calculate** produit **un rapport unique** avec :
- le **rapport descendant** : occurrences totales, formes distinctes, formes actives/supplémentaires, tableau des fréquences décroissantes (toutes les formes, hapax compris), liste des hapax, répartition selon la variable de partition ;
- les **spécificités (chi2)** : pour chaque forme et chaque catégorie de la variable de partition, chi2 et p-value (3 décimales, « <0.001 » si plus petit ; seuil réglable, 0.05 par défaut). **Vert = sur-représentée, rouge = sous-représentée** dans la catégorie.

Paramètres :fréquence minimale des formes actives, variable de partition, seuil de probabilité. Exports : **CSV, HTML, ODT**.

## Graphs

### Graphique des similarités
Graphe de **co-occurrence des formes dans un même segment** : chaque nœud = une forme (taille = fréquence), chaque lien = deux formes cooccurrentes (épaisseur = force d'association : **indice de Jaccard** par défaut, ou **chi2 / phi²**). Le **seuil d'arête** (0.2) filtre les liens faibles ; l'option **Louvain** colore les communautés de formes fortement associées. S'applique au graphe de similarités uniquement (pas à l'AFC).

### Analyse factorielle des correspondances (AFC)
L'AFC croise les **formes actives** et les **catégories de la variable de partition** : carte factorielle sur les axes 1×2 (points bleus = formes, rouges = catégories, taille = fréquence). Une forme proche d'une catégorie la caractérise. Le tableau des valeurs propres indique l'inertie des axes (fiabilité de la carte).

Les graphiques sont intégrés à la fenêtre (bouton « ouvrir dans une fenêtre séparée »), avec export **PNG** (et CSV pour l'AFC).

## Reinert classification

Onglet dédié à la **classification hiérarchique descendante (CHD) de Reinert** : le corpus est découpé en **unités de contexte initiales** (~40 occurrences, coupées à la ponctuation forte), puis classé en **classes** par dichotomies successives maximisant le chi2 entre classes. Cela permet de regrouper les segments de texte par **proximité de co-occurrence** et de faire émerger des « mondes » lexicaux.

Résultats : arbre des classes (cliquer sur une classe montre son **profil** = formes caractéristiques et unités de contexte les plus représentatives), **dendrogramme** (une couleur par classe), AFC formes × classes. Paramètres : taille des unités de contexte (40), fréquence minimale (3), nombre max de classes (10), taille minimale d'une classe (3). Export **CSV**.

## Topics

Onglet fondé sur **BERT** (embeddings contextuels : le modèle lit le texte avant et après chaque mot pour saisir le contexte), avec clustering (HDBSCAN si installé, sinon KMeans) et mots de sujets par **c-TF-IDF** (TF-IDF modifié). Il permet d'identifier les **sujets proches linguistiquement**.

Une **pop-up d'attente** s'affiche pendant le chargement du modèle (au premier lancement, celui-ci est téléchargé : plusieurs minutes). Unité d'analyse au choix : segments codés, documents entiers ou unités de contexte initiales. Résultats : tableau des topics (taille, mots c-TF-IDF, segment représentatif), **documents non classés (bruit)** = non assignés à un topic, graphiques des tailles et de la distribution des topics par catégorie de la variable de partition. Export **CSV**.

## Comment interpréter

1. Lire d'abord le résumé (occurrences, formes actives/supplémentaires), puis le tableau des fréquences.
2. Les **spécificités** donnent le profil de chaque catégorie (formes vertes = caractéristiques, p < seuil).
3. Le **graphe de similarités** et l'**AFC** donnent la vue d'ensemble des associations de formes.
4. **Reinert** et **Topics** révèlent les structures émergentes du corpus (classes / sujets).
5. Augmenter la周日 fréquence minimale des formes actives réduit le bruit des analyses multivariées.
