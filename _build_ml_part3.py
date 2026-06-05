"""Machine Learning notebooks Part 3 — lessons 15-20 (advanced + practice)."""
from _ml_helpers import (
    build_notebook, banner, section, example, note, warn,
    tricks, facts, pitfalls, practice, solutions, quiz, recap, next_lesson,
    DIVIDER, md, code, ROOT,
)

# =============================================================================
# 15 — Feature Engineering
# =============================================================================
build_notebook("15_Feature_Engineering.ipynb", [
    banner("15", "Feature Engineering",
           "Transform raw features into informative inputs — the most impactful ML skill.",
           learn=[
               "Encoding strategies: target encoding, frequency encoding",
               "Binning continuous features",
               "Polynomial and interaction features",
               "Feature selection: `SelectKBest`, `RFE`, feature importances",
               "Feature creation from domain knowledge",
           ],
           prereq=["Data Preparation", "Model Evaluation"]),
    DIVIDER,

    section(1, "Why feature engineering matters",
        "Better features > better models. A simple model with great features beats a complex model with raw data.  \n\n"
        "Types of feature engineering:\n"
        "- **Encoding**: transform categoricals to numbers correctly\n"
        "- **Scaling**: bring features to comparable range\n"
        "- **Transformation**: log, sqrt, polynomial, binning\n"
        "- **Interaction**: products or ratios of existing features\n"
        "- **Selection**: remove irrelevant/redundant features"),
    *example('''import numpy as np
import pandas as pd
from sklearn.datasets import fetch_california_housing
from sklearn.linear_model import Ridge
from sklearn.model_selection import cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

X, y = fetch_california_housing(return_X_y=True, as_frame=True)

# Raw features
pipe_raw = Pipeline([("sc",StandardScaler()),("reg",Ridge())])
score_raw = cross_val_score(pipe_raw, X, y, cv=5, scoring="r2").mean()
print(f"Raw features R2: {score_raw:.4f}")

# Add engineered features
X_eng = X.copy()
X_eng["rooms_per_person"] = X["AveRooms"] / X["Population"].clip(lower=1)
X_eng["bedrooms_ratio"]   = X["AveBedrms"] / X["AveRooms"].clip(lower=1)
X_eng["log_population"]   = np.log1p(X["Population"])

pipe_eng = Pipeline([("sc",StandardScaler()),("reg",Ridge())])
score_eng = cross_val_score(pipe_eng, X_eng, y, cv=5, scoring="r2").mean()
print(f"Engineered R2  : {score_eng:.4f}")'''),
    DIVIDER,

    section(2, "Target encoding for high-cardinality categoricals",
        "Replace a categorical value with the mean of the target variable for that category.  \n"
        "**Critical**: use cross-fitting to prevent leakage."),
    *example('''import pandas as pd
import numpy as np
from sklearn.model_selection import KFold

# Simulate high-cardinality categorical
np.random.seed(42)
df = pd.DataFrame({
    "city":  np.random.choice(["NYC","LA","Chicago","Houston","Phoenix"]*100, size=500),
    "sales": np.random.rand(500)*100,
})
target_means = df.groupby("city")["sales"].mean()
print("True mean sales per city:")
print(target_means.round(2))

# Naive target encoding (leaks — do not use in production)
df["city_encoded"] = df["city"].map(target_means)
print("\\nEncoded sample:", df.head(3)[["city","sales","city_encoded"]].values)'''),
    DIVIDER,

    section(3, "Binning continuous features",
        "Convert a continuous feature into discrete bins — useful for non-monotonic relationships."),
    *example('''import numpy as np
import pandas as pd
from sklearn.preprocessing import KBinsDiscretizer

np.random.seed(42)
ages = np.random.randint(18, 80, size=100).reshape(-1, 1)

# Uniform bins
kbd_uniform = KBinsDiscretizer(n_bins=5, encode="ordinal", strategy="uniform")
ages_binned_u = kbd_uniform.fit_transform(ages).ravel().astype(int)

# Quantile bins (equal frequency)
kbd_quantile = KBinsDiscretizer(n_bins=5, encode="ordinal", strategy="quantile")
ages_binned_q = kbd_quantile.fit_transform(ages).ravel().astype(int)

for age, bu, bq in list(zip(ages.ravel(), ages_binned_u, ages_binned_q))[:10]:
    print(f"age={age:3d}  uniform_bin={bu}  quantile_bin={bq}")'''),
    DIVIDER,

    section(4, "Feature selection — SelectKBest and RFE",
        "Remove irrelevant features to reduce noise and training time."),
    *example('''from sklearn.datasets import load_breast_cancer
from sklearn.feature_selection import SelectKBest, f_classif, RFE
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
import numpy as np

X, y = load_breast_cancer(return_X_y=True)
fn = load_breast_cancer().feature_names

# SelectKBest: keep top k by ANOVA F-statistic
for k in [5, 10, 15, 20, 30]:
    pipe = Pipeline([
        ("sc",     StandardScaler()),
        ("sel",    SelectKBest(f_classif, k=k)),
        ("clf",    LogisticRegression(max_iter=500)),
    ])
    score = cross_val_score(pipe, X, y, cv=5).mean()
    print(f"k={k:2d}  CV acc={score:.4f}")

# Best k selected features
skb = SelectKBest(f_classif, k=10)
skb.fit(X, y)
top10 = fn[skb.get_support()]
print("\\nTop 10 by ANOVA F:", list(top10))'''),
    DIVIDER,

    section(5, "Feature creation — interaction and polynomial",
        "Create new features by combining existing ones — often the biggest accuracy boost."),
    *example('''import numpy as np
import pandas as pd
from sklearn.preprocessing import PolynomialFeatures
from sklearn.linear_model import Ridge
from sklearn.model_selection import cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.datasets import fetch_california_housing

X, y = fetch_california_housing(return_X_y=True)

# Select just 4 most correlated features for readability
X_small = X[:, :4]

for degree in [1, 2]:
    pipe = Pipeline([
        ("poly", PolynomialFeatures(degree=degree, include_bias=False)),
        ("sc",   StandardScaler()),
        ("reg",  Ridge(alpha=1.0)),
    ])
    score = cross_val_score(pipe, X_small, y, cv=5, scoring="r2").mean()
    n_features = PolynomialFeatures(degree=degree).fit(X_small).n_output_features_
    print(f"degree={degree}  features={n_features:4d}  CV R2={score:.4f}")'''),

    tricks([
        "`np.log1p(X)` — log-transform skewed features (handles 0s safely).",
        "`PolynomialFeatures(degree=2, interaction_only=True)` — only x1*x2 terms, no squares.",
        "`SelectFromModel(RandomForestClassifier())` — select features based on RF importances.",
        "Bin continuous features before OHE for non-monotonic effects (e.g., age groups).",
        "`VarianceThreshold(threshold=0.01)` — remove near-zero-variance features.",
    ]),

    facts([
        "Andrew Ng (deeplearning.ai) has said that feature engineering consumes ~70% of ML project time.",
        "PolynomialFeatures(degree=2) on n features creates (n+2)*(n+1)/2 features.",
        "Target encoding is used extensively in winning Kaggle solutions for tabular data.",
        "sklearn 1.0+ includes `TargetEncoder` in `sklearn.preprocessing`.",
    ]),

    pitfalls([
        "Target encoding must use cross-fitting — naive encoding leaks the target into features.",
        "Polynomial features explode in dimensionality — always follow with regularisation or selection.",
        "SelectKBest is computed independently of the model — selected features may not be the best for a given algorithm.",
        "Creating features from the full dataset before splitting = data leakage.",
    ]),

    *practice(
        warmup=[
            "Create `rooms_per_person = AveRooms / Population` for california_housing — check correlation with target.",
            "Bin a `salary` column into 5 quantile buckets using `KBinsDiscretizer`.",
            "Apply `SelectKBest(f_classif, k=10)` to breast_cancer — print the selected feature names.",
        ],
        core=[
            "Engineer 3 new features for california_housing — test if they improve R².",
            "Compare SelectKBest for k in [5, 10, 15, 20, 30] on breast_cancer — find best k.",
            "Apply log1p transform to highly-skewed features and compare model performance.",
            "Use RFE with LogisticRegression to select the top 10 features on breast_cancer.",
        ],
        challenge=[
            "Build a full feature engineering pipeline for california_housing: new features + polynomial + selection + Ridge.",
            "Implement cross-fitted target encoding from scratch using KFold.",
            "Compare raw features vs engineered features vs PCA preprocessing for RandomForest on california_housing.",
        ],
    ),
    solutions("""import numpy as np
import pandas as pd
from sklearn.datasets import fetch_california_housing, load_breast_cancer
from sklearn.linear_model import Ridge, LogisticRegression
from sklearn.preprocessing import StandardScaler, PolynomialFeatures, KBinsDiscretizer
from sklearn.feature_selection import SelectKBest, f_classif, RFE
from sklearn.model_selection import cross_val_score, KFold
from sklearn.pipeline import Pipeline

# California housing feature engineering
X, y = fetch_california_housing(return_X_y=True, as_frame=True)
X_eng = X.copy()
X_eng['rooms_per_person'] = X['AveRooms'] / X['Population'].clip(lower=1)
X_eng['bedrooms_ratio']   = X['AveBedrms'] / X['AveRooms'].clip(lower=1)
X_eng['log_population']   = np.log1p(X['Population'])

for name, Xf in [('Raw', X.values), ('Engineered', X_eng.values)]:
    pipe = Pipeline([('sc',StandardScaler()),('reg',Ridge())])
    score = cross_val_score(pipe,Xf,y,cv=5,scoring='r2').mean()
    print(f'{name}: {score:.4f}')

# SelectKBest
Xb,yb = load_breast_cancer(return_X_y=True)
fn = load_breast_cancer().feature_names
for k in [5,10,15,20,30]:
    pipe = Pipeline([('sc',StandardScaler()),('sel',SelectKBest(f_classif,k=k)),
                     ('clf',LogisticRegression(max_iter=500))])
    score = cross_val_score(pipe,Xb,yb,cv=5).mean()
    print(f'k={k:2d}: {score:.4f}')

skb = SelectKBest(f_classif,k=10).fit(Xb,yb)
print('Top 10:', list(fn[skb.get_support()]))

# RFE
rfe = RFE(LogisticRegression(max_iter=500),n_features_to_select=10)
pipe = Pipeline([('sc',StandardScaler()),('rfe',rfe),('clf',LogisticRegression(max_iter=500))])
score = cross_val_score(pipe,Xb,yb,cv=5).mean()
print(f'RFE 10 features: {score:.4f}')

# Polynomial
Xc = fetch_california_housing(return_X_y=True)[0][:, :4]
yc = fetch_california_housing(return_X_y=True)[1]
for deg in [1,2]:
    pipe = Pipeline([('poly',PolynomialFeatures(degree=deg,include_bias=False)),
                     ('sc',StandardScaler()),('reg',Ridge())])
    score = cross_val_score(pipe,Xc,yc,cv=5,scoring='r2').mean()
    print(f'degree={deg}: {score:.4f}')
"""),

    quiz([
        ("What is target encoding?", "Replace a categorical value with the mean of the target variable for that category."),
        ("Why is naive target encoding bad?", "It leaks the target variable into features — must use cross-fitting."),
        ("SelectKBest vs RFE?", "SelectKBest: univariate filter (fast, model-agnostic). RFE: wrapper, model-specific — eliminates features iteratively."),
        ("When to use log1p transform?", "For highly right-skewed features — log compresses the long tail, stabilises variance."),
    ]),

    recap([
        "Feature engineering is the highest-ROI step in ML — better features > better models.",
        "Encode categoricals correctly: OHE for nominal, target-encode for high-cardinality.",
        "Create interactions, ratios, and log-transforms from domain knowledge.",
        "`SelectKBest` or `RFE` — always validate feature selection with cross-validation.",
    ]),

    next_lesson("16", "Pipelines and GridSearch"),
])


