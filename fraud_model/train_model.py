import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from xgboost import XGBClassifier
from sklearn.metrics import classification_report
import joblib


# Load CSV files
customer_df = pd.read_csv("fraud_model/Customer_DF (1).csv")
transaction_df = pd.read_csv("fraud_model/cust_transaction_details (1).csv")

# Merge datasets on 'customerEmail'
df = pd.merge(customer_df, transaction_df, on='customerEmail')

# Drop unnecessary columns
columns_to_drop = [
    'Unnamed: 0_x', 'Unnamed: 0_y', 'customerPhone', 'customerDevice',
    'customerIPAddress', 'customerBillingAddress', 'transactionId',
    'orderId', 'paymentMethodId', 'orderState'
]
df.drop(columns=columns_to_drop, inplace=True, errors='ignore')

# Encode categorical columns
le = LabelEncoder()
df['paymentMethodType'] = le.fit_transform(df['paymentMethodType'])
df['paymentMethodProvider'] = le.fit_transform(df['paymentMethodProvider'])

# Convert target column to integer
df['Fraud'] = df['Fraud'].astype(int)

# Prepare features and labels
X = df.drop(columns=['customerEmail', 'Fraud'])
y = df['Fraud']

# Train-test split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train XGBoost model
model = XGBClassifier(use_label_encoder=False, eval_metric='logloss')
# we set it to False to avoid warnings and just pass numerical labels directly (0, 1, etc.).
model.fit(X_train, y_train)

# Evaluate model
y_pred = model.predict(X_test)
print("\nClassification Report:\n")
print(classification_report(y_test, y_pred))

# Save model
joblib.dump(model, "fraud_model/fraud_model_xgb.pkl")
print("\n✅ Model saved as 'fraud_model/fraud_model_xgb.pkl'")
