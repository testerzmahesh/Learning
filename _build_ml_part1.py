"""Machine Learning notebooks Part 1 — lessons 00-07 (foundations)."""
from _ml_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, ROOT,
)

# =============================================================================
# 00 — Roadmap
# =============================================================================
build_notebook("00_Roadmap.ipynb", [
    banner("00", "Machine Learning Roadmap",
           "Your complete map through 20 notebooks of practical machine learning.",
           learn=[
               "What machine learning is and when to use it",
               "The three learning paradigms: supervised, unsupervised, reinforcement",
               "The sklearn ecosystem and the estimator API",
               "The end-to-end ML workflow",
               "Roadmap for notebooks 01–20",
           ]),
    DIVIDER,

    section(1, "What is Machine Learning?",
        "Machine Learning = programs that **learn patterns from data** rather than following explicit rules.\n\n"
        "| Approach | Example |\n"
        "|----------|---------|\n"
        "| Rule-based | `if price > 100: flag_expensive` |\n"
        "| Machine Learning | model learns the threshold from labelled examples |"),
    *example('''# The core ML loop — one line per step
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

# 1. Load data
X, y = load_iris(return_X_y=True)

# 2. Split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 3. Train
clf = LogisticRegression(max_iter=200)
clf.fit(X_train, y_train)

# 4. Evaluate
print(f"Accuracy: {accuracy_score(y_test, clf.predict(X_test)):.3f}")'''),
    DIVIDER,

    section(2, "Three learning paradigms",
        "| Paradigm | Labels? | Goal | Examples |\n"
        "|----------|---------|------|----------|\n"
        "| **Supervised** | Yes | Predict label | Spam detection, price prediction |\n"
        "| **Unsupervised** | No | Find structure | Clustering, dimensionality reduction |\n"
        "| **Reinforcement** | Reward signal | Learn policy | Game playing, robotics |"),
    *example('''# Supervised: predict flower species (labels given)
from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier
X, y = load_iris(return_X_y=True)
clf = RandomForestClassifier(n_estimators=50, random_state=42)
clf.fit(X[:120], y[:120])
print("Supervised prediction:", clf.predict(X[120:123]))

# Unsupervised: cluster flowers without labels
from sklearn.cluster import KMeans
km = KMeans(n_clusters=3, random_state=42, n_init=10)
km.fit(X)
print("Unsupervised clusters:", km.labels_[:10])'''),
    DIVIDER,

    section(3, "The sklearn estimator API",
        "Every sklearn object follows the same three-method contract:\n\n"
        "```\nestimator.fit(X_train, y_train)   # learn from data\nestimator.predict(X_test)          # make predictions\nestimator.score(X_test, y_test)    # evaluate\n```\n\n"
        "Transformers add: `transform(X)` and `fit_transform(X)`."),
    *example('''from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
import numpy as np

X = np.array([[1,2],[3,4],[5,6],[7,8]], dtype=float)
y = np.array([1.5, 3.5, 5.5, 7.5])

# Transformer: fit + transform
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)
print("Scaled X mean:", X_scaled.mean(axis=0).round(10))  # ~zero

# Estimator: fit + predict + score
reg = Ridge(alpha=1.0)
reg.fit(X_scaled, y)
print("R²:", reg.score(X_scaled, y).round(4))
print("Params:", reg.get_params())'''),
    DIVIDER,

    section(4, "The end-to-end ML workflow",
        "```\nRaw data\n  → EDA (explore)\n  → Preprocess (clean, encode, scale)\n  → Split (train / val / test)\n  → Train model\n  → Evaluate (cross-validation)\n  → Tune (GridSearch)\n  → Final test evaluation\n  → Deploy\n```"),
    *example('''from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.pipeline import Pipeline
import numpy as np

X, y = load_breast_cancer(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)

# Pipeline = safe workflow (no leakage)
pipe = Pipeline([("scale", StandardScaler()), ("clf", SVC(kernel="rbf"))])

# Cross-validation on training set only
cv_scores = cross_val_score(pipe, X_train, y_train, cv=5, scoring="accuracy")
print(f"CV accuracy: {cv_scores.mean():.3f} ± {cv_scores.std():.3f}")

pipe.fit(X_train, y_train)
print(f"Test accuracy: {pipe.score(X_test, y_test):.3f}")'''),
    DIVIDER,

    section(5, "Roadmap — all 20 notebooks",
        "| # | Topic | Category |\n"
        "|---|-------|----------|\n"
        "| 01 | Introduction | Foundations |\n"
        "| 02 | Data Preparation | Foundations |\n"
        "| 03 | Linear Regression | Supervised |\n"
        "| 04 | Logistic Regression | Supervised |\n"
        "| 05 | Decision Trees | Supervised |\n"
        "| 06 | Random Forests | Supervised |\n"
        "| 07 | SVM | Supervised |\n"
        "| 08 | KNN | Supervised |\n"
        "| 09 | Naive Bayes | Supervised |\n"
        "| 10 | Clustering | Unsupervised |\n"
        "| 11 | Dimensionality Reduction | Unsupervised |\n"
        "| 12 | Model Evaluation | Evaluation |\n"
        "| 13 | Regularisation | Supervised |\n"
        "| 14 | Ensemble Methods | Supervised |\n"
        "| 15 | Feature Engineering | Applied |\n"
        "| 16 | Pipelines & GridSearch | Applied |\n"
        "| 17 | Neural Networks Intro | Deep Learning |\n"
        "| 18 | Deep Learning PyTorch | Deep Learning |\n"
        "| 19 | ML Best Practices | Applied |\n"
        "| 20 | Mega Practice | Consolidation |"),

    next_lesson("01", "Introduction"),
])