# =============================================================================
# 16 — Pipelines & GridSearch
# =============================================================================
build_notebook("16_Pipelines_GridSearch.ipynb", [
    banner("16", "Pipelines and GridSearch",
           "Build correct, reproducible ML pipelines and tune hyperparameters systematically.",
           learn=[
               "Why sklearn `Pipeline` prevents data leakage",
               "Building and inspecting Pipelines",
               "`GridSearchCV` — exhaustive hyperparameter tuning",
               "`RandomizedSearchCV` — efficient random search",
               "Nested cross-validation for unbiased evaluation",
           ],
           prereq=["Data Preparation", "Model Evaluation"]),
    DIVIDER,

    section(1, "Why Pipeline?",
        "Without Pipeline:\n"
        "```python\n# WRONG — leaks test data into scaler!\nscaler.fit(X)  # fits on ALL data\nX_tr_s = scaler.transform(X_train)\nX_te_s  = scaler.transform(X_test)\n```\n\n"
        "With Pipeline:\n"
        "```python\n# CORRECT — scaler only sees training data\npipe = Pipeline([('sc', StandardScaler()), ('clf', SVC())])\npipe.fit(X_train, y_train)  # scaler fits on X_train only\npipe.predict(X_test)       # scaler.transform only, no refit\n```"),
    *example('''from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.pipeline import Pipeline

X, y = load_breast_cancer(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

# With Pipeline: scaler fitted only on X_tr
pipe = Pipeline([
    ("scaler", StandardScaler()),
    ("svc",    SVC(kernel="rbf", C=1.0)),
])
pipe.fit(X_tr, y_tr)
print(f"Pipeline accuracy: {pipe.score(X_te, y_te):.4f}")

# Inspect Pipeline
print("\\nSteps:", pipe.steps)
print("Scaler mean_ (first 3 features):", pipe.named_steps["scaler"].mean_[:3].round(2))'''),
    DIVIDER,

    section(2, "GridSearchCV",
        "Exhaustively search all combinations of hyperparameter values.  \n\n"
        "Parameters are specified with `stepname__param` syntax in a dict."),
    *example('''from sklearn.datasets import load_breast_cancer
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.model_selection import GridSearchCV

X, y = load_breast_cancer(return_X_y=True)

pipe = Pipeline([("sc", StandardScaler()), ("svc", SVC())])

# Parameter grid: 2 * 4 = 8 combinations
param_grid = {
    "svc__kernel": ["linear", "rbf"],
    "svc__C":      [0.1, 1, 10, 100],
}

gs = GridSearchCV(pipe, param_grid, cv=5, scoring="accuracy", n_jobs=-1)
gs.fit(X, y)

print(f"Best params : {gs.best_params_}")
print(f"Best CV acc : {gs.best_score_:.4f}")
print(f"Total fits  : {len(gs.cv_results_['params']) * 5}")'''),
    DIVIDER,

    section(3, "RandomizedSearchCV",
        "Sample hyperparameters randomly — much faster than GridSearch for large spaces."),
    *example('''from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import RandomizedSearchCV
from sklearn.pipeline import Pipeline
from scipy.stats import randint, uniform

X, y = load_breast_cancer(return_X_y=True)

param_dist = {
    "n_estimators":  randint(50, 500),
    "max_depth":     randint(2, 8),
    "learning_rate": uniform(0.01, 0.3),
    "subsample":     uniform(0.6, 0.4),
}

gb = GradientBoostingClassifier(random_state=42)
rs = RandomizedSearchCV(gb, param_dist, n_iter=30, cv=5,
                         scoring="accuracy", random_state=42, n_jobs=-1)
rs.fit(X, y)

print(f"Best params: {rs.best_params_}")
print(f"Best score : {rs.best_score_:.4f}")'''),
    DIVIDER,

    section(4, "Accessing GridSearch results",
        "The `cv_results_` dict contains mean/std scores for every parameter combination."),
    *example('''from sklearn.datasets import load_iris
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.model_selection import GridSearchCV
import numpy as np

X, y = load_iris(return_X_y=True)

pipe = Pipeline([("sc", StandardScaler()), ("svc", SVC())])
gs = GridSearchCV(pipe,
                  {"svc__C": [0.1, 1, 10], "svc__kernel": ["linear","rbf"]},
                  cv=5, refit=True)
gs.fit(X, y)

# Show all results sorted by rank
import pandas as pd
results = pd.DataFrame(gs.cv_results_)[["param_svc__C","param_svc__kernel",
                                         "mean_test_score","std_test_score","rank_test_score"]]
print(results.sort_values("rank_test_score").to_string(index=False))'''),
    DIVIDER,

    section(5, "Nested cross-validation",
        "To get an **unbiased estimate** of the tuned model's performance:\n\n"
        "```\nOuter loop (test performance): k-fold CV\n  Inner loop (hyperparameter tuning): GridSearchCV\n```\n\n"
        "If you use GridSearchCV results directly as your final score — it is optimistically biased."),
    *example('''from sklearn.datasets import load_breast_cancer
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.model_selection import GridSearchCV, cross_val_score, StratifiedKFold
import numpy as np

X, y = load_breast_cancer(return_X_y=True)

pipe = Pipeline([("sc", StandardScaler()), ("svc", SVC())])
param_grid = {"svc__C": [0.1, 1, 10], "svc__kernel": ["linear","rbf"]}

# Nested CV: outer 5-fold, inner 3-fold GridSearch
inner_cv  = StratifiedKFold(n_splits=3, shuffle=True, random_state=42)
outer_cv  = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

gs = GridSearchCV(pipe, param_grid, cv=inner_cv, scoring="accuracy")

# outer_cv scores give unbiased performance estimate
nested_scores = cross_val_score(gs, X, y, cv=outer_cv, scoring="accuracy")
print(f"Nested CV: {nested_scores.mean():.4f} +/- {nested_scores.std():.4f}")

# Non-nested (optimistically biased)
gs.fit(X, y)
print(f"Non-nested best score: {gs.best_score_:.4f} (biased)")'''),

    tricks([
        "`pipe.set_params(svc__C=10)` — set params after creation (useful for cloning).",
        "`pipe.named_steps['svc']` — access a fitted step directly.",
        "`Pipeline(memory=...)` — cache fitted transformers to speed up repeated GridSearch.",
        "`GridSearchCV(refit='roc_auc')` — refit on the best-scoring metric.",
        "`gs.best_estimator_` — the fitted pipeline with the best parameters.",
    ]),

    facts([
        "GridSearch with n parameters and m values per parameter requires n^m * k model fits (k=CV folds).",
        "RandomizedSearchCV with n_iter=30 often performs as well as GridSearch but takes 90% less time.",
        "sklearn Pipelines are fully serialisable with joblib — ideal for deployment.",
        "Nested CV was formalised by Cawley and Talbot in 2010 to expose selection bias.",
    ]),

    pitfalls([
        "Using GridSearch's best_score_ as the final test score is optimistically biased — use nested CV.",
        "Not using `n_jobs=-1` — GridSearch is embarrassingly parallel, always parallelise.",
        "Very large grids (>1000 combinations) are slow — prefer RandomizedSearchCV.",
        "Including the test set in GridSearchCV data — it must only see training data.",
    ]),

    *practice(
        warmup=[
            "Build a Pipeline with StandardScaler + LogisticRegression on breast_cancer — print accuracy.",
            "Run GridSearchCV on SVC with C=[0.1,1,10] and kernel=['linear','rbf'] — print best params.",
            "Access `cv_results_` from GridSearchCV — print mean scores for all combinations.",
        ],
        core=[
            "Use RandomizedSearchCV with 20 iterations on GradientBoostingClassifier — tune 4 params.",
            "Build a Pipeline with ColumnTransformer + RandomForest on a mixed-type dataset.",
            "Use `gs.best_estimator_` to predict on a test set — compare to the gs.best_score_.",
            "Run nested CV on breast_cancer with GridSearchCV(SVC) inside — print outer fold scores.",
        ],
        challenge=[
            "Compare GridSearchCV vs RandomizedSearchCV time and score on the same search space.",
            "Build a full Pipeline: imputer + encoder + scaler + PCA + classifier — tune with GridSearch.",
            "Show selection bias: compare nested CV vs non-nested CV scores on breast_cancer.",
        ],
    ),
    solutions("""from sklearn.datasets import load_breast_cancer
from sklearn.svm import SVC
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.model_selection import (GridSearchCV, RandomizedSearchCV,
                                      cross_val_score, StratifiedKFold,
                                      train_test_split)
from sklearn.decomposition import PCA
from scipy.stats import randint, uniform
import numpy as np, time

X, y = load_breast_cancer(return_X_y=True)

# Basic Pipeline
pipe = Pipeline([('sc',StandardScaler()),('lr',LogisticRegression(max_iter=500))])
Xtr,Xte,ytr,yte = train_test_split(X,y,test_size=0.2,stratify=y,random_state=42)
pipe.fit(Xtr,ytr)
print('Pipeline acc:', pipe.score(Xte,yte))

# GridSearchCV
pipe_svc = Pipeline([('sc',StandardScaler()),('svc',SVC())])
gs = GridSearchCV(pipe_svc,{'svc__C':[0.1,1,10],'svc__kernel':['linear','rbf']},
                  cv=5,n_jobs=-1)
gs.fit(X,y)
print('Best params:', gs.best_params_, 'Best score:', gs.best_score_)

# RandomizedSearchCV
param_dist = {'n_estimators':randint(50,300),'max_depth':randint(2,7),
              'learning_rate':uniform(0.01,0.3),'subsample':uniform(0.6,0.4)}
rs = RandomizedSearchCV(GradientBoostingClassifier(random_state=42),
                        param_dist,n_iter=20,cv=5,random_state=42,n_jobs=-1)
rs.fit(X,y)
print('RandomSearch best:', rs.best_params_)

# Nested CV
inner = StratifiedKFold(n_splits=3,shuffle=True,random_state=42)
outer = StratifiedKFold(n_splits=5,shuffle=True,random_state=42)
gs_nested = GridSearchCV(Pipeline([('sc',StandardScaler()),('svc',SVC())]),
                          {'svc__C':[0.1,1,10]},cv=inner)
nested = cross_val_score(gs_nested,X,y,cv=outer)
print(f'Nested CV: {nested.mean():.4f} +/- {nested.std():.4f}')
gs_nested.fit(X,y)
print(f'Non-nested: {gs_nested.best_score_:.4f}')
"""),

    quiz([
        ("Why use Pipeline instead of manual fit/transform?", "Pipeline applies fit_transform to training data and only transform to test data — prevents leakage."),
        ("GridSearch parameter syntax for Pipeline?", "Use `stepname__param` — e.g., `svc__C` to set C on the 'svc' step."),
        ("GridSearch vs RandomizedSearch?", "Grid: exhaustive, small space. Random: sample n_iter combinations — faster for large spaces."),
        ("Why is nested CV needed?", "GridSearch's best_score is optimistically biased — it selects the best CV fold combination, which inflates the estimate."),
    ]),

    recap([
        "Pipeline prevents leakage — transformers fit on train, transform on test automatically.",
        "`GridSearchCV(pipe, {'stepname__param': values})` — tune any pipeline parameter.",
        "`RandomizedSearchCV` — faster for large search spaces; often as good as GridSearch.",
        "Nested CV: GridSearch inside outer CV — gives unbiased performance estimate.",
    ]),

    next_lesson("17", "Neural Networks Intro"),
])


