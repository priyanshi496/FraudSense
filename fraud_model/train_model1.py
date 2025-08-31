# Complete Fraud Detection Model Training Code
# This script loads data, performs feature engineering, trains an XGBoost model, and evaluates performance

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score, roc_curve
import xgboost as xgb
import matplotlib.pyplot as plt
import seaborn as sns
import joblib

print("FRAUD DETECTION MODEL TRAINING")
print("=" * 35)
print()

# 1. LOAD DATA
print("1. LOADING DATA")
print("-" * 15)
df = pd.read_csv('cleaned_fraud_data.csv')
print("Dataset shape:", df.shape)
print("Original fraud rate:", round(df['isFraud'].mean() * 100, 2), "%")
print("Columns:", list(df.columns))
print()

# 2. FEATURE ENGINEERING
print("2. FEATURE ENGINEERING")
print("-" * 22)

# Create new features
df['balance_change_orig'] = df['oldbalanceOrg'] - df['newbalanceOrig']
df['balance_change_dest'] = df['newbalanceDest'] - df['oldbalanceDest']
df['amount_to_balance_ratio'] = df['amount'] / (df['oldbalanceOrg'] + 1)  # +1 to avoid division by zero
df['is_round_amount'] = (df['amount'] % 1 == 0).astype(int)

# Encode categorical variables
le_type = LabelEncoder()
df['type_encoded'] = le_type.fit_transform(df['type'])

# Create account type features (C = Customer, M = Merchant)
df['orig_is_customer'] = df['nameOrig'].str.startswith('C').astype(int)
df['dest_is_customer'] = df['nameDest'].str.startswith('C').astype(int)

print("New features created:")
print("- balance_change_orig: Change in origin account balance")
print("- balance_change_dest: Change in destination account balance") 
print("- amount_to_balance_ratio: Transaction amount relative to origin balance")
print("- is_round_amount: Whether transaction amount is a round number")
print("- type_encoded: Numerical encoding of transaction type")
print("- orig_is_customer: Whether origin account is customer (vs merchant)")
print("- dest_is_customer: Whether destination account is customer (vs merchant)")
print()

# 3. PREPARE FEATURES AND TARGET
print("3. PREPARING FEATURES AND TARGET")
print("-" * 32)

# Select features for modeling
feature_columns = [
    'step', 'type_encoded', 'amount', 'oldbalanceOrg', 'newbalanceOrig',
    'oldbalanceDest', 'newbalanceDest', 'balance_change_orig', 'balance_change_dest',
    'amount_to_balance_ratio', 'is_round_amount', 'orig_is_customer', 'dest_is_customer'
]

X = df[feature_columns]
y = df['isFraud']

print("Feature matrix shape:", X.shape)
print("Target distribution:")
print("Non-fraud:", (y == 0).sum())
print("Fraud:", (y == 1).sum())
print("Features selected:", len(feature_columns), "features")
print()

# 4. TRAIN-TEST SPLIT
print("4. TRAIN-TEST SPLIT")
print("-" * 19)

# Use stratified split to maintain fraud ratio in both sets
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.3, random_state=42, stratify=y
)

print("Training set shape:", X_train.shape)
print("Test set shape:", X_test.shape)
print("Training fraud rate:", round(y_train.mean() * 100, 2), "%")
print("Test fraud rate:", round(y_test.mean() * 100, 2), "%")
print()

# 5. MODEL TRAINING
print("5. MODEL TRAINING")
print("-" * 17)

# Calculate class weights for imbalanced dataset
fraud_count = y_train.sum()
non_fraud_count = len(y_train) - fraud_count
scale_pos_weight = non_fraud_count / fraud_count

print("Class distribution in training set:")
print("Non-fraud:", non_fraud_count)
print("Fraud:", fraud_count)
print("Scale pos weight:", round(scale_pos_weight, 2))

# Initialize and train XGBoost model
xgb_model = xgb.XGBClassifier(
    n_estimators=100,
    max_depth=6,
    learning_rate=0.1,
    scale_pos_weight=scale_pos_weight,
    random_state=42,
    eval_metric='logloss'
)

# Train the model
print("Training XGBoost model...")
xgb_model.fit(X_train, y_train)
print("Model training completed!")
print()

# 6. MAKE PREDICTIONS
print("6. MAKING PREDICTIONS")
print("-" * 21)

y_train_pred = xgb_model.predict(X_train)
y_test_pred = xgb_model.predict(X_test)
y_train_proba = xgb_model.predict_proba(X_train)[:, 1]
y_test_proba = xgb_model.predict_proba(X_test)[:, 1]

print("Predictions generated for training and test sets")
print()

# 7. MODEL EVALUATION
print("7. MODEL EVALUATION")
print("-" * 19)

print("TRAINING SET PERFORMANCE:")
print("Classification Report:")
print(classification_report(y_train, y_train_pred))



print("Classification Report:")
print(classification_report(y_test, y_test_pred))
print()

print("CONFUSION MATRICES:")
print("Training Set:")
train_cm = confusion_matrix(y_train, y_train_pred)
print(train_cm)
print()
print("Test Set:")
test_cm = confusion_matrix(y_test, y_test_pred)
print(test_cm)
print()

# 8. FEATURE IMPORTANCE
print("8. FEATURE IMPORTANCE ANALYSIS")
print("-" * 30)

# Get feature importance from the trained model
feature_importance = xgb_model.feature_importances_
feature_names = X.columns

# Create feature importance dataframe
importance_df = pd.DataFrame({
    'feature': feature_names,
    'importance': feature_importance
}).sort_values('importance', ascending=False)


# 9. VISUALIZATION
print("9. CREATING VISUALIZATIONS")
print("-" * 26)

# Plot feature importance
plt.figure(figsize=(12, 8))
plt.barh(range(len(importance_df)), importance_df['importance'])
plt.yticks(range(len(importance_df)), importance_df['feature'])
plt.xlabel('Feature Importance')
plt.title('XGBoost Feature Importance for Fraud Detection')
plt.gca().invert_yaxis()
plt.tight_layout()
plt.show()



# 10. SAVE MODEL
print("10. SAVING MODEL")
print("-" * 16)

# Save the trained model and encoder
joblib.dump(xgb_model, 'fraud_detection_xgb_model.pkl')
joblib.dump(le_type, 'transaction_type_encoder.pkl')

print("Model saved as 'fraud_detection_xgb_model.pkl'")
print("Type encoder saved as 'transaction_type_encoder.pkl'")
print()

# 11. MODEL SUMMARY

print("Dataset size:", df.shape[0], "transactions")
print("accuracy:", round((y_test_pred == y_test).mean() * 100, 2), "%")

