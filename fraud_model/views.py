from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth.models import User, Group
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import HttpResponse
import numpy as np
import joblib
import matplotlib.pyplot as plt
import io, base64
from django.db.models import Avg
from .models import CustomerSubmission,EmployeeVerification,FinalFraudRecord,FraudWebsite
import socket
from django.core.mail import send_mail
from django.conf import settings


# Load trained model
model = joblib.load('fraud_model/fraud_model_xgb.pkl')
model1 = joblib.load('fraud_model/fraud_model_v1.pkl')

# 🧑‍💻 Role helpers
def is_employee(user):
    return user.groups.filter(name='employee').exists()


def about_view(request):
    return render(request, 'about.html')



# Home
def home_view(request):
    return render(request, 'home.html')


# Signup
def signup_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')

        if password1 != password2:
            messages.error(request, "Passwords do not match.")
        elif User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken.")
        else:
            user = User.objects.create_user(username=username, password=password1)
            group = Group.objects.get(name='customer')
            user.groups.add(group)
            messages.success(request, "Customer registered successfully!")
            return redirect('login')

    return render(request, 'signup.html')


# Login
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            if is_employee(user):
                return redirect('employee_dashboard')
            elif user.groups.filter(name='customer').exists():
                return redirect('customer_check')
            else:
                logout(request)
                messages.error(request, "Unauthorized access")
        else:
            messages.error(request, "Invalid credentials")

    return render(request, 'login.html')


# Logout
def logout_view(request):
    logout(request)
    return redirect('home')



# Customer checks fraud
@login_required
@user_passes_test(lambda u: u.groups.filter(name='customer').exists())
def customer_fraud_check_view(request):
    if request.method == 'POST':
        try:
            input_data = [
                int(request.POST['no_transactions']),
                int(request.POST['no_orders']),
                int(request.POST['no_payments']),
                float(request.POST['transaction_amount']),
                int(request.POST['transaction_failed']),
                int(request.POST['payment_method_type']),
                int(request.POST['payment_method_provider']),
                int(request.POST['payment_success'])
            ]

            email = request.POST.get('user_email')
            phone = request.POST.get('user_phone')
            website = request.POST.get('user_website')

            # ✅ Check if website is already known as fraud
            is_known_fraud_website = False
            if website:
                is_known_fraud_website = FraudWebsite.objects.filter(url=website).exists()

            sample_input = np.array([input_data])
            fraud_prob = model.predict_proba(sample_input)[0][1] # [[0.85, 0.15]]

            fraud_score = round(fraud_prob * 100, 2)

            # Save full submission
            CustomerSubmission.objects.create(
                user=request.user,
                email=email,
                phone=phone,
                website=website,
                no_transactions=input_data[0],
                no_orders=input_data[1],
                no_payments=input_data[2],
                transaction_amount=input_data[3],
                transaction_failed=input_data[4],
                payment_method_type=input_data[5],
                payment_method_provider=input_data[6],
                payment_success=input_data[7],
                fraud_score=fraud_score,
            )

            return render(request, 'customer_check.html', {
                'fraud_score': fraud_score,
                'show_confirm_button': fraud_score > 70,
                'is_known_fraud_website': is_known_fraud_website
            })

        except Exception as e:
            messages.error(request, f"Error: {e}")

    return render(request, 'customer_check.html')



# Customer confirms fraud
@login_required
@user_passes_test(lambda u: u.groups.filter(name='customer').exists())
def confirm_fraud_view(request):
    if request.method == 'POST':
        score = request.POST.get('score')
        website = request.session.get('user_website')

        if website:
            exists = FraudWebsite.objects.filter(website__iexact=website).exists()
            if not exists:
                FraudWebsite.objects.create(website=website)

                # Send email to all users
                users = User.objects.all()
                subject = "New Fraudulent Website Alert"
                message = f"The website '{website}' has been reported as fraudulent.\n\nStay alert and avoid transactions with this domain."

                recipients = [u.email for u in users if u.email]

                if recipients:
                    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, recipients)

        # Save the confirmed fraud submission
        latest_submission = CustomerSubmission.objects.filter(user=request.user).latest('timestamp')
        latest_submission.confirmed_fraud = True
        latest_submission.save()    

        return redirect('customer_check')


