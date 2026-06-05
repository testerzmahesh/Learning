"""Machine Learning notebooks Part 2 — lessons 08-14 (core algorithms)."""
from _ml_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, ROOT,
)

# =============================================================================
# 08 — KNN
# =============================================================================
build_notebook("08_KNN.ipynb", [
    banner("08", "K-Nearest Neighbours",
           "The simplest ML algorithm: classify by majority vote of your nearest neighbours.",
           learn=[
               "The KNN prediction algorithm",
               "Distance metrics: Euclidean, Manhattan, Minkowski",
               "Choosing `k` and avoiding the curse of dimensionality",
               "`KNeighborsClassifier` and `KNeighborsRegressor`",
               "Pros, cons, and when to use KNN",
           ],
           prereq=["Data Preparation"]),
    DIVIDER,

    section(1, "How KNN works",
        "Given a new sample x:\n"
        "1. Compute distance from x to every training point\n"
        "2. Find the k nearest training points\n"
        "3. **Classification**: majority vote; **Regression**: average\n\n"
        "KNN is a **lazy learner** — no training phase, all computation at prediction time."),
    *example('''import numpy as np

def knn_classify(X_train, y_train, x_new, k=3):
    """Manual KNN classifier."""
    dists = np.linalg.norm(X_train - x_new, axis=1)
    nn_idx = np.argsort(dists)[:k]
    nn_labels = y_train[nn_idx]
    values, counts = np.unique(nn_labels, return_counts=True)
    return values[np.argmax(counts)]

from sklearn.datasets import load_iris
X, y = load_iris(return_X_y=True)

# Classify the first test sample manually
x_test = X[100]
manual_pred = knn_classify(X[:100], y[:100], x_test, k=5)
print(f"Manual KNN pred: {manual_pred}  (true: {y[100]})")'''),
    DIVIDER,

    section(2, "KNeighborsClassifier",
        "Key parameters: `n_neighbors` (k), `metric` (distance), `weights` ('uniform' or 'distance')."),
    *example('''from sklearn.datasets import load_iris
from sklearn.neighbors import KNeighborsClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
import numpy as np

X, y = load_iris(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

# Try different k values
print("k    train_acc  test_acc")
for k in [1, 3, 5, 7, 11, 21]:
    pipe = Pipeline([("sc", StandardScaler()),
                     ("knn", KNeighborsClassifier(n_neighbors=k))])
    pipe.fit(X_tr, y_tr)
    tr = pipe.score(X_tr, y_tr)
    te = pipe.score(X_te, y_te)
    print(f"{k:3d}  {tr:.3f}      {te:.3f}")'''),
    DIVIDER,

    section(3, "Distance metrics",
        "| Metric | Formula | Notes |\n"
        "|--------|---------|-------|\n"
        "| Euclidean (p=2) | sqrt(Σ(xi-yi)²) | Default, sensitive to scale |\n"
        "| Manhattan (p=1) | Σ|xi-yi| | Robust to outliers |\n"
        "| Minkowski | (Σ|xi-yi|^p)^(1/p) | Generalises both |"),
    *example('''from sklearn.datasets import load_breast_cancer
from sklearn.neighbors import KNeighborsClassifier
from sklearn.model_selection import cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

X, y = load_breast_cancer(return_X_y=True)

for metric, p in [("euclidean",2), ("manhattan",1), ("minkowski_p3",3)]:
    knn = KNeighborsClassifier(n_neighbors=5, metric="minkowski", p=p)
    pipe = Pipeline([("sc", StandardScaler()), ("knn", knn)])
    score = cross_val_score(pipe, X, y, cv=5).mean()
    print(f"{metric:15s}: CV accuracy = {score:.4f}")'''),
    DIVIDER,

    section(4, "Choosing k — the bias-variance tradeoff",
        "- **k=1**: zero training error, high variance (memorises data)\n"
        "- **large k**: smooth boundary, higher bias\n\n"
        "Rule of thumb: try `k = sqrt(n_train)` and fine-tune with CV."),
    *example('''from sklearn.datasets import load_digits
from sklearn.neighbors import KNeighborsClassifier
from sklearn.model_selection import cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
import numpy as np

X, y = load_digits(return_X_y=True)

k_values = range(1, 31)
cv_scores = []
for k in k_values:
    pipe = Pipeline([("sc", StandardScaler()),
                     ("knn", KNeighborsClassifier(n_neighbors=k))])
    cv_scores.append(cross_val_score(pipe, X, y, cv=5).mean())

best_k = k_values[np.argmax(cv_scores)]
print(f"Best k: {best_k}  (CV accuracy: {max(cv_scores):.4f})")
print(f"Recommended sqrt(n): {int(np.sqrt(len(X)))} ")'''),
    DIVIDER,

    section(5, "KNN Regression",
        "Predicts the **average** of the k nearest neighbours' target values."),
    *example('''from sklearn.datasets import load_diabetes
from sklearn.neighbors import KNeighborsRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import r2_score

X, y = load_diabetes(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)

for k in [3, 5, 10, 20]:
    pipe = Pipeline([("sc", StandardScaler()),
                     ("knn", KNeighborsRegressor(n_neighbors=k))])
    pipe.fit(X_tr, y_tr)
    r2 = r2_score(y_te, pipe.predict(X_te))
    print(f"k={k:3d}  R2={r2:.3f}")'''),

    tricks([
        "`weights='distance'` — weight neighbours by inverse distance (closer = more weight).",
        "`algorithm='ball_tree'` or `'kd_tree'` — faster for large datasets; 'auto' selects best.",
        "Always scale features — KNN is purely distance-based, unscaled features dominate.",
        "`n_jobs=-1` — parallel distance computations for prediction.",
        "For imbalanced data, use `weights='distance'` to prevent majority class domination.",
    ]),

    facts([
        "KNN has no explicit training phase — it is a lazy or instance-based learner.",
        "KNN prediction is O(n*d) per sample — very slow for large datasets.",
        "The curse of dimensionality: in high dimensions, all points become equidistant.",
        "KNN is one of the oldest ML algorithms — proposed by Fix and Hodges in 1951.",
    ]),

    pitfalls([
        "KNN is very slow at prediction time — O(n) per sample for brute force search.",
        "Forgetting to scale features is the most common KNN mistake.",
        "k=1 always gives 0 training error — check test accuracy instead.",
        "High-dimensional features break KNN — consider PCA before KNN.",
    ]),

    *practice(
        warmup=[
            "Train KNeighborsClassifier with k=5 on iris — print accuracy.",
            "Compare k=1 vs k=10 training and test accuracy on breast_cancer.",
            "Use `weights='distance'` vs 'uniform' — which is better on iris?",
        ],
        core=[
            "Find the best k from 1 to 30 using 5-fold CV on the digits dataset.",
            "Compare Euclidean vs Manhattan distance on breast_cancer.",
            "Train KNeighborsRegressor on diabetes for k in [1, 3, 5, 10] — compare R².",
            "Show the effect of missing StandardScaler: compare KNN with/without scaling.",
        ],
        challenge=[
            "Implement KNN from scratch using only numpy — predict class for 5 iris test samples.",
            "Plot the decision boundary for KNN with k=1, 5, 15 on a 2D dataset.",
            "Use BallTreee and KDTree algorithms — compare prediction time on a large dataset.",
        ],
    ),
    solutions("""import numpy as np
from sklearn.datasets import load_iris, load_breast_cancer, load_digits, load_diabetes
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import r2_score

# Basic KNN
X,y = load_iris(return_X_y=True)
X_tr,X_te,y_tr,y_te = train_test_split(X,y,test_size=0.2,stratify=y,random_state=42)
pipe = Pipeline([('sc',StandardScaler()),('knn',KNeighborsClassifier(n_neighbors=5))])
pipe.fit(X_tr,y_tr)
print('Iris k=5:', pipe.score(X_te,y_te))

# k=1 vs k=10
Xb,yb = load_breast_cancer(return_X_y=True)
for k in [1,10]:
    pipe = Pipeline([('sc',StandardScaler()),('knn',KNeighborsClassifier(n_neighbors=k))])
    pipe.fit(*train_test_split(Xb,yb,test_size=0.2,random_state=42)[:2])
    print(f'k={k}: test={pipe.score(*train_test_split(Xb,yb,test_size=0.2,random_state=42)[2:]):.3f}')

# Best k via CV on digits
Xd,yd = load_digits(return_X_y=True)
cv_scores = [cross_val_score(Pipeline([('sc',StandardScaler()),
             ('knn',KNeighborsClassifier(n_neighbors=k))]),Xd,yd,cv=5).mean()
             for k in range(1,31)]
best_k = np.argmax(cv_scores)+1
print(f'Best k={best_k}  CV acc={max(cv_scores):.4f}')

# KNN regression
X,y = load_diabetes(return_X_y=True)
X_tr,X_te,y_tr,y_te = train_test_split(X,y,test_size=0.2,random_state=42)
for k in [1,3,5,10]:
    pipe = Pipeline([('sc',StandardScaler()),('knn',KNeighborsRegressor(n_neighbors=k))])
    pipe.fit(X_tr,y_tr)
    print(f'k={k}: R2={r2_score(y_te,pipe.predict(X_te)):.3f}')

# KNN from scratch
def knn_pred(Xtr, ytr, Xte, k=5):
    preds = []
    for x in Xte:
        dists = np.linalg.norm(Xtr - x, axis=1)
        nn = ytr[np.argsort(dists)[:k]]
        vals, cnts = np.unique(nn, return_counts=True)
        preds.append(vals[cnts.argmax()])
    return np.array(preds)

Xi,yi = load_iris(return_X_y=True)
print('Manual KNN:', (knn_pred(Xi[:100],yi[:100],Xi[100:105],k=5)==yi[100:105]).mean())
"""),

    quiz([
        ("Why is KNN called a lazy learner?", "It does no training — all computation happens at prediction time by scanning training data."),
        ("Why must you scale features for KNN?", "KNN uses distances — large-scale features will dominate the distance calculation."),
        ("What happens with k=1?", "Memorises training data — 0 training error but typically high test error (overfitting)."),
        ("Curse of dimensionality?", "In high dimensions, all points become approximately equidistant — KNN breaks down."),
    ]),

    recap([
        "KNN: find k nearest training points, predict by majority vote (class) or average (regression).",
        "Always scale features — KNN is distance-based.",
        "Tune k with cross-validation: k=1 overfits, large k underfits.",
        "KNN is slow at prediction (O(n)) — not suitable for very large datasets.",
    ]),

    next_lesson("09", "Naive Bayes"),
])


