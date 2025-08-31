# Fraud Detection System

A Django-based web application for detecting fraudulent transactions using machine learning models.

## Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

## Installation

1. **Clone or download the project**
   ```bash
   git clone <repository-url>
   cd fraud_detection_project
   ```

2. **Install required packages**
   ```bash
   pip install django==5.2.3
   pip install pandas
   pip install scikit-learn
   pip install xgboost
   pip install joblib
   ```

3. **Apply database migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

4. **Create a superuser (optional)**
   ```bash
   python manage.py createsuperuser
   ```

## Running the Application

1. **Start the development server**
   ```bash
   python manage.py runserver
   ```

2. **Access the application**
   - Open your web browser
   - Go to: `http://127.0.0.1:8000/`

## Features

- Customer fraud submission portal
- Employee verification dashboard
- Machine learning-based fraud detection
- Fraud website tracking
- Model insights and analytics
- User authentication system

## Project Structure

- `fraud_model/` - Main Django app containing models, views, and templates
- `fraud_detection_project/` - Django project settings and configuration
- `db.sqlite3` - SQLite database file
- `manage.py` - Django management script

## Machine Learning Models

The system uses XGBoost classifier for fraud detection. Pre-trained models are included:
- `fraud_model_xgb.pkl` - XGBoost model
- `fraud_rf_v1.pkl` - Random Forest model

## Admin Access

- Username: admin
- Password: admin.2104

## Employee Access

- Username: employee2
- Password: Emp2.2104

## Troubleshooting

If you encounter any issues:
1. Ensure all required packages are installed
2. Check that Python 3.8+ is being used
3. Verify database migrations have been applied
4. Make sure port 8000 is not in use by another application

## Support

For technical support or questions, contact the development team.