# =============================================================================
# 01 — Introduction
# =============================================================================
build_notebook("01_Introduction.ipynb", [
    banner("01", "Introduction to Machine Learning",
           "Understand the ML landscape, sklearn's API, and run your first models.",
           learn=[
               "Supervised vs unsupervised vs reinforcement learning",
               "Classification vs regression tasks",
               "The sklearn estimator interface: `fit`, `predict`, `score`",
               "Key sklearn datasets for practice",
               "Evaluating a model correctly",
           ]),
    DIVIDER,

    section(1, "Supervised learning",
        "**Classification**: predict a category label — spam/ham, cat/dog, disease/healthy.  \n"
        "**Regression**: predict a continuous value — house price, temperature, stock return.  \n\n"
        "Both require labelled training examples `(X, y)`."),
    *example('''from sklearn.datasets import load_iris, load_diabetes
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.model_selection import train_test_split

# --- Classification ---
X_c, y_c = load_iris(return_X_y=True)
Xtr_c, Xte_c, ytr_c, yte_c = train_test_split(X_c, y_c, test_size=0.2, random_state=42)
clf = LogisticRegression(max_iter=200)
clf.fit(Xtr_c, ytr_c)
print(f"Classification accuracy: {clf.score(Xte_c, yte_c):.3f}")

# --- Regression ---
X_r, y_r = load_diabetes(return_X_y=True)
Xtr_r, Xte_r, ytr_r, yte_r = train_test_split(X_r, y_r, test_size=0.2, random_state=42)
reg = LinearRegression()
reg.fit(Xtr_r, ytr_r)
print(f"Regression R2: {reg.score(Xte_r, yte_r):.3f}")'''),
    DIVIDER,

    section(2, "Key sklearn datasets",
        "| Dataset | Task | Samples | Features | Load with |\n"
        "|---------|------|---------|----------|-----------|\n"
        "| iris | 3-class classification | 150 | 4 | `load_iris()` |\n"
        "| breast_cancer | binary classification | 569 | 30 | `load_breast_cancer()` |\n"
        "| digits | 10-class classification | 1797 | 64 | `load_digits()` |\n"
        "| diabetes | regression | 442 | 10 | `load_diabetes()` |\n"
        "| california_housing | regression | 20640 | 8 | `fetch_california_housing()` |\n"
        "| make_classification | synthetic | custom | custom | `make_classification()` |"),
    *example('''from sklearn.datasets import load_iris, load_digits, fetch_california_housing
import numpy as np

for name, (X, y) in [
    ("iris",             load_iris(return_X_y=True)),
    ("digits",           load_digits(return_X_y=True)),
]:
    print(f"{name:20s}  X={X.shape}  y classes={np.unique(y)}")

X_ca, y_ca = fetch_california_housing(return_X_y=True)
print(f"{'california_housing':20s}  X={X_ca.shape}  y range={y_ca.min():.1f}-{y_ca.max():.1f}")'''),
    DIVIDER,

    section(3, "The estimator API in depth",
        "All sklearn models share a consistent interface:\n\n"
        "| Method | Purpose |\n"
        "|--------|---------|\n"
        "| `fit(X, y)` | Train on data |\n"
        "| `predict(X)` | Predict labels |\n"
        "| `predict_proba(X)` | Predict class probabilities |\n"
        "| `score(X, y)` | Default metric (accuracy/R²) |\n"
        "| `get_params()` | Get hyperparameters |\n"
        "| `set_params(**params)` | Set hyperparameters |"),
    *example('''from sklearn.ensemble import RandomForestClassifier
from sklearn.datasets import load_iris

X, y = load_iris(return_X_y=True)
clf = RandomForestClassifier(n_estimators=100, random_state=42)
clf.fit(X, y)

# predict — class labels
print("Predictions:", clf.predict(X[:5]))

# predict_proba — probabilities per class
print("Probabilities:", clf.predict_proba(X[:3]).round(3))

# score
print("Accuracy:", clf.score(X, y))

# introspect
print("Params:", clf.get_params())'''),
    DIVIDER,

    section(4, "Your first complete pipeline",
        "A minimal but correct ML workflow — split, fit, predict, evaluate."),
    *example('''from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report

X, y = load_breast_cancer(return_X_y=True)

# Stratified split preserves class ratio
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)

# Scale (fit only on train!)
scaler = StandardScaler()
X_train_s = scaler.fit_transform(X_train)
X_test_s  = scaler.transform(X_test)

clf = LogisticRegression(max_iter=500)
clf.fit(X_train_s, y_train)
y_pred = clf.predict(X_test_s)

print(classification_report(y_test, y_pred,
      target_names=["malignant", "benign"]))'''),

    tricks([
        "`return_X_y=True` — skip the Bunch object, get X and y directly.",
        "`make_classification(n_samples=1000, n_features=20, random_state=42)` — fast synthetic data.",
        "`clf.classes_` — the class labels in the order used internally.",
        "Chain `fit_transform` on transformers; use `transform` (not `fit_transform`) on test data.",
        "`Pipeline` combines steps — always prefer Pipeline over manual fit/transform chains.",
    ]),

    facts([
        "scikit-learn was started by David Cournapeau as a Google Summer of Code project in 2007.",
        "The name `sklearn` is used in imports because `scikit-learn` is not a valid Python identifier.",
        "sklearn 1.0 was released in 2021 — after 14 years of development.",
        "The Iris dataset (1936) by R.A. Fisher is one of the most used datasets in ML history.",
    ]),

    pitfalls([
        "Never call `fit_transform` on test data — this leaks test statistics into the model.",
        "`stratify=y` is essential for imbalanced datasets — skip it and your split may be skewed.",
        "Random state matters for reproducibility — always set `random_state=42` (or any fixed int).",
        "`score()` returns accuracy for classifiers and R² for regressors — know which you want.",
    ]),

    *practice(
        warmup=[
            "Load `load_digits()` and print X.shape, y.shape, and the unique class labels.",
            "Train a LogisticRegression on iris and print accuracy.",
            "Print `predict_proba` for 3 test samples — verify probabilities sum to 1.",
        ],
        core=[
            "Train 3 different classifiers on breast_cancer and compare accuracy.",
            "Use `make_classification(n_samples=500, n_features=10)` — train, test, score.",
            "Print `get_params()` for RandomForestClassifier — identify 3 key hyperparameters.",
            "Implement the full workflow: split → scale → fit → classification_report.",
        ],
        challenge=[
            "Compare accuracy of 5 classifiers on digits dataset in a single loop.",
            "Check the class balance in breast_cancer — is stratified split necessary? Verify.",
            "Build a function `quick_eval(clf, X, y)` that runs 5-fold CV and prints mean ± std.",
        ],
    ),
    solutions("""from sklearn.datasets import load_digits, load_breast_cancer, make_classification
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import classification_report
import numpy as np

# Q1
X, y = load_digits(return_X_y=True)
print(X.shape, y.shape, np.unique(y))

# Q2
from sklearn.datasets import load_iris
Xi, yi = load_iris(return_X_y=True)
clf = LogisticRegression(max_iter=200)
Xtr,Xte,ytr,yte = train_test_split(Xi, yi, test_size=0.2, random_state=42)
clf.fit(Xtr,ytr); print('Iris accuracy:', clf.score(Xte,yte))

# Compare 5 classifiers on digits
Xd, yd = load_digits(return_X_y=True)
Xd_tr,Xd_te,yd_tr,yd_te = train_test_split(Xd,yd,test_size=0.2,random_state=42)
for name, clf in [
    ('LogReg', LogisticRegression(max_iter=1000)),
    ('RF', RandomForestClassifier(n_estimators=100, random_state=42)),
    ('SVC', SVC()),
    ('DT', DecisionTreeClassifier(random_state=42)),
    ('GB', GradientBoostingClassifier(random_state=42)),
]:
    clf.fit(Xd_tr, yd_tr)
    print(f'{name:8s}: {clf.score(Xd_te, yd_te):.3f}')

# quick_eval
def quick_eval(clf, X, y):
    scores = cross_val_score(clf, X, y, cv=5, scoring='accuracy')
    print(f'{type(clf).__name__}: {scores.mean():.3f} +/- {scores.std():.3f}')

quick_eval(RandomForestClassifier(n_estimators=100,random_state=42), Xd, yd)
"""),

    quiz([
        ("What is the difference between fit and transform?", "`fit` learns parameters from data; `transform` applies the learned transformation."),
        ("Why use stratify=y in train_test_split?", "To preserve the class proportion from the full dataset in both train and test splits."),
        ("What does predict_proba return?", "A 2D array of shape (n_samples, n_classes) — probability of each class for each sample."),
        ("Why never fit_transform on test data?", "It would leak test set statistics into preprocessing — giving optimistic performance estimates."),
    ]),

    recap([
        "Supervised learning: labelled `(X, y)` — classification (categories) or regression (numbers).",
        "sklearn API: `fit` → `predict` → `score` — identical for all estimators.",
        "Always split before fitting — `stratify=y` for classification.",
        "Scale on train only: `scaler.fit_transform(X_train)`, `scaler.transform(X_test)`.",
    ]),

    next_lesson("02", "Data Preparation"),
])


