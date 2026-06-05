"""NLP notebooks Part 2 — lessons 08-14 (classical ML + neural)."""
from _nlp_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, ROOT,
)

# =============================================================================
# 08 — Bag of Words & TF-IDF
# =============================================================================
build_notebook("08_Bag_of_Words_TF_IDF.ipynb", [
    banner("08", "Bag of Words and TF-IDF",
           "Turn text into numbers — the foundation of classical NLP machine learning.",
           learn=[
               "Bag of Words (BoW): `CountVectorizer`",
               "TF-IDF: `TfidfVectorizer` — weight by importance",
               "N-grams: bigrams, trigrams",
               "Vocabulary control: `max_features`, `min_df`, `max_df`",
               "Inspecting and interpreting the feature matrix",
           ],
           prereq=["Text Preprocessing", "Tokenisation"]),
    DIVIDER,

    section(1, "Bag of Words",
        "Represent each document as a vector of word counts — order doesn't matter."),
    *example('from sklearn.feature_extraction.text import CountVectorizer\n\ncorpus = [\n    "the cat sat on the mat",\n    "the dog sat on the log",\n    "cats and dogs are friends",\n]\n\nvec = CountVectorizer()\nX = vec.fit_transform(corpus)\n\nprint("Vocabulary:", vec.get_feature_names_out())\nprint("\\nDocument-term matrix:")\nimport pandas as pd\nprint(pd.DataFrame(X.toarray(), columns=vec.get_feature_names_out()))'),
    DIVIDER,

    section(2, "TF-IDF — term frequency × inverse document frequency",
        "**TF** = how often a term appears in a document  \n"
        "**IDF** = penalise terms that appear in many documents  \n"
        "**TF-IDF** = TF × IDF — high score = important AND distinctive"),
    *example('from sklearn.feature_extraction.text import TfidfVectorizer\nimport pandas as pd\n\ncorpus = [\n    "machine learning is a subset of artificial intelligence",\n    "deep learning uses neural networks for machine learning",\n    "natural language processing is a field of artificial intelligence",\n    "neural networks power modern deep learning systems",\n]\n\ntfidf = TfidfVectorizer()\nX = tfidf.fit_transform(corpus)\n\ndf = pd.DataFrame(X.toarray().round(3), columns=tfidf.get_feature_names_out())\nprint("Top TF-IDF terms per document:")\nfor i, row in df.iterrows():\n    top = row.nlargest(4)\n    print(f"  Doc {i}: {list(top.index)}")'),
    DIVIDER,

    section(3, "N-grams",
        "Capture multi-word phrases: bigrams (`'machine learning'`), trigrams (`'deep neural network'`)."),
    *example('from sklearn.feature_extraction.text import TfidfVectorizer\n\ncorpus = [\n    "machine learning is powerful",\n    "deep learning powers AI",\n    "natural language processing",\n]\n\n# Unigrams + bigrams\nvec = TfidfVectorizer(ngram_range=(1, 2))\nX = vec.fit_transform(corpus)\nprint("Features (unigram + bigram):")\nprint(vec.get_feature_names_out())'),
    DIVIDER,

    section(4, "Vocabulary control",
        "Large vocabularies slow down models — prune with `max_features`, `min_df`, `max_df`."),
    *example('from sklearn.feature_extraction.text import TfidfVectorizer\n\ncorpus = [\n    "NLP is the future of artificial intelligence and machine learning",\n    "machine learning requires large amounts of data and compute",\n    "artificial intelligence includes machine learning and deep learning",\n    "natural language processing and computer vision are NLP applications",\n]\n\n# Controlled vocabulary\nvec = TfidfVectorizer(\n    max_features=10,     # top 10 by TF-IDF score\n    min_df=2,            # must appear in at least 2 docs\n    max_df=0.9,          # ignore if in > 90% of docs\n    stop_words="english",\n    ngram_range=(1, 2),\n)\nX = vec.fit_transform(corpus)\nprint("Controlled vocab:", vec.get_feature_names_out())\nprint("Matrix shape:", X.shape)'),
    DIVIDER,

    section(5, "Cosine similarity between documents",
        "TF-IDF vectors → measure document similarity."),
    *example('from sklearn.feature_extraction.text import TfidfVectorizer\nfrom sklearn.metrics.pairwise import cosine_similarity\nimport numpy as np\n\ndocs = [\n    "Python is a popular programming language",\n    "Python is used for data science and machine learning",\n    "Java and C++ are also popular programming languages",\n    "Machine learning requires large datasets",\n]\n\nvec = TfidfVectorizer(stop_words="english")\nX = vec.fit_transform(docs)\n\nsim = cosine_similarity(X)\nprint("Cosine similarity matrix:")\nprint(sim.round(3))\nprint("\\nMost similar to doc 0:", np.argsort(sim[0])[::-1][1])'),

    tricks([
        "`TfidfVectorizer(sublinear_tf=True)` applies log(TF) — better for long documents.",
        "`vec.vocabulary_` — dict mapping terms to column indices.",
        "`X.toarray()` converts sparse matrix to dense NumPy — fine for small datasets.",
        "For large corpora, keep the sparse matrix — `X.shape` for millions of docs × 50k terms.",
        "`analyzer='char_wb'` — character n-grams, great for handling misspellings.",
    ]),

    facts([
        "TF-IDF was invented by Karen Spärck Jones in 1972 — still widely used today.",
        "Bag of Words completely discards word order — 'dog bites man' = 'man bites dog'.",
        "The document-term matrix for Wikipedia is ~6 million docs × 100k terms — stored as sparse.",
        "TF-IDF is the default baseline for text retrieval — search engines started with it.",
    ]),

    pitfalls([
        "Call `.fit_transform()` on training data only — `.transform()` on test data (no refitting!).",
        "Without `stop_words`, 'the', 'is', 'a' dominate the vocabulary and obscure signal.",
        "TF-IDF doesn't capture semantics — 'king' and 'monarch' get different vectors.",
        "N-grams grow the vocabulary exponentially — `ngram_range=(1,3)` can produce 100k+ features.",
    ]),

    *practice(
        warmup=[
            "Create a BoW matrix for 4 short sentences. Print the vocabulary.",
            "Apply `TfidfVectorizer` to 3 sentences. Print top TF-IDF term per document.",
            "Add bigrams to a vectoriser and observe the new feature names.",
        ],
        core=[
            "Find the most similar document to a query using cosine similarity with TF-IDF.",
            "Apply `TfidfVectorizer(stop_words='english', max_features=20)` to a 6-doc corpus.",
            "Compare BoW vs TF-IDF feature values for the same document.",
            "Build a simple document search function: `search(query, docs)` → ranked results.",
        ],
        challenge=[
            "Build a mini search engine: index 10 Wikipedia-style sentences, rank by TF-IDF cosine similarity to a query.",
            "Use character n-grams (`analyzer='char_wb'`) and compare to word n-grams for spell variants.",
            "Visualise TF-IDF weights as a heatmap using matplotlib.",
        ],
    ),
    solutions("""from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pandas as pd, numpy as np

corpus = [
    "NLP is the study of language",
    "Machine learning is a subset of AI",
    "Deep learning powers NLP and AI",
    "Language models use deep learning",
]

bow = CountVectorizer()
X_bow = bow.fit_transform(corpus)
print(bow.get_feature_names_out())

tfidf = TfidfVectorizer(stop_words='english')
X = tfidf.fit_transform(corpus)
for i, row in pd.DataFrame(X.toarray(), columns=tfidf.get_feature_names_out()).iterrows():
    print(f"Doc {i} top term: {row.idxmax()}")

def search(query, docs):
    vec = TfidfVectorizer(stop_words='english')
    X = vec.fit_transform(docs)
    q = vec.transform([query])
    scores = cosine_similarity(q, X)[0]
    ranked = np.argsort(scores)[::-1]
    for i in ranked[:3]:
        print(f"  [{scores[i]:.3f}] {docs[i]}")

search("deep learning neural network", corpus)

# Character n-grams
cvec = TfidfVectorizer(analyzer='char_wb', ngram_range=(3,4), max_features=20)
Xc = cvec.fit_transform(corpus)
print(cvec.get_feature_names_out())
"""),

    quiz([
        ("TF-IDF formula?", "TF(t,d) × log(N/df(t)) — frequency in document × inverse document frequency."),
        ("Why `min_df=2`?", "Ignore terms that appear in only 1 document — they are too rare to generalise."),
        ("What does `sublinear_tf=True` do?", "Replaces TF with log(1+TF) — reduces effect of very frequent terms."),
        ("BoW ignores what?", "Word order — 'dog bites man' has the same BoW vector as 'man bites dog'."),
    ]),

    recap([
        "BoW = word counts per document; TF-IDF = weighted by distinctiveness.",
        "`CountVectorizer` → BoW; `TfidfVectorizer` → TF-IDF.",
        "Cosine similarity on TF-IDF vectors → document similarity / search.",
        "Control vocabulary with `max_features`, `min_df`, `max_df`, `stop_words`.",
    ]),

    next_lesson("09", "Text Classification"),
])


