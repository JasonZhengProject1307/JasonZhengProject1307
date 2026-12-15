"""Adapted from FinalCreditcardApprove. Run from the credit-risk folder."""
import numpy as np
import pandas as pd

BAD_THRESHOLD = 2
TEST_SIZE = 0.25
RANDOM_STATE = 42

APP_PATH = "data/application_record.csv"
CREDIT_PATH = "data/credit_record.csv"

df_app = pd.read_csv(APP_PATH)
df_credit = pd.read_csv(CREDIT_PATH)

print("application_record shape:", df_app.shape)
print("credit_record shape:", df_credit.shape)

print("\napplication_record columns:\n", df_app.columns.tolist())
print("\ncredit_record columns:\n", df_credit.columns.tolist())

print("\nmissing rate (top 10) - application_record:\n",
      df_app.isna().mean().sort_values(ascending=False).head(10))

print("\nmissing rate (top 10) - credit_record:\n",
      df_credit.isna().mean().sort_values(ascending=False).head(10))

status_map = {"C": 0, "X": 0, "0": 0, "1": 1, "2": 2, "3": 3, "4": 4, "5": 5}

df_credit2 = df_credit.copy()
df_credit2["STATUS_NUM"] = df_credit2["STATUS"].astype(str).map(status_map)

if df_credit2["STATUS_NUM"].isna().any():
    bad_vals = df_credit2.loc[df_credit2["STATUS_NUM"].isna(), "STATUS"].unique()
    raise ValueError(f"Unknown STATUS values found: {bad_vals}")

id_max = (
    df_credit2.groupby("ID")["STATUS_NUM"]
    .max()
    .rename("MAX_DELINQ")
    .reset_index()
)

id_max["TARGET_BAD"] = (id_max["MAX_DELINQ"] >= BAD_THRESHOLD).astype(int)

print("Bad rate (by ID):", id_max["TARGET_BAD"].mean())
print("TARGET_BAD counts:\n", id_max["TARGET_BAD"].value_counts())

df = df_app.merge(id_max[["ID", "TARGET_BAD"]], on="ID", how="inner")
print("Final modeling df shape:", df.shape)
print("Bad rate in final df:", df["TARGET_BAD"].mean())

df_model = df.copy()

if "DAYS_EMPLOYED" in df_model.columns:
    df_model.loc[df_model["DAYS_EMPLOYED"] > 200000, "DAYS_EMPLOYED"] = np.nan
    df_model["EMP_YEARS"] = (-df_model["DAYS_EMPLOYED"]) / 365.25

if "DAYS_BIRTH" in df_model.columns:
    df_model["AGE_YEARS"] = (-df_model["DAYS_BIRTH"]) / 365.25

if "ID" in df_model.columns:
    df_model = df_model.drop(columns=["ID"])


from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

y = df_model["TARGET_BAD"].astype(int)
X = df_model.drop(columns=["TARGET_BAD"]).copy()

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=y
)

cat_cols = X_train.select_dtypes(include=["object", "category"]).columns.tolist()
num_cols = [c for c in X_train.columns if c not in cat_cols]

try:
    ohe_sparse = OneHotEncoder(handle_unknown="ignore", sparse_output=True)
except TypeError:
    ohe_sparse = OneHotEncoder(handle_unknown="ignore", sparse=True)

preprocess_sparse = ColumnTransformer(
    transformers=[
        ("num", Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]), num_cols),
        ("cat", Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", ohe_sparse),
        ]), cat_cols),
    ],
    remainder="drop"
)

try:
    ohe_dense = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
except TypeError:
    ohe_dense = OneHotEncoder(handle_unknown="ignore", sparse=False)

preprocess_dense = ColumnTransformer(
    transformers=[
        ("num", Pipeline([
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]), num_cols),
        ("cat", Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", ohe_dense),
        ]), cat_cols),
    ],
    remainder="drop"
)

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from imblearn.pipeline import Pipeline as ImbPipeline
from imblearn.over_sampling import SMOTE


logreg = Pipeline([
    ("prep", preprocess_sparse),
    ("model", LogisticRegression(max_iter=2000, class_weight="balanced", random_state=RANDOM_STATE)),
])

rf = Pipeline([
    ("prep", preprocess_sparse),
    ("model", RandomForestClassifier(
        n_estimators=400, n_jobs=2, random_state=RANDOM_STATE, class_weight="balanced_subsample"
    )),
])

logreg_smote = ImbPipeline([
    ("prep", preprocess_dense),
    ("smote", SMOTE(random_state=RANDOM_STATE, k_neighbors=5)),
    ("model", LogisticRegression(max_iter=2000, random_state=RANDOM_STATE)),
])

pos = y_train.sum()
neg = len(y_train) - pos
scale_pos_weight = neg / pos

xgb = Pipeline([
    ("prep", preprocess_sparse),
    ("model", XGBClassifier(
        n_estimators=600,
        max_depth=4,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        min_child_weight=1,
        reg_lambda=1.0,
        reg_alpha=0.0,
        gamma=0.0,
        objective="binary:logistic",
        eval_metric="aucpr",
        scale_pos_weight=scale_pos_weight,
        tree_method="hist",
        random_state=RANDOM_STATE,
        n_jobs=2
    ))
])

models = {
    "LogReg": logreg,
    "RandomForest": rf,
    "LogReg+SMOTE": logreg_smote,
    "XGBoost": xgb,
}


from sklearn.metrics import roc_auc_score, average_precision_score, f1_score, precision_score, recall_score

rows = []
probas = {}

for name, pipe in models.items():
    pipe.fit(X_train, y_train)

    p = pipe.predict_proba(X_test)[:, 1]
    probas[name] = p

    y_hat = (p >= 0.5).astype(int)

    rows.append({
        "Model": name,
        "ROC_AUC": roc_auc_score(y_test, p),
        "PR_AUC": average_precision_score(y_test, p),
        "F1@0.5": f1_score(y_test, y_hat, zero_division=0),
        "Precision@0.5": precision_score(y_test, y_hat, zero_division=0),
        "Recall@0.5": recall_score(y_test, y_hat, zero_division=0),
    })

results = pd.DataFrame(rows).sort_values("PR_AUC", ascending=False).reset_index(drop=True)
print(results.to_string(index=False))