# Employee dashboard
@login_required
@user_passes_test(is_employee)
def employee_dashboard_view(request):
    # Show only confirmed frauds
    submissions = CustomerSubmission.objects.filter(confirmed_fraud=True).order_by('-timestamp')#type:ignore
    return render(request, 'employee_dashboard.html', {'submissions': submissions})


# 🧑‍💼 (Optional) View all fraud reports
@login_required
@user_passes_test(is_employee)
def view_fraud_reports_view(request):
    reports = CustomerSubmission.objects.filter(confirmed_fraud=True).order_by('-timestamp')#type:ignore
    return render(request, 'view_fraud_reports.html', {'reports': reports})


@login_required
@user_passes_test(is_employee)
def submission_view(request):
    reports = CustomerSubmission.objects.filter(confirmed_fraud=True).order_by('-timestamp')#type:ignore
    return render(request, 'submission_overview.html', {'reports': reports})


@login_required
@user_passes_test(is_employee)
def customer_submission_detail_view(request, submission_id):
    submission = get_object_or_404(CustomerSubmission, id=submission_id)
    return render(request, 'cust_submission.html', {'submission': submission})




# 🧑‍💼 Shortcut route
@login_required
@user_passes_test(is_employee)
def employee_home_view(request):
    return redirect('employee_dashboard')

@login_required
@user_passes_test(lambda u: u.groups.filter(name='employee').exists())
def employee_reverify_view(request, submission_id):
    submission = get_object_or_404(CustomerSubmission, id=submission_id)

    # Extract website and resolve IP
    website_url = submission.website or ""
    ip_address = "N/A"
    if website_url:
        try:
            domain = website_url.split("//")[-1].split("/")[0]
            ip_address = socket.gethostbyname(domain)
        except Exception as e:
            print(f"⚠️ Could not resolve IP: {e}")

    if request.method == "POST":
        try:
            sender_id = request.POST['sender_id']
            old_balance = float(request.POST['old_balance'])
            new_balance = float(request.POST['new_balance'])
            recipient_id = request.POST['recipient_id']
            recipient_old_balance = float(request.POST['recipient_old_balance'])
            recipient_new_balance = float(request.POST['recipient_new_balance'])

            # Extract amount and one-hot encode payment type
            amount = float(submission.transaction_amount)
            pay_type_code = submission.payment_method_type

            type_ohe = [0, 0, 0, 0, 0]
            if pay_type_code == 0:
                type_ohe[3] = 1  # Credit Card => PAYMENT
            elif pay_type_code == 1:
                type_ohe[2] = 1  # Debit Card => DEBIT
            elif pay_type_code == 2:
                type_ohe[4] = 1  # UPI => TRANSFER
            elif pay_type_code == 3:
                type_ohe[0] = 1  # Netbanking => CASH_IN

            features = np.array([[1, amount, old_balance, new_balance,
                                  recipient_old_balance, recipient_new_balance,
                                  *type_ohe]])

            is_fraud = bool(model1.predict(features)[0])

            # Save verification
            verification = EmployeeVerification.objects.create(
                submission=submission,
                employee=request.user,
                sender_id=sender_id,
                recipient_id=recipient_id,
                old_balance=old_balance,
                new_balance=new_balance,
                recipient_old_balance=recipient_old_balance,
                recipient_new_balance=recipient_new_balance,
                is_fraud=is_fraud,
                ip_address=ip_address
            )

            # Final record for tracking
            FinalFraudRecord.objects.create(
                submission=submission,
                employee_verification=verification,
                customer_email=submission.email,
                customer_phone=submission.phone,
                website=submission.website,
                ip_address=ip_address,
                amount=submission.transaction_amount,
                fraud_score=submission.fraud_score,
                employee_confirmed_fraud=is_fraud
            )

            # 💡 Add to fraud website DB if it's fraud and not already present
            if is_fraud and website_url:
                if not FraudWebsite.objects.filter(url=website_url).exists():
                    FraudWebsite.objects.create(url=website_url)

            # ✉️ Send email to customer who submitted the form
            customer_email = submission.email
            if customer_email:
                try:
                    if is_fraud:
                        send_mail(
                            subject="🚨 Fraud Confirmation - Thank You!",
                            message=(
                                f"Dear user,\n\n"
                                f"Thank you for reporting the fraudulent activity on website: {website_url}\n"
                                f"Our team has reviewed it and confirmed it as fraud.\n\n"
                                f"We appreciate your support in helping keep others safe.\n\n"
                                f"Regards,\nFraudSense Team"
                            ),
                            from_email=settings.EMAIL_HOST_USER,
                            recipient_list=[customer_email],
                            fail_silently=False,
                        )
                        messages.success(request, f"📧 Email sent to customer: {customer_email}")
                except Exception as email_exc:
                    print("❌ Email sending error:", email_exc)
                    messages.warning(request, "⚠️ Failed to send email to customer.")
            else:
                messages.warning(request, "⚠️ No customer email provided to send confirmation.")

            return redirect('employee_verification_result', is_fraud=int(is_fraud))

        except Exception as exc:
            print("⚠️ Error:", exc)
            messages.error(request, f"Error occurred: {exc}")

    website_known_fraud = FraudWebsite.objects.filter(url=website_url).exists()
    return render(request, 'employee_reverify.html', {
        'submission': submission,
        'website_known_fraud': website_known_fraud
    })




