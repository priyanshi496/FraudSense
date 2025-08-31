from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    ROLE_CHOICES = (
        ('customer', 'Customer'),
        ('employee', 'Employee'),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)

    def __str__(self) -> str:
        return f"{self.user.username} - {self.role}"  # type: ignore
    

class CustomerSubmission(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    no_transactions = models.IntegerField()
    no_orders = models.IntegerField()
    no_payments = models.IntegerField()
    transaction_amount = models.FloatField()
    transaction_failed = models.IntegerField()
    payment_method_type = models.IntegerField()
    payment_method_provider = models.IntegerField()
    payment_success = models.IntegerField()
    fraud_score = models.FloatField()
    website = models.CharField(max_length=100)
    timestamp = models.DateTimeField(auto_now_add=True)
    confirmed_fraud = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username} - {self.fraud_score}%"

class EmployeeVerification(models.Model):
    submission = models.ForeignKey(CustomerSubmission, on_delete=models.CASCADE)
    employee   = models.ForeignKey(User, on_delete=models.CASCADE)

    sender_id  = models.CharField(max_length=50, default="N/A")
    recipient_id = models.CharField(max_length=50, default="N/A")

    old_balance            = models.FloatField(default=0.0)
    new_balance            = models.FloatField(default=0.0)
    recipient_old_balance  = models.FloatField(default=0.0)
    recipient_new_balance  = models.FloatField(default=0.0)

    is_fraud   = models.BooleanField(default=False)
    ip_address = models.CharField(max_length=45, default="N/A")   # ← **add this**
    verified_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.employee.username} verified submission #{self.submission_id}"




class FinalFraudRecord(models.Model):
    submission = models.ForeignKey(CustomerSubmission, on_delete=models.CASCADE)
    employee_verification = models.ForeignKey(EmployeeVerification, on_delete=models.SET_NULL, null=True, blank=True)

    # Key identifying info
    customer_email = models.EmailField()
    customer_phone = models.CharField(max_length=15)
    website = models.CharField(max_length=100)
    ip_address = models.CharField(max_length=45, default='N/A')  # Optional

    # Transaction summary
    amount = models.FloatField()
    fraud_score = models.FloatField()
    employee_confirmed_fraud = models.BooleanField()
    recorded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Fraud Record #{self.id} for {self.customer_email}"


class FraudWebsite(models.Model):
    url = models.URLField(unique=True)
    date_added = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.url
