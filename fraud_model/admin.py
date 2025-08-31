from django.contrib import admin
from .models import Profile
from .models import CustomerSubmission
from .models import FinalFraudRecord
from .models import EmployeeVerification
from .models import FraudWebsite

# Register your models here.
admin.site.register(Profile)
admin.site.register(CustomerSubmission)
admin.site.register(FinalFraudRecord)
admin.site.register(EmployeeVerification)
admin.site.register(FraudWebsite)