# =============================================================================
# 09 — Naive Bayes
# =============================================================================
build_notebook("09_Naive_Bayes.ipynb", [
    banner("09", "Naive Bayes",
           "Probabilistic classification based on Bayes' theorem — fast, simple, surprisingly effective.",
           learn=[
               "Bayes' theorem and posterior probability",
               "The naive independence assumption",
               "`GaussianNB`, `MultinomialNB`, `BernoulliNB`",
               "Naive Bayes for text classification",
               "When naive Bayes outperforms complex models",
           ],
           prereq=["Introduction"]),
    DIVIDER,

    section(1, "Bayes' theorem",
        "**Bayes' theorem**: `P(class|features) ∝ P(features|class) × P(class)`  \n\n"
        "- `P(class|features)` — **posterior** (what we want)\n"
        "- `P(features|class)` — **likelihood** (feature distribution per class)\n"
        "- `P(class)` — **prior** (class frequency)\n\n"
        "**Naive assumption**: features are conditionally independent given the class."),
    *example('''import numpy as np

# Manual Naive Bayes for 1 feature
# Training data: 5 spam, 5 ham emails with word count "free"
free_spam = [3, 5, 4, 6, 2]   # "free" count in spam
free_ham  = [0, 1, 0, 2, 0]   # "free" count in ham

# Gaussian likelihood: estimate mean and std per class
mu_spam, std_spam = np.mean(free_spam), np.std(free_spam)
mu_ham,  std_ham  = np.mean(free_ham),  np.std(free_ham)

def gaussian_likelihood(x, mu, std):
    return np.exp(-0.5 * ((x-mu)/std)**2) / (std * np.sqrt(2*np.pi))

# Predict for new email with "free" count = 4
x_new = 4
p_spam = gaussian_likelihood(x_new, mu_spam, std_spam) * 0.5   # 50/50 prior
p_ham  = gaussian_likelihood(x_new, mu_ham,  std_ham)  * 0.5

print(f"P(spam|free=4): {p_spam/(p_spam+p_ham):.3f}")
print(f"P(ham |free=4): {p_ham /(p_spam+p_ham):.3f}")'''),
    DIVIDER,

    section(2, "GaussianNB — continuous features",
        "Assumes each feature is normally distributed within each class."),
    *example('''from sklearn.datasets import load_iris
from sklearn.naive_bayes import GaussianNB
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import classification_report

X, y = load_iris(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

gnb = GaussianNB()
gnb.fit(X_tr, y_tr)

print(f"Test accuracy: {gnb.score(X_te, y_te):.3f}")
print(f"CV accuracy  : {cross_val_score(gnb, X, y, cv=5).mean():.3f}")
print("\\nClass priors:", gnb.class_prior_.round(3))
print("Feature means (class 0):", gnb.theta_[0].round(3))'''),
    DIVIDER,

    section(3, "MultinomialNB — text classification",
        "Works with discrete counts (word frequencies).  \n"
        "`alpha` is the Laplace smoothing parameter (avoids zero probabilities)."),
    *example('''from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.model_selection import cross_val_score
import numpy as np

# Tiny text corpus
texts = [
    "buy cheap pills free offer",
    "win prize money click now",
    "free credit card limited offer",
    "meeting tomorrow at 3pm",
    "please review the report",
    "lunch plans for friday",
    "buy tickets for concert",
    "conference call rescheduled",
]
labels = [1,1,1,0,0,0,0,0]  # 1=spam, 0=ham

pipe = Pipeline([
    ("vect", CountVectorizer()),
    ("clf",  MultinomialNB(alpha=1.0)),
])
pipe.fit(texts, labels)

tests = ["free money offer", "meeting cancelled today"]
for t, p in zip(tests, pipe.predict(tests)):
    print(f"[{'SPAM' if p else 'HAM '}] {t}")'''),
    DIVIDER,

    section(4, "BernoulliNB — binary features",
        "Works with binary features (feature present/absent).  \n"
        "Useful when features are binary indicators (e.g., does this word appear at all?)."),
    *example('''from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import BernoulliNB, MultinomialNB
from sklearn.datasets import fetch_20newsgroups
from sklearn.pipeline import Pipeline
from sklearn.model_selection import cross_val_score

# Compare Multinomial vs Bernoulli on 20 newsgroups (2 categories)
cats = ["sci.med", "rec.sport.baseball"]
data = fetch_20newsgroups(subset="all", categories=cats,
                          remove=("headers","footers","quotes"))

for name, clf in [("MultinomialNB", MultinomialNB()),
                   ("BernoulliNB",   BernoulliNB())]:
    pipe = Pipeline([("vect", CountVectorizer(max_features=5000)), ("clf", clf)])
    score = cross_val_score(pipe, data.data, data.target, cv=5).mean()
    print(f"{name:15s}: CV accuracy = {score:.4f}")'''),
    DIVIDER,

    section(5, "Comparing Naive Bayes variants",
        "| Variant | Input type | Use case |\n"
        "|---------|-----------|----------|\n"
        "| `GaussianNB` | Continuous | Iris, sensor data, real-valued features |\n"
        "| `MultinomialNB` | Integer counts ≥ 0 | Word counts, TF-IDF |\n"
        "| `BernoulliNB` | Binary (0/1) | Word presence/absence |\n"
        "| `ComplementNB` | Integer counts | Imbalanced text classification |"),
    *example('''from sklearn.datasets import load_iris, load_breast_cancer
from sklearn.naive_bayes import GaussianNB
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.model_selection import cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

X, y = load_breast_cancer(return_X_y=True)

results = {
    "GaussianNB":          GaussianNB(),
    "LogisticRegression":  Pipeline([("sc",StandardScaler()),("lr",LogisticRegression(max_iter=500))]),
    "RandomForest":        RandomForestClassifier(n_estimators=100, random_state=42),
    "SVC":                 Pipeline([("sc",StandardScaler()),("svc",SVC())]),
}

print(f"{'Model':25s}  CV accuracy")
for name, clf in results.items():
    score = cross_val_score(clf, X, y, cv=5).mean()
    print(f"{name:25s}: {score:.4f}")'''),

    tricks([
        "`var_smoothing` in GaussianNB (default 1e-9) — add small variance to prevent zero likelihood.",
        "`alpha=1.0` in MultinomialNB — Laplace smoothing, prevents zero probability for unseen words.",
        "`class_prior=None` — let NB estimate from data; or pass custom priors.",
        "MultinomialNB works directly with TF-IDF (non-negative values) or raw counts.",
        "GaussianNB is extremely fast — good baseline for high-dimensional sensor data.",
    ]),

    facts([
        "Naive Bayes is called 'naive' because the feature independence assumption is almost always wrong.",
        "Despite the wrong assumption, NB often outperforms complex models on text classification.",
        "Spam filters in the 1990s were built with Naive Bayes — still used today.",
        "GaussianNB has O(n*d) training and O(d) prediction — one of the fastest algorithms.",
    ]),

    pitfalls([
        "MultinomialNB requires non-negative features — doesn't work with TF-IDF if values are negative.",
        "Zero-frequency problem: if a word never appears in class spam, P(spam)=0. Fix: `alpha > 0`.",
        "GaussianNB assumes normal distribution per feature — breaks for skewed distributions.",
        "Don't use NB for correlated features — the independence assumption will hurt badly.",
    ]),

    *practice(
        warmup=[
            "Train GaussianNB on iris — print accuracy and class priors.",
            "Build a MultinomialNB text classifier on 8 labelled sentences.",
            "Print the log-probabilities from GaussianNB for 3 test samples.",
        ],
        core=[
            "Compare GaussianNB vs LogisticRegression vs SVC on breast_cancer (CV).",
            "Train MultinomialNB on 20newsgroups (2 categories) — print accuracy.",
            "Compare MultinomialNB vs BernoulliNB on 20newsgroups.",
            "Use `predict_proba` from GaussianNB — identify the most uncertain predictions.",
        ],
        challenge=[
            "Implement GaussianNB from scratch: estimate mu/sigma per class, compute posterior.",
            "Tune `alpha` for MultinomialNB on 20newsgroups with cross-validation.",
            "Build a spam classifier: train on custom 20 examples, test on 5 new messages.",
        ],
    ),
    solutions("""import numpy as np
from sklearn.datasets import load_iris, load_breast_cancer
from sklearn.datasets import fetch_20newsgroups
from sklearn.naive_bayes import GaussianNB, MultinomialNB, BernoulliNB
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler

# GaussianNB on iris
X,y = load_iris(return_X_y=True)
X_tr,X_te,y_tr,y_te = train_test_split(X,y,test_size=0.2,stratify=y,random_state=42)
gnb = GaussianNB()
gnb.fit(X_tr,y_tr)
print('GNB iris:', gnb.score(X_te,y_te))
print('Priors:', gnb.class_prior_)

# Compare classifiers on breast cancer
Xb,yb = load_breast_cancer(return_X_y=True)
for name, clf in [
    ('GaussianNB', GaussianNB()),
    ('LogReg', Pipeline([('sc',StandardScaler()),('lr',LogisticRegression(max_iter=500))])),
    ('RF', RandomForestClassifier(n_estimators=100,random_state=42)),
    ('SVC', Pipeline([('sc',StandardScaler()),('svc',SVC())])),
]:
    score = cross_val_score(clf, Xb, yb, cv=5).mean()
    print(f'{name:15s}: {score:.4f}')

# MultinomialNB on 20newsgroups
cats = ['sci.med','rec.sport.baseball']
data = fetch_20newsgroups(subset='all',categories=cats,remove=('headers','footers','quotes'))
for name, clf in [('Multinomial',MultinomialNB()),('Bernoulli',BernoulliNB())]:
    pipe = Pipeline([('vect',CountVectorizer(max_features=5000)),('clf',clf)])
    score = cross_val_score(pipe, data.data, data.target, cv=5).mean()
    print(f'{name}: {score:.4f}')

# alpha tuning
for alpha in [0.01,0.1,1.0,5.0]:
    pipe = Pipeline([('vect',CountVectorizer()),('clf',MultinomialNB(alpha=alpha))])
    score = cross_val_score(pipe,data.data,data.target,cv=5).mean()
    print(f'alpha={alpha}: {score:.4f}')
"""),

    quiz([
        ("What is the naive assumption in Naive Bayes?", "Features are conditionally independent given the class label."),
        ("MultinomialNB vs BernoulliNB?", "Multinomial: feature counts (how many times a word appears). Bernoulli: binary (did the word appear?)."),
        ("What is Laplace smoothing (alpha)?", "Add alpha pseudo-counts to avoid zero probabilities for unseen feature-class combinations."),
        ("When does GaussianNB work well?", "When features are approximately normally distributed and relatively independent."),
    ]),

    recap([
        "Naive Bayes: `P(class|X) ∝ P(X|class) × P(class)` — multiply likelihoods (naive independence).",
        "GaussianNB: continuous features; MultinomialNB: word counts; BernoulliNB: binary.",
        "`alpha > 0` (Laplace smoothing) is essential for text classifiers.",
        "NB is fast, interpretable, and a strong baseline — especially for text.",
    ]),

    next_lesson("10", "Clustering"),
])