# =============================================================================
# 09 — Text Classification
# =============================================================================
build_notebook("09_Text_Classification.ipynb", [
    banner("09", "Text Classification",
           "Build models that categorise text — spam detection, topic labelling, and more.",
           learn=[
               "Pipeline: vectorise → classify",
               "Naive Bayes, Logistic Regression, SVM for text",
               "Train/test split and evaluation metrics",
               "Cross-validation and hyperparameter tuning",
               "Inspecting feature importances",
           ],
           prereq=["Bag of Words and TF-IDF"]),
    DIVIDER,

    section(1, "The text classification pipeline",
        "Text → features (TF-IDF) → classifier → label."),
    *example('from sklearn.pipeline import Pipeline\nfrom sklearn.feature_extraction.text import TfidfVectorizer\nfrom sklearn.naive_bayes import MultinomialNB\nfrom sklearn.datasets import fetch_20newsgroups\nfrom sklearn.metrics import classification_report\n\n# Load a subset of 20 Newsgroups\ncategories = ["sci.space", "rec.sport.hockey", "talk.politics.guns", "comp.graphics"]\ntrain = fetch_20newsgroups(subset="train", categories=categories, remove=("headers","footers","quotes"))\ntest  = fetch_20newsgroups(subset="test",  categories=categories, remove=("headers","footers","quotes"))\n\nprint(f"Training examples: {len(train.data)}")\nprint(f"Test examples    : {len(test.data)}")\nprint(f"Categories       : {train.target_names}")'),
    DIVIDER,

    section(2, "Naive Bayes classifier",
        "Fast, simple, and surprisingly effective for text classification."),
    *example('from sklearn.pipeline import Pipeline\nfrom sklearn.feature_extraction.text import TfidfVectorizer\nfrom sklearn.naive_bayes import MultinomialNB\nfrom sklearn.metrics import accuracy_score, classification_report\n\npipe = Pipeline([\n    ("tfidf", TfidfVectorizer(stop_words="english", max_features=10000)),\n    ("clf",  MultinomialNB(alpha=0.1)),\n])\n\npipe.fit(train.data, train.target)\npreds = pipe.predict(test.data)\n\nprint(f"Accuracy: {accuracy_score(test.target, preds):.3f}")\nprint(classification_report(test.target, preds, target_names=train.target_names))'),
    DIVIDER,

    section(3, "Logistic Regression and SVM",
        "Often outperform Naive Bayes — especially with TF-IDF features."),
    *example('from sklearn.linear_model import LogisticRegression\nfrom sklearn.svm import LinearSVC\nfrom sklearn.pipeline import Pipeline\nfrom sklearn.feature_extraction.text import TfidfVectorizer\nfrom sklearn.metrics import accuracy_score\n\nmodels = {\n    "Logistic Regression": LogisticRegression(max_iter=1000, C=1.0),\n    "Linear SVM":          LinearSVC(C=1.0, max_iter=2000),\n}\n\nfor name, clf in models.items():\n    pipe = Pipeline([\n        ("tfidf", TfidfVectorizer(stop_words="english", max_features=10000)),\n        ("clf",   clf),\n    ])\n    pipe.fit(train.data, train.target)\n    acc = accuracy_score(test.target, pipe.predict(test.data))\n    print(f"{name:25s}: {acc:.3f}")'),
    DIVIDER,

    section(4, "Evaluation: precision, recall, F1",
        "**Precision** = correct positives / predicted positives  \n"
        "**Recall** = correct positives / actual positives  \n"
        "**F1** = harmonic mean of precision and recall"),
    *example('from sklearn.metrics import confusion_matrix\nimport numpy as np\n\n# Use the Naive Bayes pipe from earlier\npreds = pipe.predict(test.data)\n\n# Confusion matrix\ncm = confusion_matrix(test.target, preds)\nprint("Confusion matrix:")\nprint(cm)\nprint("\\nDiagonal (correct):", cm.diagonal())\nprint("Correct %         :", (cm.diagonal()/cm.sum(axis=1)*100).round(1))'),
    DIVIDER,

    section(5, "Feature importances — most informative words",
        "Inspect which words drive classification decisions."),
    *example('from sklearn.feature_extraction.text import TfidfVectorizer\nfrom sklearn.linear_model import LogisticRegression\nimport numpy as np\n\nvec  = TfidfVectorizer(stop_words="english", max_features=5000)\nX    = vec.fit_transform(train.data)\nclf  = LogisticRegression(max_iter=500, C=1.0).fit(X, train.target)\n\nfeature_names = np.array(vec.get_feature_names_out())\n\nprint("Top 10 words per category:")\nfor i, cat in enumerate(train.target_names):\n    top_idx = clf.coef_[i].argsort()[-10:][::-1]\n    print(f"  {cat}: {list(feature_names[top_idx])}")'),

    tricks([
        "`Pipeline` chains vectoriser + classifier — prevents data leakage between train/test.",
        "`LinearSVC` is faster than `SVC(kernel='linear')` — use for text with large feature space.",
        "`TfidfVectorizer(sublinear_tf=True, norm='l2')` — often the best default for text classification.",
        "Use `GridSearchCV` on the pipeline with `param_grid={'tfidf__max_features':[5000,10000], 'clf__C':[0.1,1,10]}`.",
    ]),

    facts([
        "Naive Bayes text classification was the original spam filter — used by Paul Graham's SpamBayes (2002).",
        "Linear SVM with TF-IDF still competes with BERT on short-text classification tasks.",
        "The 20 Newsgroups dataset (1995) is still a standard benchmark for text classification.",
        "F1 score is the metric of choice when classes are imbalanced — accuracy can be misleading.",
    ]),

    pitfalls([
        "Never `fit_transform` on test data — only `transform`. The `Pipeline` handles this automatically.",
        "Class imbalance: if 95% of emails are ham, a 'always predict ham' model has 95% accuracy but is useless.",
        "`MultinomialNB` requires non-negative features — TF-IDF values are always non-negative ✓.",
        "Evaluate on a held-out test set — cross-validation on training data may still overfit.",
    ]),

    *practice(
        warmup=[
            "Load the 20 Newsgroups dataset (2 categories). Print a sample document.",
            "Build a TF-IDF + Naive Bayes pipeline and fit it.",
            "Predict the category of a custom sentence.",
        ],
        core=[
            "Compare Naive Bayes, Logistic Regression, and LinearSVC on 4 newsgroup categories.",
            "Print the confusion matrix and compute per-class accuracy.",
            "Find the top 5 most informative words for each category using Logistic Regression coefficients.",
            "Cross-validate using `cross_val_score(pipe, X_text, y, cv=5)`.",
        ],
        challenge=[
            "Tune the pipeline with `GridSearchCV` — try different `max_features`, `ngram_range`, and `C`.",
            "Build a custom text classifier for a domain of your choice (create 20+ examples per class).",
            "Handle class imbalance: use `class_weight='balanced'` and compare F1 scores.",
        ],
    ),
    solutions("""from sklearn.datasets import fetch_20newsgroups
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import cross_val_score
import numpy as np

cats = ['sci.space','rec.sport.hockey']
train = fetch_20newsgroups(subset='train', categories=cats, remove=('headers','footers','quotes'))
test  = fetch_20newsgroups(subset='test',  categories=cats, remove=('headers','footers','quotes'))

for name, clf in [('NB', MultinomialNB()), ('LR', LogisticRegression(max_iter=1000)), ('SVM', LinearSVC())]:
    pipe = Pipeline([('tfidf', TfidfVectorizer(stop_words='english', max_features=8000)), ('clf', clf)])
    pipe.fit(train.data, train.target)
    acc = accuracy_score(test.target, pipe.predict(test.data))
    print(f'{name}: {acc:.3f}')

# Custom prediction
pipe = Pipeline([('tfidf', TfidfVectorizer(stop_words='english')), ('clf', LogisticRegression(max_iter=500))])
pipe.fit(train.data, train.target)
sample = ["The rocket launched into orbit successfully", "He scored a hat-trick in the last period"]
print([train.target_names[p] for p in pipe.predict(sample)])

# Feature importances
vec = TfidfVectorizer(stop_words='english', max_features=3000)
X_tr = vec.fit_transform(train.data)
lr = LogisticRegression(max_iter=500).fit(X_tr, train.target)
feats = np.array(vec.get_feature_names_out())
for i, cat in enumerate(train.target_names):
    top = feats[lr.coef_[i].argsort()[-8:][::-1]]
    print(f'{cat}: {list(top)}')
"""),

    quiz([
        ("Why use Pipeline for text classification?", "Prevents data leakage — vectoriser is fit only on training data, not test."),
        ("When to use F1 instead of accuracy?", "When classes are imbalanced — accuracy is misleading if one class dominates."),
        ("What is MultinomialNB alpha for?", "Laplace smoothing — prevents zero probabilities for unseen words."),
        ("Best baseline for text classification?", "TF-IDF + LinearSVC — fast, accurate, interpretable."),
    ]),

    recap([
        "`Pipeline([('tfidf', TfidfVectorizer()), ('clf', Classifier())])` — the standard text ML pipeline.",
        "NB is fast; LR and SVM are more accurate — try all three.",
        "Evaluate with `classification_report` — shows precision, recall, F1 per class.",
        "Inspect `clf.coef_` with `get_feature_names_out()` to understand model decisions.",
    ]),

    next_lesson("10", "Sentiment Analysis"),
])