# =============================================================================
# 17 — Neural Networks Intro
# =============================================================================
build_notebook("17_Neural_Networks_Intro.ipynb", [
    banner("17", "Neural Networks Introduction",
           "From perceptrons to multi-layer networks — the foundation of deep learning.",
           learn=[
               "The perceptron and activation functions",
               "Multi-Layer Perceptron (MLP) architecture",
               "`MLPClassifier` and `MLPRegressor` in sklearn",
               "Training: backpropagation, learning rate, epochs",
               "Overfitting in neural networks: dropout and early stopping",
           ],
           prereq=["Logistic Regression", "Model Evaluation"]),
    DIVIDER,

    section(1, "The neuron and activation functions",
        "A single neuron: `output = activation(w·x + b)`  \n\n"
        "| Activation | Formula | Range | Use |\n"
        "|-----------|---------|-------|-----|\n"
        "| `relu` | max(0, z) | [0, ∞) | Hidden layers (default) |\n"
        "| `tanh` | (e^z - e^-z)/(e^z + e^-z) | (-1, 1) | RNNs, older networks |\n"
        "| `sigmoid` | 1/(1+e^-z) | (0, 1) | Binary output |\n"
        "| `softmax` | e^zi / Σe^zj | (0,1), sum=1 | Multi-class output |"),
    *example('''import numpy as np

def relu(z):    return np.maximum(0, z)
def tanh(z):    return np.tanh(z)
def sigmoid(z): return 1 / (1 + np.exp(-z))

z = np.array([-3, -1, 0, 1, 3])
print("z         :", z)
print("relu(z)   :", relu(z))
print("tanh(z)   :", tanh(z).round(3))
print("sigmoid(z):", sigmoid(z).round(3))

# ReLU is most common in hidden layers — simple, no vanishing gradient problem
print("\\nReLU: negative inputs -> 0 (sparse activations)")'''),
    DIVIDER,

    section(2, "MLPClassifier in sklearn",
        "Key parameters:\n"
        "- `hidden_layer_sizes=(100,)` — one layer of 100 neurons\n"
        "- `hidden_layer_sizes=(100, 50)` — two hidden layers\n"
        "- `activation` — 'relu' (default), 'tanh', 'logistic'\n"
        "- `solver` — 'adam' (default, large data), 'lbfgs' (small data)\n"
        "- `alpha` — L2 regularisation strength"),
    *example('''from sklearn.datasets import load_digits
from sklearn.neural_network import MLPClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report

X, y = load_digits(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

scaler = StandardScaler()
X_tr_s = scaler.fit_transform(X_tr)
X_te_s  = scaler.transform(X_te)

mlp = MLPClassifier(
    hidden_layer_sizes=(256, 128),
    activation="relu",
    solver="adam",
    max_iter=200,
    random_state=42
)
mlp.fit(X_tr_s, y_tr)
print(f"Test accuracy: {mlp.score(X_te_s, y_te):.4f}")
print(f"Training loss (final): {mlp.loss_:.4f}")'''),
    DIVIDER,

    section(3, "Effect of architecture",
        "More layers and neurons = more capacity — but also more overfitting risk."),
    *example('''from sklearn.datasets import load_digits
from sklearn.neural_network import MLPClassifier
from sklearn.model_selection import cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

X, y = load_digits(return_X_y=True)

configs = {
    "(64,)":          (64,),
    "(128,)":         (128,),
    "(256,)":         (256,),
    "(256, 128)":     (256, 128),
    "(512, 256, 128)":(512, 256, 128),
}

for name, layers in configs.items():
    pipe = Pipeline([
        ("sc",  StandardScaler()),
        ("mlp", MLPClassifier(hidden_layer_sizes=layers, max_iter=300,
                               random_state=42, solver="adam")),
    ])
    score = cross_val_score(pipe, X, y, cv=3).mean()
    print(f"{name:20s}: CV acc = {score:.4f}")'''),
    DIVIDER,

    section(4, "Early stopping to prevent overfitting",
        "Stop training when validation loss stops improving."),
    *example('''from sklearn.datasets import load_digits
from sklearn.neural_network import MLPClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

X, y = load_digits(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
sc = StandardScaler()

# Without early stopping
mlp_no_es = MLPClassifier(hidden_layer_sizes=(512,256), max_iter=1000,
                            random_state=42, solver="adam")
mlp_no_es.fit(sc.fit_transform(X_tr), y_tr)
print(f"No early stopping: test acc={mlp_no_es.score(sc.transform(X_te), y_te):.4f}"
      f"  iterations={mlp_no_es.n_iter_}")

# With early stopping
mlp_es = MLPClassifier(hidden_layer_sizes=(512,256), max_iter=1000,
                        early_stopping=True, validation_fraction=0.1,
                        n_iter_no_change=10, random_state=42, solver="adam")
mlp_es.fit(sc.fit_transform(X_tr), y_tr)
print(f"With early stopping: test acc={mlp_es.score(sc.transform(X_te), y_te):.4f}"
      f"  iterations={mlp_es.n_iter_}")'''),
    DIVIDER,

    section(5, "MLPRegressor",
        "Same API for regression — useful as a universal function approximator."),
    *example('''from sklearn.datasets import fetch_california_housing
from sklearn.neural_network import MLPRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import r2_score

X, y = fetch_california_housing(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)

pipe = Pipeline([
    ("sc",  StandardScaler()),
    ("mlp", MLPRegressor(hidden_layer_sizes=(256,128,64),
                          activation="relu", solver="adam",
                          max_iter=500, early_stopping=True,
                          random_state=42)),
])
pipe.fit(X_tr, y_tr)
r2 = r2_score(y_te, pipe.predict(X_te))
print(f"California Housing R2: {r2:.4f}")'''),

    tricks([
        "Always `StandardScaler` before MLPClassifier — neural networks are very sensitive to scale.",
        "`solver='lbfgs'` for small datasets (<5000 samples) — often faster and more accurate.",
        "`early_stopping=True, n_iter_no_change=10` — prevent overfitting with automatic stopping.",
        "`alpha` (L2 reg) defaults to 0.0001 — increase to reduce overfitting.",
        "`mlp.loss_curve_` — list of loss values per iteration — plot to diagnose convergence.",
    ]),

    facts([
        "sklearn's MLPClassifier uses backpropagation and stochastic gradient descent.",
        "The 'universal approximation theorem' (1989) proved that a 2-layer MLP can approximate any continuous function.",
        "Adam optimiser (Kingma & Ba, 2014) is the most popular optimiser for neural networks.",
        "sklearn's MLP does not support GPU — use PyTorch or TensorFlow for GPU acceleration.",
    ]),

    pitfalls([
        "Not scaling features before MLP is the most common mistake — always use StandardScaler.",
        "Too large a network on small data → overfitting — use `alpha` or `early_stopping`.",
        "`max_iter` too small causes ConvergenceWarning — always check if the model converged.",
        "sklearn's MLP is not suitable for images, text, or sequences — use PyTorch/TensorFlow instead.",
    ]),

    *practice(
        warmup=[
            "Train MLPClassifier(hidden_layer_sizes=(100,)) on digits — print test accuracy.",
            "Compare relu vs tanh activation on digits.",
            "Plot `mlp.loss_curve_` to see training convergence.",
        ],
        core=[
            "Compare 5 architectures on digits: (64,), (128,), (256,), (256,128), (512,256,128).",
            "Use `early_stopping=True` — compare iterations and accuracy to no-early-stopping.",
            "Tune `alpha` in [0.0001, 0.001, 0.01, 0.1] with cross-validation on digits.",
            "Train MLPRegressor on california_housing — compare R² to RandomForestRegressor.",
        ],
        challenge=[
            "Implement a 1-hidden-layer MLP forward pass from scratch using numpy.",
            "Use GridSearchCV to tune hidden_layer_sizes and alpha on digits.",
            "Implement backpropagation for a single neuron (1 weight, 1 bias, MSE loss).",
        ],
    ),
    solutions("""import numpy as np
from sklearn.datasets import load_digits, fetch_california_housing
from sklearn.neural_network import MLPClassifier, MLPRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import r2_score

# Basic MLP
Xd,yd = load_digits(return_X_y=True)
Xd_tr,Xd_te,yd_tr,yd_te = train_test_split(Xd,yd,test_size=0.2,stratify=yd,random_state=42)
sc = StandardScaler()
mlp = MLPClassifier(hidden_layer_sizes=(256,128),max_iter=300,random_state=42)
mlp.fit(sc.fit_transform(Xd_tr),yd_tr)
print('MLP digits:', mlp.score(sc.transform(Xd_te),yd_te))

# Architecture comparison
for layers in [(64,),(128,),(256,),(256,128),(512,256,128)]:
    pipe = Pipeline([('sc',StandardScaler()),
                     ('mlp',MLPClassifier(hidden_layer_sizes=layers,max_iter=300,random_state=42))])
    score = cross_val_score(pipe,Xd,yd,cv=3).mean()
    print(f'{str(layers):20s}: {score:.4f}')

# activation comparison
for act in ['relu','tanh','logistic']:
    pipe = Pipeline([('sc',StandardScaler()),
                     ('mlp',MLPClassifier(hidden_layer_sizes=(256,),activation=act,
                                          max_iter=300,random_state=42))])
    score = cross_val_score(pipe,Xd,yd,cv=5).mean()
    print(f'{act}: {score:.4f}')

# MLPRegressor
Xc,yc = fetch_california_housing(return_X_y=True)
Xc_tr,Xc_te,yc_tr,yc_te = train_test_split(Xc,yc,test_size=0.2,random_state=42)
for name, reg in [
    ('RF', RandomForestRegressor(n_estimators=100,random_state=42,n_jobs=-1)),
    ('MLP', Pipeline([('sc',StandardScaler()),
                      ('mlp',MLPRegressor(hidden_layer_sizes=(256,128),max_iter=500,
                                          early_stopping=True,random_state=42))])),
]:
    if hasattr(reg,'fit'):
        reg.fit(Xc_tr,yc_tr)
        r2 = r2_score(yc_te,reg.predict(Xc_te))
    else:
        reg.fit(Xc_tr,yc_tr)
        r2 = r2_score(yc_te,reg.predict(Xc_te))
    print(f'{name}: R2={r2:.4f}')
"""),

    quiz([
        ("Why is ReLU the default activation?", "It avoids vanishing gradients and is computationally efficient — gradient is either 0 or 1."),
        ("What is early stopping?", "Stop training when validation loss doesn't improve for n_iter_no_change iterations."),
        ("Adam vs LBFGS solver?", "Adam: gradient-based, good for large datasets. LBFGS: second-order optimiser, better for small data."),
        ("What is `alpha` in MLPClassifier?", "L2 regularisation strength — larger alpha = more regularisation = simpler network."),
    ]),

    recap([
        "MLP: stack of linear layers with non-linear activations — universal function approximator.",
        "Always scale features before MLP — `StandardScaler` in a Pipeline.",
        "`early_stopping=True` — free regularisation, prevents overtraining.",
        "sklearn MLP is for tabular data — use PyTorch/TensorFlow for images, text, sequences.",
    ]),

    next_lesson("18", "Deep Learning PyTorch"),
])


