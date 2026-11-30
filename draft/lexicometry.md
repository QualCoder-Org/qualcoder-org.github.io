### path: 5.6.-Lexicometry

## Statistiques textuelles (lexicométrie)

QualCoder propose une fonctionnalité de **statistiques textuelles** fondée sur la **lexicométrie**, inspirée du logiciel et de la méthode [IRaMuTeQ](https://iramuteq.org/). Ces statistiques se fondent sur  la **fréquence des mots** et de leurs **co-occurrences**.

QualCoder reprend l'approche développée par IRaMuTeQ, notamment la [méthode de classification de Max Reinert](http://www.numdam.org/item/CAD_1990__15_1_21_0/) : découper le corpus en segments (les « unités de contexte »), puis appliquer divers traitements pour comprendre la fréquence et la répartition des mots.

**Accès** : menu **Analyse → Statistiques textuelles**. La fenêtre, intitulée « Lexicométrie (statistiques textuelles) », s'ouvre dans l'onglet **Rapports** et comporte **5 onglets** : **Corpus, Statistiques, Graphiques, Classement Reinert, Thèmes**. Chaque onglet affiche un rappel succinct de ses paramètres.



### Vocabulaire {#lexicometry-vocabulary}


| Terme                 | Définition                                                                                                                                                                                            |
| --------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Corpus                | Ensemble des textes analysés                                                                                                                                                                          |
| Segment               | Unité de texte analysée : texte codé, document entier, ou unité contextuelle initiale                                                                                                                 |
| Occurrence            | Nombre total de mots ; un segment contient plusieurs occurrences                                                                                                                                      |
| Forme                 | Mot distinct après normalisation (les « types »)                                                                                                                                                      |
| Forme active          | Forme dont la fréquence est supérieure ou égale au seuil **« Formes actives minimales »** ; seules les formes actives participent aux analyses multivariées (AFC, graphique des similarités, Reinert) |
| Forme supplémentaire  | Forme sous ce seuil : affichée dans les rapports, exclue de ces analyses                                                                                                                              |
| Hapax                 | Forme n'apparaissant qu'une seule fois dans le corpus                                                                                                                                                 |
| Variable de partition | Variable catégorielle (code, cas, document, attribut de fichier ou de cas) découpant le corpus en catégories                                                                                          |
| UCI                   | Unité contextuelle initiale : segment d'environ 40 occurrences, découpé aux frontières de la ponctuation forte                                                                                        |


### Les grandes familles de méthodes, et où les trouver {#lexicometry-methods}


| Famille de méthodes                      | Onglet                                     | Question répondue                                 |
| ---------------------------------------- | ------------------------------------------ | ------------------------------------------------- |
| Analyses de fréquences                   | **Statistiques**                           | Quels mots, combien de fois ?                     |
| Analyses factorielles (AFC)              | **Graphiques** → AFC                       | Quelles formes caractérisent quelles catégories ? |
| Classifications (CHD de Reinert)         | **Classement Reinert**                     | Quels groupes de sens émergent ?                  |
| Analyses de réseaux (similitudes)        | **Graphiques** → graphique des similarités | Quels mots co-occurrent ?                         |
| Modélisation thématique (topic modeling) | **Thèmes**                                 | Quels thèmes structurent le corpus ?              |


### Onglet Corpus : je choisis ce qui est analysé {#lexicometry-corpus}

Le corpus est construit à partir de la sélection courante, affichée dans la barre d'état (« Fichiers : … | Cas : … | Codes : … » ; sans filtre de code, l'état affiche « tous (documents entiers) ») :

- **Sélection de fichiers** : restreint le corpus aux fichiers texte choisis.
- **Sélection de cas** : restreint le corpus aux segments des cas choisis (uniquement quand des codes sont sélectionnés, voir ci-dessous).
- **Sélection de codes** : 
  - **aucun code sélectionné** → le corpus est constitué des **documents entiers** ; seule la sélection de fichiers s'applique (la sélection de cas est ignorée) ;
  - **des codes précis sont sélectionnés** → le corpus est constitué **uniquement des textes codés** par ces codes, filtrés par fichiers et cas sélectionnés.

Deux paramètres de normalisation s'appliquent à tout le corpus :