def employee_verification_result_view(request, is_fraud):
    return render(request, 'employee_verification_result.html', {
        'is_fraud': bool(is_fraud)
    })


@login_required
def model_insights_view(request):
    # Get total submissions (Customer side)
    total_submissions = CustomerSubmission.objects.count()

    # Average fraud score
    avg_score = CustomerSubmission.objects.aggregate(avg=Avg("fraud_score"))["avg"] or 0

    # Fraud scores for distribution
    scores = list(CustomerSubmission.objects.values_list("fraud_score", flat=True))

    chart_base64 = None
    if scores:
        # Apply dark theme
        plt.style.use("dark_background")

        fig, ax = plt.subplots(figsize=(6, 4), facecolor="#0a0e1a")
        ax.set_facecolor("#0a0e1a")

        # Histogram with neon-glow look
        ax.hist(scores, bins=10, color="#667eea", edgecolor="#FFFFFF80", linewidth=1.2)
        # edgecolor "#FFFFFF80" = white at 50% opacity

        # Labels & title
        ax.set_title("Fraud Score Distribution", fontsize=14, color="white", pad=15)
        ax.set_xlabel("Fraud Score", fontsize=12, color="white")
        ax.set_ylabel("Frequency", fontsize=12, color="white")

        # Style ticks
        ax.tick_params(colors="white")

        # Spine color with transparency
        for spine in ax.spines.values():
            spine.set_color("#FFFFFF4D")  # white at ~30% opacity

        # Grid with subtle glow
        ax.grid(True, color="#FFFFFF26", linestyle="--", linewidth=0.6)  
        # "#FFFFFF26" = white at ~15% opacity

        # Save to buffer
        buf = io.BytesIO()
        plt.savefig(buf, format="png", bbox_inches="tight", transparent=True)
        plt.close(fig)
        buf.seek(0)
        chart_base64 = base64.b64encode(buf.getvalue()).decode("utf-8")

    context = {
        "total_submissions": total_submissions,
        "avg_score": round(avg_score, 2),
        "chart": chart_base64,
    }
    return render(request, "model_insights.html", context)



def fraud_websites_view(request):
    websites = FraudWebsite.objects.all().order_by("-date_added")
    return render(request, "fraud_websites.html", {"websites": websites})