# =============================================================================
# 10 — Sentiment Analysis
# =============================================================================
build_notebook("10_Sentiment_Analysis.ipynb", [
    banner("10", "Sentiment Analysis",
           "Detect positive, negative, and neutral opinion in text.",
           learn=[
               "Rule-based sentiment: VADER",
               "ML-based sentiment: TF-IDF + classifier",
               "Aspect-based sentiment analysis",
               "Handling negation",
               "Evaluation and common pitfalls",
           ],
           prereq=["Text Classification"]),
    DIVIDER,

    section(1, "VADER — rule-based sentiment",
        "VADER (Valence Aware Dictionary for sEntiment Reasoning) — no training required.  \n"
        "Returns: `pos`, `neg`, `neu`, and `compound` (overall score in [-1, 1])."),
    *example('import nltk\nfrom nltk.sentiment.vader import SentimentIntensityAnalyzer\nnltk.download("vader_lexicon", quiet=True)\n\nsia = SentimentIntensityAnalyzer()\n\nreviews = [\n    "This movie is absolutely fantastic! Best film I have seen all year.",\n    "I HATED this movie. Complete waste of time and money!!!",\n    "The movie was okay, nothing special.",\n    "Not bad at all — actually quite enjoyable.",\n    "The acting was great but the plot was terrible.",\n]\n\nfor review in reviews:\n    scores = sia.polarity_scores(review)\n    label = "POS" if scores["compound"] >= 0.05 else ("NEG" if scores["compound"] <= -0.05 else "NEU")\n    print(f"[{label}] {scores[\'compound\']:+.2f}  {review[:50]}")'),
    DIVIDER,

    section(2, "VADER handles intensifiers and negation",
        "VADER understands ALL CAPS, punctuation, emojis, and modifiers."),
    *example('from nltk.sentiment.vader import SentimentIntensityAnalyzer\nsia = SentimentIntensityAnalyzer()\n\ntest_cases = [\n    "good",\n    "GOOD",\n    "GOOD!!!!",\n    "not good",\n    "not very good",\n    "really not good at all",\n    "kinda good I guess",\n    "absolutely amazing 😊",\n]\n\nfor text in test_cases:\n    c = sia.polarity_scores(text)["compound"]\n    print(f"{text:35s} → {c:+.3f}")'),
    DIVIDER,

    section(3, "ML-based sentiment with scikit-learn",
        "Train a classifier on labelled reviews for domain-specific accuracy."),
    *example('from sklearn.datasets import load_files\nfrom sklearn.feature_extraction.text import TfidfVectorizer\nfrom sklearn.linear_model import LogisticRegression\nfrom sklearn.pipeline import Pipeline\nfrom sklearn.model_selection import train_test_split\nfrom sklearn.metrics import classification_report\n\n# Use 20newsgroups subset as a proxy (binary: sport vs space = different "sentiment" domains)\nfrom sklearn.datasets import fetch_20newsgroups\ndata = fetch_20newsgroups(subset="all",\n    categories=["rec.sport.hockey","sci.space"],\n    remove=("headers","footers","quotes"))\n\nX_train, X_test, y_train, y_test = train_test_split(\n    data.data, data.target, test_size=0.2, random_state=42\n)\n\npipe = Pipeline([\n    ("tfidf", TfidfVectorizer(stop_words="english", max_features=8000, ngram_range=(1,2))),\n    ("clf",   LogisticRegression(max_iter=1000)),\n])\npipe.fit(X_train, y_train)\npreds = pipe.predict(X_test)\nprint(classification_report(y_test, preds, target_names=data.target_names))'),
    DIVIDER,

    section(4, "Simple product review sentiment demo",
        "Build and test a mini sentiment analyser on custom reviews."),
    *example('from sklearn.pipeline import Pipeline\nfrom sklearn.feature_extraction.text import TfidfVectorizer\nfrom sklearn.linear_model import LogisticRegression\n\n# Mini labelled dataset\nreviews = [\n    ("Absolutely love this product! Works perfectly.", 1),\n    ("Great quality, fast delivery, very happy.", 1),\n    ("Five stars, would definitely buy again!", 1),\n    ("Exceeded my expectations, highly recommend.", 1),\n    ("Amazing value for money.", 1),\n    ("Terrible quality, broke after one day.", 0),\n    ("Complete waste of money, very disappointed.", 0),\n    ("Worst purchase I have ever made.", 0),\n    ("Does not work as advertised, very poor.", 0),\n    ("Awful product, returning immediately.", 0),\n]\n\ntexts, labels = zip(*reviews)\npipe = Pipeline([\n    ("tfidf", TfidfVectorizer()),\n    ("clf",   LogisticRegression()),\n])\npipe.fit(texts, labels)\n\nnew_reviews = [\n    "Honestly not bad for the price",\n    "I hate it, terrible experience",\n    "Pretty good product overall",\n]\nfor r in new_reviews:\n    pred = pipe.predict([r])[0]\n    prob = pipe.predict_proba([r])[0]\n    print(f"[{\'POS\' if pred else \'NEG\'}  {max(prob):.0%}] {r}")'),

    tricks([
        "VADER `compound` score: ≥ 0.05 = positive, ≤ -0.05 = negative, else neutral.",
        "Boost VADER for domain text: `sia.lexicon.update({'excellent': 4.0, 'terrible': -4.0})`.",
        "For negation handling: `not good` → VADER handles it; ML models need bigrams (`ngram_range=(1,2)`).",
        "`predict_proba` gives confidence — a 51/49 split means the model is uncertain.",
    ]),

    facts([
        "VADER was specifically designed for social media text (tweets, reviews) — 2014.",
        "Amazon product reviews are the most commonly used dataset for sentiment ML.",
        "Sentiment analysis is the most commercially applied NLP task — used in every CRM system.",
        "Fine-grained sentiment: 5 classes (very neg → very pos) is much harder than 3-class.",
    ]),

    pitfalls([
        "VADER doesn't understand sarcasm: 'Great, another Monday' scores positive.",
        "Domain mismatch: a sentiment model trained on movie reviews fails on medical records.",
        "Negation scope is hard: 'The food was not bad, but the service was terrible.' — mixed.",
        "Short texts (1–3 words) are harder — not enough context for ML models.",
    ]),

    *practice(
        warmup=[
            "Score 5 sentences with VADER and print compound score + label.",
            "Test VADER on negation: 'good', 'not good', 'not at all good'.",
            "Score a sentence with all caps vs normal case and compare.",
        ],
        core=[
            "Build a mini ML sentiment classifier from your own 10+ labelled examples.",
            "Compare VADER vs your ML classifier on 5 new sentences.",
            "Find 3 sentences where VADER gets it wrong — explain why.",
            "Add bigrams to your TF-IDF vectoriser and check if accuracy improves.",
        ],
        challenge=[
            "Customise VADER: add 5 domain-specific words to the lexicon and test improvement.",
            "Aspect-based: given 'The food was great but the service was slow', identify aspect (food, service) and sentiment for each.",
            "Build a 3-class (positive/neutral/negative) classifier and report macro-F1.",
        ],
    ),
    solutions("""from nltk.sentiment.vader import SentimentIntensityAnalyzer
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import nltk
nltk.download('vader_lexicon', quiet=True)

sia = SentimentIntensityAnalyzer()
sents = ["I love this!", "Terrible product.", "It was okay.", "Not bad at all.", "AMAZING!!!"]
for s in sents:
    c = sia.polarity_scores(s)['compound']
    lab = 'POS' if c >= 0.05 else ('NEG' if c <= -0.05 else 'NEU')
    print(f'[{lab}] {c:+.3f} {s}')

for t in ['good', 'not good', 'not at all good', 'GOOD!']:
    print(t, '->', sia.polarity_scores(t)['compound'])

reviews = [
    ("Absolutely love this!", 1), ("Great quality!", 1), ("Five stars!", 1),
    ("Terrible, broke immediately.", 0), ("Complete waste.", 0), ("Worst ever.", 0),
]
texts, labels = zip(*reviews)
pipe = Pipeline([('tfidf', TfidfVectorizer(ngram_range=(1,2))), ('clf', LogisticRegression())])
pipe.fit(texts, labels)

# Custom VADER lexicon
sia.lexicon['phenomenal'] = 4.5
sia.lexicon['atrocious'] = -4.5
print(sia.polarity_scores('phenomenal service')['compound'])

# Aspect-based (simple rule-based)
aspects = {'food': ['food','meal','taste','dish'], 'service': ['service','staff','waiter','server']}
text = 'The food was great but the service was slow'
for aspect, kws in aspects.items():
    words = text.split()
    for i, w in enumerate(words):
        if w in kws:
            context = ' '.join(words[max(0,i-3):i+4])
            score = sia.polarity_scores(context)['compound']
            print(f'{aspect}: {score:+.3f} ({context})')
"""),

    quiz([
        ("VADER compound score range?", "[-1, 1] — 1 = maximally positive, -1 = maximally negative."),
        ("Why do ML models need bigrams for sentiment?", "To capture negation: 'not good' is one bigram — unigrams split 'not' and 'good' apart."),
        ("VADER strength: social media vs formal text?", "Social media — designed for tweets, reviews with slang, caps, and emojis."),
        ("What is aspect-based sentiment?", "Identifying the sentiment for specific aspects (food, service, price) rather than overall."),
    ]),

    recap([
        "VADER: rule-based, no training, works well for reviews/tweets.",
        "ML sentiment: TF-IDF + LogisticRegression — needs labelled data.",
        "Always use bigrams to handle negation in ML sentiment models.",
        "Evaluate per-class F1 — accuracy hides imbalanced class problems.",
    ]),

    next_lesson("11", "Topic Modelling"),
])