# =============================================================================
# 10 — Clustering
# =============================================================================
build_notebook("10_Clustering.ipynb", [
    banner("10", "Clustering",
           "Find hidden structure in unlabelled data — group similar samples together.",
           learn=[
               "K-Means: centroid-based clustering",
               "Elbow method and silhouette score for choosing k",
               "DBSCAN: density-based clustering",
               "Evaluating clusters without labels",
               "Real-world applications of clustering",
           ],
           prereq=["Data Preparation"]),
    DIVIDER,

    section(1, "K-Means",
        "K-Means algorithm:\n"
        "1. Initialise k centroids randomly\n"
        "2. Assign each point to the nearest centroid\n"
        "3. Recompute centroids as cluster means\n"
        "4. Repeat until convergence\n\n"
        "Minimises **inertia** (sum of squared distances to nearest centroid)."),
    *example('''from sklearn.datasets import make_blobs
from sklearn.cluster import KMeans
import numpy as np

X, y_true = make_blobs(n_samples=300, centers=4, cluster_std=0.8, random_state=42)

km = KMeans(n_clusters=4, random_state=42, n_init=10)
km.fit(X)

print(f"Labels (first 10): {km.labels_[:10]}")
print(f"Inertia          : {km.inertia_:.2f}")
print(f"Centroids shape  : {km.cluster_centers_.shape}")
print(f"Iterations       : {km.n_iter_}")'''),
    DIVIDER,

    section(2, "Elbow method — choosing k",
        "Plot inertia vs k — look for the 'elbow' (point of diminishing returns)."),
    *example('''from sklearn.datasets import make_blobs
from sklearn.cluster import KMeans
import numpy as np

X, _ = make_blobs(n_samples=300, centers=4, cluster_std=0.8, random_state=42)

inertias = []
k_range = range(1, 11)
for k in k_range:
    km = KMeans(n_clusters=k, random_state=42, n_init=10)
    km.fit(X)
    inertias.append(km.inertia_)

print("k  | Inertia    | Drop")
for i, (k, inn) in enumerate(zip(k_range, inertias)):
    drop = inertias[i-1] - inn if i > 0 else 0
    print(f"{k:2d} | {inn:10.2f} | {drop:10.2f}")
print("-> Elbow at k=4 (largest drop ends)")'''),
    DIVIDER,

    section(3, "Silhouette score",
        "Silhouette score per sample: `s = (b - a) / max(a, b)`  \n\n"
        "- `a` = mean distance to same-cluster points  \n"
        "- `b` = mean distance to nearest other cluster  \n"
        "- Range: -1 (wrong cluster) to +1 (well clustered), 0 = boundary"),
    *example('''from sklearn.datasets import make_blobs
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
import numpy as np

X, _ = make_blobs(n_samples=300, centers=4, cluster_std=0.8, random_state=42)

print(f"{'k':3s}  {'Inertia':10s}  {'Silhouette':10s}")
for k in range(2, 9):
    km = KMeans(n_clusters=k, random_state=42, n_init=10)
    labels = km.fit_predict(X)
    sil = silhouette_score(X, labels)
    print(f"{k:3d}  {km.inertia_:10.2f}  {sil:10.4f}")'''),
    DIVIDER,

    section(4, "DBSCAN — density-based clustering",
        "DBSCAN (Density-Based Spatial Clustering of Applications with Noise):\n\n"
        "- Groups points that are closely packed together\n"
        "- Marks outliers as noise (label = -1)\n"
        "- **No need to specify k** — discovers the number of clusters\n"
        "- Key params: `eps` (neighbourhood radius), `min_samples` (core point threshold)"),
    *example('''from sklearn.datasets import make_moons
from sklearn.cluster import DBSCAN, KMeans
import numpy as np

X, _ = make_moons(n_samples=200, noise=0.05, random_state=42)

# K-Means fails on non-convex shapes
km = KMeans(n_clusters=2, random_state=42, n_init=10)
km_labels = km.fit_predict(X)

# DBSCAN handles non-convex clusters
db = DBSCAN(eps=0.3, min_samples=5)
db_labels = db.fit_predict(X)

print(f"K-Means clusters found: {len(set(km_labels))}")
print(f"DBSCAN clusters found : {len(set(db_labels)) - (1 if -1 in db_labels else 0)}")
print(f"DBSCAN noise points   : {(db_labels == -1).sum()}")'''),
    DIVIDER,

    section(5, "Clustering on real data",
        "Apply clustering to the digits dataset — cluster images of handwritten digits."),
    *example('''from sklearn.datasets import load_digits
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score
import numpy as np

X, y = load_digits(return_X_y=True)

# Reduce dimensionality for faster clustering
pca = PCA(n_components=50, random_state=42)
X_pca = pca.fit_transform(X)

km = KMeans(n_clusters=10, random_state=42, n_init=10)
labels = km.fit_predict(X_pca)

ari = adjusted_rand_score(y, labels)
print(f"Adjusted Rand Index: {ari:.3f}  (1=perfect, 0=random)")
print(f"Silhouette score   : {0:.3f}")  # placeholder
# note: ARI > 0.5 is quite good for unsupervised clustering'''),

    tricks([
        "`KMeans(n_init=10)` — run 10 times with different seeds, keep the best result.",
        "`KMeans(init='k-means++')` (default) — smart initialisation, avoids bad starts.",
        "`km.fit_predict(X)` — fit and return labels in one step.",
        "DBSCAN `eps` selection: use k-distance graph — find the elbow at k=min_samples.",
        "`adjusted_rand_score` and `adjusted_mutual_info_score` — evaluate clustering against ground truth.",
    ]),

    facts([
        "K-Means is guaranteed to converge but not to the global optimum.",
        "DBSCAN was introduced by Ester et al. in 1996 and won the SIGKDD test of time award.",
        "K-Means assumes spherical, equal-size clusters — fails on elongated or non-convex shapes.",
        "K-Means++ initialisation (Arthur & Vassilvitskii, 2007) speeds up convergence significantly.",
    ]),

    pitfalls([
        "K-Means requires you to choose k — use elbow + silhouette to guide the choice.",
        "K-Means is sensitive to outliers — one bad centroid can ruin a cluster.",
        "DBSCAN is sensitive to `eps` and `min_samples` — requires tuning for each dataset.",
        "Clustering metrics without labels (inertia, silhouette) don't tell you if clusters are meaningful.",
    ]),

    *practice(
        warmup=[
            "Cluster make_blobs(centers=3) with KMeans(k=3) — print inertia and silhouette score.",
            "Run the elbow method for k=1 to 10 on a 4-cluster dataset.",
            "Apply DBSCAN to make_moons — print number of clusters and noise points.",
        ],
        core=[
            "Find the best k for digits dataset using silhouette score (k from 5 to 15).",
            "Compare KMeans vs DBSCAN on make_moons dataset.",
            "Cluster iris (ignoring labels) with k=3 and compute adjusted_rand_score.",
            "Use PCA(50) before KMeans on digits — compare ARI with and without PCA.",
        ],
        challenge=[
            "Implement K-Means from scratch: random init, assign, update centroids, 100 iterations.",
            "Use `SpectralClustering` on make_circles — compare to KMeans.",
            "Build a customer segmentation: cluster a synthetic customer dataset and describe each cluster.",
        ],
    ),
    solutions("""import numpy as np
from sklearn.datasets import make_blobs, make_moons, load_digits, load_iris
from sklearn.cluster import KMeans, DBSCAN
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score, adjusted_rand_score

# KMeans on blobs
X, _ = make_blobs(n_samples=300, centers=3, random_state=42)
km = KMeans(n_clusters=3, random_state=42, n_init=10)
labels = km.fit_predict(X)
print('Inertia:', km.inertia_)
print('Silhouette:', silhouette_score(X, labels).round(4))

# Elbow method
X4, _ = make_blobs(n_samples=300, centers=4, random_state=42)
inergs = [KMeans(n_clusters=k, random_state=42, n_init=10).fit(X4).inertia_ for k in range(1,11)]
for k,i in enumerate(inergs,1): print(f'k={k}: {i:.1f}')

# DBSCAN on moons
Xm, _ = make_moons(n_samples=200, noise=0.05, random_state=42)
db = DBSCAN(eps=0.3, min_samples=5)
db_labels = db.fit_predict(Xm)
n_clusters = len(set(db_labels)) - (1 if -1 in db_labels else 0)
print('DBSCAN clusters:', n_clusters, 'noise:', (db_labels==-1).sum())

# Iris clustering
Xi, yi = load_iris(return_X_y=True)
km3 = KMeans(n_clusters=3, random_state=42, n_init=10)
labels3 = km3.fit_predict(Xi)
print('Iris ARI:', adjusted_rand_score(yi, labels3).round(4))

# Digits with PCA
Xd, yd = load_digits(return_X_y=True)
pca = PCA(n_components=50, random_state=42)
Xd_pca = pca.fit_transform(Xd)
best_k, best_sil = 10, -1
for k in range(5,16):
    km = KMeans(n_clusters=k, random_state=42, n_init=5)
    lbs = km.fit_predict(Xd_pca)
    sil = silhouette_score(Xd_pca, lbs)
    if sil > best_sil: best_k, best_sil = k, sil
print(f'Best k for digits: {best_k}  sil={best_sil:.4f}')
"""),

    quiz([
        ("What does KMeans minimise?", "Inertia — the sum of squared distances from each point to its assigned centroid."),
        ("What does DBSCAN label as -1?", "Noise points — samples that don't belong to any dense cluster."),
        ("Silhouette score range?", "-1 to 1 — higher is better; 0 means on the boundary between two clusters."),
        ("KMeans vs DBSCAN for non-convex clusters?", "KMeans fails on non-convex (moon, circle) shapes; DBSCAN handles them naturally."),
    ]),

    recap([
        "K-Means: assign to nearest centroid, update centroids — minimises inertia.",
        "Elbow + silhouette score — choose k where both agree.",
        "DBSCAN: density-based, auto-discovers k, handles noise and non-convex shapes.",
        "Without labels: use silhouette or ARI (if some labels known); always visualise.",
    ]),

    next_lesson("11", "Dimensionality Reduction"),
])


