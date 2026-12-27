"""What three boosting libraries do with histograms, missing values and penalties, as their official
pages say in the versions of the day."""

from visuals import column, records, still

# XGBoost 3.5.0 (parameters page and FAQ), LightGBM 4.7.0 (Features, Parameters, Advanced Topics),
# scikit-learn 1.10 (HistGradientBoostingClassifier).
COLS = ["what", "it does"]
xgboost = [["bins", "≤256"], ["missing", "learns side"], ["leaf cost", "γ, λ, α"]]
lightgbm = [["bins", "≤255"], ["missing", "on (NaN)"], ["leaf cost", "gain, λ₁, λ₂"]]
sklearn = [["bins", "≤255, +1"], ["missing", "learns side"], ["leaf cost", "λ only"]]

still(
    "Bins of a column's values, missing values, and what a leaf costs, in XGBoost 3.5, LightGBM 4.7 and scikit-learn 1.10.",
    column(records(COLS, xgboost), title="XGBoost"),
    column(records(COLS, lightgbm), title="LightGBM"),
    column(records(COLS, sklearn), title="scikit-learn"),
)
