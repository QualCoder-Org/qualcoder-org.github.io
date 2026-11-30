# Statistiques textuelles (lexicométrie) dans QualCoder

QualCoder possède une fonctionnalité de **statistiques textuelles** fondée sur l'analyse **lexicométrique**, inspirée du logiciel et de la méthode [IRaMuTeQ](https://iramuteq.org/).

L'analyse textuelle est une forme d'analyse **quantitative** d'un corpus de textes. Lorsqu'elle s'applique au lexique, on parle d'analyse « **lexicométrique** ». Concrètement, elle mène différentes statistiques fondées sur la **fréquence des mots** et leurs **co-occurrences**.

QualCoder reprend l'approche développée par IRaMuTeQ, notamment la [méthode de classification de Max Reinert](http://www.numdam.org/item/CAD_1990__15_1_21_0/) : découper le corpus en segments (les « unités de contexte »), puis appliquer divers traitements pour comprendre la fréquence et la répartition des mots.

**Accès** : menu **Analysis → Text statistics** (entrée « Text statistics », placée juste avant « View Graph »). La fenêtre s'ouvre dans l'onglet **Reports**, intitulée « Lexicometry (text statistics) », avec **5 onglets : Corpus, Statistics, Graphs, Reinert classification, Topics**. Chaque onglet possède un bouton d'aide (icône « ? ») ouvrant la fenêtre **Text analysis**, qui reprend les définitions et la description de chaque onglet.

## Vocabulaire

| Terme | Définition |
|---|---|
| Corpus | Ensemble des textes analysés |
| Segment | Unité de texte analysée (texte codé, document entier, ou unité de contexte initiale) |
| Occurrence | Nombre total de mots ; un segment contient plusieurs occurrences |
| Forme | Mot distinct après normalisation (les « types ») |
| Forme active | Forme dont la fréquence ≥ le seuil **« Minimum active forms »** — seules les formes actives participent aux analyses multivariées (AFC, graphe de similarités, Reinert) |
| Forme supplémentaire | Forme sous ce seuil : affichée dans les rapports, exclue de ces analyses |
| Hapax | Forme n'apparaissant qu'une seule fois |
| Variable de partition | Variable catégorielle (code, cas, document, attribut) découpant le corpus en catégories |

## Les grandes familles de méthodes, et où les trouver

| Famille de méthodes (IRaMuTeQ) | Onglet QualCoder | Question répondue |
|---|---|---|
| Analyses de fréquences | **Statistics** | Quels mots, combien de fois ? |
| Analyses factorielles (AFC) | **Graphs** → AFC | Quelles formes caractérisent quelles catégories ? |
| Classifications (CHD de Reinert) | **Reinert classification** | Quels groupes de sens émergent ? |
| Analyses de réseaux (similitudes) | **Graphs** → graphe de similarités | Quels mots co-occurrent ? |
| Modélisation thématique (topic modeling) | **Topics** (BERT) | Quels sujets structurent le corpus ? |

> QualCoder ne propose pas (encore) les régressions (Lasso, Ridge, Random Forest, SVM) d'IRaMuTeQ.

## Onglet par onglet

### Corpus — « je choisis ce qui est analysé »

**Règle de sélection (déduite des codes)** :
- **tous les codes** (aucun filtre) → corpus = **documents entiers** (seule la sélection de fichiers s'applique) ;
- **codes précis sélectionnés** → corpus = **seulement leurs textes codés**.

La barre d'état indique la sélection courante (« Codes: all (whole documents) » quand aucun filtre de code n'est actif). On y choisit la **langue** (stopwords intégrés) et la **racinisation légère** (« Light stemming » : tronque les suffixes, ex. « courir / courant » → « cour » ; aucun lemmatiseur lourd). Boutons : **Build corpus** (aperçu des segments), **Export IRaMuTeQ** (`.txt` au format `**** *variable_modalité`).

### Statistics — « je décris le corpus et je compare des groupes »

Un seul bouton **Calculate** produit **un seul rapport** dans une seule zone de texte :
- **rapport descendant** : occurrences totales, formes distinctes, formes actives/supplémentaires, tableau des fréquences décroissantes (toutes les formes, hapax compris), hapax, répartition selon la variable de partition ;
- **spécificités (chi2)** : par forme et par catégorie de la variable de partition, chi2 et p-value (3 décimales, « <0.001 » ; seuil réglable, 0.05 par défaut). **Vert = sur-représentée, rouge = sous-représentée**.

Paramètres : **Minimum active forms**, **variable de partition**, **seuil de probabilité**. Exports : **CSV, HTML, ODT** (boutons à icônes, libellé dans l'infobulle).

### Graphs — « je visualise les associations »

Deux panneaux avec paramètres partagés : **Minimum active forms**, **Association** (Jaccard index / chi2), **Edge threshold** (0.2 — filtre les liens faibles du graphe de similarités uniquement, pas de l'AFC), case **Communities** (Louvain).

- **Graphe de similarités** : nœud = forme (taille = fréquence), lien = co-occurrence dans un même segment (épaisseur = force d'association), couleurs = communautés.
- **AFC** : carte factorielle axes 1×2 du tableau **formes actives × catégories de la variable de partition** (bleu = formes, rouge = catégories, taille = fréquence) ; tableau des valeurs propres/inertie pour juger la fiabilité.

Graphiques intégrés à la fenêtre, avec bouton « ouvrir dans une fenêtre séparée » et export **PNG** (CSV pour l'AFC).

### Reinert classification — « je fais émerger des thèmes »

**CHD** : découpage en **unités de contexte initiales** (~40 occurrences, bornées par la ponctuation forte) puis classes par dichotomies maximisant le chi2 entre classes. Paramètres : taille des UCI (40), fréquence minimale (3), nombre max de classes (10), taille min d'une classe (3). Résultats : arbre des classes (clic → **profil** : formes caractéristiques + unités de contexte représentatives), **dendrogramme** (une couleur par classe, formes représentatives), AFC formes × classes. Export **CSV**.

### Topics — « BERT trouve les sujets »

**BERT** = plongements contextuels (le modèle lit avant/après chaque mot) + clustering (HDBSCAN si installé, sinon KMeans) + mots de sujets par **c-TF-IDF**. **Pop-up d'attente** au premier lancement (téléchargement du modèle, plusieurs minutes). Unité d'analyse : segments codés / documents entiers / unités de contexte initiales. Résultats : tableau des topics (taille, mots c-TF-IDF, segment représentatif), **documents non classés (bruit)**, graphiques des tailles et distribution par catégorie de la variable. Export **CSV**.

## Ordre de travail conseillé

1. **Corpus** : granularité + langue, vérifier l'aperçu. 2. **Statistics** : Calculate → résumé puis spécificités. 3. **Graphs** : similarités puis AFC. 4. **Reinert** : CHD → dendrogramme + profils. 5. **Topics** : si besoin de sujets sémantiques.

## Exports récapitulatifs

Corpus IRaMuTeQ `.txt` · rapport Statistics : CSV/HTML/ODT · spécificités : CSV/HTML · graphiques : PNG (+ fenêtre séparée) · Reinert et Topics : CSV.