# =============================================================================
# 11 — Dimensionality Reduction
# =============================================================================
build_notebook("11_Dimensionality_Reduction.ipynb", [
    banner("11", "Dimensionality Reduction",
           "Compress high-dimensional data while preserving the most important information.",
           learn=[
               "The curse of dimensionality",
               "PCA: principal components and explained variance",
               "Choosing the number of components",
               "t-SNE for 2D visualisation",
               "PCA as preprocessing for downstream models",
           ],
           prereq=["Data Preparation"]),
    DIVIDER,

    section(1, "The curse of dimensionality",
        "As dimensions increase:\n"
        "- Distance metrics become meaningless (all distances converge)\n"
        "- Data becomes sparse — exponentially more samples needed\n"
        "- Algorithms slow down and overfit\n\n"
        "**Solution**: reduce to the most informative dimensions."),
    *example('''import numpy as np

# Demonstrate curse: in high dims, distances become similar
rng = np.random.default_rng(42)

for d in [2, 10, 50, 100, 500]:
    pts = rng.standard_normal((100, d))
    # Distance from origin to all 100 points
    dists = np.linalg.norm(pts, axis=1)
    print(f"d={d:4d}  mean_dist={dists.mean():.2f}  std={dists.std():.2f}  "
          f"cv={dists.std()/dists.mean():.3f}  (lower cv = more similar dists)")'''),
    DIVIDER,

    section(2, "PCA — Principal Component Analysis",
        "PCA finds the directions of **maximum variance** in the data:  \n\n"
        "1. Standardise the data\n"
        "2. Compute covariance matrix\n"
        "3. Find eigenvectors (principal components) and eigenvalues (variance)\n"
        "4. Project data onto the top k components"),
    *example('''from sklearn.datasets import load_digits
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
import numpy as np

X, y = load_digits(return_X_y=True)
print(f"Original shape: {X.shape}")

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

pca = PCA(n_components=50, random_state=42)
X_pca = pca.fit_transform(X_scaled)
print(f"Reduced shape : {X_pca.shape}")
print(f"Variance explained (50 components): "
      f"{pca.explained_variance_ratio_.sum():.3f}")'''),
    DIVIDER,

    section(3, "Choosing the number of components",
        "Plot cumulative explained variance — choose k where curve flattens (>95%)."),
    *example('''from sklearn.datasets import load_digits
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
import numpy as np

X, _ = load_digits(return_X_y=True)
X_s = StandardScaler().fit_transform(X)

pca_full = PCA(random_state=42)
pca_full.fit(X_s)

cumvar = np.cumsum(pca_full.explained_variance_ratio_)

for threshold in [0.80, 0.90, 0.95, 0.99]:
    n_components = (cumvar < threshold).sum() + 1
    print(f"{threshold:.0%} variance explained: {n_components} components "
          f"(from {X.shape[1]})")'''),
    DIVIDER,

    section(4, "t-SNE — 2D visualisation",
        "t-SNE (t-distributed Stochastic Neighbour Embedding) is a non-linear method designed **only** for visualisation.  \n\n"
        "- Preserves local neighbourhood structure\n"
        "- Not suitable for preprocessing (non-deterministic, slow)\n"
        "- Use PCA first to reduce to ~50 dims, then t-SNE to 2D"),
    *example('''from sklearn.datasets import load_digits
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
from sklearn.preprocessing import StandardScaler
import numpy as np

X, y = load_digits(return_X_y=True)
X_s = StandardScaler().fit_transform(X)

# Step 1: PCA to 50 dims (speed up t-SNE)
X_pca = PCA(n_components=50, random_state=42).fit_transform(X_s)

# Step 2: t-SNE to 2D
tsne = TSNE(n_components=2, perplexity=30, random_state=42)
X_2d = tsne.fit_transform(X_pca)

print(f"2D shape: {X_2d.shape}")
# Each class should cluster together
for cls in range(10):
    pts = X_2d[y == cls]
    print(f"Digit {cls}: centroid=({pts[:,0].mean():.1f}, {pts[:,1].mean():.1f})")'''),
    DIVIDER,

    section(5, "PCA as preprocessing",
        "PCA + downstream classifier often improves speed and sometimes accuracy."),
    *example('''from sklearn.datasets import load_digits
from sklearn.decomposition import PCA
from sklearn.svm import SVC
from sklearn.model_selection import cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
import time

X, y = load_digits(return_X_y=True)

# Without PCA
pipe_raw = Pipeline([("sc", StandardScaler()), ("svc", SVC(kernel="rbf"))])

# With PCA (50 components)
pipe_pca = Pipeline([("sc", StandardScaler()),
                     ("pca", PCA(n_components=50, random_state=42)),
                     ("svc", SVC(kernel="rbf"))])

for name, pipe in [("Without PCA", pipe_raw), ("With PCA-50", pipe_pca)]:
    t0 = time.perf_counter()
    score = cross_val_score(pipe, X, y, cv=5).mean()
    elapsed = time.perf_counter() - t0
    print(f"{name:14s}: CV acc={score:.4f}  time={elapsed:.2f}s")'''),

    tricks([
        "`PCA(n_components=0.95)` — automatically select components explaining 95% variance.",
        "Always `StandardScaler` before PCA — PCA is sensitive to feature scale.",
        "`pca.explained_variance_ratio_` — variance explained by each component.",
        "`pca.components_` — the principal component directions (shape: n_components x n_features).",
        "Use `PCA` (not t-SNE) for preprocessing; use t-SNE only for 2D visualisation.",
    ]),

    facts([
        "PCA was invented by Karl Pearson in 1901 — one of the oldest ML techniques.",
        "t-SNE was introduced by van der Maaten and Hinton in 2008.",
        "sklearn PCA uses SVD (Singular Value Decomposition) — more numerically stable than the covariance matrix approach.",
        "TruncatedSVD is PCA for sparse matrices — use it instead of PCA for text TF-IDF data.",
    ]),

    pitfalls([
        "t-SNE is for visualisation only — never use it as a preprocessing step for modelling.",
        "t-SNE is not deterministic and not invertible — different runs give different layouts.",
        "PCA removes information — don't use too few components; verify explained variance.",
        "Forgetting StandardScaler before PCA is the most common mistake.",
    ]),

    *practice(
        warmup=[
            "Apply PCA(n_components=2) to iris after StandardScaler — print explained variance.",
            "Apply PCA(n_components=0.95) to digits — how many components are selected?",
            "Print `explained_variance_ratio_` for the first 5 components of PCA on breast_cancer.",
        ],
        core=[
            "Find the minimum components for 90%, 95%, 99% variance on digits.",
            "Build a Pipeline: StandardScaler + PCA(50) + LogisticRegression on digits — compare accuracy to no-PCA.",
            "Run t-SNE on digits (after PCA to 50) and print the 2D centroid of each digit class.",
            "Use TruncatedSVD on a TF-IDF matrix (from 20newsgroups) — reduce to 100 components.",
        ],
        challenge=[
            "Implement PCA from scratch using numpy's `np.linalg.eig` or `np.linalg.svd`.",
            "Plot explained variance curve and mark the 95% threshold.",
            "Compare LogisticRegression accuracy with PCA(k) for k in [5,10,20,50,full] on digits.",
        ],
    ),
    solutions("""import numpy as np
from sklearn.datasets import load_iris, load_digits, load_breast_cancer
from sklearn.decomposition import PCA, TruncatedSVD
from sklearn.manifold import TSNE
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score

# PCA on iris
Xi,yi = load_iris(return_X_y=True)
sc = StandardScaler()
Xi_s = sc.fit_transform(Xi)
pca2 = PCA(n_components=2)
Xi_2d = pca2.fit_transform(Xi_s)
print('Iris PCA 2D explained var:', pca2.explained_variance_ratio_.sum().round(4))

# PCA auto-95% on digits
Xd,yd = load_digits(return_X_y=True)
Xd_s = StandardScaler().fit_transform(Xd)
pca95 = PCA(n_components=0.95,random_state=42)
pca95.fit(Xd_s)
print('Components for 95% variance:', pca95.n_components_)

# Pipeline PCA + LR comparison
for n_comp in [5,10,20,50,'full']:
    if n_comp == 'full':
        pipe = Pipeline([('sc',StandardScaler()),('lr',LogisticRegression(max_iter=500))])
    else:
        pipe = Pipeline([('sc',StandardScaler()),('pca',PCA(n_components=n_comp,random_state=42)),
                         ('lr',LogisticRegression(max_iter=500))])
    score = cross_val_score(pipe,Xd,yd,cv=5).mean()
    print(f'PCA({n_comp}): {score:.4f}')

# t-SNE
X_pca50 = PCA(n_components=50,random_state=42).fit_transform(Xd_s)
X_2d = TSNE(n_components=2,perplexity=30,random_state=42).fit_transform(X_pca50)
for cls in range(10):
    pts = X_2d[yd==cls]
    print(f'Digit {cls}: ({pts[:,0].mean():.1f},{pts[:,1].mean():.1f})')
"""),

    quiz([
        ("What does PCA(n_components=0.95) do?", "Automatically selects the minimum number of components that explain 95% of variance."),
        ("Can t-SNE be used for preprocessing?", "No — it is not invertible, not deterministic, and doesn't preserve global structure."),
        ("Why StandardScaler before PCA?", "PCA finds directions of maximum variance — unscaled features with large variance will dominate."),
        ("What does explained_variance_ratio_ sum to?", "The fraction of total variance explained by the selected components. All components sum to 1.0."),
    ]),

    recap([
        "PCA finds directions of maximum variance — use for compression and preprocessing.",
        "`PCA(n_components=0.95)` auto-selects components for 95% explained variance.",
        "Always `StandardScaler` before PCA.",
        "t-SNE: only for 2D/3D visualisation — never for ML preprocessing.",
    ]),

    next_lesson("12", "Model Evaluation"),
])