# =============================================================================
# 11 — Topic Modelling (LDA)
# =============================================================================
build_notebook("11_Topic_Modelling.ipynb", [
    banner("11", "Topic Modelling with LDA",
           "Discover hidden themes in large text collections — unsupervised.",
           learn=[
               "Latent Dirichlet Allocation (LDA) intuition",
               "LDA with scikit-learn `LatentDirichletAllocation`",
               "Choosing the number of topics",
               "Interpreting and labelling topics",
               "Non-negative Matrix Factorisation (NMF) alternative",
           ],
           prereq=["Bag of Words and TF-IDF"]),
    DIVIDER,

    section(1, "What is topic modelling?",
        "**Topic modelling** finds latent themes in a corpus — without labels.  \n\n"
        "LDA assumes:\n"
        "- Each document is a mixture of topics\n"
        "- Each topic is a distribution over words\n"
        "- You specify the number of topics `k`"),
    *example('from sklearn.datasets import fetch_20newsgroups\nfrom sklearn.feature_extraction.text import CountVectorizer\nfrom sklearn.decomposition import LatentDirichletAllocation\nimport numpy as np\n\n# Load 4 categories\ncats = ["sci.space","rec.sport.hockey","talk.politics.guns","comp.graphics"]\ndocs = fetch_20newsgroups(subset="train", categories=cats,\n                          remove=("headers","footers","quotes")).data[:400]\nprint(f"Loaded {len(docs)} documents")\nprint("Sample:", docs[0][:200])'),
    DIVIDER,

    section(2, "Fitting LDA",
        "Vectorise with `CountVectorizer` (not TF-IDF — LDA expects raw counts)."),
    *example('from sklearn.feature_extraction.text import CountVectorizer\nfrom sklearn.decomposition import LatentDirichletAllocation\nimport numpy as np\n\n# BoW — LDA needs raw counts, not TF-IDF\nvec = CountVectorizer(max_features=2000, stop_words="english",\n                      min_df=5, max_df=0.9)\nX   = vec.fit_transform(docs)\n\n# Fit LDA with 4 topics\nlda = LatentDirichletAllocation(n_components=4, random_state=42, max_iter=20)\nlda.fit(X)\nprint("LDA fitted. Component shape:", lda.components_.shape)'),
    DIVIDER,

    section(3, "Interpreting topics — top words",
        "Each topic is a row in `lda.components_` — higher weight = more associated."),
    *example('feature_names = np.array(vec.get_feature_names_out())\n\ndef print_topics(model, feature_names, n_top=10):\n    for topic_idx, topic in enumerate(model.components_):\n        top_words = feature_names[topic.argsort()[-n_top:][::-1]]\n        print(f"Topic {topic_idx}: {list(top_words)}")\n\nprint_topics(lda, feature_names)'),
    DIVIDER,

    section(4, "Document-topic distribution",
        "Each document gets a probability over topics — find its dominant topic."),
    *example('doc_topic = lda.transform(X)   # shape: (n_docs, n_topics)\n\nprint("Document-topic distributions (first 5 docs):")\nfor i, dist in enumerate(doc_topic[:5]):\n    dominant = dist.argmax()\n    print(f"  Doc {i}: {dist.round(3)}  → dominant topic {dominant}")'),
    DIVIDER,

    section(5, "NMF — an alternative to LDA",
        "Non-negative Matrix Factorisation often produces cleaner topics than LDA."),
    *example('from sklearn.decomposition import NMF\nfrom sklearn.feature_extraction.text import TfidfVectorizer\n\n# NMF works better with TF-IDF\ntfidf = TfidfVectorizer(max_features=2000, stop_words="english", min_df=5)\nX_tfidf = tfidf.fit_transform(docs)\n\nnmf = NMF(n_components=4, random_state=42)\nnmf.fit(X_tfidf)\n\nfeature_names_tfidf = np.array(tfidf.get_feature_names_out())\nprint("NMF Topics:")\nprint_topics(nmf, feature_names_tfidf)'),

    tricks([
        "LDA uses `CountVectorizer` (raw counts); NMF uses `TfidfVectorizer` — each pair works best.",
        "`perplexity_` and `score()` can help choose number of topics — lower perplexity is better.",
        "Run LDA several times with different seeds — topics are stochastic.",
        "If topics don't make sense, increase `min_df` to remove rare words and try again.",
        "`pyLDAvis` library creates an interactive topic visualisation — `pip install pyldavis`.",
    ]),

    facts([
        "LDA was introduced by Blei, Ng, and Jordan in 2003 — one of the most cited ML papers.",
        "The original LDA paper has been cited over 30 000 times.",
        "LDA is a generative probabilistic model — it 'generates' words from topic distributions.",
        "NMF was used by Lee and Seung (1999) to decompose face images into parts.",
    ]),

    pitfalls([
        "LDA requires BoW (count matrix) not TF-IDF — TF-IDF gives poor LDA results.",
        "Number of topics is a hyperparameter — there's no perfect answer; try 5, 10, 20 and inspect.",
        "Short documents (tweets, titles) give poor LDA results — need at least 100 words per doc.",
        "Topic labels are subjective — you interpret the top words; there's no ground truth.",
    ]),

    *practice(
        warmup=[
            "Load 200 docs from 2 newsgroup categories. Fit LDA with 2 topics. Print top 5 words per topic.",
            "Print the dominant topic for the first 3 documents.",
            "Fit NMF on the same data and compare topics to LDA.",
        ],
        core=[
            "Try k=3,5,7 topics and inspect quality — which looks cleanest?",
            "Build a function `get_document_topics(text, lda, vec)` that returns topic probabilities.",
            "Find the 3 documents most representative of each topic.",
            "Compare LDA and NMF topic words for the same corpus.",
        ],
        challenge=[
            "Implement topic coherence: for each topic, compute average PMI of top-10 word pairs.",
            "Visualise the topic-document distribution as a stacked bar chart.",
            "Apply topic modelling to a real dataset (e.g., 20 newsgroups, movie plots, paper abstracts).",
        ],
    ),
    solutions("""from sklearn.datasets import fetch_20newsgroups
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.decomposition import LatentDirichletAllocation, NMF
import numpy as np

cats = ['sci.space','rec.sport.hockey']
docs = fetch_20newsgroups(subset='train', categories=cats,
                          remove=('headers','footers','quotes')).data[:200]
vec = CountVectorizer(max_features=1500, stop_words='english', min_df=5)
X = vec.fit_transform(docs)

lda = LatentDirichletAllocation(n_components=2, random_state=42)
lda.fit(X)

feats = np.array(vec.get_feature_names_out())
for i, topic in enumerate(lda.components_):
    print(f'LDA Topic {i}:', feats[topic.argsort()[-8:][::-1]].tolist())

# Doc topics
dt = lda.transform(X)
for i in range(3):
    print(f'Doc {i}: dominant={dt[i].argmax()} probs={dt[i].round(3)}')

# NMF
tv = TfidfVectorizer(max_features=1500, stop_words='english', min_df=5)
Xt = tv.fit_transform(docs)
nmf = NMF(n_components=2, random_state=42)
nmf.fit(Xt)
feats2 = np.array(tv.get_feature_names_out())
for i, topic in enumerate(nmf.components_):
    print(f'NMF Topic {i}:', feats2[topic.argsort()[-8:][::-1]].tolist())

# Most representative docs per topic
dt = lda.transform(X)
for t in range(2):
    top_doc = dt[:, t].argmax()
    print(f'Topic {t} best doc: {docs[top_doc][:100]}')
"""),

    quiz([
        ("LDA uses BoW or TF-IDF?", "BoW (CountVectorizer with raw counts) — TF-IDF gives poor LDA results."),
        ("What does `lda.components_` represent?", "Topic-word distribution matrix (n_topics × n_words) — higher = more associated."),
        ("LDA vs NMF?", "Both factorize the document matrix; LDA is probabilistic; NMF is algebraic and often crisper."),
        ("How to choose k (number of topics)?", "Try several values, inspect top words, use perplexity or coherence score."),
    ]),

    recap([
        "LDA: generative model — document = mix of topics, topic = mix of words.",
        "`LatentDirichletAllocation` + `CountVectorizer` — the standard sklearn combination.",
        "`doc_topic = lda.transform(X)` → per-document topic probabilities.",
        "NMF with TF-IDF is a clean alternative — often sharper topics.",
    ]),

    next_lesson("12", "Word Embeddings"),
])