# =============================================================================
# 18 — Deep Learning with PyTorch
# =============================================================================
build_notebook("18_Deep_Learning_PyTorch.ipynb", [
    banner("18", "Deep Learning with PyTorch",
           "Build and train neural networks with PyTorch — the research-grade deep learning framework.",
           learn=[
               "PyTorch tensors and operations",
               "Automatic differentiation with `autograd`",
               "Building networks with `nn.Module` and `nn.Sequential`",
               "The training loop: forward, loss, backward, step",
               "Full classification example on a real dataset",
           ],
           prereq=["Neural Networks Intro"]),
    DIVIDER,

    section(1, "PyTorch tensors",
        "Tensors are like numpy arrays but with GPU support and autograd tracking."),
    *example('''try:
    import torch
    import numpy as np

    # Create tensors
    t1 = torch.tensor([1.0, 2.0, 3.0])
    t2 = torch.zeros(3, 4)
    t3 = torch.randn(2, 3)

    print("t1:", t1)
    print("t2 shape:", t2.shape)
    print("t3:", t3)

    # From numpy
    arr = np.array([1, 2, 3])
    t_from_np = torch.from_numpy(arr.astype(np.float32))
    print("From numpy:", t_from_np)

    # Operations
    print("t1 + t1:", t1 + t1)
    print("t1.sum():", t1.sum())
    print("Device:", t1.device)
except ImportError:
    print("pip install torch")'''),
    DIVIDER,

    section(2, "Autograd — automatic differentiation",
        "PyTorch tracks all operations on `requires_grad=True` tensors and computes gradients automatically."),
    *example('''try:
    import torch

    # Simple gradient: dL/dw for L = (w*x - y)^2
    x = torch.tensor(2.0)
    y = torch.tensor(5.0)
    w = torch.tensor(1.0, requires_grad=True)

    L = (w * x - y) ** 2   # loss

    L.backward()            # compute dL/dw

    # dL/dw = 2 * (w*x - y) * x = 2*(2-5)*2 = -12
    print(f"w.grad = {w.grad}")   # should be -12

    # Manual check
    print(f"Manual: {2 * (w.item()*x.item() - y.item()) * x.item()}")
except ImportError:
    print("pip install torch")'''),
    DIVIDER,

    section(3, "nn.Sequential — building networks",
        "Stack layers declaratively — no need to write the forward pass manually."),
    *example('''try:
    import torch
    import torch.nn as nn

    # 4 inputs -> 64 -> 32 -> 3 output (e.g., iris classification)
    model = nn.Sequential(
        nn.Linear(4, 64),
        nn.ReLU(),
        nn.Linear(64, 32),
        nn.ReLU(),
        nn.Linear(32, 3),
    )

    print(model)
    print(f"Parameters: {sum(p.numel() for p in model.parameters()):,}")

    # Forward pass
    x = torch.randn(8, 4)   # batch of 8 samples, 4 features
    output = model(x)
    print(f"Input shape: {x.shape}  Output shape: {output.shape}")
except ImportError:
    print("pip install torch")'''),
    DIVIDER,

    section(4, "The training loop",
        "The standard PyTorch training loop: **forward → loss → backward → step**"),
    *example('''try:
    import torch
    import torch.nn as nn
    from sklearn.datasets import load_iris
    from sklearn.preprocessing import StandardScaler
    from sklearn.model_selection import train_test_split
    import numpy as np

    X, y = load_iris(return_X_y=True)
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)

    sc = StandardScaler()
    X_tr_s = sc.fit_transform(X_tr).astype(np.float32)
    X_te_s  = sc.transform(X_te).astype(np.float32)

    X_train_t = torch.from_numpy(X_tr_s)
    y_train_t = torch.from_numpy(y_tr).long()
    X_test_t  = torch.from_numpy(X_te_s)
    y_test_t  = torch.from_numpy(y_te).long()

    model = nn.Sequential(nn.Linear(4,64),nn.ReLU(),nn.Linear(64,32),nn.ReLU(),nn.Linear(32,3))
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.01)

    for epoch in range(100):
        model.train()
        optimizer.zero_grad()
        outputs = model(X_train_t)
        loss    = criterion(outputs, y_train_t)
        loss.backward()
        optimizer.step()

    model.eval()
    with torch.no_grad():
        y_pred = model(X_test_t).argmax(dim=1)
    acc = (y_pred == y_test_t).float().mean()
    print(f"Test accuracy: {acc:.4f}  (final loss: {loss.item():.4f})")
except ImportError:
    print("pip install torch")'''),
    DIVIDER,

    section(5, "nn.Module — custom networks",
        "Subclassing `nn.Module` gives full flexibility — define `__init__` and `forward`."),
    *example('''try:
    import torch
    import torch.nn as nn
    import torch.nn.functional as F

    class MLP(nn.Module):
        def __init__(self, input_dim, hidden_dims, output_dim, dropout=0.2):
            super().__init__()
            dims = [input_dim] + list(hidden_dims) + [output_dim]
            self.layers = nn.ModuleList([
                nn.Linear(dims[i], dims[i+1]) for i in range(len(dims)-1)
            ])
            self.dropout = nn.Dropout(dropout)

        def forward(self, x):
            for layer in self.layers[:-1]:
                x = F.relu(layer(x))
                x = self.dropout(x)
            return self.layers[-1](x)

    model = MLP(input_dim=30, hidden_dims=[128, 64], output_dim=2, dropout=0.3)
    print(model)
    x = torch.randn(16, 30)
    print("Output:", model(x).shape)
except ImportError:
    print("pip install torch")'''),

    tricks([
        "`optimizer.zero_grad()` at the start of each batch — gradients accumulate by default.",
        "`model.eval()` + `torch.no_grad()` for inference — disables dropout and gradient tracking.",
        "`torch.manual_seed(42)` for reproducibility.",
        "`nn.BatchNorm1d` after linear layers — stabilises training for deep networks.",
        "`torch.save(model.state_dict(), 'model.pth')` — save only weights, not the model class.",
    ]),

    facts([
        "PyTorch was developed by Meta AI (Facebook) and released in 2016.",
        "Dynamic computation graphs (eager execution) make PyTorch easier to debug than TensorFlow 1.x.",
        "PyTorch is the dominant framework in academic research (~70% of papers as of 2024).",
        "Hugging Face's Transformers library is built on top of PyTorch.",
    ]),

    pitfalls([
        "Forgetting `optimizer.zero_grad()` — gradients accumulate across batches.",
        "Forgetting `model.eval()` and `torch.no_grad()` at inference — slower and inconsistent (dropout active).",
        "Not moving both model and data to the same device (CPU/GPU) — causes runtime errors.",
        "Using numpy arrays directly in PyTorch — always convert to tensors first.",
    ]),

    *practice(
        warmup=[
            "Create a 3x3 random tensor and compute its mean, std, and sum.",
            "Build `nn.Sequential` for a 2-layer MLP: input=10, hidden=32, output=5.",
            "Compute the gradient of `L = (2*w - 3)^2` with respect to w=1.0 using autograd.",
        ],
        core=[
            "Train a PyTorch MLP on the iris dataset for 200 epochs — print loss every 50 epochs.",
            "Add dropout to the MLP and compare accuracy with/without dropout on digits.",
            "Train on breast_cancer: compare sklearn MLPClassifier vs PyTorch MLP accuracy.",
            "Implement a data loader using `torch.utils.data.DataLoader` and train in mini-batches.",
        ],
        challenge=[
            "Train a PyTorch MLP on digits (64 features, 10 classes) — match sklearn MLPClassifier accuracy.",
            "Implement learning rate scheduling: `torch.optim.lr_scheduler.StepLR`.",
            "Track train and validation loss per epoch — implement early stopping manually.",
        ],
    ),
    solutions("""try:
    import torch
    import torch.nn as nn
    import torch.nn.functional as F
    from torch.utils.data import TensorDataset, DataLoader
    from sklearn.datasets import load_iris, load_digits
    from sklearn.preprocessing import StandardScaler
    from sklearn.model_selection import train_test_split
    import numpy as np

    torch.manual_seed(42)

    # Tensor basics
    t = torch.randn(3,3)
    print('mean:', t.mean(), 'std:', t.std(), 'sum:', t.sum())

    # Autograd
    w = torch.tensor(1.0, requires_grad=True)
    L = (2*w - 3)**2
    L.backward()
    print('grad:', w.grad)  # 2*2*(2-3) = -4

    # Iris MLP
    X,y = load_iris(return_X_y=True)
    X_tr,X_te,y_tr,y_te = train_test_split(X,y,test_size=0.2,random_state=42)
    sc = StandardScaler()
    Xtr_t = torch.from_numpy(sc.fit_transform(X_tr).astype(np.float32))
    Xte_t = torch.from_numpy(sc.transform(X_te).astype(np.float32))
    ytr_t = torch.from_numpy(y_tr).long()
    yte_t = torch.from_numpy(y_te).long()

    model = nn.Sequential(nn.Linear(4,64),nn.ReLU(),nn.Dropout(0.2),nn.Linear(64,32),nn.ReLU(),nn.Linear(32,3))
    opt = torch.optim.Adam(model.parameters(),lr=0.01)
    crit = nn.CrossEntropyLoss()

    for ep in range(200):
        model.train()
        opt.zero_grad()
        loss = crit(model(Xtr_t),ytr_t)
        loss.backward(); opt.step()
        if (ep+1) % 50 == 0: print(f'Epoch {ep+1}: loss={loss.item():.4f}')

    model.eval()
    with torch.no_grad():
        preds = model(Xte_t).argmax(1)
    print('Iris acc:', (preds==yte_t).float().mean().item())
except ImportError:
    print('pip install torch')
"""),

    quiz([
        ("What is autograd?", "PyTorch automatic differentiation — tracks all operations and computes gradients via chain rule."),
        ("optimizer.zero_grad() — why?", "Gradients accumulate by default — zero_grad clears them before each backward pass."),
        ("model.eval() vs model.train()?", "eval(): disables dropout and fixes BatchNorm stats. train(): enables dropout, updates BatchNorm."),
        ("nn.Sequential vs nn.Module?", "Sequential: simple layer stacking, no custom logic. Module: full flexibility with custom forward()method."),
    ]),

    recap([
        "Tensors: PyTorch arrays — GPU-capable, autograd-tracked.",
        "Training loop: `zero_grad → forward → loss → backward → step`.",
        "`nn.Sequential` for simple networks; `nn.Module` for custom architectures.",
        "`model.eval()` + `torch.no_grad()` for inference — always.",
    ]),

    next_lesson("19", "ML Best Practices"),
])