# =============================================================================
# 12 — Model Evaluation
# =============================================================================
build_notebook("12_Model_Evaluation.ipynb", [
    banner("12", "Model Evaluation",
           "Measure your model correctly — avoid overconfident estimates.",
           learn=[
               "Train / validation / test discipline",
               "Cross-validation: k-fold, stratified, leave-one-out",
               "Bias-variance tradeoff",
               "Classification metrics: precision, recall, F1, ROC-AUC",
               "Regression metrics: MSE, MAE, R², RMSE",
           ],
           prereq=["Introduction"]),
    DIVIDER,

    section(1, "Train / val / test split",
        "The golden rule: **the test set is used exactly once** at the end.  \n\n"
        "```\nAll data\n  ├── Training set (60–80%) — fit models\n  ├── Validation set (10–20%) — tune hyperparameters\n  └── Test set (10–20%) — final unbiased estimate\n```\n\n"
        "Cross-validation replaces the explicit validation set."),
    *example('''from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier

X, y = load_breast_cancer(return_X_y=True)

# First split: separate test set
X_trainval, X_test, y_trainval, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)

# Second split: separate validation set from train
X_train, X_val, y_train, y_val = train_test_split(
    X_trainval, y_trainval, test_size=0.2, stratify=y_trainval, random_state=42)

clf = RandomForestClassifier(n_estimators=100, random_state=42)
clf.fit(X_train, y_train)

print(f"Train accuracy     : {clf.score(X_train, y_train):.3f}")
print(f"Validation accuracy: {clf.score(X_val, y_val):.3f}")
print(f"Test accuracy      : {clf.score(X_test, y_test):.3f}")
print(f"Sizes — train:{len(X_train)} val:{len(X_val)} test:{len(X_test)}")'''),
    DIVIDER,

    section(2, "Cross-validation",
        "K-fold CV: split data into k folds, train on k-1, test on 1 — repeat k times.  \n"
        "Result: k scores — report mean ± std."),
    *example('''from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import (cross_val_score, StratifiedKFold,
                                      cross_validate)

X, y = load_breast_cancer(return_X_y=True)
clf = RandomForestClassifier(n_estimators=100, random_state=42)

# Basic CV
scores = cross_val_score(clf, X, y, cv=5, scoring="accuracy")
print(f"5-fold CV: {scores.mean():.4f} +/- {scores.std():.4f}")

# Stratified (preserves class balance in each fold)
skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
scores_strat = cross_val_score(clf, X, y, cv=skf, scoring="f1_macro")
print(f"Stratified 5-fold F1: {scores_strat.mean():.4f}")

# Multiple metrics at once
cv_results = cross_validate(clf, X, y, cv=5,
                             scoring=["accuracy","f1","roc_auc"])
for metric in ["test_accuracy","test_f1","test_roc_auc"]:
    print(f"{metric}: {cv_results[metric].mean():.4f}")'''),
    DIVIDER,

    section(3, "Bias-variance tradeoff",
        "- **High bias** (underfitting): model too simple, high train and test error\n"
        "- **High variance** (overfitting): model too complex, low train error, high test error\n"
        "- **Goal**: find the sweet spot — low error on both"),
    *example('''from sklearn.datasets import load_digits
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import cross_val_score
import numpy as np

X, y = load_digits(return_X_y=True)

print(f"{'depth':6s}  {'train_mean':10s}  {'test_mean':10s}  {'gap':8s}")
for depth in [1, 2, 3, 5, 8, 12, None]:
    clf = DecisionTreeClassifier(max_depth=depth, random_state=42)
    clf.fit(X, y)
    train_score = clf.score(X, y)

    test_scores = cross_val_score(clf, X, y, cv=5)
    test_mean = test_scores.mean()
    print(f"{str(depth):6s}  {train_score:10.4f}  {test_mean:10.4f}  "
          f"{train_score - test_mean:8.4f}")'''),
    DIVIDER,

    section(4, "Classification metrics",
        "| Metric | Formula | When to use |\n"
        "|--------|---------|-------------|\n"
        "| Accuracy | (TP+TN)/(P+N) | Balanced classes |\n"
        "| Precision | TP/(TP+FP) | Cost of false positives is high |\n"
        "| Recall | TP/(TP+FN) | Cost of false negatives is high |\n"
        "| F1 | 2*P*R/(P+R) | Imbalanced classes, balance P & R |\n"
        "| ROC-AUC | area under ROC curve | Ranking/probability quality |"),
    *example('''from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import (classification_report, confusion_matrix,
                              roc_auc_score, precision_recall_curve)
import numpy as np

X, y = load_breast_cancer(return_X_y=True)
X_tr,X_te,y_tr,y_te = train_test_split(X,y,test_size=0.2,stratify=y,random_state=42)
clf = RandomForestClassifier(n_estimators=100,random_state=42)
clf.fit(X_tr,y_tr)

y_pred = clf.predict(X_te)
y_proba = clf.predict_proba(X_te)[:,1]

print(classification_report(y_te, y_pred, target_names=["malignant","benign"]))
print(f"ROC-AUC: {roc_auc_score(y_te, y_proba):.4f}")
print("Confusion matrix:")
print(confusion_matrix(y_te, y_pred))'''),
    DIVIDER,

    section(5, "Regression metrics",
        "Always report multiple metrics — they capture different aspects of error."),
    *example('''from sklearn.datasets import fetch_california_housing
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import numpy as np

X, y = fetch_california_housing(return_X_y=True)
X_tr,X_te,y_tr,y_te = train_test_split(X,y,test_size=0.2,random_state=42)
reg = RandomForestRegressor(n_estimators=100,random_state=42,n_jobs=-1)
reg.fit(X_tr,y_tr)
y_pred = reg.predict(X_te)

mse  = mean_squared_error(y_te, y_pred)
mae  = mean_absolute_error(y_te, y_pred)
r2   = r2_score(y_te, y_pred)
rmse = np.sqrt(mse)
print(f"MSE  : {mse:.4f}")
print(f"RMSE : {rmse:.4f}")
print(f"MAE  : {mae:.4f}")
print(f"R2   : {r2:.4f}")'''),

    tricks([
        "`cross_validate(clf, X, y, scoring=['accuracy','f1','roc_auc'])` — multiple metrics in one CV call.",
        "`StratifiedKFold(shuffle=True, random_state=42)` — always shuffle for reliable estimates.",
        "`roc_auc_score(y, proba)` requires probabilities (predict_proba), not predictions.",
        "`classification_report(zero_division=0)` — suppress warnings for classes with no predictions.",
        "For imbalanced data: use `scoring='f1_macro'` or `'roc_auc'` instead of `'accuracy'`.",
    ]),

    facts([
        "ROC-AUC = 0.5 means the model is no better than random. ROC-AUC = 1.0 is perfect.",
        "Precision and recall have an inverse relationship — improving one usually hurts the other.",
        "R² can be negative if the model is worse than predicting the mean (possible with small test sets).",
        "Leave-One-Out CV (LOOCV) is unbiased but expensive — use only for very small datasets (<100).",
    ]),

    pitfalls([
        "Reporting accuracy on imbalanced datasets is misleading — always check class distribution.",
        "Using the test set for hyperparameter tuning is data leakage — use CV or a validation set.",
        "High CV score with high variance (std > 0.05) means the estimate is unreliable.",
        "Confusion matrix rows=actual, columns=predicted — double-check this every time.",
    ]),

    *practice(
        warmup=[
            "Run 5-fold CV on RandomForest + breast_cancer — print mean accuracy ± std.",
            "Print the full `classification_report` for a model on digits.",
            "Compute ROC-AUC for LogisticRegression on breast_cancer.",
        ],
        core=[
            "Demonstrate bias-variance: plot train/CV error vs max_depth for DecisionTree on digits.",
            "Use `cross_validate` with 3 metrics simultaneously on RandomForest + breast_cancer.",
            "Compare accuracy vs F1-macro on an imbalanced dataset.",
            "Run 3-fold, 5-fold, and 10-fold CV on breast_cancer — compare mean and std.",
        ],
        challenge=[
            "Implement k-fold cross-validation from scratch using only numpy array slicing.",
            "Plot the ROC curve (TPR vs FPR) for RandomForest on breast_cancer.",
            "Show the effect of not stratifying in CV: compare stratified vs non-stratified on imbalanced data.",
        ],
    ),
    solutions("""import numpy as np
from sklearn.datasets import load_breast_cancer, load_digits, fetch_california_housing
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import (train_test_split, cross_val_score,
                                      cross_validate, StratifiedKFold)
from sklearn.metrics import (classification_report, roc_auc_score,
                              mean_squared_error, r2_score)
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
import numpy as np

# CV on breast cancer
Xb,yb = load_breast_cancer(return_X_y=True)
clf = RandomForestClassifier(n_estimators=100,random_state=42)
scores = cross_val_score(clf,Xb,yb,cv=5)
print(f'5-fold CV: {scores.mean():.4f} +/- {scores.std():.4f}')

# Multiple metrics
cv_res = cross_validate(clf,Xb,yb,cv=5,scoring=['accuracy','f1','roc_auc'])
for m in ['test_accuracy','test_f1','test_roc_auc']:
    print(f'{m}: {cv_res[m].mean():.4f}')

# Bias-variance
Xd,yd = load_digits(return_X_y=True)
for depth in [1,2,3,5,8,12,None]:
    dt = DecisionTreeClassifier(max_depth=depth,random_state=42)
    dt.fit(Xd,yd)
    tr = dt.score(Xd,yd)
    te = cross_val_score(dt,Xd,yd,cv=5).mean()
    print(f'depth={str(depth):4s}  train={tr:.4f}  cv={te:.4f}  gap={tr-te:.4f}')

# ROC-AUC
pipe = Pipeline([('sc',StandardScaler()),('lr',LogisticRegression(max_iter=500))])
Xb_tr,Xb_te,yb_tr,yb_te = train_test_split(Xb,yb,test_size=0.2,stratify=yb,random_state=42)
pipe.fit(Xb_tr,yb_tr)
probs = pipe.predict_proba(Xb_te)[:,1]
print('ROC-AUC:', roc_auc_score(yb_te,probs).round(4))
print(classification_report(yb_te, pipe.predict(Xb_te)))
"""),

    quiz([
        ("What is the golden rule of the test set?", "Use it exactly once — at the very end, after all model selection is complete."),
        ("Precision vs recall — which matters for spam detection?", "High precision (don't flag legitimate emails as spam) — but context-dependent."),
        ("What does ROC-AUC = 0.5 mean?", "The model performs no better than random chance."),
        ("5-fold vs 10-fold CV?", "10-fold: lower bias, higher variance; 5-fold: faster, slightly higher bias, lower variance."),
    ]),

    recap([
        "Train/val/test split: train to fit, val to tune, test for final unbiased estimate.",
        "Cross-validation: k-fold gives mean ± std — more reliable than single split.",
        "Classification: accuracy (balanced), F1 (imbalanced), ROC-AUC (ranking quality).",
        "Regression: R² (explained variance), RMSE (interpretable error), MAE (outlier-robust).",
    ]),

    next_lesson("13", "Regularisation"),
])


