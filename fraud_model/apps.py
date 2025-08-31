from django.apps import AppConfig


class FraudModelConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'  # type: ignore
    name = 'fraud_model'