# =============================================================================
# 02 — Data Preparation
# =============================================================================
build_notebook("02_Data_Preparation.ipynb", [
    banner("02", "Data Preparation",
           "Turn messy raw data into a clean, model-ready feature matrix.",
           learn=[
               "Handling missing values with `SimpleImputer`",
               "Encoding categorical features: `OrdinalEncoder`, `OneHotEncoder`",
               "Feature scaling: `StandardScaler`, `MinMaxScaler`, `RobustScaler`",
               "Train/test split with stratification",
               "Combining steps with `ColumnTransformer`",
           ],
           prereq=["Introduction"]),
    DIVIDER,

    section(1, "Loading and inspecting data",
        "Always inspect data before modelling — shape, dtypes, missing values, class balance."),
    *example('''import pandas as pd
import numpy as np
from sklearn.datasets import fetch_openml

# Load titanic as a realistic example
titanic = fetch_openml("titanic", version=1, as_frame=True, parser="auto")
df = titanic.frame
print(df.shape)
print(df.dtypes.value_counts())
print("\\nMissing values:")
print(df.isnull().sum()[df.isnull().sum() > 0])'''),
    DIVIDER,

    section(2, "Handling missing values",
        "| Strategy | When to use | sklearn |\n"
        "|----------|------------|--------|\n"
        "| Mean/median | Numeric, not too skewed | `SimpleImputer(strategy='mean')` |\n"
        "| Most frequent | Categorical | `SimpleImputer(strategy='most_frequent')` |\n"
        "| Constant | Categorical, explicit missing | `SimpleImputer(strategy='constant', fill_value='Unknown')` |\n"
        "| Drop | Rare missing, large dataset | `df.dropna()` |"),
    *example('''import numpy as np
from sklearn.impute import SimpleImputer

X = np.array([[1, 2, np.nan],
              [4, np.nan, 6],
              [7, 8, 9],
              [np.nan, 11, 12]])

imp_mean = SimpleImputer(strategy="mean")
X_filled = imp_mean.fit_transform(X)
print("Filled (mean):")
print(X_filled)

# Per-column statistics learned
print("Learned means:", imp_mean.statistics_)'''),
    DIVIDER,

    section(3, "Encoding categorical features",
        "Models need numbers — but encode correctly:\n\n"
        "- **Ordinal/label** (`LabelEncoder`, `OrdinalEncoder`): only when order matters (small, medium, large)\n"
        "- **One-hot** (`OneHotEncoder`): nominal categories (colour, country)\n"
        "- **Target encoding**: high-cardinality categoricals"),
    *example('''import numpy as np
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder

# Ordinal (size has a natural order)
sizes = np.array([["small"], ["medium"], ["large"], ["small"]])
oe = OrdinalEncoder(categories=[["small","medium","large"]])
print("Ordinal:", oe.fit_transform(sizes).ravel())

# One-hot (colour has no order)
colours = np.array([["red"], ["blue"], ["green"], ["blue"]])
ohe = OneHotEncoder(sparse_output=False)
print("One-hot:")
print(ohe.fit_transform(colours))
print("Feature names:", ohe.get_feature_names_out())'''),
    DIVIDER,

    section(4, "Feature scaling",
        "| Scaler | Formula | When to use |\n"
        "|--------|---------|-------------|\n"
        "| `StandardScaler` | `(x - mean) / std` | Most algorithms (SVM, LR, PCA) |\n"
        "| `MinMaxScaler` | `(x - min) / (max - min)` | Neural networks, KNN |\n"
        "| `RobustScaler` | `(x - median) / IQR` | Datasets with outliers |"),
    *example('''import numpy as np
from sklearn.preprocessing import StandardScaler, MinMaxScaler, RobustScaler

# Inject an outlier
X = np.array([[1],[2],[3],[4],[5],[100]], dtype=float)

for name, sc in [("Standard", StandardScaler()),
                  ("MinMax",   MinMaxScaler()),
                  ("Robust",   RobustScaler())]:
    Xs = sc.fit_transform(X).ravel().round(2)
    print(f"{name:10s}: {Xs}")'''),
    DIVIDER,

    section(5, "ColumnTransformer — mixed pipelines",
        "Apply different transformations to different column types simultaneously."),
    *example('''import pandas as pd
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline

# Toy dataset with mixed types
df = pd.DataFrame({
    "age":    [25, np.nan, 35, 42, 28],
    "salary": [50000, 65000, np.nan, 80000, 55000],
    "dept":   ["eng", "sales", "eng", "hr", "sales"],
    "gender": ["M", "F", "M", np.nan, "F"],
})
y = np.array([0, 1, 0, 1, 0])

numeric_pipe = Pipeline([
    ("impute", SimpleImputer(strategy="median")),
    ("scale",  StandardScaler()),
])
categ_pipe = Pipeline([
    ("impute", SimpleImputer(strategy="most_frequent")),
    ("ohe",    OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
])

ct = ColumnTransformer([
    ("num", numeric_pipe, ["age", "salary"]),
    ("cat", categ_pipe,   ["dept", "gender"]),
])

X_out = ct.fit_transform(df)
print("Output shape:", X_out.shape)
print("Feature names:", ct.get_feature_names_out())'''),

    tricks([
        "`ColumnTransformer(remainder='passthrough')` — include untransformed columns as-is.",
        "`SimpleImputer(add_indicator=True)` — add a binary column marking where values were missing.",
        "`OneHotEncoder(drop='first')` — drop one dummy variable to avoid multicollinearity.",
        "`StandardScaler(with_mean=False)` — for sparse matrices (don't center sparse data).",
        "`pd.get_dummies(df)` — quick OHE for pandas, but doesn't work in sklearn Pipeline.",
    ]),

    facts([
        "Feature scaling has no effect on tree-based models (Decision Trees, Random Forests, XGBoost).",
        "One-hot encoding k categories creates k (or k-1 with drop='first') new features.",
        "The `RobustScaler` is preferred when outliers are present — IQR is not affected by extremes.",
        "Missing data mechanisms: MCAR (random), MAR (related to other features), MNAR (related to the missing value).",
    ]),

    pitfalls([
        "Never fit scalers/imputers on test data — `fit_transform` on train, `transform` on test.",
        "Label encoding nominal categories (e.g., red=0, blue=1, green=2) implies an order that doesn't exist.",
        "OHE creates high-dimensional sparse data for high-cardinality columns — use target encoding instead.",
        "Dropping rows with NaN before splitting can cause test leakage if NaN pattern is target-related.",
    ]),

    *practice(
        warmup=[
            "Use `SimpleImputer(strategy='mean')` on a 4x3 array with 3 NaN values.",
            "One-hot encode a column of 4 city names using `OneHotEncoder`.",
            "Scale a column [10, 20, 30, 40, 1000] with all three scalers — compare results.",
        ],
        core=[
            "Load the titanic dataset; impute Age (median) and Embarked (most_frequent).",
            "Build a `ColumnTransformer` for a mixed dataframe with 2 numeric and 2 categorical columns.",
            "Verify that `fit_transform(X_train)` and `transform(X_test)` use only train statistics.",
            "Compare model accuracy with and without StandardScaler on LogisticRegression + breast_cancer.",
        ],
        challenge=[
            "Build a full preprocessing pipeline for the titanic dataset: impute + encode + scale + LogReg.",
            "Create a function `summarise_missing(df)` that prints count, %, and suggested imputation strategy.",
            "Compare OHE vs OrdinalEncoder on a nominal column — show why OrdinalEncoder is wrong.",
        ],
    ),
    solutions("""import numpy as np, pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler, MinMaxScaler, RobustScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression

# Imputer
X = np.array([[1,2,np.nan],[4,np.nan,6],[7,8,9],[np.nan,11,12]])
imp = SimpleImputer(strategy='mean')
print(imp.fit_transform(X))

# OHE
cities = np.array([['London'],['Paris'],['Berlin'],['London']])
ohe = OneHotEncoder(sparse_output=False)
print(ohe.fit_transform(cities))

# Mixed ColumnTransformer
df = pd.DataFrame({'age':[25,np.nan,35,42],'salary':[50000,65000,np.nan,80000],
                   'dept':['eng','sales','eng','hr'],'gender':['M','F','M',np.nan]})
y = np.array([0,1,0,1])
num_p = Pipeline([('imp',SimpleImputer(strategy='median')),('sc',StandardScaler())])
cat_p = Pipeline([('imp',SimpleImputer(strategy='most_frequent')),
                  ('ohe',OneHotEncoder(handle_unknown='ignore',sparse_output=False))])
ct = ColumnTransformer([('num',num_p,['age','salary']),('cat',cat_p,['dept','gender'])])
print(ct.fit_transform(df).shape)

# With vs without scaling
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import cross_val_score
Xb, yb = load_breast_cancer(return_X_y=True)
for sc, name in [(None,'No scale'),(StandardScaler(),'Standard')]:
    if sc:
        pipe = Pipeline([('s',sc),('c',LogisticRegression(max_iter=500))])
    else:
        pipe = Pipeline([('c',LogisticRegression(max_iter=500))])
    scores = cross_val_score(pipe, Xb, yb, cv=5)
    print(f'{name}: {scores.mean():.3f}')
"""),

    quiz([
        ("When should you use RobustScaler?", "When the dataset has significant outliers — it uses median and IQR, not mean and std."),
        ("OrdinalEncoder vs OneHotEncoder?", "OrdinalEncoder for ordered categories; OneHotEncoder for nominal (unordered) categories."),
        ("Why fit only on training data?", "Fitting on test data leaks information — the model would see test set statistics during training."),
        ("What is `ColumnTransformer` for?", "Apply different preprocessing pipelines to different column subsets simultaneously."),
    ]),

    recap([
        "`SimpleImputer` — fill missing values with mean, median, or most frequent.",
        "`OneHotEncoder` for nominal, `OrdinalEncoder` for ordered categoricals.",
        "Scalers: Standard (general), MinMax (NNs), Robust (outliers) — fit on train only.",
        "`ColumnTransformer` — apply per-column transforms; combine with `Pipeline`.",
    ]),

    next_lesson("03", "Linear Regression"),
])


