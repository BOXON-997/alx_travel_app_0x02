from celery import shared_task
from django.core.mail import send_mail
from django.utils import timezone
from .models import Payment

@shared_task
def send_payment_confirmation(payment_id):
    try:
        payment = Payment.objects.get(id=payment_id)
        send_mail(
            'Payment Confirmed',
            f'Payment {payment.transaction_id} successful for {payment.amount} ETB.\n'
            f'Status: {payment.status}',
            'noreply@yourapp.com',
            [payment.user.email],
            fail_silently=False,
        )
    except Payment.DoesNotExist:
        print(f"Payment {payment_id} not found")