# =============================================================================
# 12 — Word Embeddings
# =============================================================================
build_notebook("12_Word_Embeddings.ipynb", [
    banner("12", "Word Embeddings — Word2Vec, GloVe, fastText",
           "Give words meaning as vectors — capture semantic relationships.",
           learn=[
               "What are word embeddings and why they beat BoW",
               "Word2Vec: CBOW and Skip-gram",
               "Training Word2Vec with gensim",
               "Pre-trained GloVe vectors",
               "Semantic similarity, analogies, and arithmetic",
           ],
           prereq=["Bag of Words and TF-IDF"]),
    DIVIDER,

    section(1, "From BoW to embeddings",
        "BoW treats every word as independent. Word embeddings learn **dense representations**  \n"
        "where similar words have similar vectors.\n\n"
        "- `king - man + woman ≈ queen` (famous Word2Vec analogy)\n"
        "- `Paris - France + Germany ≈ Berlin`\n"
        "- Synonyms cluster together in vector space"),
    *example('# BoW: "cat" and "kitten" are totally different\nfrom sklearn.feature_extraction.text import CountVectorizer\nvec = CountVectorizer()\nX = vec.fit_transform(["cat sat", "kitten sat", "dog ran"])\nprint("BoW vocab:", vec.get_feature_names_out())\n# cat and kitten are different columns → orthogonal vectors\n# Embeddings: cat and kitten will be close in vector space'),
    DIVIDER,

    section(2, "Training Word2Vec with gensim",
        "Word2Vec learns from context — words that appear in similar contexts get similar vectors."),
    *example('from gensim.models import Word2Vec\nfrom gensim.utils import simple_preprocess\n\n# Sample corpus\nsentences = [\n    "the king rules the kingdom with wisdom",\n    "the queen rules the land with grace",\n    "man and woman are both human beings",\n    "paris is the capital of france",\n    "berlin is the capital of germany",\n    "london is the capital of england",\n    "dog and cat are popular pets",\n    "kitten is a young cat",\n    "puppy is a young dog",\n]\n\ntokenised = [simple_preprocess(s) for s in sentences]\nprint("Tokenised:", tokenised[:2])\n\n# Train Word2Vec\nmodel = Word2Vec(\n    sentences=tokenised,\n    vector_size=50,   # embedding dimension\n    window=3,         # context window\n    min_count=1,      # include all words\n    workers=1,        # reproducible\n    seed=42,\n    epochs=200,\n)\nprint("Vocabulary:", list(model.wv.key_to_index.keys()))'),
    DIVIDER,

    section(3, "Semantic similarity and analogies",
        "The core power of word embeddings — arithmetic on meaning."),
    *example('# Most similar words\nprint("Similar to king:", model.wv.most_similar("king", topn=3))\nprint("Similar to cat :", model.wv.most_similar("cat",  topn=3))\n\n# Cosine similarity between words\nprint("\\nSimilarity scores:")\nprint(f"  king  ↔ queen  : {model.wv.similarity(\'king\', \'queen\'):.3f}")\nprint(f"  cat   ↔ kitten : {model.wv.similarity(\'cat\',  \'kitten\'):.3f}")\nprint(f"  king  ↔ puppy  : {model.wv.similarity(\'king\',  \'puppy\'):.3f}")\n\n# Word analogy\n# king - man + woman = ?\nresult = model.wv.most_similar(positive=["king","woman"], negative=["man"], topn=1)\nprint(f"\\nking - man + woman = {result}")'),
    DIVIDER,

    section(4, "Pre-trained embeddings — GloVe",
        "GloVe (Global Vectors) trained on billions of words — much better for real tasks."),
    *example('# Using pre-trained GloVe via gensim downloader\n# Small model for demo — downloads ~66MB once\ntry:\nimport gensim.downloader as api\n    glove = api.load("glove-wiki-gigaword-50")\n    print("GloVe loaded:", glove.vectors.shape)\n\n    print("Similar to \'computer\':", glove.most_similar("computer", topn=5))\n    print("Similarity science/maths:", glove.similarity("science", "mathematics").round(3))\n\n    # Famous analogy\n    result = glove.most_similar(positive=["paris","germany"], negative=["france"], topn=1)\n    print("paris - france + germany =", result)\nexcept Exception as e:\n    print(f"Download skipped in demo: {e}")'),
    DIVIDER,

    section(5, "Document embeddings — average word vectors",
        "Average word vectors to get a document embedding."),
    *example('import numpy as np\n\ndef doc_vector(text, model):\n    """Average word vectors for a document."""\n    tokens = text.lower().split()\n    vectors = [model.wv[t] for t in tokens if t in model.wv]\n    if not vectors:\n        return np.zeros(model.vector_size)\n    return np.mean(vectors, axis=0)\n\ndocs = [\n    "the king and queen rule the kingdom",\n    "a puppy is a young dog",\n    "paris is the capital of france",\n]\n\nvecs = np.array([doc_vector(d, model) for d in docs])\n\n# Cosine similarity between docs\nfrom sklearn.metrics.pairwise import cosine_similarity\nprint("Doc-doc similarity:")\nprint(cosine_similarity(vecs).round(3))'),

    tricks([
        "`model.wv.most_similar(positive=['king','woman'], negative=['man'])` — word arithmetic.",
        "`model.wv.doesnt_match(['cat','dog','car','kitten'])` — find the odd one out.",
        "For production, use pre-trained GloVe or fastText — small training corpora give poor vectors.",
        "`model.wv.save_word2vec_format('vectors.txt')` — save for use in other tools.",
        "Sentence embeddings: average vectors for simple use; use `sentence-transformers` for better quality.",
    ]),

    facts([
        "Word2Vec was published by Mikolov et al. at Google in 2013 — one of the most impactful NLP papers.",
        "GloVe was trained on 840 billion tokens from Common Crawl — a 300-dim model is 5GB.",
        "fastText (Facebook) extends Word2Vec to subwords — handles misspellings and rare words.",
        "The word2vec king-queen analogy works because the model learns gender as a direction in vector space.",
    ]),

    pitfalls([
        "Small training corpora (< 1M words) give poor Word2Vec embeddings — use pre-trained vectors.",
        "OOV (out of vocabulary) words return `KeyError` — always check `word in model.wv`.",
        "Averaging word vectors loses word order — 'dog bites man' = 'man bites dog'.",
        "Pre-trained embeddings have biases (gender, race) from training data — be aware.",
    ]),

    *practice(
        warmup=[
            "Train Word2Vec on 10 custom sentences. Find the 3 most similar words to a word of your choice.",
            "Compute cosine similarity between two words in your model.",
            "Use `doesnt_match` to find the odd word out in: ['cat','dog','car','hamster'].",
        ],
        core=[
            "Implement `doc_vector(text, model)` using average word vectors.",
            "Find the most similar document to a query using doc_vector + cosine similarity.",
            "Visualise 10 words in 2D using PCA on their embeddings.",
            "Demonstrate the word analogy: king - man + woman (train on a larger corpus).",
        ],
        challenge=[
            "Download GloVe (50-dim) and compare analogies with your trained Word2Vec.",
            "Build a simple semantic search: rank documents by embedding similarity to a query.",
            "Explore gender bias: compute the vector for 'programmer - man + woman' — what word is closest?",
        ],
    ),
    solutions("""from gensim.models import Word2Vec
from gensim.utils import simple_preprocess
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.decomposition import PCA

sentences = [
    "the king rules the land", "the queen rules the kingdom",
    "man is a human being", "woman is a human being",
    "paris is a city in france", "berlin is in germany",
    "cat is a popular pet", "kitten is a young cat",
    "dog barks loudly", "puppy is a young dog",
    "computer is a machine", "laptop is a portable computer",
]
tokenised = [simple_preprocess(s) for s in sentences]
model = Word2Vec(sentences=tokenised, vector_size=50, window=3, min_count=1, workers=1, seed=42, epochs=300)

print(model.wv.most_similar('cat', topn=3))
print(model.wv.similarity('cat','kitten'))
print(model.wv.doesnt_match(['cat','dog','car','kitten']))

def doc_vector(text, model):
    tokens = text.lower().split()
    vecs = [model.wv[t] for t in tokens if t in model.wv]
    return np.mean(vecs, axis=0) if vecs else np.zeros(model.vector_size)

docs = ["the king rules", "paris is in france", "cat and kitten play"]
vecs = np.array([doc_vector(d, model) for d in docs])
print(cosine_similarity(vecs).round(3))

# PCA visualisation
words = ['king','queen','man','woman','paris','berlin','cat','kitten','dog','puppy']
word_vecs = np.array([model.wv[w] for w in words if w in model.wv])
pca = PCA(n_components=2)
coords = pca.fit_transform(word_vecs)
for w, (x,y) in zip(words, coords):
    print(f'{w}: ({x:.2f}, {y:.2f})')
"""),

    quiz([
        ("What does Word2Vec's skip-gram model predict?", "Context words given a centre word."),
        ("Why average word vectors for documents?", "Simple approximation — assumes document meaning ≈ average of word meanings."),
        ("What is OOV?", "Out-of-Vocabulary — a word not seen during training. Use fastText for subword OOV handling."),
        ("GloVe vs Word2Vec?", "Both produce word vectors; GloVe uses global co-occurrence statistics; Word2Vec uses local context windows."),
    ]),

    recap([
        "Word embeddings: dense vectors where similar words are geometrically close.",
        "Word2Vec: train from scratch with gensim on your corpus.",
        "Pre-trained GloVe/fastText: better quality for general NLP tasks.",
        "Document embedding: average word vectors — works for retrieval, not for fine-grained tasks.",
    ]),

    next_lesson("13", "Text Similarity"),
])