# =============================================================================
# 19 — ML Best Practices
# =============================================================================
build_notebook("19_ML_Best_Practices.ipynb", [
    banner("19", "ML Best Practices",
           "Build reliable, reproducible, and deployable ML systems.",
           learn=[
               "Data leakage: the silent killer of ML models",
               "Reproducibility: seeds, versioning, environments",
               "Model serialisation with joblib and pickle",
               "Monitoring: data drift and performance degradation",
               "Production checklist for ML systems",
           ],
           prereq=["all ML notebooks"]),
    DIVIDER,

    section(1, "Data leakage — the silent killer",
        "**Data leakage** = information from the future or test set corrupting the model.  \n\n"
        "Common leakage sources:\n"
        "- Fitting scalers/imputers on the full dataset (not just train)\n"
        "- Feature engineering using future information\n"
        "- Duplicates spanning train and test\n"
        "- Target-correlated features derived from the target"),
    *example('''from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

X, y = load_breast_cancer(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

# WRONG: scaler fitted on all data (leaks test info)
scaler_bad = StandardScaler()
scaler_bad.fit(X)  # <-- leaks test set statistics!
X_tr_bad = scaler_bad.transform(X_tr)
X_te_bad  = scaler_bad.transform(X_te)

lr = LogisticRegression(max_iter=500)
lr.fit(X_tr_bad, y_tr)
score_bad = lr.score(X_te_bad, y_te)

# CORRECT: Pipeline fits only on training data
pipe = Pipeline([("sc",StandardScaler()),("lr",LogisticRegression(max_iter=500))])
pipe.fit(X_tr, y_tr)
score_good = pipe.score(X_te, y_te)

print(f"With leakage   : {score_bad:.4f}")
print(f"Without leakage: {score_good:.4f}")
print(f"Difference: {score_bad - score_good:.4f} (inflated by leakage)")'''),
    DIVIDER,

    section(2, "Reproducibility",
        "Make your results reproducible across runs and environments."),
    *example('''import numpy as np
import random
from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

# Fix all random seeds
SEED = 42
np.random.seed(SEED)
random.seed(SEED)

X, y = load_breast_cancer(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=SEED)

clf = RandomForestClassifier(n_estimators=100, random_state=SEED)
clf.fit(X_tr, y_tr)
print(f"Reproducible accuracy: {clf.score(X_te, y_te):.4f}")

# This will give the same result on every run
# Always pass random_state to every stochastic function'''),
    DIVIDER,

    section(3, "Model serialisation",
        "Save and load models with joblib (faster for sklearn) or pickle."),
    *example('''from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
import joblib
import tempfile, os

X, y = load_iris(return_X_y=True)
pipe = Pipeline([("sc",StandardScaler()),
                 ("clf",RandomForestClassifier(n_estimators=50, random_state=42))])
pipe.fit(X, y)
print(f"Training accuracy: {pipe.score(X, y):.4f}")

# Save model
with tempfile.TemporaryDirectory() as tmpdir:
    path = os.path.join(tmpdir, "model.joblib")
    joblib.dump(pipe, path)
    print(f"Model saved: {path}  ({os.path.getsize(path)//1024}KB)")

    # Load model
    loaded_pipe = joblib.load(path)
    print(f"Loaded accuracy : {loaded_pipe.score(X, y):.4f}")'''),
    DIVIDER,

    section(4, "Class imbalance strategies",
        "| Strategy | How | When |\n"
        "|----------|-----|------|\n"
        "| `class_weight='balanced'` | Reweight loss function | Built into most sklearn models |\n"
        "| Oversampling (SMOTE) | Synthesise minority samples | imbalanced-learn library |\n"
        "| Undersampling | Remove majority samples | Large majority class |\n"
        "| Threshold tuning | Lower decision threshold | Post-training |\n"
        "| Use F1/ROC-AUC | Report the right metric | Always |"),
    *example('''from sklearn.datasets import make_classification
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
import numpy as np

# Heavily imbalanced: 95% class 0, 5% class 1
X, y = make_classification(n_samples=1000, n_features=20,
                            weights=[0.95, 0.05], random_state=42)

print(f"Class distribution: {np.bincount(y)}")

# Without class_weight
pipe_default = Pipeline([("sc",StandardScaler()),("lr",LogisticRegression(max_iter=500))])
f1_default = cross_val_score(pipe_default, X, y, cv=5, scoring="f1").mean()
acc_default = cross_val_score(pipe_default, X, y, cv=5, scoring="accuracy").mean()

# With class_weight='balanced'
pipe_balanced = Pipeline([("sc",StandardScaler()),
                           ("lr",LogisticRegression(max_iter=500, class_weight="balanced"))])
f1_balanced = cross_val_score(pipe_balanced, X, y, cv=5, scoring="f1").mean()
acc_balanced = cross_val_score(pipe_balanced, X, y, cv=5, scoring="accuracy").mean()

print(f"Default  — accuracy={acc_default:.4f}  F1={f1_default:.4f}")
print(f"Balanced — accuracy={acc_balanced:.4f}  F1={f1_balanced:.4f}")'''),
    DIVIDER,

    section(5, "Production ML checklist",
        "Before deploying any ML model to production:"),
    *example('''checklist = {
    "Data": [
        "No data leakage — all preprocessing in Pipeline",
        "Stratified train/test split for classification",
        "Check for duplicate rows spanning train/test",
        "Verify feature distributions: train vs deployment",
    ],
    "Model": [
        "Cross-validated performance with appropriate metric",
        "Random state fixed for all stochastic components",
        "Model saved with joblib + version tag",
        "Performance on minority class checked separately",
    ],
    "Evaluation": [
        "Use correct metric: F1/ROC-AUC for imbalanced, RMSE/R2 for regression",
        "Test set used only once at the very end",
        "Nested CV if hyperparameter tuning is done",
        "Human-interpretable analysis of errors",
    ],
    "Deployment": [
        "Input validation: check feature types and ranges",
        "Logging: save predictions + inputs for monitoring",
        "Monitor performance over time (data drift)",
        "Retrain schedule defined",
    ],
}

for category, items in checklist.items():
    print(f"\\n{category}:")
    for item in items:
        print(f"  OK  {item}")'''),

    tricks([
        "Always use `Pipeline` — it makes leakage impossible in preprocessing.",
        "`joblib.dump(model, 'model_v1.joblib')` — version your model files explicitly.",
        "`class_weight='balanced'` is a one-line fix for class imbalance in most sklearn models.",
        "Use `random_state=42` everywhere — make your code fully reproducible.",
        "Log predictions + inputs in production — you need them for debugging and monitoring.",
    ]),

    facts([
        "Studies estimate that 80%+ of ML projects fail due to data quality and leakage issues.",
        "Concept drift: the statistical properties of the target variable change over time.",
        "Data drift: the statistical properties of the input features change over time.",
        "MLflow, Weights & Biases, and Neptune are popular tools for experiment tracking.",
    ]),

    pitfalls([
        "Fitting any transformer (scaler, imputer, encoder) on the full dataset — always use Pipeline.",
        "Reporting accuracy on imbalanced data — always report F1, precision, recall, and ROC-AUC.",
        "Not versioning models — impossible to reproduce or roll back if something goes wrong.",
        "Deploying without input validation — malformed inputs will cause silent failures.",
    ]),

    *practice(
        warmup=[
            "Demonstrate data leakage: fit scaler on full dataset vs Pipeline — compare scores.",
            "Save and reload a fitted Pipeline using joblib.",
            "Apply `class_weight='balanced'` to an imbalanced dataset — compare F1 vs default.",
        ],
        core=[
            "Build a production-ready Pipeline: imputer + OHE + scaler + RF on a mixed-type df.",
            "Demonstrate selection bias: GridSearch best_score vs nested CV on breast_cancer.",
            "Create a complete experiment log: dataset, model params, CV score, test score.",
            "Monitor concept drift: train on first half of a dataset, test on second half — compare performance.",
        ],
        challenge=[
            "Build a model deployment function: `load_model(path)` + `predict(X, model_path)` with input validation.",
            "Implement SMOTE manually: generate synthetic minority samples by interpolating between pairs.",
            "Build a drift detector: compare feature distributions between two batches using statistical tests.",
        ],
    ),
    solutions("""import numpy as np
import random, joblib, tempfile, os
from sklearn.datasets import load_breast_cancer, load_iris, make_classification
from sklearn.model_selection import (train_test_split, cross_val_score,
                                      GridSearchCV, StratifiedKFold)
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline

# Data leakage demo
Xb,yb = load_breast_cancer(return_X_y=True)
Xb_tr,Xb_te,yb_tr,yb_te = train_test_split(Xb,yb,test_size=0.2,stratify=yb,random_state=42)

sc_bad = StandardScaler().fit(Xb)  # WRONG
lr = LogisticRegression(max_iter=500)
lr.fit(sc_bad.transform(Xb_tr),yb_tr)
print('With leakage:', lr.score(sc_bad.transform(Xb_te),yb_te))

pipe = Pipeline([('sc',StandardScaler()),('lr',LogisticRegression(max_iter=500))])
pipe.fit(Xb_tr,yb_tr)
print('No leakage:', pipe.score(Xb_te,yb_te))

# Save/load
Xi,yi = load_iris(return_X_y=True)
pipe = Pipeline([('sc',StandardScaler()),
                 ('clf',RandomForestClassifier(n_estimators=50,random_state=42))])
pipe.fit(Xi,yi)
with tempfile.TemporaryDirectory() as d:
    path = os.path.join(d,'model.joblib')
    joblib.dump(pipe,path)
    loaded = joblib.load(path)
    print('Loaded acc:', loaded.score(Xi,yi))

# Class imbalance
Xim,yim = make_classification(n_samples=1000,weights=[0.95,0.05],random_state=42)
for cw in [None,'balanced']:
    pipe = Pipeline([('sc',StandardScaler()),
                     ('lr',LogisticRegression(class_weight=cw,max_iter=500))])
    f1 = cross_val_score(pipe,Xim,yim,cv=5,scoring='f1').mean()
    print(f'class_weight={cw}: F1={f1:.4f}')

# Nested CV
SEED = 42
np.random.seed(SEED); random.seed(SEED)
inner = StratifiedKFold(n_splits=3,shuffle=True,random_state=SEED)
outer = StratifiedKFold(n_splits=5,shuffle=True,random_state=SEED)
gs = GridSearchCV(Pipeline([('sc',StandardScaler()),('lr',LogisticRegression(max_iter=500))]),
                  {'lr__C':[0.01,0.1,1,10]},cv=inner)
nested = cross_val_score(gs,Xb,yb,cv=outer)
print(f'Nested CV: {nested.mean():.4f} +/- {nested.std():.4f}')
"""),

    quiz([
        ("What is data leakage?", "Information from the test set or future leaking into the training process — leads to optimistically biased estimates."),
        ("How does Pipeline prevent leakage?", "Transformers are only fitted on training data during fit(); only transform() is called on test data."),
        ("Why version model files?", "To reproduce results, compare model versions, and roll back if a new version degrades."),
        ("class_weight='balanced' does what?", "Adjusts sample weights so that the minority class contributes equally to the loss."),
    ]),

    recap([
        "Pipeline prevents leakage — always use it for preprocessing.",
        "Reproducibility: `random_state=42` everywhere, `np.random.seed`, version control.",
        "`joblib.dump/load` — serialise trained pipelines for deployment.",
        "Imbalanced data: `class_weight='balanced'` + F1/ROC-AUC as metrics.",
    ]),

    next_lesson("20", "Mega Practice"),
])