# =============================================================================
# 03 — Linear Regression
# =============================================================================
build_notebook("03_Linear_Regression.ipynb", [
    banner("03", "Linear Regression",
           "The simplest predictive model — and the foundation for everything that follows.",
           learn=[
               "The linear model: coefficients and intercept",
               "Fitting with `LinearRegression` (OLS)",
               "Evaluation metrics: MSE, MAE, RMSE, R²",
               "Visualising residuals",
               "Extending with polynomial features",
           ],
           prereq=["Data Preparation"]),
    DIVIDER,

    section(1, "The linear model",
        "Prediction: `y_hat = w0 + w1*x1 + w2*x2 + ... + wn*xn`  \n\n"
        "Ordinary Least Squares minimises the sum of squared residuals:  \n\n"
        "`min Σ (y_i - y_hat_i)²`"),
    *example('''import numpy as np
import matplotlib.pyplot as plt

np.random.seed(42)
X = np.linspace(0, 10, 50).reshape(-1, 1)
y = 2.5 * X.ravel() + 3 + np.random.randn(50) * 2

# Manual OLS for 1-feature case
x_flat = X.ravel()
w1 = np.cov(x_flat, y)[0,1] / np.var(x_flat)
w0 = y.mean() - w1 * x_flat.mean()
print(f"Manual OLS:  w0={w0:.3f}  w1={w1:.3f}")

from sklearn.linear_model import LinearRegression
lr = LinearRegression()
lr.fit(X, y)
print(f"sklearn LR:  intercept={lr.intercept_:.3f}  coef={lr.coef_[0]:.3f}")'''),
    DIVIDER,

    section(2, "sklearn LinearRegression",
        "Attributes after `fit`:\n\n"
        "- `coef_` — feature weights\n"
        "- `intercept_` — bias term\n"
        "- `n_features_in_` — number of input features"),
    *example('''from sklearn.datasets import load_diabetes
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
import numpy as np

X, y = load_diabetes(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

lr = LinearRegression()
lr.fit(X_train, y_train)

print(f"Intercept : {lr.intercept_:.2f}")
print(f"Coefs     : {lr.coef_.round(2)}")
print(f"R2 test   : {lr.score(X_test, y_test):.3f}")'''),
    DIVIDER,

    section(3, "Evaluation metrics",
        "| Metric | Formula | Notes |\n"
        "|--------|---------|-------|\n"
        "| MSE | mean((y - y_hat)²) | Penalises large errors heavily |\n"
        "| MAE | mean(|y - y_hat|) | Robust to outliers |\n"
        "| RMSE | sqrt(MSE) | Same unit as y |\n"
        "| R² | 1 - SS_res/SS_tot | 1=perfect, 0=mean baseline, can be negative |"),
    *example('''from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from sklearn.datasets import load_diabetes
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
import numpy as np

X, y = load_diabetes(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
lr = LinearRegression().fit(X_tr, y_tr)
y_pred = lr.predict(X_te)

mse  = mean_squared_error(y_te, y_pred)
mae  = mean_absolute_error(y_te, y_pred)
r2   = r2_score(y_te, y_pred)
rmse = np.sqrt(mse)
print(f"MSE  = {mse:.2f}")
print(f"RMSE = {rmse:.2f}")
print(f"MAE  = {mae:.2f}")
print(f"R2   = {r2:.3f}")'''),
    DIVIDER,

    section(4, "Residual analysis",
        "A good model has **randomly scattered** residuals (no pattern).  \n"
        "Patterns in residuals = model is missing something (nonlinearity, heteroscedasticity)."),
    *example('''from sklearn.datasets import load_diabetes
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
import numpy as np

X, y = load_diabetes(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
lr = LinearRegression().fit(X_tr, y_tr)

y_pred    = lr.predict(X_te)
residuals = y_te - y_pred

print(f"Mean residual  : {residuals.mean():.2f}   (should be ~0)")
print(f"Std residual   : {residuals.std():.2f}")
print(f"Max residual   : {residuals.max():.2f}")
print(f"Min residual   : {residuals.min():.2f}")

# A good sign: residuals roughly normally distributed
hist, bin_edges = np.histogram(residuals, bins=10)
print("Residual distribution (rough histogram):", hist)'''),
    DIVIDER,

    section(5, "Polynomial features",
        "Linear regression + polynomial features = polynomial regression — still a linear model!"),
    *example('''import numpy as np
from sklearn.preprocessing import PolynomialFeatures
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import r2_score

np.random.seed(42)
X = np.linspace(-3, 3, 100).reshape(-1, 1)
y = X.ravel()**2 + np.random.randn(100) * 0.5

# Degree 1 (straight line — underfits)
pipe1 = Pipeline([("poly", PolynomialFeatures(degree=1)), ("lr", LinearRegression())])
pipe1.fit(X, y)
print(f"Degree 1 R2: {r2_score(y, pipe1.predict(X)):.3f}")

# Degree 2 (correct model)
pipe2 = Pipeline([("poly", PolynomialFeatures(degree=2)), ("lr", LinearRegression())])
pipe2.fit(X, y)
print(f"Degree 2 R2: {r2_score(y, pipe2.predict(X)):.3f}")

# Degree 10 (overfits training data)
pipe10 = Pipeline([("poly", PolynomialFeatures(degree=10)), ("lr", LinearRegression())])
pipe10.fit(X, y)
print(f"Degree 10 R2 (train): {r2_score(y, pipe10.predict(X)):.3f}")'''),

    tricks([
        "`LinearRegression(fit_intercept=False)` — force the line through the origin.",
        "`lr.coef_` is 1D for single-output; 2D for multi-output regression.",
        "`PolynomialFeatures(degree=2, interaction_only=True)` — only cross-terms, no squares.",
        "`cross_val_score(lr, X, y, cv=5, scoring='r2')` — CV R² for reliable estimates.",
        "`mean_squared_error(y, y_pred, squared=False)` — directly returns RMSE.",
    ]),

    facts([
        "LinearRegression uses Singular Value Decomposition (SVD), not gradient descent.",
        "R² can be negative when the model is worse than simply predicting the mean.",
        "Each feature coefficient in linear regression assumes all other features are held constant.",
        "Adding polynomial features of degree d to n features creates O(n^d) new features.",
    ]),

    pitfalls([
        "Don't use R² alone — always also check residual plots for patterns.",
        "Polynomial features grow exponentially — degree 5 with 10 features = 3003 features.",
        "Extrapolation: linear models can predict crazy values outside the training range.",
        "Correlated features cause unstable coefficients (multicollinearity) — check VIF.",
    ]),

    *practice(
        warmup=[
            "Fit LinearRegression on the diabetes dataset and print coef_ and intercept_.",
            "Compute MSE, MAE, and R² for a LinearRegression on the diabetes test set.",
            "Create polynomial features of degree 2 from a single feature and print the shape.",
        ],
        core=[
            "Fit LinearRegression and plot predicted vs actual values for diabetes test set.",
            "Plot residuals vs predicted values — check for patterns.",
            "Compare degree 1, 2, 3, 5 polynomial regression R² on train and test sets.",
            "Use `fetch_california_housing` — fit LinearRegression and compute RMSE.",
        ],
        challenge=[
            "Implement simple OLS (w = (X^T X)^-1 X^T y) from scratch and compare to sklearn.",
            "Detect multicollinearity: compute the correlation matrix of diabetes features.",
            "Find the optimal polynomial degree by plotting CV R² vs degree (1 to 8).",
        ],
    ),
    solutions("""from sklearn.datasets import load_diabetes, fetch_california_housing
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import PolynomialFeatures
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import numpy as np

X, y = load_diabetes(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
lr = LinearRegression().fit(X_tr, y_tr)
print('coef:', lr.coef_.round(2))
print('intercept:', lr.intercept_.round(2))

y_pred = lr.predict(X_te)
print('MSE:', mean_squared_error(y_te, y_pred).round(2))
print('MAE:', mean_absolute_error(y_te, y_pred).round(2))
print('R2 :', r2_score(y_te, y_pred).round(3))
print('RMSE:', np.sqrt(mean_squared_error(y_te, y_pred)).round(2))

# Polynomial degree comparison
np.random.seed(42)
Xp = np.linspace(-3,3,100).reshape(-1,1)
yp = Xp.ravel()**2 + np.random.randn(100)*0.5
Xp_tr,Xp_te,yp_tr,yp_te = train_test_split(Xp,yp,test_size=0.2,random_state=42)
for deg in [1,2,3,5]:
    pipe = Pipeline([('poly',PolynomialFeatures(degree=deg)),('lr',LinearRegression())])
    pipe.fit(Xp_tr,yp_tr)
    tr_r2 = r2_score(yp_tr, pipe.predict(Xp_tr))
    te_r2 = r2_score(yp_te, pipe.predict(Xp_te))
    print(f'degree={deg}  train R2={tr_r2:.3f}  test R2={te_r2:.3f}')

# OLS from scratch
Xa = np.column_stack([np.ones(len(X_tr)), X_tr])
w = np.linalg.lstsq(Xa, y_tr, rcond=None)[0]
print('Manual intercept:', w[0].round(2), '  sklearn:', lr.intercept_.round(2))
"""),

    quiz([
        ("What does R²=0 mean?", "The model predicts no better than simply predicting the mean of y — the baseline."),
        ("MSE vs MAE — which is more sensitive to outliers?", "MSE — it squares the errors, so large errors get disproportionately penalised."),
        ("What does PolynomialFeatures(degree=2) do?", "Adds squared and cross-product terms — e.g., x1, x2 → x1, x2, x1^2, x1*x2, x2^2."),
        ("Is polynomial regression a linear model?", "Yes — it is linear in the coefficients, even though it fits nonlinear shapes in the feature space."),
    ]),

    recap([
        "Linear model: `y_hat = intercept + coef_ @ X` — fit by minimising squared residuals (OLS).",
        "Metrics: R² (proportion of variance explained), RMSE (interpretable error in y units).",
        "Residuals should be randomly scattered — patterns mean missing structure.",
        "`PolynomialFeatures` extends linear regression to polynomial curves — watch for overfitting.",
    ]),

    next_lesson("04", "Logistic Regression"),
])