# =============================================================================
# 13 — Text Similarity
# =============================================================================
build_notebook("13_Text_Similarity.ipynb", [
    banner("13", "Text Similarity",
           "Measure how similar two texts are — from exact matching to semantic similarity.",
           learn=[
               "String edit distance: Levenshtein",
               "Token-based similarity: Jaccard",
               "TF-IDF cosine similarity",
               "Semantic similarity with sentence-transformers",
               "Practical applications: deduplication, search, FAQ matching",
           ],
           prereq=["Word Embeddings", "Bag of Words and TF-IDF"]),
    DIVIDER,

    section(1, "Edit distance — Levenshtein",
        "Count the minimum edits (insert, delete, substitute) to transform one string to another."),
    *example('# Python standard library has no edit distance, use this simple implementation\ndef levenshtein(s1, s2):\n    m, n = len(s1), len(s2)\n    dp = [[0]*(n+1) for _ in range(m+1)]\n    for i in range(m+1): dp[i][0] = i\n    for j in range(n+1): dp[0][j] = j\n    for i in range(1,m+1):\n        for j in range(1,n+1):\n            cost = 0 if s1[i-1]==s2[j-1] else 1\n            dp[i][j] = min(dp[i-1][j]+1, dp[i][j-1]+1, dp[i-1][j-1]+cost)\n    return dp[m][n]\n\npairs = [\n    ("kitten", "sitting"),\n    ("python", "pytton"),\n    ("NLP", "NLQ"),\n    ("hello", "hello"),\n]\nfor a, b in pairs:\n    print(f"levenshtein({a!r}, {b!r}) = {levenshtein(a,b)}")'),
    DIVIDER,

    section(2, "Jaccard similarity",
        "Overlap of token sets — fast for exact word matching."),
    *example('def jaccard(text1, text2):\n    t1, t2 = set(text1.lower().split()), set(text2.lower().split())\n    return len(t1 & t2) / len(t1 | t2) if t1 | t2 else 0.0\n\npairs = [\n    ("the cat sat on the mat", "the cat sat on the log"),\n    ("machine learning is hard", "deep learning is hard"),\n    ("I love python", "python is my favourite language"),\n    ("hello world", "goodbye world"),\n]\nfor a, b in pairs:\n    print(f"{jaccard(a,b):.3f}  |  {a[:30]:30s}  ↔  {b[:30]}")'),
    DIVIDER,

    section(3, "TF-IDF cosine similarity",
        "Best general-purpose text similarity for medium-length documents."),
    *example('from sklearn.feature_extraction.text import TfidfVectorizer\nfrom sklearn.metrics.pairwise import cosine_similarity\nimport numpy as np\n\ncorpus = [\n    "Python is a programming language",\n    "Python is used for data science and NLP",\n    "Java is also a popular programming language",\n    "Natural language processing uses Python",\n    "The cat sat on the mat",\n]\n\nvec = TfidfVectorizer(stop_words="english")\nX = vec.fit_transform(corpus)\n\nquery = "NLP with Python for data analysis"\nq_vec = vec.transform([query])\n\nsims = cosine_similarity(q_vec, X)[0]\nranked = np.argsort(sims)[::-1]\nprint("Query:", query)\nprint("\\nRanked results:")\nfor i in ranked:\n    print(f"  [{sims[i]:.3f}] {corpus[i]}")'),
    DIVIDER,

    section(4, "Semantic similarity with sentence-transformers",
        "Go beyond keyword matching — understand meaning."),
    *example('try:\n    from sentence_transformers import SentenceTransformer\n    from sklearn.metrics.pairwise import cosine_similarity\n    import numpy as np\n\n    model = SentenceTransformer("all-MiniLM-L6-v2")  # fast, small, good quality\n\n    sentences = [\n        "A man is playing guitar",\n        "Someone is strumming a musical instrument",\n        "The stock market crashed today",\n        "Financial markets saw a sharp decline",\n        "A dog is chasing a ball in the park",\n    ]\n\n    embeddings = model.encode(sentences)\n    sim = cosine_similarity(embeddings)\n\n    print("Semantic similarity matrix (top pairs):")\n    n = len(sentences)\n    for i in range(n):\n        for j in range(i+1, n):\n            if sim[i][j] > 0.3:\n                print(f"  [{sim[i][j]:.3f}] {sentences[i][:40]:40s} ↔ {sentences[j][:40]}")\nexcept ImportError:\n    print("pip install sentence-transformers")'),
    DIVIDER,

    section(5, "Deduplication — finding near-duplicates",
        "Practical application: flag similar documents in a dataset."),
    *example('from sklearn.feature_extraction.text import TfidfVectorizer\nfrom sklearn.metrics.pairwise import cosine_similarity\nimport numpy as np\n\ndocs = [\n    "Apple released a new iPhone model today",\n    "Apple today announced a new iPhone",\n    "Google launched a new Pixel phone",\n    "Tesla released its quarterly earnings report",\n    "Tesla quarterly results were released today",\n]\n\nvec = TfidfVectorizer(stop_words="english")\nX = vec.fit_transform(docs)\nsim = cosine_similarity(X)\n\nTHRESHOLD = 0.4\nprint("Near-duplicate pairs (cosine > 0.4):")\nfor i in range(len(docs)):\n    for j in range(i+1, len(docs)):\n        if sim[i][j] > THRESHOLD:\n            print(f"  [{sim[i][j]:.3f}] Doc{i} ↔ Doc{j}")\n            print(f"    {docs[i]}")\n            print(f"    {docs[j]}")'),

    tricks([
        "`cosine_similarity(X, X)` computes all-pairs similarity in one call — efficient for deduplication.",
        "For near-duplicate detection at scale, use MinHash (from `datasketch`) — O(n) instead of O(n²).",
        "`sentence-transformers` `all-MiniLM-L6-v2` is the best quality/speed tradeoff for short texts.",
        "BM25 (`rank_bm25` library) is often better than TF-IDF for document retrieval.",
    ]),

    facts([
        "Cosine similarity ignores document length — unlike dot product.",
        "Sentence-transformers encode semantics: 'auto' ≈ 'car' even though the words are different.",
        "Levenshtein distance is O(mn) for two strings of length m and n.",
        "The `all-MiniLM-L6-v2` model is only 22MB and runs on CPU in milliseconds per sentence.",
    ]),

    pitfalls([
        "TF-IDF cosine similarity misses synonyms — 'automobile' and 'car' get 0 similarity.",
        "Levenshtein on full sentences is very slow — use only for short strings (< 50 chars).",
        "Jaccard on unigrams ignores word order and semantics — use as a fast filter only.",
        "sentence-transformers first call downloads the model — requires internet connection.",
    ]),

    *practice(
        warmup=[
            "Compute Levenshtein distance between 'kitten' and 'sitting'.",
            "Compute Jaccard similarity between two sentences.",
            "Rank 5 documents by cosine similarity to a query.",
        ],
        core=[
            "Build a `find_duplicates(docs, threshold=0.8)` function using TF-IDF cosine similarity.",
            "Compare TF-IDF similarity vs Jaccard similarity on 5 sentence pairs.",
            "Use sentence-transformers to encode 5 sentences and find the closest pair.",
            "Build a simple FAQ matcher: given a question, return the most similar FAQ.",
        ],
        challenge=[
            "Build a semantic search engine: 20 sentences + sentence-transformers → rank by semantic similarity.",
            "Compare TF-IDF vs sentence-transformers on paraphrase detection (same meaning, different words).",
            "Implement MinHash for approximate near-duplicate detection using `datasketch`.",
        ],
    ),
    solutions("""from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

def levenshtein(s1, s2):
    m,n = len(s1),len(s2)
    dp = [[0]*(n+1) for _ in range(m+1)]
    for i in range(m+1): dp[i][0]=i
    for j in range(n+1): dp[0][j]=j
    for i in range(1,m+1):
        for j in range(1,n+1):
            cost = 0 if s1[i-1]==s2[j-1] else 1
            dp[i][j] = min(dp[i-1][j]+1,dp[i][j-1]+1,dp[i-1][j-1]+cost)
    return dp[m][n]
print(levenshtein('kitten','sitting'))

def jaccard(a,b):
    s1,s2 = set(a.lower().split()), set(b.lower().split())
    return len(s1&s2)/len(s1|s2) if s1|s2 else 0.0
print(jaccard("the cat sat on the mat","the cat sat on the log"))

docs = [
    "Python is great for NLP",
    "NLP with Python is powerful",
    "Java is a compiled language",
    "The cat is on the mat",
    "Python powers data science",
]
vec = TfidfVectorizer(stop_words='english')
X = vec.fit_transform(docs)
q = vec.transform(["NLP Python data"])
sims = cosine_similarity(q, X)[0]
for i in np.argsort(sims)[::-1]:
    print(f'[{sims[i]:.3f}] {docs[i]}')

def find_duplicates(docs, threshold=0.5):
    vec = TfidfVectorizer(stop_words='english')
    X = vec.fit_transform(docs)
    sim = cosine_similarity(X)
    pairs = []
    for i in range(len(docs)):
        for j in range(i+1, len(docs)):
            if sim[i][j] > threshold:
                pairs.append((i,j,sim[i][j]))
    return pairs

dupes = find_duplicates(docs, threshold=0.3)
for i,j,s in dupes:
    print(f'[{s:.3f}] {docs[i]} / {docs[j]}')
"""),

    quiz([
        ("When does TF-IDF cosine similarity fail?", "Synonyms — 'car' and 'automobile' are different tokens → zero similarity."),
        ("When to use sentence-transformers vs TF-IDF?", "Sentence-transformers for semantic/paraphrase matching; TF-IDF for keyword overlap."),
        ("What is Jaccard similarity?", "|intersection| / |union| of token sets."),
        ("Why cosine over dot product for similarity?", "Cosine normalises by length — a long document doesn't automatically score higher."),
    ]),

    recap([
        "Levenshtein: character edit distance — for spell checking, fuzzy matching.",
        "Jaccard: token set overlap — fast filter for near-duplicates.",
        "TF-IDF cosine: best general keyword similarity.",
        "Sentence-transformers: semantic similarity — handles synonyms and paraphrase.",
    ]),

    next_lesson("14", "Sequence Models RNN and LSTM"),
])