# =============================================================================
# 20 — Mega Practice
# =============================================================================
build_notebook("20_Mega_Practice.ipynb", [
    banner("20", "Machine Learning Mega Practice — Full Workout",
           "50+ problems across every ML topic — prove you have mastered it all.",
           learn=[
               "Consolidate all concepts from notebooks 01-19",
               "Multi-step problems chaining multiple techniques",
               "Real-world mini-projects",
           ],
           prereq=["all ML notebooks 01-19"]),

    md("## How to use this notebook\n"
       "- Work through each section **without looking at the solution** first.\n"
       "- Click **Solution** only after you have attempted the problem.\n"
       "- Problems are tagged: Easy / Medium / Hard\n"),
    DIVIDER,

    section("A", "Data Preparation",
        "Covers: splitting, scaling, encoding, missing values, ColumnTransformer."),
    code("import numpy as np, pandas as pd\nfrom sklearn.model_selection import train_test_split\nfrom sklearn.preprocessing import StandardScaler, OneHotEncoder\nfrom sklearn.impute import SimpleImputer\nfrom sklearn.compose import ColumnTransformer\nfrom sklearn.pipeline import Pipeline\n# Your code here\n"),

    md("### A1 — Stratified split\nLoad `load_breast_cancer`. Show that `stratify=y` preserves class ratio in train and test sets."),
    *[md("<details><summary>Solution</summary>\n\n```python\nfrom sklearn.datasets import load_breast_cancer\nfrom sklearn.model_selection import train_test_split\nimport numpy as np\nX,y = load_breast_cancer(return_X_y=True)\nXtr,Xte,ytr,yte = train_test_split(X,y,test_size=0.2,stratify=y,random_state=42)\nprint('Full ratio:' , y.mean().round(3))\nprint('Train ratio:', ytr.mean().round(3))\nprint('Test ratio :', yte.mean().round(3))\n```\n\n</details>")],

    md("### A2 — ColumnTransformer\nCreate a DataFrame with 2 numeric and 2 categorical columns, some NaN. Build a ColumnTransformer: median impute + scale numeric, most_frequent impute + OHE categorical."),
    *[md("<details><summary>Solution</summary>\n\n```python\nimport pandas as pd, numpy as np\nfrom sklearn.compose import ColumnTransformer\nfrom sklearn.pipeline import Pipeline\nfrom sklearn.impute import SimpleImputer\nfrom sklearn.preprocessing import StandardScaler, OneHotEncoder\ndf = pd.DataFrame({'age':[25,np.nan,35,42],'salary':[50000,65000,np.nan,80000],'dept':['eng','sales','eng',np.nan],'gender':['M','F',np.nan,'F']})\nnum_p = Pipeline([('imp',SimpleImputer(strategy='median')),('sc',StandardScaler())])\ncat_p = Pipeline([('imp',SimpleImputer(strategy='most_frequent')),('ohe',OneHotEncoder(sparse_output=False))])\nct = ColumnTransformer([('num',num_p,['age','salary']),('cat',cat_p,['dept','gender'])])\nprint(ct.fit_transform(df))\n```\n\n</details>")],

    md("### A3 — Scaling comparison\nShow that RobustScaler is more robust to outliers than StandardScaler. Create a feature [1,2,3,4,5,100] and compare the two scalers."),
    *[md("<details><summary>Solution</summary>\n\n```python\nimport numpy as np\nfrom sklearn.preprocessing import StandardScaler, RobustScaler\nX = np.array([[1],[2],[3],[4],[5],[100]],dtype=float)\nfor sc, name in [(StandardScaler(),'Standard'),(RobustScaler(),'Robust')]:\n    Xs = sc.fit_transform(X).ravel().round(2)\n    print(f'{name}: {Xs}')\n```\n\n</details>")],
    DIVIDER,

    section("B", "Supervised Learning",
        "Covers: Linear/Logistic regression, Decision Trees, RF, SVM, KNN, NB."),
    code("from sklearn.datasets import load_iris, load_breast_cancer, load_digits, load_diabetes\nfrom sklearn.model_selection import train_test_split, cross_val_score\nfrom sklearn.metrics import classification_report\n# Your code here\n"),

    md("### B1 — Compare 5 classifiers\nTrain 5 different classifiers on `load_digits` and compare 5-fold CV accuracy."),
    *[md("<details><summary>Solution</summary>\n\n```python\nfrom sklearn.datasets import load_digits\nfrom sklearn.model_selection import cross_val_score\nfrom sklearn.linear_model import LogisticRegression\nfrom sklearn.tree import DecisionTreeClassifier\nfrom sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier\nfrom sklearn.svm import SVC\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.pipeline import Pipeline\nX,y = load_digits(return_X_y=True)\nfor name, clf in [\n  ('LR', Pipeline([('sc',StandardScaler()),('lr',LogisticRegression(max_iter=1000))])),\n  ('DT', DecisionTreeClassifier(random_state=42)),\n  ('RF', RandomForestClassifier(n_estimators=100,random_state=42)),\n  ('GB', GradientBoostingClassifier(n_estimators=100,random_state=42)),\n  ('SVC', Pipeline([('sc',StandardScaler()),('svc',SVC())])),\n]:\n    score = cross_val_score(clf,X,y,cv=5).mean()\n    print(f'{name}: {score:.4f}')\n```\n\n</details>")],

    md("### B2 — Bias-variance demo\nFit DecisionTreeClassifier with max_depth = 1 to 20 on `load_digits`. Plot train vs CV error vs depth."),
    *[md("<details><summary>Solution</summary>\n\n```python\nfrom sklearn.datasets import load_digits\nfrom sklearn.tree import DecisionTreeClassifier\nfrom sklearn.model_selection import cross_val_score\nX,y = load_digits(return_X_y=True)\nfor d in range(1,21):\n    clf = DecisionTreeClassifier(max_depth=d,random_state=42)\n    clf.fit(X,y)\n    tr = clf.score(X,y)\n    cv = cross_val_score(clf,X,y,cv=5).mean()\n    print(f'd={d:2d}  train={tr:.3f}  cv={cv:.3f}  gap={tr-cv:.3f}')\n```\n\n</details>")],

    md("### B3 — Polynomial regression\nFit polynomial regression (degree 1 to 8) on a sinusoidal dataset. Find the optimal degree via CV."),
    *[md("<details><summary>Solution</summary>\n\n```python\nimport numpy as np\nfrom sklearn.preprocessing import PolynomialFeatures\nfrom sklearn.linear_model import Ridge\nfrom sklearn.pipeline import Pipeline\nfrom sklearn.model_selection import cross_val_score\nnp.random.seed(42)\nX = np.linspace(0,2*np.pi,100).reshape(-1,1)\ny = np.sin(X.ravel()) + np.random.randn(100)*0.2\nbest = (-99, 0)\nfor deg in range(1,9):\n    pipe = Pipeline([('poly',PolynomialFeatures(degree=deg)),('reg',Ridge())])\n    score = cross_val_score(pipe,X,y,cv=5,scoring='r2').mean()\n    print(f'degree={deg}: R2={score:.4f}')\n    if score > best[0]: best = (score, deg)\nprint(f'Best degree: {best[1]}')\n```\n\n</details>")],

    md("### B4 — SVM kernel comparison\nCompare linear, rbf, and poly kernels on `make_moons` with noise=0.3."),
    *[md("<details><summary>Solution</summary>\n\n```python\nfrom sklearn.datasets import make_moons\nfrom sklearn.svm import SVC\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.pipeline import Pipeline\nfrom sklearn.model_selection import cross_val_score\nX,y = make_moons(n_samples=400,noise=0.3,random_state=42)\nfor k in ['linear','rbf','poly']:\n    pipe = Pipeline([('sc',StandardScaler()),('svc',SVC(kernel=k,gamma='scale'))])\n    print(f'{k}: {cross_val_score(pipe,X,y,cv=5).mean():.4f}')\n```\n\n</details>")],
    DIVIDER,

    section("C", "Model Evaluation & Regularisation",
        "Covers: CV, metrics, Ridge, Lasso, GridSearch."),
    code("from sklearn.model_selection import cross_val_score, GridSearchCV\nfrom sklearn.metrics import classification_report, roc_auc_score\nfrom sklearn.linear_model import Ridge, Lasso, ElasticNet, RidgeCV\n# Your code here\n"),

    md("### C1 — ROC-AUC and F1 on imbalanced data\nCreate a dataset with 90/10 class imbalance. Compare accuracy, F1, and ROC-AUC."),
    *[md("<details><summary>Solution</summary>\n\n```python\nfrom sklearn.datasets import make_classification\nfrom sklearn.linear_model import LogisticRegression\nfrom sklearn.model_selection import cross_val_score\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.pipeline import Pipeline\nimport numpy as np\nX,y = make_classification(n_samples=1000,weights=[0.9,0.1],random_state=42)\npipe = Pipeline([('sc',StandardScaler()),('lr',LogisticRegression(max_iter=500))])\nfor metric in ['accuracy','f1','roc_auc']:\n    score = cross_val_score(pipe,X,y,cv=5,scoring=metric).mean()\n    print(f'{metric}: {score:.4f}')\n```\n\n</details>")],

    md("### C2 — Lasso feature selection\nTrain Lasso on `load_diabetes` for alpha in [0.01, 0.1, 1.0]. Print which features are selected (non-zero coef)."),
    *[md("<details><summary>Solution</summary>\n\n```python\nfrom sklearn.datasets import load_diabetes\nfrom sklearn.linear_model import Lasso\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.pipeline import Pipeline\nX,y = load_diabetes(return_X_y=True)\nfn = load_diabetes().feature_names\nfor alpha in [0.01,0.1,1.0]:\n    pipe = Pipeline([('sc',StandardScaler()),('lasso',Lasso(alpha=alpha,max_iter=5000))])\n    pipe.fit(X,y)\n    coefs = pipe.named_steps['lasso'].coef_\n    sel = [fn[i] for i,c in enumerate(coefs) if c != 0]\n    print(f'alpha={alpha}: {len(sel)} features: {sel}')\n```\n\n</details>")],

    md("### C3 — GridSearchCV on Pipeline\nBuild Pipeline(StandardScaler + SVC). Grid search C=[0.1,1,10] and kernel=['linear','rbf']. Print best params and score."),
    *[md("<details><summary>Solution</summary>\n\n```python\nfrom sklearn.datasets import load_breast_cancer\nfrom sklearn.svm import SVC\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.pipeline import Pipeline\nfrom sklearn.model_selection import GridSearchCV\nX,y = load_breast_cancer(return_X_y=True)\npipe = Pipeline([('sc',StandardScaler()),('svc',SVC())])\ngs = GridSearchCV(pipe,{'svc__C':[0.1,1,10],'svc__kernel':['linear','rbf']},cv=5,n_jobs=-1)\ngs.fit(X,y)\nprint('Best params:', gs.best_params_)\nprint('Best score:', gs.best_score_)\n```\n\n</details>")],
    DIVIDER,

    section("D", "Unsupervised Learning",
        "Covers: KMeans, DBSCAN, PCA, t-SNE."),
    code("from sklearn.cluster import KMeans, DBSCAN\nfrom sklearn.decomposition import PCA\nfrom sklearn.metrics import silhouette_score, adjusted_rand_score\n# Your code here\n"),

    md("### D1 — Optimal clusters on iris\nCluster iris with KMeans for k=2 to 8. Use silhouette score to find the best k. Compare to true 3 classes with ARI."),
    *[md("<details><summary>Solution</summary>\n\n```python\nfrom sklearn.datasets import load_iris\nfrom sklearn.cluster import KMeans\nfrom sklearn.metrics import silhouette_score, adjusted_rand_score\nX,y = load_iris(return_X_y=True)\nbest_k, best_sil = 2, -1\nfor k in range(2,9):\n    km = KMeans(n_clusters=k,random_state=42,n_init=10)\n    labels = km.fit_predict(X)\n    sil = silhouette_score(X,labels)\n    print(f'k={k}: sil={sil:.4f}')\n    if sil > best_sil: best_k,best_sil = k,sil\nkm = KMeans(n_clusters=best_k,random_state=42,n_init=10)\nprint('Best k:', best_k)\nprint('ARI vs true labels:', adjusted_rand_score(y,km.fit_predict(X)).round(4))\n```\n\n</details>")],

    md("### D2 — PCA preprocessing\nApply StandardScaler + PCA(0.95) + RandomForest to digits. Compare accuracy with and without PCA."),
    *[md("<details><summary>Solution</summary>\n\n```python\nfrom sklearn.datasets import load_digits\nfrom sklearn.decomposition import PCA\nfrom sklearn.ensemble import RandomForestClassifier\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.pipeline import Pipeline\nfrom sklearn.model_selection import cross_val_score\nX,y = load_digits(return_X_y=True)\nfor name, pipe in [\n  ('No PCA', Pipeline([('sc',StandardScaler()),('rf',RandomForestClassifier(n_estimators=100,random_state=42))])),\n  ('PCA 95%', Pipeline([('sc',StandardScaler()),('pca',PCA(n_components=0.95,random_state=42)),('rf',RandomForestClassifier(n_estimators=100,random_state=42))])),\n]:\n    score = cross_val_score(pipe,X,y,cv=5).mean()\n    print(f'{name}: {score:.4f}')\n```\n\n</details>")],
    DIVIDER,

    section("E", "Ensembles & Full Pipelines",
        "Covers: RF, GBM, Voting, Stacking, full pipeline."),
    code("from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, VotingClassifier\n# Your code here\n"),

    md("### E1 — Ensemble comparison\nCompare RF, GBM, VotingClassifier(RF+GBM+LR) on breast_cancer using 5-fold CV."),
    *[md("<details><summary>Solution</summary>\n\n```python\nfrom sklearn.datasets import load_breast_cancer\nfrom sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, VotingClassifier\nfrom sklearn.linear_model import LogisticRegression\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.pipeline import Pipeline\nfrom sklearn.model_selection import cross_val_score\nX,y = load_breast_cancer(return_X_y=True)\nrf = RandomForestClassifier(n_estimators=100,random_state=42)\ngb = GradientBoostingClassifier(n_estimators=100,random_state=42)\nlr = Pipeline([('sc',StandardScaler()),('lr',LogisticRegression(max_iter=500))])\nvc = VotingClassifier([('rf',rf),('gb',gb),('lr',lr)],voting='soft')\nfor name, clf in [('RF',rf),('GB',gb),('Voting',vc)]:\n    print(f'{name}: {cross_val_score(clf,X,y,cv=5).mean():.4f}')\n```\n\n</details>")],

    md("### E2 — Full production pipeline\nBuild a Pipeline for a mixed-type dataset: impute + OHE numeric/categorical + StandardScaler + GradientBoosting. Evaluate with 5-fold CV."),
    *[md("<details><summary>Solution</summary>\n\n```python\nimport pandas as pd, numpy as np\nfrom sklearn.compose import ColumnTransformer\nfrom sklearn.pipeline import Pipeline\nfrom sklearn.impute import SimpleImputer\nfrom sklearn.preprocessing import StandardScaler, OneHotEncoder\nfrom sklearn.ensemble import GradientBoostingClassifier\nfrom sklearn.model_selection import cross_val_score\nnp.random.seed(42)\ndf = pd.DataFrame({'age':np.random.randint(20,65,200).astype(float),'salary':np.random.randint(30000,120000,200).astype(float),'dept':np.random.choice(['eng','sales','hr'],200),'gender':np.random.choice(['M','F'],200)})\ndf.loc[df.sample(20).index,'age'] = np.nan\ndf.loc[df.sample(15).index,'salary'] = np.nan\ny = (df['salary'].fillna(df['salary'].median()) > 60000).astype(int).values\nnum_p = Pipeline([('imp',SimpleImputer(strategy='median')),('sc',StandardScaler())])\ncat_p = Pipeline([('imp',SimpleImputer(strategy='most_frequent')),('ohe',OneHotEncoder(sparse_output=False))])\nct = ColumnTransformer([('num',num_p,['age','salary']),('cat',cat_p,['dept','gender'])])\npipe = Pipeline([('ct',ct),('clf',GradientBoostingClassifier(n_estimators=100,random_state=42))])\nprint('CV acc:', cross_val_score(pipe,df,y,cv=5).mean().round(4))\n```\n\n</details>")],
    DIVIDER,

    section("F", "Mini Projects",
        "End-to-end ML projects."),

    md("### F1 — Breast cancer diagnosis system\nBuild a complete breast cancer classifier:\n1. Stratified split\n2. Pipeline with StandardScaler + RandomForest\n3. 5-fold CV\n4. GridSearch for n_estimators and max_depth\n5. Final test classification report"),
    *[md("<details><summary>Solution</summary>\n\n```python\nfrom sklearn.datasets import load_breast_cancer\nfrom sklearn.ensemble import RandomForestClassifier\nfrom sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.pipeline import Pipeline\nfrom sklearn.metrics import classification_report\nX,y = load_breast_cancer(return_X_y=True)\nXtr,Xte,ytr,yte = train_test_split(X,y,test_size=0.2,stratify=y,random_state=42)\npipe = Pipeline([('sc',StandardScaler()),('rf',RandomForestClassifier(random_state=42))])\ngs = GridSearchCV(pipe,{'rf__n_estimators':[50,100,200],'rf__max_depth':[None,10,20]},cv=5,n_jobs=-1)\ngs.fit(Xtr,ytr)\nprint('Best params:', gs.best_params_)\nprint('CV acc:', gs.best_score_.round(4))\nprint(classification_report(yte,gs.predict(Xte),target_names=['malignant','benign']))\n```\n\n</details>")],

    md("### F2 — Housing price predictor\nPredict california housing prices:\n1. Stratified split by binned target\n2. Feature engineering: 2 new features\n3. Pipeline with PolynomialFeatures(2) + Ridge\n4. Compare to baseline LinearRegression\n5. Report RMSE and R2"),
    *[md("<details><summary>Solution</summary>\n\n```python\nimport numpy as np, pandas as pd\nfrom sklearn.datasets import fetch_california_housing\nfrom sklearn.model_selection import train_test_split, cross_val_score\nfrom sklearn.preprocessing import StandardScaler, PolynomialFeatures\nfrom sklearn.linear_model import LinearRegression, Ridge\nfrom sklearn.pipeline import Pipeline\nfrom sklearn.metrics import mean_squared_error, r2_score\nX,y = fetch_california_housing(return_X_y=True,as_frame=True)\nX['rooms_per_person'] = X['AveRooms'] / X['Population'].clip(lower=1)\nX['log_population'] = np.log1p(X['Population'])\nXtr,Xte,ytr,yte = train_test_split(X.values,y,test_size=0.2,random_state=42)\nfor name, pipe in [\n  ('LinearReg', Pipeline([('sc',StandardScaler()),('reg',LinearRegression())])),\n  ('Ridge+Poly', Pipeline([('poly',PolynomialFeatures(degree=2,include_bias=False)),('sc',StandardScaler()),('reg',Ridge(alpha=10))])),\n]:\n    pipe.fit(Xtr,ytr)\n    y_pred = pipe.predict(Xte)\n    rmse = np.sqrt(mean_squared_error(yte,y_pred))\n    r2   = r2_score(yte,y_pred)\n    print(f'{name}: RMSE={rmse:.4f}  R2={r2:.4f}')\n```\n\n</details>")],
    DIVIDER,

    md("---\n"
       "## Congratulations!\n"
       "You have completed the full Machine Learning learning series.\n\n"
       "**What you have mastered:**\n"
       "- Data preparation: imputation, encoding, scaling, splitting\n"
       "- Supervised learning: Linear/Logistic Regression, Decision Trees, RF, SVM, KNN, NB\n"
       "- Unsupervised learning: KMeans, DBSCAN, PCA, t-SNE\n"
       "- Model evaluation: CV, bias-variance, classification and regression metrics\n"
       "- Regularisation: Ridge, Lasso, ElasticNet\n"
       "- Ensemble methods: Bagging, Boosting, Voting, Stacking\n"
       "- Production skills: Pipelines, GridSearch, best practices\n"
       "- Neural networks: MLPClassifier, PyTorch basics\n\n"
       "**Next steps:**\n"
       "- Study XGBoost, LightGBM, CatBoost for tabular data competitions\n"
       "- Explore deep learning: CNNs (vision), RNNs/Transformers (NLP)\n"
       "- Learn MLOps: MLflow, model monitoring, CI/CD for ML\n"
       "- Work on Kaggle competitions to apply these skills on real datasets\n"),
])

print(f"\nML Part 3 (lessons 15-20) built in {ROOT.resolve()}")