- **Langue** : choisit la liste de mots vides (stopwords) intégrée. Langues disponibles : français, anglais, allemand, espagnol, italien, portugais.
- **Racination légère** (Light stemming) : tronque les suffixes pour regrouper les variantes d'un même mot (ex. « courir / courant » → « cour »). La racinisation est purement suffixielle (pas de lemmatiseur) et n'est appliquée que pour le français et l'anglais ; les autres langues ne sont pas modifiées.

Le bouton **Build corpus** construit le corpus et affiche un aperçu des segments (200 premiers maximum) ainsi que des totaux : nombre de segments, de formes, de formes actives et d'occurrences. Ces totaux se recalculent à chaque analyse, donc tout changement de sélection ou de paramètre est toujours pris en compte.

Le bouton **Export IRaMuTeQ** enregistre le corpus au format texte d'IRaMuTeQ (`.txt`) : chaque segment est précédé d'une ligne `****` et de ses variables étoilées `*code_<modalité>`, `*cas_<modalité>`, `*doc_<modalité>`, plus une ligne `*<attribut>_<modalité>` par attribut de fichier ou de cas. Le fichier s'analyse directement dans IRaMuTeQ.



### Onglet Statistiques : je décris le corpus et je compare des groupes {#lexicometry-statistics}

Un seul bouton **Calculer** produit un rapport unique :

- **statistiques descendantes** : occurrences totales, formes distinctes, formes actives et supplémentaires, tableau des fréquences décroissantes (toutes les formes, hapax compris), liste des hapax, et répartition par catégorie de la variable de partition ;
- **spécificités (chi2)** : calculées uniquement si une variable de partition est sélectionnée. Pour chaque forme et chaque catégorie : effectif observé, effectif attendu, chi2, valeur signée et p-value (3 décimales, « &lt;0.001 » en dessous du seuil). Dans le rapport, **vert = forme sur-représentée** dans la catégorie, **rouge = sous-représentée**.

Paramètres : **Formes actives minimales** (1 par défaut), **variable de partition** (aucune par défaut), **seuil de probabilité** (0,05 par défaut).

Exports : rapport complet en **CSV, HTML ou ODT** ; spécificités seules en **CSV ou HTML**. Les boutons n'affichent que leur icône : le libellé est dans l'infobulle.



### Onglet Graphiques : je visualise les associations {#lexicometry-graphs}

L'onglet est divisé en deux panneaux, avec des paramètres en partie partagés : **Formes actives minimales** (1 par défaut), mesure d'**association** (indice de Jaccard ou chi2), **seuil de détection** (Edge threshold, 0,2 par défaut), case **Communautés**, et liste **halo**.

#### Graphique des similarités