# =============================================================================
# 04 — Logistic Regression
# =============================================================================
build_notebook("04_Logistic_Regression.ipynb", [
    banner("04", "Logistic Regression",
           "Classification via probabilities — the workhorse of binary classification.",
           learn=[
               "The sigmoid function: converting scores to probabilities",
               "Binary classification with `LogisticRegression`",
               "Multi-class: one-vs-rest (OvR) and softmax",
               "The `C` parameter — regularisation strength",
               "Classification report and confusion matrix",
           ],
           prereq=["Linear Regression"]),
    DIVIDER,

    section(1, "From regression to classification",
        "Linear regression outputs an unbounded number. To get a probability (0–1):  \n\n"
        "**Sigmoid**: `σ(z) = 1 / (1 + e^(-z))`  \n\n"
        "Logistic regression: `P(y=1|X) = σ(w·X + b)`  \n"
        "Decision boundary: predict class 1 if `P(y=1|X) > 0.5`."),
    *example('''import numpy as np

def sigmoid(z):
    return 1 / (1 + np.exp(-z))

z = np.array([-3, -2, -1, 0, 1, 2, 3])
print("z         :", z)
print("sigmoid(z):", sigmoid(z).round(3))

# At z=0 → 0.5 (decision boundary)
# z>0 → predict class 1, z<0 → predict class 0'''),
    DIVIDER,

    section(2, "Binary classification",
        "LogisticRegression in sklearn minimises the log-loss (cross-entropy) with L2 regularisation by default."),
    *example('''from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, confusion_matrix

X, y = load_breast_cancer(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

sc = StandardScaler()
X_tr_s = sc.fit_transform(X_tr)
X_te_s  = sc.transform(X_te)

clf = LogisticRegression(C=1.0, max_iter=500)
clf.fit(X_tr_s, y_tr)

y_pred = clf.predict(X_te_s)
print(classification_report(y_te, y_pred, target_names=["malignant","benign"]))
print("Confusion matrix:")
print(confusion_matrix(y_te, y_pred))'''),
    DIVIDER,

    section(3, "Predict probabilities",
        "`predict_proba` returns `[P(class_0), P(class_1)]` for each sample."),
    *example('''from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

X, y = load_breast_cancer(return_X_y=True)
X_tr,X_te,y_tr,y_te = train_test_split(X,y,test_size=0.2,stratify=y,random_state=42)
sc = StandardScaler()
clf = LogisticRegression(max_iter=500).fit(sc.fit_transform(X_tr), y_tr)

probs = clf.predict_proba(sc.transform(X_te[:5]))
for i, (p, true) in enumerate(zip(probs, y_te[:5])):
    pred = clf.classes_[p.argmax()]
    print(f"Sample {i}: P(mal)={p[0]:.3f}  P(ben)={p[1]:.3f}  pred={pred}  true={true}")'''),
    DIVIDER,

    section(4, "Multi-class classification",
        "Strategies: **OvR** (one-vs-rest) — n binary classifiers; **Softmax** (multinomial) — joint."),
    *example('''from sklearn.datasets import load_iris
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report

X, y = load_iris(return_X_y=True)
X_tr,X_te,y_tr,y_te = train_test_split(X,y,test_size=0.2,stratify=y,random_state=42)
sc = StandardScaler()

# OvR
clf_ovr = LogisticRegression(multi_class="ovr", max_iter=500)
clf_ovr.fit(sc.fit_transform(X_tr), y_tr)
print("OvR accuracy:", clf_ovr.score(sc.transform(X_te), y_te))

# Softmax (multinomial)
clf_mn = LogisticRegression(multi_class="multinomial", solver="lbfgs", max_iter=500)
clf_mn.fit(sc.fit_transform(X_tr), y_tr)
print("Softmax accuracy:", clf_mn.score(sc.transform(X_te), y_te))'''),
    DIVIDER,

    section(5, "The C parameter — regularisation",
        "`C = 1/lambda` — **larger C = less regularisation = more flexibility** (can overfit)  \n"
        "`C = 1/lambda` — **smaller C = more regularisation = simpler model** (can underfit)"),
    *example('''from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
import numpy as np

X, y = load_breast_cancer(return_X_y=True)

for C in [0.001, 0.01, 0.1, 1, 10, 100]:
    pipe = Pipeline([("sc", StandardScaler()),
                     ("lr", LogisticRegression(C=C, max_iter=1000))])
    score = cross_val_score(pipe, X, y, cv=5, scoring="accuracy").mean()
    print(f"C={C:7.3f}  CV accuracy={score:.4f}")'''),

    tricks([
        "`solver='lbfgs'` for small datasets; `solver='saga'` for L1 or large datasets.",
        "`LogisticRegressionCV` — automatically tunes `C` with cross-validation.",
        "`class_weight='balanced'` — adjusts for imbalanced classes automatically.",
        "`coef_` gives feature weights — positive coef means that feature pushes toward class 1.",
        "`decision_function(X)` returns the raw linear score before sigmoid.",
    ]),

    facts([
        "Logistic regression, despite the name, is a classification algorithm.",
        "The loss function is log-loss (binary cross-entropy) — not mean squared error.",
        "Logistic regression is the building block of neural network output layers.",
        "Maximum likelihood estimation (MLE) and minimising log-loss are equivalent for logistic regression.",
    ]),

    pitfalls([
        "LogisticRegression requires feature scaling — SVM and LR are distance-based algorithms.",
        "With `max_iter` too low, the solver may not converge — always check for ConvergenceWarning.",
        "Class imbalance distorts the decision boundary — use `class_weight='balanced'`.",
        "High C (low regularisation) with many features → overfitting. Tune C with CV.",
    ]),

    *practice(
        warmup=[
            "Compute sigmoid([-3, -1, 0, 1, 3]) manually.",
            "Fit LogisticRegression on iris — print accuracy and predict_proba for 3 samples.",
            "Print the confusion matrix for breast_cancer with LogisticRegression.",
        ],
        core=[
            "Compare OvR vs multinomial LogisticRegression on the digits dataset.",
            "Plot CV accuracy vs C values [0.001, 0.01, 0.1, 1, 10, 100].",
            "Use `classification_report` — interpret precision vs recall tradeoff for breast_cancer.",
            "Apply `class_weight='balanced'` on an imbalanced dataset and compare F1 score.",
        ],
        challenge=[
            "Use `LogisticRegressionCV` to find the best C on breast_cancer.",
            "Plot the ROC curve for breast_cancer LogisticRegression (use predict_proba).",
            "Implement logistic regression from scratch: sigmoid, log-loss, gradient, 100-step GD.",
        ],
    ),
    solutions("""import numpy as np
from sklearn.datasets import load_iris, load_breast_cancer, load_digits
from sklearn.linear_model import LogisticRegression, LogisticRegressionCV
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score

# Sigmoid
def sigmoid(z): return 1/(1+np.exp(-z))
print(sigmoid(np.array([-3,-1,0,1,3])).round(3))

# OvR vs Multinomial on digits
Xd, yd = load_digits(return_X_y=True)
Xd_tr,Xd_te,yd_tr,yd_te = train_test_split(Xd,yd,test_size=0.2,random_state=42)
sc = StandardScaler()
for mc in ['ovr','multinomial']:
    clf = LogisticRegression(multi_class=mc, max_iter=2000, solver='lbfgs')
    clf.fit(sc.fit_transform(Xd_tr), yd_tr)
    print(f'{mc}: {clf.score(sc.transform(Xd_te), yd_te):.3f}')

# C sweep
Xb, yb = load_breast_cancer(return_X_y=True)
for C in [0.001,0.01,0.1,1,10,100]:
    pipe = Pipeline([('sc',StandardScaler()),('lr',LogisticRegression(C=C,max_iter=1000))])
    score = cross_val_score(pipe, Xb, yb, cv=5).mean()
    print(f'C={C:.3f}: {score:.4f}')

# ROC AUC
Xb_tr,Xb_te,yb_tr,yb_te = train_test_split(Xb,yb,test_size=0.2,stratify=yb,random_state=42)
pipe = Pipeline([('sc',StandardScaler()),('lr',LogisticRegression(max_iter=500))])
pipe.fit(Xb_tr, yb_tr)
probs = pipe.predict_proba(Xb_te)[:,1]
print('ROC AUC:', roc_auc_score(yb_te, probs).round(4))
"""),

    quiz([
        ("What does C control in LogisticRegression?", "Inverse regularisation strength — larger C = less regularisation = more complex boundary."),
        ("Why does logistic regression need feature scaling?", "The solver uses gradient-based optimisation — unscaled features cause different step sizes per feature."),
        ("OvR vs multinomial multi-class?", "OvR trains n binary classifiers independently; multinomial trains a joint model with softmax."),
        ("What is the decision threshold by default?", "0.5 — predict class 1 if P(y=1|X) > 0.5. Change with custom threshold on predict_proba."),
    ]),

    recap([
        "Logistic regression = linear model + sigmoid = probability of class 1.",
        "`C` controls regularisation: large C → flexible (overfit risk), small C → regularised.",
        "`predict_proba` returns class probabilities — default threshold is 0.5.",
        "Multi-class: `multi_class='ovr'` or `'multinomial'` — defaults depend on solver.",
    ]),

    next_lesson("05", "Decision Trees"),
])


