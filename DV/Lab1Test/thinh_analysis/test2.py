# %% [markdown]
# ### Factors Affecting `all_time_quantity_sold` of Book Titles
# 1. Correlation analysis + multicollinearity removal
# 2. Extremely Randomized Trees (ExtraTrees)
# 3. Feature importance via SHAP

# %% [code]
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.preprocessing import OneHotEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import shap
import warnings
warnings.filterwarnings('ignore')

# Load data
df = pd.read_csv('output/books_cleaned.csv')
# print(f"Shape: {df.shape}")

# todo Filter here
target = 'original_price'
df = df[(df['all_time_quantity_sold'] >= 100)]

num_cols = [
    'original_price', 'rating_average', 'review_count',
    'all_time_quantity_sold', 'number_of_page', 
]
cat_cols = []
cat_cols = ['book_cover', 'language_book', 'publisher_vn' ]

df_model = df[num_cols + cat_cols].copy()
df_model['day_ago_created'] = (pd.to_datetime('now') - pd.to_datetime(df['creation_date'])).dt.days
num_cols += ['day_ago_created']

# Numeric: coerce to float
for col in num_cols:
    df_model[col] = pd.to_numeric(df_model[col], errors='coerce')

# Categorical: one-hot encode
df_model[cat_cols] = df_model[cat_cols].fillna('Unknown').astype(str)


ohe = OneHotEncoder(sparse_output=False, handle_unknown='ignore')
cat_encoded = ohe.fit_transform(df_model[cat_cols])
cat_col_names = ohe.get_feature_names_out(cat_cols)

# Drop rows with NaN FIRST, then one-hot encode
df_model = df_model.dropna()
df_cat_orig = df_model[cat_cols].copy()  # save after dropna so index aligns
ohe = OneHotEncoder(sparse_output=False, handle_unknown='ignore')
cat_encoded = ohe.fit_transform(df_model[cat_cols])
cat_col_names = ohe.get_feature_names_out(cat_cols)

df_num = df_model.drop(columns=cat_cols).reset_index(drop=True)
cat_df = pd.DataFrame(cat_encoded, columns=cat_col_names)
df_model = pd.concat([df_num, cat_df], axis=1)
# print(f"\nShape after cleaning: {df_model.shape}")

# %% [code]
# Build feature list (exclude target)
num_feature_cols = [c for c in num_cols if c != target]
cat_feature_cols = list(cat_col_names)
all_feature_cols = num_feature_cols + cat_feature_cols

# Correlation matrix: numeric features only (no encoded cats in heatmap)
corr = df_model[num_feature_cols + [target]].corr()

# %% [code]
# Heatmap (numeric only, lower triangle + diagonal)
fig, ax = plt.subplots(figsize=(10, 8))
mask = np.triu(np.ones_like(corr, dtype=bool), k=1)
sns.heatmap(corr, annot=True, fmt='.2f', cmap='RdBu_r', center=0,
            mask=mask, square=True, ax=ax, linewidths=0.5,
            annot_kws={'size': 10}, vmin=-1, vmax=1)
ax.set_title('Correlation Heatmap - Book Sales Features', fontsize=14)
plt.tight_layout()
plt.show()

# Multicollinearity on numeric columns only (one-hot cats excluded)
numeric_unique = list(dict.fromkeys(num_cols))
corr_all = df_model[numeric_unique].corr()

# %% [code]
# Multicollinearity removal: |r| > 0.8
THRESHOLD = 0.8
to_drop = []
drop_log = []
corr_with_target = corr_all[target].abs()

# We only want to check the feature columns, not the target itself
features_only = [c for c in corr_all.columns if c != target]

for i in range(len(features_only)):
    for j in range(i + 1, len(features_only)):
        col_i = features_only[i]
        col_j = features_only[j]
        
        # Calculate correlation between feature i and feature j
        r_val = corr_all.loc[col_i, col_j]
        
        if abs(r_val) > THRESHOLD:
            # Logic: Drop the one that has a lower correlation with the target
            if corr_with_target[col_i] > corr_with_target[col_j]:
                drop_col = col_j
                stay_col = col_i
            else:
                drop_col = col_i
                stay_col = col_j
            
            if drop_col not in to_drop:
                to_drop.append(drop_col)
                drop_log.append(f"Dropped: {drop_col} (kept {stay_col}) | r={r_val:.3f}")

# Drop highly correlated numeric features
to_drop_set = set(to_drop)
feature_cols = [c for c in all_feature_cols if c not in to_drop_set]
# Cap one-hot features to top 10 (limit for SHAP speed)
MAX_CAT_FEATURES = 10
top_cat_features = []
for col in cat_cols:
    # pick top 10 most frequent categories
    top_vals = df_cat_orig[col].value_counts().head(MAX_CAT_FEATURES).index.tolist()
    for val in top_vals:
        col_name = f"{col}_{val}"
        if col_name in feature_cols:
            top_cat_features.append(col_name)

feature_cols = num_feature_cols + top_cat_features
# print(f"\nSelected features (capped): {feature_cols}")


X = df_model[feature_cols]
y = df_model[target]

# %% [code]
# Train / Test split 80 / 20
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2
)
# print(f"Train: {X_train.shape[0]} | Test: {X_test.shape[0]}")

# ExtraTrees Regressor
etr = ExtraTreesRegressor(
    n_estimators=100,
    max_depth=5,
    min_samples_split=5,
    random_state=42,
    n_jobs=-1
)
etr.fit(X_train, y_train)

# Metrics on train set
y_pred_train = etr.predict(X_train)
rmse_train = np.sqrt(mean_squared_error(y_train, y_pred_train))
mae_train = mean_absolute_error(y_train, y_pred_train)
r2_train = r2_score(y_train, y_pred_train)

print(f"\n=== Train Set Metrics ===")
print(f"  RMSE: {rmse_train:.2f}")
print(f"   MAE: {mae_train:.2f}")
print(f"    R2: {r2_train:.4f}")

# Metrics on test set
y_pred_test = etr.predict(X_test)
rmse_test = np.sqrt(mean_squared_error(y_test, y_pred_test))
mae_test = mean_absolute_error(y_test, y_pred_test)
r2_test = r2_score(y_test, y_pred_test)


print(f"\n=== Test Set Metrics ===")
print(f"  RMSE: {rmse_test:.2f}")
print(f"   MAE: {mae_test:.2f}")
print(f"    R2: {r2_test:.4f}")

# %% [code]
# SHAP Analysis
explainer = shap.TreeExplainer(etr)
shap_values = explainer.shap_values(X)

# # SHAP bar plot
fig, ax = plt.subplots(figsize=(12, 7))
shap.summary_plot(shap_values, X, plot_type='bar', show=False, max_display=10)
plt.title('SHAP Feature Importance (Mean |SHAP Value|)', fontsize=13)
plt.tight_layout()
plt.savefig('output/objective_shap_importance.png', dpi=150)
print("Saved: output/objective_shap_importance.png")
plt.show()

# SHAP beeswarm
fig, ax = plt.subplots(figsize=(12, 7))
shap.summary_plot(shap_values, X, show=False, max_display=10)
plt.title('SHAP Beeswarm: Direction of Feature Effects', fontsize=13)
plt.tight_layout()
plt.savefig('output/objective_shap_beeswarm.png', dpi=150)
print("Saved: output/objective_shap_beeswarm.png")
plt.show()