Chaque **nœud** est une forme active (taille proportionnelle à sa fréquence) ; deux formes sont **reliées** quand elles co-occurrent dans un même segment (épaisseur du lien proportionnelle à la force d'association). La force d'association est soit l'indice de Jaccard, soit le coefficient phi² (chi2 du tableau de présence/absence divisé par le nombre de segments) ; les liens sous le seuil ne sont pas tracés. 

La case **Communautés** applique l'algorithme de Louvain et colore les nœuds par communauté ; la liste des communautés et des 20 liens les plus forts s'affiche sous le graphique. La liste **halo** dessine un halo rouge autour d'une forme et de ses voisines directes.

#### Analyse factorielle des correspondances (AFC)

L'AFC projette sur les axes 1 × 2 le tableau **formes actives × colonnes**. Les colonnes sont soit les **catégories de la variable de partition** (formes en bleu, catégories en rouge, taille proportionnelle à la fréquence), soit les **segments** eux-mêmes avec l'option « Segments ». Le tableau des **valeurs propres** (pourcentage d'inertie et cumul) permet de juger la part d'information restituée par chaque axe.

Chaque graphique est intégré à la fenêtre, peut être ouvert dans une **fenêtre séparée** (non bloquante, avec export PNG), et exporté en **PNG** ; l'AFC exporte aussi ses **coordonnées en CSV**.



### Onglet Classement Reinert : je fais émerger des thèmes {#lexicometry-reinert}

La **classification hiérarchique descendante (CHD)** de Reinert se déroule en deux temps : découpage du corpus en **unités contextuelles initiales** (UCI) d'environ 40 occurrences, bornées par la ponctuation forte (les phrases plus longues sont coupées au plus près de la taille cible) ; puis partition en classes par dichotomies successives qui **maximisent le chi2** entre classes. La classification s'arrête quand une classe contient moins de deux fois la taille minimale, ou quand le nombre maximal de classes est atteint.

Paramètres (valeurs par défaut) : **taille initiale de l'unité de contexte** en occurrences (**40**), fréquence minimale d'une forme (**3**), **nombre maximal de classes** (**10**), **unités de contexte initiales minimales par classe** (**3**). La barre d'état affiche le nombre de classes, d'UCI, le chi2 global et le **rapport chi2/df** (un rapport élevé indique une partition nette).

Résultats :

- **arbre des classes** : cliquer sur une classe affiche son **profil** (formes caractéristiques avec fréquence, chi2 et valeur signée, en vert si sur-représentée, en rouge sinon) et ses **UCI représentatives** ;
- **dendrogramme** : feuilles = classes, hauteur des nœuds = chi2 de la scission, une couleur par classe avec ses formes les plus représentatives ;
- **AFC formes × classes** : projection des classes et des formes sur les premiers axes.

Export : **CSV** (classes, profils complets, UCI représentatives).



### Onglet Thèmes : BERT trouve les thèmes {#lexicometry-topics}

La modélisation thématique de type **BERTopic** combine trois étapes : des **plongements (embeddings) BERT** contextuels, où le modèle lit le contexte avant/après de chaque mot ; un **clustering** des documents (HDBSCAN s'il est installé, sinon k-means) ; et l'extraction des **principaux mots** de chaque thème par **c-TF-IDF**.

**Prérequis** : les paquets Python `sentence-transformers` et `torch` doivent être installés (`pip install sentence-transformers torch`). Au **premier lancement**, une fenêtre d'attente s'affiche : le modèle est téléchargé et le calcul peut prendre plusieurs minutes.

Paramètres : **modèle d'intégration** (paraphrase-multilingual-MiniLM-L12-v2 par défaut, ou `intfloat/multilingual-e5-large` installé par l'assistant IA), **unité d'analyse** (segments codés, documents entiers, ou UCI d'environ 40 occurrences comme dans le classement Reinert), **minimum de documents par thème** (**5** ; les groupes plus petits sont du bruit), **principaux mots par thème** (**10**), et variable de partition optionnelle.

Résultats : tableau des thèmes (taille, mots caractéristiques avec leur score c-TF-IDF, segment représentatif), **documents non classés (le bruit)** rejetés par le clustering, **diagramme des tailles des thèmes** et **répartition des thèmes par modalité** de la variable de partition. Export : **CSV**.



### Ordre de travail conseillé {#lexicometry-workflow}

1. **Corpus** : choisir la granularité (codes ou documents entiers) et la langue, vérifier l'aperçu et les totaux.
2. **Statistiques** : Calculer, d'abord le résumé descendant, puis les spécificités avec une variable de partition.
3. **Graphiques** : graphique des similarités pour les co-occurrences, puis AFC pour la structure d'ensemble.
4. **Classement Reinert** : CHD, explorer les profils de classes avec le dendrogramme et l'AFC.
5. **Thèmes** : si le corpus est assez grand, pour des thèmes sémantiques au-delà du simple vocabulaire.

### Exports récapitulatifs {#lexicometry-exports}

- Corpus : **IRaMuTeQ `.txt`**
- Rapport Statistiques : **CSV / HTML / ODT** ; spécificités : **CSV / HTML**
- Graphiques : **PNG** (intégrés, en fenêtre séparée, ou export) ; coordonnées AFC : **CSV**
- Classement Reinert et Thèmes : **CSV**


---------------
### path: 5.6.-Lexicometry

## Text statistics (lexicometry)

QualCoder provides a **text statistics** feature based on **lexicometry**, inspired by the [IRaMuTeQ](https://iramuteq.org/) software and method. These statistics rely on the **frequency of words** and their **co-occurrences**.

QualCoder follows the approach developed by IRaMuTeQ, in particular [Max Reinert's classification method](http://www.numdam.org/item/CAD_1990__15_1_21_0/): split the corpus into segments (the "context units"), then apply various treatments to understand the frequency and distribution of words.

**Access**: menu **Analysis → Text statistics**. The window, titled "Lexicometry (text statistics)", opens in the **Reports** tab and contains **5 tabs**: **Corpus, Statistics, Graphs, Reinert classification, Topics**. Each tab shows a short reminder of its parameters.

### Vocabulary {#lexicometry-vocabulary}


| Term               | Definition                                                                                                                                                                            |
| ------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Corpus             | The set of texts being analysed                                                                                                                                                       |
| Segment            | Unit of text analysed: a coded text, a whole document, or an initial context unit                                                                                                     |
| Occurrence         | The total number of words; a segment contains several occurrences                                                                                                                     |
| Form               | A distinct word after normalisation (the "types")                                                                                                                                     |
| Active form        | A form whose frequency is greater than or equal to the **"Minimum active forms"** threshold; only active forms take part in the multivariate analyses (CA, similarity graph, Reinert) |
| Supplementary form | A form below that threshold: shown in the reports, excluded from these analyses                                                                                                       |
| Hapax              | A form occurring only once in the corpus                                                                                                                                              |
| Partition variable | A categorical variable (code, case, document, file or case attribute) splitting the corpus into categories                                                                            |
| ICU                | Initial context unit: a segment of about 40 occurrences, cut at strong punctuation boundaries                                                                                         |


### The main families of methods, and where to find them {#lexicometry-methods}


| Family of methods               | QualCoder tab                 | Question answered                          |
| ------------------------------- | ----------------------------- | ------------------------------------------ |
| Frequency analyses              | **Statistics**                | Which words, how many times?               |
| Factorial analyses (CA)         | **Graphs** → CA               | Which forms characterise which categories? |
| Classifications (Reinert CHD)   | **Reinert classification**    | Which groups of meaning emerge?            |
| Network analyses (similarities) | **Graphs** → similarity graph | Which words co-occur?                      |
| Topic modeling                  | **Topics**                    | Which topics structure the corpus?         |


### Corpus tab: I choose what is analysed {#lexicometry-corpus}

The corpus is built from the current selection, shown in the status bar ("Files: … | Cases: … | Codes: …"; with no code filter, the status reads "all (whole documents)"):

- **Select files**: restricts the corpus to the chosen text files.
- **Select cases**: restricts the corpus to the segments of the chosen cases (only when codes are selected, see below).
- **Select codes**:
  - **no code selected** → the corpus consists of the **whole documents**; only the file selection applies (the case selection is ignored);
  - **specific codes selected** → the corpus consists **only of the text segments coded** with these codes, filtered by the selected files and cases.

Two normalisation parameters apply to the whole corpus:

- **Language**: selects the built-in stopword list. Available languages: French, English, German, Spanish, Italian, Portuguese.
- **Light stemming**: truncates suffixes to group variants of the same word (e.g. "running / runner" → "run"). The stemming is purely suffix-based (no lemmatiser) and is applied only to French and English; other languages are left unchanged.

The **Build corpus** button builds the corpus and shows a preview of the segments (first 200 at most) along with totals: number of segments, forms, active forms and occurrences. These totals are recomputed on every analysis, so any change of selection or parameter is always taken into account.

The **Export IRaMuTeQ** button saves the corpus in the IRaMuTeQ text format (`.txt`): each segment is preceded by a `****` line and its starred variables `*code_<modality>`, `*case_<modality>`, `*doc_<modality>`, plus one `*<attribute>_<modality>` line per file or case attribute. The file can be analysed directly in IRaMuTeQ.

### Statistics tab: I describe the corpus and compare groups {#lexicometry-statistics}

A single **Calculate** button produces a single report:

- **descending statistics**: total occurrences, distinct forms, active and supplementary forms, table of decreasing frequencies (all forms, hapax included), list of hapax, and breakdown by category of the partition variable;
- **specificities (chi-square)**: computed only if a partition variable is selected. For each form and category: observed count, expected count, chi-square, signed value and p-value (3 decimals, "&lt;0.001" below the threshold). In the report, **green = over-represented** form in the category, **red = under-represented**.

Parameters: **Minimum active forms** (default 1), **partition variable** (default none), **probability threshold** (default 0.05).

Exports: full report as **CSV, HTML or ODT**; specificities alone as **CSV or HTML**. The buttons show only an icon: the label is in the tooltip.

### Graphs tab: I visualise the associations {#lexicometry-graphs}

The tab is split into two panels, with partly shared parameters: **Minimum active forms** (default 1), **association** measure (Jaccard index or chi-square), **Edge threshold** (default 0.2), a **Communities** checkbox, and a **halo** list.

#### Similarity graph

Each **node** is an active form (size proportional to its frequency); two forms are **linked** when they co-occur within the same segment (edge width proportional to the association strength). The association strength is either the Jaccard index or the phi-squared coefficient (the chi-square of the presence/absence table divided by the number of segments); links below the threshold are not drawn.

The **Communities** checkbox applies the Louvain algorithm and colours the nodes by community; the list of communities and of the 20 strongest links is shown below the graph. The **halo** list draws a red halo around a form and its direct neighbours.

#### Correspondence analysis (CA)

The CA projects the **active forms × columns** table onto axes 1 × 2. The columns are either the **categories of the partition variable** (forms in blue, categories in red, size proportional to frequency) or the **segments** themselves with the "Segments" option. The **eigenvalues** table (inertia percentage and cumulative) helps judge how much information each axis carries.

Each chart is embedded in the window, can be opened in a **separate (non-blocking) window** with PNG export, and exported as **PNG**; the CA also exports its **coordinates as CSV**.

### Reinert classification tab: I let themes emerge {#lexicometry-reinert}

Reinert's **descending hierarchical classification (CHD)** works in two steps: the corpus is cut into **initial context units** (ICU) of about 40 occurrences, bounded by strong punctuation (longer sentences are cut as close as possible to the target size); then classes are formed by successive binary splits that **maximise the chi-square** between classes. The classification stops when a class contains fewer than twice the minimum class size, or when the maximum number of classes is reached.

Parameters (defaults): **initial context unit size** in occurrences (**40**), minimum frequency of a form (**3**), **maximum number of classes** (**10**), **minimum initial context units per class** (**3**). The status bar shows the number of classes and ICUs, the global chi-square and the **chi-square/df ratio** (a high ratio indicates a clear-cut partition).

Results:

- **class tree**: clicking a class shows its **profile** (characteristic forms with frequency, chi-square and signed value, in green when over-represented, in red otherwise) and its **representative ICUs**;
- **dendrogram**: leaves = classes, node height = chi-square of the split, one colour per class with its most representative forms;
- **CA forms × classes**: projection of the classes and forms onto the first axes.

Export: **CSV** (classes, full profiles, representative ICUs).

### Topics tab: BERT finds the topics {#lexicometry-topics}

BERTopic-style topic modelling combines three steps: contextual **BERT embeddings**, where the model reads the context before and after each word; a **clustering** of the documents (HDBSCAN if installed, otherwise k-means); and the extraction of each topic's **top words** by **c-TF-IDF**.

**Prerequisites**: the Python packages `sentence-transformers` and `torch` must be installed (`pip install sentence-transformers torch`). On the **first run**, a waiting dialog is shown: the model is downloaded and the computation can take several minutes.

Parameters: **embedding model** (paraphrase-multilingual-MiniLM-L12-v2 by default, or `intfloat/multilingual-e5-large` installed by the AI setup wizard), **unit of analysis** (coded segments, whole documents, or ICUs of about 40 occurrences as in the Reinert classification), **minimum documents per topic** (**5**; smaller groups are noise), **top words per topic** (**10**), and an optional partition variable.

Results: a table of topics (size, characteristic words with their c-TF-IDF score, representative segment), **noise documents** rejected by the clustering, a **topic sizes** bar chart and the **topic distribution per modality** of the partition variable. Export: **CSV**.

### Suggested order of work {#lexicometry-workflow}

1. **Corpus**: choose the granularity (codes or whole documents) and the language, check the preview and the totals.
2. **Statistics**: Calculate, first the descending summary, then the specificities with a partition variable.
3. **Graphs**: similarity graph for the co-occurrences, then CA for the overall structure.
4. **Reinert classification**: CHD, explore the class profiles with the dendrogram and the CA.
5. **Topics**: if the corpus is large enough, for semantic topics beyond mere vocabulary.

### Exports summary {#lexicometry-exports}

- Corpus: **IRaMuTeQ `.txt`**
- Statistics report: **CSV / HTML / ODT**; specificities: **CSV / HTML**
- Charts: **PNG** (embedded, separate window, or export); CA coordinates: **CSV**
- Reinert classification and Topics: **CSV**