# =============================================================================
# 05 — Decision Trees
# =============================================================================
build_notebook("05_Decision_Trees.ipynb", [
    banner("05", "Decision Trees",
           "Interpretable, non-parametric models that partition the feature space.",
           learn=[
               "How trees split: Gini impurity and entropy",
               "Training `DecisionTreeClassifier` and `DecisionTreeRegressor`",
               "Controlling depth to prevent overfitting",
               "Visualising trees with `export_text` and `plot_tree`",
               "Feature importance from trees",
           ],
           prereq=["Introduction"]),
    DIVIDER,

    section(1, "How a decision tree splits",
        "At each node, find the feature and threshold that best separates classes.  \n\n"
        "**Gini impurity**: `G = 1 - Σ p_k²` — 0 = pure, 0.5 = worst (binary)  \n"
        "**Entropy**: `H = -Σ p_k * log2(p_k)` — 0 = pure"),
    *example('''import numpy as np

def gini(y):
    classes, counts = np.unique(y, return_counts=True)
    p = counts / len(y)
    return 1 - np.sum(p**2)

def entropy(y):
    classes, counts = np.unique(y, return_counts=True)
    p = counts / len(y)
    return -np.sum(p * np.log2(p + 1e-9))

# Pure node (all same class)
y_pure = np.array([1,1,1,1,1])
# Mixed node (50/50)
y_mixed = np.array([0,0,0,1,1,1])

print(f"Pure   — Gini: {gini(y_pure):.3f}  Entropy: {entropy(y_pure):.3f}")
print(f"Mixed  — Gini: {gini(y_mixed):.3f}  Entropy: {entropy(y_mixed):.3f}")'''),
    DIVIDER,

    section(2, "Training a Decision Tree",
        "Key hyperparameters:\n\n"
        "- `max_depth` — maximum tree depth (None = unlimited → overfits)\n"
        "- `min_samples_split` — minimum samples to split a node\n"
        "- `min_samples_leaf` — minimum samples in a leaf\n"
        "- `criterion` — 'gini' or 'entropy'"),
    *example('''from sklearn.datasets import load_iris
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split

X, y = load_iris(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)

for max_depth in [1, 2, 3, 5, None]:
    clf = DecisionTreeClassifier(max_depth=max_depth, random_state=42)
    clf.fit(X_tr, y_tr)
    tr_acc = clf.score(X_tr, y_tr)
    te_acc = clf.score(X_te, y_te)
    n_leaves = clf.get_n_leaves()
    print(f"depth={str(max_depth):4s}  train={tr_acc:.3f}  test={te_acc:.3f}  leaves={n_leaves}")'''),
    DIVIDER,

    section(3, "Visualising the tree",
        "`export_text` prints an ASCII tree — easy to share or log."),
    *example('''from sklearn.datasets import load_iris
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.model_selection import train_test_split

X, y = load_iris(return_X_y=True)
feature_names = load_iris().feature_names
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)

clf = DecisionTreeClassifier(max_depth=3, random_state=42)
clf.fit(X_tr, y_tr)

print(export_text(clf, feature_names=list(feature_names)))'''),
    DIVIDER,

    section(4, "Feature importances",
        "Tree-based feature importances = mean decrease in Gini/entropy over all splits using that feature."),
    *example('''from sklearn.datasets import load_breast_cancer
from sklearn.tree import DecisionTreeClassifier
import numpy as np

X, y = load_breast_cancer(return_X_y=True)
feature_names = load_breast_cancer().feature_names

clf = DecisionTreeClassifier(max_depth=5, random_state=42)
clf.fit(X, y)

importances = clf.feature_importances_
top_idx = np.argsort(importances)[::-1][:8]
print("Top 8 features:")
for i in top_idx:
    print(f"  {feature_names[i]:35s}: {importances[i]:.4f}")'''),
    DIVIDER,

    section(5, "Regression trees",
        "Same algorithm but splits minimise MSE instead of Gini/entropy."),
    *example('''from sklearn.tree import DecisionTreeRegressor
from sklearn.datasets import load_diabetes
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score
import numpy as np

X, y = load_diabetes(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)

for max_depth in [2, 4, 6, None]:
    reg = DecisionTreeRegressor(max_depth=max_depth, random_state=42)
    reg.fit(X_tr, y_tr)
    print(f"depth={str(max_depth):4s}  train R2={reg.score(X_tr,y_tr):.3f}"
          f"  test R2={reg.score(X_te,y_te):.3f}")'''),

    tricks([
        "`clf.get_depth()` and `clf.get_n_leaves()` — inspect the fitted tree.",
        "`min_impurity_decrease=0.01` — prune splits that provide little information gain.",
        "`ccp_alpha` (cost-complexity pruning) — post-pruning parameter for cleaner trees.",
        "Use `cross_val_score` to find the best `max_depth` instead of looking at train accuracy.",
        "`export_graphviz(clf, ...)` — export to DOT format for full graphical visualisation.",
    ]),

    facts([
        "Decision trees are the only popular ML algorithm that can be fully visualised and interpreted.",
        "A fully grown tree memorises the training data — every leaf has exactly one sample.",
        "CART (Classification and Regression Trees) is the algorithm behind sklearn trees.",
        "Gini impurity and entropy give almost identical results — Gini is faster to compute.",
    ]),

    pitfalls([
        "Unlimited depth always overfits — always set `max_depth` or use ensemble methods.",
        "Trees are high variance — small changes in training data can produce very different trees.",
        "Feature importances can be biased toward high-cardinality features.",
        "`DecisionTreeClassifier` does not need feature scaling — it only uses thresholds.",
    ]),

    *practice(
        warmup=[
            "Train DecisionTreeClassifier on iris with `max_depth=2` — print accuracy.",
            "Print the ASCII tree using `export_text`.",
            "Compare Gini vs entropy criterion on breast_cancer — which is better?",
        ],
        core=[
            "Plot train vs test accuracy for `max_depth` in range 1 to 20 — find the sweet spot.",
            "Print the top 5 most important features for breast_cancer.",
            "Train DecisionTreeRegressor on diabetes — compare depths 2, 4, 8, None.",
            "Use `cross_val_score` to find the best `max_depth` from 1 to 15.",
        ],
        challenge=[
            "Implement Gini impurity and information gain from scratch for a single split.",
            "Use `cost_complexity_pruning_path` to find optimal `ccp_alpha` for breast_cancer.",
            "Train a tree on 20% of iris, show how the tree changes with 5 different train samples.",
        ],
    ),
    solutions("""import numpy as np
from sklearn.datasets import load_iris, load_breast_cancer, load_diabetes
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor, export_text
from sklearn.model_selection import train_test_split, cross_val_score

X, y = load_iris(return_X_y=True)
X_tr,X_te,y_tr,y_te = train_test_split(X,y,test_size=0.2,random_state=42)

clf = DecisionTreeClassifier(max_depth=2, random_state=42)
clf.fit(X_tr,y_tr)
print('Accuracy:', clf.score(X_te,y_te))
print(export_text(clf, feature_names=list(load_iris().feature_names)))

# depth sweep
for d in range(1,21):
    clf = DecisionTreeClassifier(max_depth=d,random_state=42)
    clf.fit(X_tr,y_tr)
    tr=clf.score(X_tr,y_tr); te=clf.score(X_te,y_te)
    print(f'd={d:2d}  train={tr:.3f}  test={te:.3f}')

# Feature importances
Xb, yb = load_breast_cancer(return_X_y=True)
clf = DecisionTreeClassifier(max_depth=5,random_state=42).fit(Xb,yb)
fi = clf.feature_importances_
for i in np.argsort(fi)[::-1][:5]:
    print(f'{load_breast_cancer().feature_names[i]:35s}: {fi[i]:.4f}')

# Best depth via CV
scores = [cross_val_score(DecisionTreeClassifier(max_depth=d,random_state=42),
                          Xb,yb,cv=5).mean() for d in range(1,16)]
print('Best depth:', np.argmax(scores)+1, 'CV acc:', max(scores).round(4))
"""),

    quiz([
        ("What is Gini impurity of a pure node?", "0 — all samples belong to the same class."),
        ("Why does unlimited depth always overfit?", "The tree memorises training data — each leaf can have a single sample with 100% training accuracy."),
        ("Do trees need feature scaling?", "No — trees use thresholds, not distances or gradient descent."),
        ("What does feature_importances_ measure?", "Mean decrease in Gini (or entropy) over all splits that use that feature."),
    ]),

    recap([
        "Trees split on thresholds to maximise purity (Gini or entropy).",
        "`max_depth` is the key regularisation hyperparameter — always tune it.",
        "Feature importances = mean decrease in impurity — useful for feature selection.",
        "Trees are interpretable but high-variance — prefer Random Forests for real tasks.",
    ]),

    next_lesson("06", "Random Forests"),
])