# =============================================================================
# 13 — Regularisation
# =============================================================================
build_notebook("13_Regularisation.ipynb", [
    banner("13", "Regularisation",
           "Prevent overfitting by penalising model complexity.",
           learn=[
               "Why regularisation is needed",
               "Ridge regression (L2 penalty)",
               "Lasso regression (L1 penalty — feature selection)",
               "ElasticNet: combining L1 and L2",
               "Cross-validated regularisation: `RidgeCV`, `LassoCV`",
           ],
           prereq=["Linear Regression", "Model Evaluation"]),
    DIVIDER,

    section(1, "Overfitting and regularisation",
        "Regularisation adds a **penalty term** to the loss function to discourage large coefficients:  \n\n"
        "- **OLS**: minimise `||y - Xw||²`\n"
        "- **Ridge (L2)**: minimise `||y - Xw||² + alpha * ||w||²`\n"
        "- **Lasso (L1)**: minimise `||y - Xw||² + alpha * ||w||₁`\n\n"
        "Higher `alpha` = more regularisation = simpler model."),
    *example('''import numpy as np
from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.preprocessing import PolynomialFeatures
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score
from sklearn.pipeline import Pipeline

np.random.seed(42)
X = np.linspace(-3, 3, 60).reshape(-1,1)
y = 0.5*X.ravel()**3 - X.ravel() + np.random.randn(60)*2

X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3, random_state=42)

for name, reg in [("Linear",   LinearRegression()),
                   ("Ridge",    Ridge(alpha=1.0)),
                   ("Lasso",    Lasso(alpha=0.1))]:
    pipe = Pipeline([("poly", PolynomialFeatures(degree=8)), ("reg", reg)])
    pipe.fit(X_tr, y_tr)
    print(f"{name:10s}  train R2={r2_score(y_tr, pipe.predict(X_tr)):.3f}"
          f"  test R2={r2_score(y_te, pipe.predict(X_te)):.3f}")'''),
    DIVIDER,

    section(2, "Ridge regression (L2)",
        "Ridge shrinks all coefficients towards zero — none becomes exactly zero.  \n"
        "Good for: many features that all contribute."),
    *example('''from sklearn.datasets import load_diabetes
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
import numpy as np

X, y = load_diabetes(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)

print(f"{'alpha':8s}  {'test R2':8s}  {'coef max':10s}")
for alpha in [0, 0.1, 1, 10, 100, 1000]:
    if alpha == 0:
        pipe = Pipeline([("sc",StandardScaler()),("reg",LinearRegression())])
    else:
        pipe = Pipeline([("sc",StandardScaler()),("reg",Ridge(alpha=alpha))])
    pipe.fit(X_tr, y_tr)
    r2 = pipe.score(X_te, y_te)
    coef_max = np.abs(pipe.named_steps["reg"].coef_).max()
    print(f"{alpha:8.1f}  {r2:8.3f}  {coef_max:10.2f}")'''),
    DIVIDER,

    section(3, "Lasso regression (L1)",
        "Lasso drives some coefficients to **exactly zero** — built-in feature selection.  \n"
        "Good for: many features, only a few are relevant."),
    *example('''from sklearn.datasets import load_diabetes
from sklearn.linear_model import Lasso
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
import numpy as np

X, y = load_diabetes(return_X_y=True)
feature_names = load_diabetes().feature_names
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)

for alpha in [0.01, 0.1, 1.0, 10.0]:
    pipe = Pipeline([("sc",StandardScaler()),("lasso",Lasso(alpha=alpha, max_iter=5000))])
    pipe.fit(X_tr, y_tr)
    coefs = pipe.named_steps["lasso"].coef_
    n_zero = (coefs == 0).sum()
    print(f"alpha={alpha:5.2f}  R2={pipe.score(X_te,y_te):.3f}  "
          f"zeros={n_zero}/{len(coefs)}")'''),
    DIVIDER,

    section(4, "ElasticNet",
        "ElasticNet combines L1 and L2: `alpha * (l1_ratio * L1 + (1-l1_ratio) * L2)`  \n\n"
        "- `l1_ratio=1` → Lasso; `l1_ratio=0` → Ridge; `l1_ratio=0.5` → ElasticNet"),
    *example('''from sklearn.datasets import load_diabetes
from sklearn.linear_model import ElasticNet, Ridge, Lasso
from sklearn.model_selection import cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

X, y = load_diabetes(return_X_y=True)

for name, reg in [("Ridge",              Ridge(alpha=1.0)),
                   ("Lasso",              Lasso(alpha=0.1)),
                   ("ElasticNet(0.5)",    ElasticNet(alpha=0.1, l1_ratio=0.5)),
                   ("ElasticNet(0.9)",    ElasticNet(alpha=0.1, l1_ratio=0.9))]:
    pipe = Pipeline([("sc", StandardScaler()), ("reg", reg)])
    score = cross_val_score(pipe, X, y, cv=5, scoring="r2").mean()
    print(f"{name:22s}: CV R2 = {score:.4f}")'''),
    DIVIDER,

    section(5, "RidgeCV and LassoCV — automatic alpha selection",
        "Use cross-validated versions to automatically find the best alpha."),
    *example('''from sklearn.datasets import load_diabetes
from sklearn.linear_model import RidgeCV, LassoCV
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
import numpy as np

X, y = load_diabetes(return_X_y=True)
alphas = np.logspace(-3, 3, 100)

# RidgeCV
ridge_cv = Pipeline([("sc", StandardScaler()),
                      ("reg", RidgeCV(alphas=alphas, cv=5))])
ridge_cv.fit(X, y)
print(f"RidgeCV best alpha: {ridge_cv.named_steps['reg'].alpha_:.4f}")
print(f"RidgeCV CV score  : {ridge_cv.named_steps['reg'].best_score_:.4f}")

# LassoCV
lasso_cv = Pipeline([("sc", StandardScaler()),
                      ("reg", LassoCV(alphas=alphas, cv=5, max_iter=5000))])
lasso_cv.fit(X, y)
print(f"LassoCV best alpha: {lasso_cv.named_steps['reg'].alpha_:.4f}")'''),

    tricks([
        "`Ridge(alpha=0)` == `LinearRegression` (numerically identical).",
        "`np.logspace(-3, 3, 100)` — always use log-spaced alpha grid, not linear.",
        "Lasso path (`LassoPath`) — efficient way to compute Lasso for all alphas.",
        "`ElasticNetCV` — CV version of ElasticNet, tunes both `alpha` and `l1_ratio`.",
        "Always `StandardScaler` before regularised regression — alpha has consistent scale.",
    ]),

    facts([
        "Ridge regression was introduced by Hoerl and Kennard in 1970.",
        "Lasso (Least Absolute Shrinkage and Selection Operator) was introduced by Tibshirani in 1996.",
        "ElasticNet was introduced by Zou and Hastie in 2005.",
        "The L1 penalty creates sparsity because the absolute value function is not differentiable at zero.",
    ]),

    pitfalls([
        "Not scaling before Ridge/Lasso/ElasticNet — alpha penalises all coefficients equally, unscaled features are treated unfairly.",
        "Very large alpha makes all coefficients zero — check that R² doesn't collapse.",
        "Lasso can arbitrarily select one feature from a group of correlated features.",
        "ElasticNet is preferred over Lasso when features are highly correlated.",
    ]),

    *practice(
        warmup=[
            "Fit Ridge(alpha=1.0) on diabetes — compare coef_ to LinearRegression.",
            "Fit Lasso(alpha=0.1) on diabetes — count how many coefficients are exactly zero.",
            "Use RidgeCV to find the best alpha on diabetes.",
        ],
        core=[
            "Plot test R² vs alpha for Ridge (alpha from 0.001 to 1000, log scale) on diabetes.",
            "Compare Lasso coefficients for alpha=[0.01, 0.1, 1.0] — show feature selection.",
            "Compare Ridge, Lasso, ElasticNet CV R² on california_housing.",
            "Use LassoCV to auto-select alpha — print the selected features (non-zero coefficients).",
        ],
        challenge=[
            "Implement Ridge regression from scratch: closed-form solution w = (X^T X + alpha*I)^-1 X^T y.",
            "Plot the Lasso regularisation path: coefficients vs alpha.",
            "Simulate a high-dimensional setting: 100 features, only 10 are relevant. Show Lasso recovers them.",
        ],
    ),
    solutions("""import numpy as np
from sklearn.datasets import load_diabetes
from sklearn.linear_model import (LinearRegression, Ridge, Lasso,
                                   ElasticNet, RidgeCV, LassoCV)
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

X, y = load_diabetes(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)

# Ridge vs OLS
for name, reg in [('OLS',LinearRegression()),('Ridge',Ridge(alpha=1.0))]:
    pipe = Pipeline([('sc',StandardScaler()),('reg',reg)])
    pipe.fit(X_tr,y_tr)
    print(f'{name}: R2={pipe.score(X_te,y_te):.3f}  max_coef={np.abs(pipe.named_steps["reg"].coef_).max():.2f}')

# Lasso feature selection
fn = load_diabetes().feature_names
for alpha in [0.01,0.1,1.0]:
    pipe = Pipeline([('sc',StandardScaler()),('lasso',Lasso(alpha=alpha,max_iter=5000))])
    pipe.fit(X_tr,y_tr)
    coefs = pipe.named_steps['lasso'].coef_
    selected = [fn[i] for i,c in enumerate(coefs) if c != 0]
    print(f'alpha={alpha}: {len(selected)} features selected: {selected}')

# RidgeCV and LassoCV
alphas = np.logspace(-3,3,100)
ridge_cv = Pipeline([('sc',StandardScaler()),('reg',RidgeCV(alphas=alphas,cv=5))])
ridge_cv.fit(X,y)
print('RidgeCV best alpha:', ridge_cv.named_steps['reg'].alpha_)

lasso_cv = Pipeline([('sc',StandardScaler()),('reg',LassoCV(cv=5,max_iter=5000))])
lasso_cv.fit(X,y)
print('LassoCV best alpha:', lasso_cv.named_steps['reg'].alpha_)

# Compare all
for name, reg in [('Ridge',Ridge(alpha=1)),('Lasso',Lasso(alpha=0.1)),
                   ('ElasticNet',ElasticNet(alpha=0.1,l1_ratio=0.5))]:
    pipe = Pipeline([('sc',StandardScaler()),('reg',reg)])
    score = cross_val_score(pipe,X,y,cv=5,scoring='r2').mean()
    print(f'{name}: CV R2={score:.4f}')
"""),

    quiz([
        ("Ridge vs Lasso — which performs feature selection?", "Lasso (L1) drives coefficients to exactly zero — Ridge (L2) only shrinks them."),
        ("What does larger alpha do in regularisation?", "More regularisation — shrinks coefficients more, simpler model, less overfitting."),
        ("When should you use ElasticNet?", "When features are correlated — Lasso picks one arbitrarily, ElasticNet tends to include all correlated features together."),
        ("Why scale before regularisation?", "Alpha penalises coefficients equally — unscaled features with different magnitudes would be unfairly penalised."),
    ]),

    recap([
        "Ridge (L2): shrinks all coefficients — none become exactly zero.",
        "Lasso (L1): some coefficients become exactly zero — feature selection.",
        "ElasticNet: mix of L1 and L2 — best for correlated features.",
        "`RidgeCV`/`LassoCV` — auto-select alpha with cross-validation.",
    ]),

    next_lesson("14", "Ensemble Methods"),
])