# =============================================================================
# 14 — Sequence Models (RNN / LSTM)
# =============================================================================
build_notebook("14_Sequence_Models.ipynb", [
    banner("14", "Sequence Models — RNN and LSTM",
           "Understand how neural networks process text as sequences.",
           learn=[
               "Why sequences need special architecture",
               "Recurrent Neural Network (RNN) intuition",
               "LSTM: solving the vanishing gradient problem",
               "Text classification with LSTM (PyTorch demo)",
               "When to use sequence models vs transformers",
           ],
           prereq=["Word Embeddings"]),
    DIVIDER,

    section(1, "Why text is a sequence",
        "Word order matters — the same words in different order change meaning:  \n"
        "'**Dog bites man**' ≠ '**Man bites dog**'  \n\n"
        "BoW and TF-IDF discard order. RNNs process tokens **left to right**, maintaining state."),
    *example('# BoW ignores order — both sentences get the same vector\nfrom sklearn.feature_extraction.text import CountVectorizer\n\ns1 = "dog bites man"\ns2 = "man bites dog"\n\nvec = CountVectorizer()\nX = vec.fit_transform([s1, s2])\nprint("Same BoW vector?", (X[0] != X[1]).nnz == 0)  # True — order lost'),
    DIVIDER,

    section(2, "RNN intuition",
        "An RNN maintains a **hidden state** — a memory of what it has seen so far.  \n\n"
        "```\n"
        "x_1 → [h_1] → x_2 → [h_2] → x_3 → [h_3] → ... → output\n"
        "         ↑______↑______↑ (each hidden state depends on previous)\n"
        "```\n\n"
        "**Problem**: gradients vanish over long sequences — the model forgets context."),
    *example('# Conceptual RNN in pure Python (no PyTorch needed to understand)\nimport numpy as np\n\ndef rnn_step(x, h_prev, W_xh, W_hh, b_h):\n    """One step of a simple RNN."""\n    h_next = np.tanh(W_xh @ x + W_hh @ h_prev + b_h)\n    return h_next\n\n# Simulate a tiny RNN processing a 3-token sequence\nnp.random.seed(42)\nhidden_size, input_size = 4, 3\n\nW_xh = np.random.randn(hidden_size, input_size) * 0.1\nW_hh = np.random.randn(hidden_size, hidden_size) * 0.1\nb_h  = np.zeros(hidden_size)\n\nh = np.zeros(hidden_size)\nsequence = [np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0])]\n\nfor i, x in enumerate(sequence):\n    h = rnn_step(x, h, W_xh, W_hh, b_h)\n    print(f"After token {i+1}: h = {h.round(4)}")'),
    DIVIDER,

    section(3, "LSTM — Long Short-Term Memory",
        "LSTM adds **gates** to control what to remember and forget:  \n"
        "- **Forget gate** — what to erase from memory  \n"
        "- **Input gate** — what new info to store  \n"
        "- **Output gate** — what to output  \n\n"
        "This solves the vanishing gradient problem — LSTMs can remember context over 100s of tokens."),
    *example('# PyTorch LSTM demo\ntry:\n    import torch\n    import torch.nn as nn\n\n    lstm = nn.LSTM(input_size=10, hidden_size=20, num_layers=1, batch_first=True)\n\n    # Simulate batch of 4 sequences, each 8 tokens long, 10-dim embeddings\n    x = torch.randn(4, 8, 10)\n    output, (h_n, c_n) = lstm(x)\n\n    print("Input shape  :", x.shape)\n    print("Output shape :", output.shape)   # (batch, seq, hidden)\n    print("h_n shape    :", h_n.shape)       # final hidden state\n    print("c_n shape    :", c_n.shape)       # cell state\nexcept ImportError:\n    print("pip install torch")'),
    DIVIDER,

    section(4, "Text classification with LSTM",
        "A minimal working LSTM text classifier with PyTorch."),
    *example('try:\n    import torch, torch.nn as nn\n    import numpy as np\n\n    # Toy dataset: positive/negative sentences\n    data = [\n        (["i", "love", "this", "product"], 1),\n        (["great", "quality", "amazing"], 1),\n        (["fantastic", "recommend", "love"], 1),\n        (["terrible", "hate", "awful"], 0),\n        (["bad", "disappointing", "terrible"], 0),\n        (["worst", "ever", "awful", "bad"], 0),\n    ]\n\n    # Build vocabulary\n    vocab = {w: i+1 for i, w in enumerate(set(w for ws, _ in data for w in ws))}\n    vocab["<PAD>"] = 0\n\n    def encode(tokens, max_len=6):\n        ids = [vocab.get(t, 0) for t in tokens]\n        return ids + [0]*(max_len - len(ids))\n\n    X = torch.tensor([encode(ws) for ws, _ in data])\n    y = torch.tensor([label for _, label in data], dtype=torch.float)\n\n    # LSTM model\n    class SentimentLSTM(nn.Module):\n        def __init__(self):\n            super().__init__()\n            self.emb  = nn.Embedding(len(vocab)+1, 8, padding_idx=0)\n            self.lstm = nn.LSTM(8, 16, batch_first=True)\n            self.fc   = nn.Linear(16, 1)\n        def forward(self, x):\n            emb = self.emb(x)\n            _, (h, _) = self.lstm(emb)\n            return torch.sigmoid(self.fc(h[-1])).squeeze()\n\n    model_lstm = SentimentLSTM()\n    opt = torch.optim.Adam(model_lstm.parameters(), lr=0.01)\n    loss_fn = nn.BCELoss()\n\n    for epoch in range(50):\n        pred = model_lstm(X)\n        loss = loss_fn(pred, y)\n        opt.zero_grad(); loss.backward(); opt.step()\n\n    with torch.no_grad():\n        preds = (model_lstm(X) > 0.5).int()\n        print("Training accuracy:", (preds == y.int()).float().mean().item())\nexcept ImportError:\n    print("pip install torch")'),
    DIVIDER,

    section(5, "RNN vs LSTM vs Transformer — when to use what",
        "| Model | Strength | Use when |\n"
        "|-------|---------|----------|\n"
        "| RNN | Simple, fast | Very short sequences, toy problems |\n"
        "| LSTM/GRU | Handles long-range deps | Sequence labelling, time series |\n"
        "| Transformer/BERT | Best quality, parallel | Classification, QA, NLU at scale |\n\n"
        "In 2024, **Transformers have replaced LSTMs** for most NLP tasks.  \n"
        "LSTMs are still used in time series, on-device models, and edge deployments."),
    *example('# Summary: when is each appropriate?\nprint("RNN        : Simple short sequences, < 20 tokens")\nprint("LSTM/GRU   : Long sequences, sequence labelling, NER")\nprint("Transformer: Everything else — classification, QA, generation")'),

    tricks([
        "GRU (Gated Recurrent Unit) is like a simpler LSTM — fewer parameters, similar performance.",
        "`batch_first=True` in PyTorch LSTM — input shape `(batch, seq, features)` instead of `(seq, batch, features)`.",
        "Bidirectional LSTM: reads sequence forward AND backward — better for classification.",
        "Pre-train word embeddings with Word2Vec/GloVe, then freeze or fine-tune in LSTM.",
    ]),

    facts([
        "LSTM was invented by Hochreiter and Schmidhuber in 1997.",
        "Before Transformers (2017), LSTMs were state-of-the-art for translation, summarisation, and NLU.",
        "The vanishing gradient problem: gradients become exponentially small during backprop through long sequences.",
        "GRU (2014) is a simplified LSTM with 2 gates instead of 3 — often performs comparably.",
    ]),

    pitfalls([
        "LSTMs are sequential — cannot be parallelised like Transformers. Much slower to train.",
        "Padding and masking: variable-length sequences need padding + `pack_padded_sequence`.",
        "LSTMs overfit on small datasets — use Transformers with pre-training for small data.",
        "Bidirectional LSTM doubles hidden size — account for this in the FC layer.",
    ]),

    *practice(
        warmup=[
            "Create a PyTorch LSTM layer with input=10, hidden=32. Run a (batch=2, seq=5, feat=10) tensor through it.",
            "Print the shapes of output, h_n, and c_n.",
            "Describe in words what the forget gate, input gate, and output gate do.",
        ],
        core=[
            "Extend the toy sentiment LSTM to use a pre-built embedding layer with a vocabulary of 100 words.",
            "Add a second LSTM layer (`num_layers=2`) and train again — does accuracy change?",
            "Implement a bidirectional LSTM and compare to unidirectional.",
            "Add dropout to the LSTM (`dropout=0.3`) and explain when it helps.",
        ],
        challenge=[
            "Build a character-level LSTM that predicts the next character — train on a short text.",
            "Implement sequence labelling (NER-style): given word → output tag (O, B-PER, I-PER) with LSTM.",
            "Compare LSTM vs Naive Bayes + TF-IDF on the same text classification task.",
        ],
    ),
    solutions("""import torch, torch.nn as nn

lstm = nn.LSTM(input_size=10, hidden_size=32, num_layers=1, batch_first=True)
x = torch.randn(2, 5, 10)
out, (h, c) = lstm(x)
print('output:', out.shape, 'h_n:', h.shape, 'c_n:', c.shape)

# Bidirectional LSTM
bilstm = nn.LSTM(10, 16, batch_first=True, bidirectional=True)
out2, (h2, c2) = bilstm(x)
print('bidir output:', out2.shape)  # hidden*2 = 32

# Two-layer LSTM
lstm2 = nn.LSTM(10, 16, num_layers=2, batch_first=True, dropout=0.3)
out3, _ = lstm2(x)
print('2-layer output:', out3.shape)

# Sentiment training (same as section 4, abbreviated)
data = [
    (["love","great","amazing"], 1), (["fantastic","excellent","perfect"], 1),
    (["terrible","hate","awful"], 0), (["worst","bad","disappointing"], 0),
]
vocab = {w:i+1 for i,w in enumerate(set(w for ws,_ in data for w in ws))}
vocab["<PAD>"] = 0
def encode(ws, ml=4): ids=[vocab.get(w,0) for w in ws]; return ids+[0]*(ml-len(ids))
X = torch.tensor([encode(ws) for ws,_ in data])
y = torch.tensor([l for _,l in data], dtype=torch.float)

class SentLSTM(nn.Module):
    def __init__(self):
        super().__init__()
        self.emb=nn.Embedding(len(vocab)+1,8,padding_idx=0)
        self.lstm=nn.LSTM(8,16,batch_first=True,bidirectional=True)
        self.fc=nn.Linear(32,1)
    def forward(self,x):
        e=self.emb(x)
        _,(h,_)=self.lstm(e)
        h_cat=torch.cat([h[0],h[1]],dim=1)
        return torch.sigmoid(self.fc(h_cat)).squeeze()

m=SentLSTM(); opt=torch.optim.Adam(m.parameters(),lr=0.01); loss_fn=nn.BCELoss()
for _ in range(100):
    p=m(X); l=loss_fn(p,y); opt.zero_grad(); l.backward(); opt.step()
with torch.no_grad():
    print('acc:', (m(X)>0.5).int().eq(y.int()).float().mean().item())
"""),

    quiz([
        ("What problem does LSTM solve over vanilla RNN?", "Vanishing gradient — LSTM gates allow gradients to flow over long distances."),
        ("What are the 3 LSTM gates?", "Forget gate, input gate, output gate."),
        ("Why are Transformers preferred over LSTMs today?", "Transformers parallelise training and capture global context; LSTMs are sequential."),
        ("`batch_first=True` means?", "Input tensor shape is (batch, sequence, features) instead of (sequence, batch, features)."),
    ]),

    recap([
        "RNNs process sequences left-to-right with hidden state — suffer from vanishing gradients.",
        "LSTMs add gates to control memory — can remember context over 100s of tokens.",
        "GRU is a simpler LSTM alternative — fewer parameters, similar performance.",
        "In 2024, Transformers dominate NLP — use LSTMs only for edge/time-series use cases.",
    ]),

    next_lesson("15", "Transformers and BERT"),
])

print(f"\nNLP Part 2 (lessons 08-14) built in {ROOT.resolve()}")