# =============================================================================
# 06 — Random Forests
# =============================================================================
build_notebook("06_Random_Forests.ipynb", [
    banner("06", "Random Forests",
           "Ensembles of trees: reduce variance and achieve state-of-the-art performance.",
           learn=[
               "Bootstrap aggregation (bagging) — why averaging trees helps",
               "Random feature subsampling — the key ingredient",
               "Training `RandomForestClassifier` and `RandomForestRegressor`",
               "Out-of-bag (OOB) error estimation",
               "Feature importances and permutation importance",
           ],
           prereq=["Decision Trees"]),
    DIVIDER,

    section(1, "From one tree to a forest",
        "Single tree: **high variance** — sensitive to training data.  \n"
        "Solution: **bagging** (Bootstrap AGGregatING):\n"
        "1. Sample N training sets with replacement (**bootstrap**)\n"
        "2. Train a tree on each\n"
        "3. **Average** predictions (regression) or **majority vote** (classification)"),
    *example('''from sklearn.datasets import load_iris
from sklearn.tree import DecisionTreeClassifier
from sklearn.utils import resample
import numpy as np

X, y = load_iris(return_X_y=True)
np.random.seed(42)

# Manual bagging: 10 trees
preds = []
for i in range(10):
    X_boot, y_boot = resample(X, y, random_state=i)
    tree = DecisionTreeClassifier(random_state=i)
    tree.fit(X_boot, y_boot)
    preds.append(tree.predict(X))

# Majority vote
preds = np.array(preds)
from scipy.stats import mode
final_pred = mode(preds, axis=0).mode
acc_single = max(DecisionTreeClassifier(random_state=i).fit(X, y).score(X, y) for i in range(10))
print("Bagging accuracy (manual):", (final_pred == y).mean().round(3))'''),
    DIVIDER,

    section(2, "RandomForestClassifier",
        "Random Forest = Bagging + **random feature subsampling** at each split.  \n"
        "This decorrelates the trees — the ensemble is stronger."),
    *example('''from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

X, y = load_breast_cancer(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

rf = RandomForestClassifier(
    n_estimators=100,    # number of trees
    max_features="sqrt", # features per split (sqrt(n_features) is default for classification)
    max_depth=None,      # individual trees grow fully
    random_state=42
)
rf.fit(X_tr, y_tr)
print(f"Train accuracy: {rf.score(X_tr, y_tr):.3f}")
print(f"Test  accuracy: {rf.score(X_te, y_te):.3f}")'''),
    DIVIDER,

    section(3, "Out-of-bag (OOB) error",
        "Each tree is trained on ~63% of data (bootstrap). The remaining 37% = **OOB samples**.  \n"
        "OOB error ≈ CV estimate — free, no extra computation!"),
    *example('''from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import RandomForestClassifier

X, y = load_breast_cancer(return_X_y=True)

rf = RandomForestClassifier(
    n_estimators=200,
    oob_score=True,     # enable OOB evaluation
    random_state=42
)
rf.fit(X, y)
print(f"OOB score (accuracy): {rf.oob_score_:.4f}")
print(f"Training accuracy   : {rf.score(X, y):.4f}")'''),
    DIVIDER,

    section(4, "Feature importances",
        "Two types:\n\n"
        "1. **Impurity-based** (`feature_importances_`) — fast, can be biased for high-cardinality features\n"
        "2. **Permutation importance** (`permutation_importance`) — shuffles each feature, measures accuracy drop — more reliable"),
    *example('''from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
import numpy as np

X, y = load_breast_cancer(return_X_y=True)
feature_names = load_breast_cancer().feature_names

rf = RandomForestClassifier(n_estimators=100, random_state=42)
rf.fit(X, y)

# Impurity-based
top_idx = np.argsort(rf.feature_importances_)[::-1][:5]
print("Top 5 (impurity):")
for i in top_idx:
    print(f"  {feature_names[i]:35s}: {rf.feature_importances_[i]:.4f}")

# Permutation importance
result = permutation_importance(rf, X, y, n_repeats=10, random_state=42)
top_perm = np.argsort(result.importances_mean)[::-1][:5]
print("Top 5 (permutation):")
for i in top_perm:
    print(f"  {feature_names[i]:35s}: {result.importances_mean[i]:.4f}")'''),
    DIVIDER,

    section(5, "RandomForestRegressor",
        "Same algorithm for continuous targets — averages tree predictions."),
    *example('''from sklearn.datasets import fetch_california_housing
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error
import numpy as np

X, y = fetch_california_housing(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)

rf = RandomForestRegressor(n_estimators=100, random_state=42)
rf.fit(X_tr, y_tr)

rmse = np.sqrt(mean_squared_error(y_te, rf.predict(X_te)))
print(f"Test R2  : {rf.score(X_te, y_te):.3f}")
print(f"Test RMSE: {rmse:.3f}")'''),

    tricks([
        "`n_estimators=100` is a good default — accuracy plateaus after ~200 trees.",
        "`max_features='sqrt'` (classification), `max_features=1/3` (regression) — default values.",
        "`n_jobs=-1` — use all CPU cores for parallel training.",
        "`oob_score=True` — get free cross-validation estimate without extra compute.",
        "`warm_start=True` — add more trees to an existing forest without retraining.",
    ]),

    facts([
        "Random Forests were introduced by Leo Breiman in 2001.",
        "The 'random' in Random Forest refers to random feature subsampling at each split.",
        "Bootstrap sampling covers ~63.2% of unique samples (1 - 1/e ≈ 0.632).",
        "Random Forests are among the best off-the-shelf algorithms — often competitive with boosting.",
    ]),

    pitfalls([
        "Random Forests don't extrapolate — predictions are bounded by the training range.",
        "Feature importances can be misleading for correlated features — use permutation importance.",
        "Large forests with deep trees use a lot of memory — `max_depth=15-20` helps.",
        "Random Forests don't need feature scaling — they use thresholds.",
    ]),

    *practice(
        warmup=[
            "Train RandomForestClassifier (100 trees) on iris — print train and test accuracy.",
            "Enable `oob_score=True` and print the OOB score on breast_cancer.",
            "Print the top 5 most important features for the breast_cancer dataset.",
        ],
        core=[
            "Compare accuracy of 1, 10, 50, 100, 200, 500 trees on breast_cancer.",
            "Compare impurity-based vs permutation importance for the top 5 features.",
            "Train RandomForestRegressor on california_housing — print R² and RMSE.",
            "Use `n_jobs=-1` and time the training with 100 vs 500 trees.",
        ],
        challenge=[
            "Build a manual bagging classifier with 20 DecisionTrees — compare to RandomForestClassifier.",
            "Find optimal `n_estimators` and `max_depth` using cross-validation.",
            "Plot OOB error vs number of trees (1 to 200) to find the convergence point.",
        ],
    ),
    solutions("""from sklearn.datasets import load_iris, load_breast_cancer, fetch_california_housing
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.inspection import permutation_importance
from sklearn.metrics import mean_squared_error
import numpy as np, time

# Basic RF
X, y = load_iris(return_X_y=True)
X_tr,X_te,y_tr,y_te = train_test_split(X,y,test_size=0.2,random_state=42)
rf = RandomForestClassifier(n_estimators=100,random_state=42)
rf.fit(X_tr,y_tr)
print('Iris train/test:', rf.score(X_tr,y_tr), rf.score(X_te,y_te))

# OOB
Xb,yb = load_breast_cancer(return_X_y=True)
rf = RandomForestClassifier(n_estimators=100,oob_score=True,random_state=42)
rf.fit(Xb,yb)
print('OOB score:', rf.oob_score_)

# n_estimators comparison
Xb_tr,Xb_te,yb_tr,yb_te = train_test_split(Xb,yb,test_size=0.2,random_state=42)
for n in [1,10,50,100,200,500]:
    rf = RandomForestClassifier(n_estimators=n,random_state=42,n_jobs=-1)
    rf.fit(Xb_tr,yb_tr)
    print(f'n={n:3d}: {rf.score(Xb_te,yb_te):.4f}')

# Regression
Xc,yc = fetch_california_housing(return_X_y=True)
Xc_tr,Xc_te,yc_tr,yc_te = train_test_split(Xc,yc,test_size=0.2,random_state=42)
rf = RandomForestRegressor(n_estimators=100,random_state=42,n_jobs=-1)
rf.fit(Xc_tr,yc_tr)
print('R2:', rf.score(Xc_te,yc_te).round(3))
print('RMSE:', np.sqrt(mean_squared_error(yc_te,rf.predict(Xc_te))).round(3))
"""),

    quiz([
        ("Why are Random Forests better than a single tree?", "Averaging many uncorrelated trees reduces variance without increasing bias."),
        ("What is OOB error?", "Error on the ~37% of samples not seen by each tree — a free cross-validation estimate."),
        ("Max features in RF vs single tree?", "Single tree uses all features; RF samples sqrt(n_features) at each split to decorrelate trees."),
        ("Impurity importance vs permutation importance?", "Impurity: fast but biased for correlated/high-cardinality features. Permutation: slower but unbiased."),
    ]),

    recap([
        "Bagging: bootstrap sample N datasets, train N trees, average predictions.",
        "Random Forest adds feature subsampling — decorrelates trees, reduces variance.",
        "`oob_score=True` gives a free CV estimate — use it instead of a held-out val set.",
        "`n_jobs=-1` — always parallelize training for large forests.",
    ]),

    next_lesson("07", "SVM"),
])