# =============================================================================
# 14 — Ensemble Methods
# =============================================================================
build_notebook("14_Ensemble_Methods.ipynb", [
    banner("14", "Ensemble Methods",
           "Combine multiple models for better predictions — the secret weapon of Kaggle winners.",
           learn=[
               "Bagging: reduce variance by averaging (`BaggingClassifier`)",
               "Boosting: reduce bias by sequential learning (`GradientBoostingClassifier`)",
               "AdaBoost: adaptive boosting",
               "Voting and stacking classifiers",
               "When to choose which ensemble",
           ],
           prereq=["Decision Trees", "Random Forests"]),
    DIVIDER,

    section(1, "Ensemble taxonomy",
        "| Method | Idea | Models | Examples |\n"
        "|--------|------|--------|----------|\n"
        "| **Bagging** | Average independently trained models | Parallel | Random Forest, BaggingClassifier |\n"
        "| **Boosting** | Train sequentially, each fixing predecessor errors | Sequential | GradientBoosting, AdaBoost, XGBoost |\n"
        "| **Voting** | Average or vote predictions | Any mix | VotingClassifier |\n"
        "| **Stacking** | Train meta-model on base model predictions | Any mix | StackingClassifier |"),
    *example('''from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import (RandomForestClassifier, GradientBoostingClassifier,
                               AdaBoostClassifier, BaggingClassifier, VotingClassifier)
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.model_selection import cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

X, y = load_breast_cancer(return_X_y=True)

models = {
    "DecisionTree":         DecisionTreeClassifier(random_state=42),
    "Bagging(DT)":          BaggingClassifier(estimator=DecisionTreeClassifier(),
                                               n_estimators=100, random_state=42),
    "RandomForest":         RandomForestClassifier(n_estimators=100, random_state=42),
    "GradientBoosting":     GradientBoostingClassifier(n_estimators=100, random_state=42),
    "AdaBoost":             AdaBoostClassifier(n_estimators=100, random_state=42, algorithm="SAMME"),
}

for name, clf in models.items():
    score = cross_val_score(clf, X, y, cv=5).mean()
    print(f"{name:22s}: {score:.4f}")'''),
    DIVIDER,

    section(2, "Gradient Boosting",
        "Sequentially adds trees that **correct the residual errors** of the previous ensemble.  \n\n"
        "Key parameters:\n"
        "- `n_estimators` — number of trees\n"
        "- `learning_rate` — shrinkage of each tree contribution\n"
        "- `max_depth` — depth of individual trees (usually 3–5)"),
    *example('''from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import train_test_split, cross_val_score

X, y = load_breast_cancer(return_X_y=True)

# Effect of learning_rate + n_estimators
print(f"{'n_est':6s}  {'lr':6s}  {'CV acc':8s}")
for n_est, lr in [(50,0.5),(100,0.2),(200,0.1),(500,0.05)]:
    gb = GradientBoostingClassifier(n_estimators=n_est, learning_rate=lr,
                                    max_depth=3, random_state=42)
    score = cross_val_score(gb, X, y, cv=5).mean()
    print(f"{n_est:6d}  {lr:6.2f}  {score:.4f}")'''),
    DIVIDER,

    section(3, "AdaBoost",
        "AdaBoost (Adaptive Boosting):\n"
        "1. Train a weak learner\n"
        "2. Increase weights for misclassified samples\n"
        "3. Train next learner on re-weighted data\n"
        "4. Combine all learners with weighted majority vote"),
    *example('''from sklearn.datasets import load_iris
from sklearn.ensemble import AdaBoostClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import cross_val_score

X, y = load_iris(return_X_y=True)

# Stump (depth=1) as the weak learner
ada = AdaBoostClassifier(
    estimator=DecisionTreeClassifier(max_depth=1),
    n_estimators=200,
    learning_rate=0.5,
    algorithm="SAMME",
    random_state=42
)

scores = cross_val_score(ada, X, y, cv=5)
print(f"AdaBoost CV: {scores.mean():.4f} +/- {scores.std():.4f}")
print(f"Single stump: {cross_val_score(DecisionTreeClassifier(max_depth=1), X, y, cv=5).mean():.4f}")'''),
    DIVIDER,

    section(4, "Voting Classifier",
        "Combine diverse models — majority vote (hard) or average probabilities (soft)."),
    *example('''from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import VotingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.model_selection import cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

X, y = load_breast_cancer(return_X_y=True)

# Soft voting: average class probabilities
clf1 = Pipeline([("sc",StandardScaler()),("lr",LogisticRegression(max_iter=500))])
clf2 = RandomForestClassifier(n_estimators=100, random_state=42)
clf3 = Pipeline([("sc",StandardScaler()),("svc",SVC(probability=True, kernel="rbf"))])

voting = VotingClassifier(
    estimators=[("lr",clf1),("rf",clf2),("svc",clf3)],
    voting="soft"
)

for name, clf in [("LogReg",clf1),("RF",clf2),("SVC",clf3),("Voting",voting)]:
    score = cross_val_score(clf, X, y, cv=5).mean()
    print(f"{name:8s}: {score:.4f}")'''),
    DIVIDER,

    section(5, "Stacking",
        "Train base learners, then train a **meta-learner** on their predictions."),
    *example('''from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import StackingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

X, y = load_breast_cancer(return_X_y=True)

# Base learners
estimators = [
    ("rf",  RandomForestClassifier(n_estimators=50, random_state=42)),
    ("svc", Pipeline([("sc",StandardScaler()),("svc",SVC(probability=True))])),
    ("dt",  DecisionTreeClassifier(max_depth=5, random_state=42)),
]

# Meta-learner: LogisticRegression on base learner predictions
stack = StackingClassifier(
    estimators=estimators,
    final_estimator=LogisticRegression(max_iter=500),
    cv=5,
)

score = cross_val_score(stack, X, y, cv=5).mean()
print(f"Stacking CV: {score:.4f}")'''),

    tricks([
        "`GradientBoostingClassifier(subsample=0.8)` — stochastic GB: sample 80% per tree, reduces overfitting.",
        "`n_estimators * learning_rate` is roughly constant — more trees = smaller learning rate.",
        "VotingClassifier `voting='soft'` almost always outperforms `'hard'` when models are calibrated.",
        "`StackingClassifier(passthrough=True)` — also passes original features to the meta-learner.",
        "For production: `HistGradientBoostingClassifier` is sklearn's fast GB (handles NaN natively).",
    ]),

    facts([
        "XGBoost (Chen & Guestrin, 2016) dominated ML competitions for years — it is a highly optimised GB.",
        "Boosting cannot be parallelised — each tree depends on the previous. Bagging can.",
        "The 'No Free Lunch' theorem says no algorithm wins on all problems — ensembles hedge this.",
        "Stacking was formalised by Wolpert in 1992 and is still a top technique on Kaggle.",
    ]),

    pitfalls([
        "Gradient Boosting can overfit with too many trees or too high a learning rate — use early stopping.",
        "Voting with correlated models provides little benefit — use diverse base learners.",
        "Stacking with small datasets risks overfitting the meta-learner.",
        "AdaBoost with weak learners that are too weak (random chance) fails to boost.",
    ]),

    *practice(
        warmup=[
            "Compare DecisionTree vs BaggingClassifier(100 trees) on breast_cancer.",
            "Train GradientBoostingClassifier on iris — print accuracy.",
            "Build a VotingClassifier with 3 models on breast_cancer.",
        ],
        core=[
            "Sweep learning_rate and n_estimators for GradientBoosting on breast_cancer.",
            "Compare RF, GBM, AdaBoost on digits dataset.",
            "Build StackingClassifier (3 base learners + LR meta) on breast_cancer.",
            "Use `HistGradientBoostingClassifier` — compare speed to GradientBoostingClassifier.",
        ],
        challenge=[
            "Implement AdaBoost from scratch: weight update + weighted majority vote for 10 stumps.",
            "Use GridSearchCV on GradientBoostingClassifier to tune n_estimators and learning_rate.",
            "Compare 5 ensemble methods on digits: RF, GB, AdaBoost, Voting, Stacking.",
        ],
    ),
    solutions("""import numpy as np
from sklearn.datasets import load_breast_cancer, load_digits, load_iris
from sklearn.ensemble import (RandomForestClassifier, GradientBoostingClassifier,
                               AdaBoostClassifier, BaggingClassifier,
                               VotingClassifier, StackingClassifier,
                               HistGradientBoostingClassifier)
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.model_selection import cross_val_score, GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
import time

Xb, yb = load_breast_cancer(return_X_y=True)

# Bagging vs DT
for name, clf in [('DT',DecisionTreeClassifier(random_state=42)),
                   ('Bagging',BaggingClassifier(estimator=DecisionTreeClassifier(),
                                                 n_estimators=100,random_state=42))]:
    print(f'{name}: {cross_val_score(clf,Xb,yb,cv=5).mean():.4f}')

# GBM sweep
for n_est, lr in [(50,0.5),(100,0.2),(200,0.1),(500,0.05)]:
    gb = GradientBoostingClassifier(n_estimators=n_est,learning_rate=lr,max_depth=3,random_state=42)
    print(f'n={n_est} lr={lr}: {cross_val_score(gb,Xb,yb,cv=5).mean():.4f}')

# Voting
clf1 = Pipeline([('sc',StandardScaler()),('lr',LogisticRegression(max_iter=500))])
clf2 = RandomForestClassifier(n_estimators=100,random_state=42)
clf3 = Pipeline([('sc',StandardScaler()),('svc',SVC(probability=True))])
voting = VotingClassifier([('lr',clf1),('rf',clf2),('svc',clf3)],voting='soft')
for name,clf in [('LR',clf1),('RF',clf2),('Voting',voting)]:
    print(f'{name}: {cross_val_score(clf,Xb,yb,cv=5).mean():.4f}')

# Speed comparison
for name, clf in [('GB',GradientBoostingClassifier(n_estimators=100,random_state=42)),
                   ('HGB',HistGradientBoostingClassifier(max_iter=100,random_state=42))]:
    t0=time.perf_counter()
    cross_val_score(clf,Xb,yb,cv=5)
    print(f'{name}: {time.perf_counter()-t0:.2f}s')
"""),

    quiz([
        ("Bagging vs Boosting?", "Bagging: parallel, independent learners, reduces variance. Boosting: sequential, error-correcting, reduces bias."),
        ("What is the shrinkage in Gradient Boosting?", "The learning_rate multiplies each tree contribution — prevents overfitting, requires more trees."),
        ("Hard vs soft voting?", "Hard: majority class vote. Soft: average class probabilities — better when models are calibrated."),
        ("What is stacking?", "Train base learners, use their out-of-fold predictions as features for a meta-learner."),
    ]),

    recap([
        "Bagging: parallel trees, reduces variance — Random Forest is the canonical example.",
        "Boosting: sequential, error-correcting — GradientBoosting, AdaBoost, XGBoost.",
        "Voting: simple combination of diverse models — soft > hard.",
        "Stacking: meta-learner trained on base learner predictions — often the strongest ensemble.",
    ]),

    next_lesson("15", "Feature Engineering"),
])

print(f"\nML Part 2 (lessons 08-14) built in {ROOT.resolve()}")