# =============================================================================
# 07 — SVM
# =============================================================================
build_notebook("07_SVM.ipynb", [
    banner("07", "Support Vector Machines",
           "Maximum margin classifiers — robust, powerful, and kernel-capable.",
           learn=[
               "The maximum margin decision boundary",
               "Soft margin: the `C` hyperparameter",
               "Kernel trick: linear, RBF, polynomial",
               "Training `SVC` and `SVR` with sklearn",
               "When to use SVM vs other classifiers",
           ],
           prereq=["Data Preparation", "Logistic Regression"]),
    DIVIDER,

    section(1, "Maximum margin",
        "SVM finds the hyperplane that **maximises the margin** between classes.  \n\n"
        "- **Support vectors**: the training points closest to the boundary\n"
        "- **Margin**: distance from boundary to nearest support vectors\n"
        "- Larger margin → better generalisation"),
    *example('''from sklearn.datasets import make_classification
from sklearn.svm import SVC
from sklearn.model_selection import train_test_split
import numpy as np

# Linearly separable 2D dataset
X, y = make_classification(n_samples=200, n_features=2, n_redundant=0,
                            n_informative=2, random_state=42, n_clusters_per_class=1)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)

# Linear kernel SVM
svc = SVC(kernel="linear", C=1.0)
svc.fit(X_tr, y_tr)
print(f"Accuracy: {svc.score(X_te, y_te):.3f}")
print(f"Number of support vectors: {svc.support_vectors_.shape[0]}")
print(f"Support vectors per class: {svc.n_support_}")'''),
    DIVIDER,

    section(2, "The C parameter — soft margin",
        "Hard margin SVM fails if classes overlap. **Soft margin** (C parameter) allows some misclassifications:  \n\n"
        "- **Large C**: small margin, few errors tolerated → complex boundary, overfit risk\n"
        "- **Small C**: large margin, more errors tolerated → simpler boundary, underfit risk"),
    *example('''from sklearn.datasets import load_breast_cancer
from sklearn.svm import SVC
from sklearn.model_selection import cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

X, y = load_breast_cancer(return_X_y=True)

for C in [0.01, 0.1, 1, 10, 100]:
    pipe = Pipeline([("sc", StandardScaler()),
                     ("svc", SVC(kernel="rbf", C=C))])
    score = cross_val_score(pipe, X, y, cv=5).mean()
    print(f"C={C:6.2f}  CV accuracy={score:.4f}")'''),
    DIVIDER,

    section(3, "The kernel trick",
        "Map data to a higher-dimensional space where it becomes linearly separable — without explicitly computing the transformation.  \n\n"
        "| Kernel | Function | When to use |\n"
        "|--------|----------|-------------|\n"
        "| `linear` | `x^T x'` | Linearly separable data |\n"
        "| `rbf` (Gaussian) | `exp(-gamma||x-x'||^2)` | Most cases — default |\n"
        "| `poly` | `(gamma x^T x' + r)^d` | Text, structured data |"),
    *example('''from sklearn.datasets import make_moons
from sklearn.svm import SVC
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

X, y = make_moons(n_samples=300, noise=0.2, random_state=42)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
sc = StandardScaler()
X_tr_s = sc.fit_transform(X_tr)
X_te_s  = sc.transform(X_te)

for kernel in ["linear", "rbf", "poly"]:
    svc = SVC(kernel=kernel, C=1.0, gamma="scale")
    svc.fit(X_tr_s, y_tr)
    print(f"kernel={kernel:8s}  accuracy={svc.score(X_te_s, y_te):.3f}")'''),
    DIVIDER,

    section(4, "SVM on real data",
        "SVM with RBF kernel is very competitive on medium-sized datasets (~1000–100000 samples)."),
    *example('''from sklearn.datasets import load_digits
from sklearn.svm import SVC
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

X, y = load_digits(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

pipe = Pipeline([
    ("sc", StandardScaler()),
    ("svc", SVC(kernel="rbf", C=5.0, gamma="scale")),
])
pipe.fit(X_tr, y_tr)
print(f"Digits test accuracy: {pipe.score(X_te, y_te):.4f}")

cv_score = cross_val_score(pipe, X, y, cv=5).mean()
print(f"CV accuracy         : {cv_score:.4f}")'''),
    DIVIDER,

    section(5, "SVR — Support Vector Regression",
        "SVR uses the same margin idea for regression — predict within an epsilon-insensitive tube."),
    *example('''from sklearn.svm import SVR
from sklearn.datasets import load_diabetes
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import r2_score

X, y = load_diabetes(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)

for kernel in ["linear", "rbf"]:
    pipe = Pipeline([
        ("sc",  StandardScaler()),
        ("svr", SVR(kernel=kernel, C=100, epsilon=0.1)),
    ])
    pipe.fit(X_tr, y_tr)
    r2 = r2_score(y_te, pipe.predict(X_te))
    print(f"SVR {kernel:8s}  R2={r2:.3f}")'''),

    tricks([
        "Always `StandardScaler` before SVM — it is highly sensitive to feature scale.",
        "`gamma='scale'` (default): `1 / (n_features * X.var())` — adaptive gamma.",
        "For large datasets (>50000) use `LinearSVC` — much faster than `SVC(kernel='linear')`.",
        "`SVC(probability=True)` — enables `predict_proba` but is slower (uses Platt scaling).",
        "`class_weight='balanced'` — handles class imbalance.",
    ]),

    facts([
        "SVM was introduced by Cortes and Vapnik in 1995.",
        "The kernel trick was independently discovered by Boser, Guyon, and Vapnik in 1992.",
        "SVM is a convex optimisation problem — always finds the global optimum.",
        "SVM is memory-efficient: only support vectors are stored, not all training points.",
    ]),

    pitfalls([
        "SVM does not scale to very large datasets (>100000 rows) — use SGDClassifier instead.",
        "Forgetting to scale features is the most common SVM mistake.",
        "`SVC(probability=True)` slows training significantly — avoid if probabilities not needed.",
        "The RBF kernel has two hyperparameters (C and gamma) — always tune both together.",
    ]),

    *practice(
        warmup=[
            "Train SVC(kernel='rbf') on breast_cancer with StandardScaler — print accuracy.",
            "Compare linear vs rbf kernel on make_moons dataset.",
            "Print the number of support vectors for each class on iris.",
        ],
        core=[
            "Sweep C values [0.01, 0.1, 1, 10, 100] with rbf kernel on breast_cancer — plot CV accuracy.",
            "Compare SVC vs LogisticRegression vs RandomForest on digits dataset.",
            "Train SVR with rbf kernel on diabetes — compare R² to LinearRegression.",
            "Build a Pipeline with StandardScaler + SVC — verify it prevents test leakage.",
        ],
        challenge=[
            "Grid search C and gamma simultaneously on breast_cancer (use GridSearchCV).",
            "Show that SVC without StandardScaler performs much worse — compare accuracy.",
            "Compare `SVC` vs `LinearSVC` training time on a 5000-sample dataset.",
        ],
    ),
    solutions("""from sklearn.datasets import load_breast_cancer, load_digits, load_diabetes, make_moons
from sklearn.svm import SVC, SVR, LinearSVC
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import r2_score
import numpy as np, time

# Basic SVC
Xb,yb = load_breast_cancer(return_X_y=True)
pipe = Pipeline([('sc',StandardScaler()),('svc',SVC(kernel='rbf'))])
Xb_tr,Xb_te,yb_tr,yb_te = train_test_split(Xb,yb,test_size=0.2,stratify=yb,random_state=42)
pipe.fit(Xb_tr,yb_tr)
print('Breast cancer SVC:', pipe.score(Xb_te,yb_te))

# make_moons kernel comparison
Xm,ym = make_moons(n_samples=300,noise=0.2,random_state=42)
Xm_tr,Xm_te,ym_tr,ym_te = train_test_split(Xm,ym,test_size=0.2,random_state=42)
sc = StandardScaler()
Xm_tr_s = sc.fit_transform(Xm_tr); Xm_te_s = sc.transform(Xm_te)
for k in ['linear','rbf','poly']:
    svc = SVC(kernel=k,gamma='scale')
    svc.fit(Xm_tr_s,ym_tr)
    print(f'{k}: {svc.score(Xm_te_s,ym_te):.3f}')

# Compare classifiers on digits
Xd,yd = load_digits(return_X_y=True)
for name, clf in [('LogReg',LogisticRegression(max_iter=2000)),
                   ('RF',RandomForestClassifier(n_estimators=100,random_state=42)),
                   ('SVC',Pipeline([('sc',StandardScaler()),('svc',SVC(kernel='rbf'))]))]:
    score = cross_val_score(clf,Xd,yd,cv=5).mean()
    print(f'{name}: {score:.4f}')

# SVR
X,y = load_diabetes(return_X_y=True)
X_tr,X_te,y_tr,y_te = train_test_split(X,y,test_size=0.2,random_state=42)
for k in ['linear','rbf']:
    pipe = Pipeline([('sc',StandardScaler()),('svr',SVR(kernel=k,C=100))])
    pipe.fit(X_tr,y_tr)
    print(f'SVR {k}: R2={r2_score(y_te,pipe.predict(X_te)):.3f}')
"""),

    quiz([
        ("What are support vectors?", "The training samples closest to the decision boundary — they define the margin."),
        ("Large C vs small C in SVM?", "Large C: narrow margin, fewer errors tolerated (can overfit). Small C: wide margin, more errors allowed (can underfit)."),
        ("What does the kernel trick do?", "Implicitly maps data to a higher-dimensional space where it becomes linearly separable."),
        ("Why does SVM need StandardScaler?", "The margin computation is based on Euclidean distance — unscaled features dominate."),
    ]),

    recap([
        "SVM finds the maximum-margin hyperplane — defined by support vectors.",
        "`C` controls the soft-margin: large C = complex boundary, small C = simple.",
        "RBF kernel handles non-linear data — always tune C and gamma together.",
        "Always scale before SVM — `StandardScaler` in a `Pipeline`.",
    ]),

    next_lesson("08", "KNN"),
])

print(f"\nML Part 1 (lessons 00-07) built in {ROOT.resolve()}")
