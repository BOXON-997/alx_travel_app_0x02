from django.shortcuts import render

# Create your views here.
from rest_framework import generics
from .models import Listing
from .serializer import ListingSerializer

import requests
import os
from decouple import config
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
from listings.models import Payment


class ListingListCreate(generics.ListCreateAPIView):
    queryset = Listing.objects.all()
    serializer_class = ListingSerializer


CHAPA_SECRET_KEY = config('CHAPA_SECRET_KEY')
CHAPA_API_URL = config('CHAPA_API_URL', default='https://api.chapa.co/v1')

@api_view(['POST'])
def initiate_payment(request):
    booking_reference = request.data.get('booking_reference')
    amount = float(request.data.get('amount'))
    user_id = request.user.id
    
    if not booking_reference or not amount:
        return Response({'error': 'Missing required fields'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Create payment record
    payment = Payment.objects.create(
        booking_reference=booking_reference,
        amount=amount,
        user_id=user_id
    )
    
    # Chapa payment initiation
    payload = {
        'amount': amount,
        'currency': 'ETB',
        'email': request.user.email,
        'first_name': request.user.first_name,
        'last_name': request.user.last_name,
        'tx_ref': payment.booking_reference,
        'callback_url': f"{settings.FRONTEND_URL}/payment/callback/",
        'return_url': f"{settings.FRONTEND_URL}/payment/success/",
    }
    
    headers = {
        'Authorization': f'Bearer {CHAPA_SECRET_KEY}',
        'Content-Type': 'application/json'
    }
    
    response = requests.post(f'{CHAPA_API_URL}/payment/initialize', 
                           json=payload, headers=headers)
    
    if response.status_code == 200:
        result = response.json()
        payment.transaction_id = result.get('data', {}).get('id')
        payment.save()
        
        return Response({
            'status': 'success',
            'message': 'Payment initiated',
            'data': {
                'checkout_url': result['data']['checkout_url'],
                'transaction_id': payment.transaction_id
            }
        })
    else:
        payment.status = 'Failed'
        payment.save()
        return Response({'error': 'Payment initiation failed'}, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
def verify_payment(request):
    tx_ref = request.GET.get('tx_ref')
    
    if not tx_ref:
        return Response({'error': 'Transaction reference required'}, status=status.HTTP_400_BAD_REQUEST)
    
    payment = Payment.objects.filter(booking_reference=tx_ref).first()
    if not payment:
        return Response({'error': 'Payment not found'}, status=status.HTTP_404_NOT_FOUND)
    
    headers = {
        'Authorization': f'Bearer {CHAPA_SECRET_KEY}'
    }
    
    response = requests.get(f'{CHAPA_API_URL}/payment/verify/{tx_ref}', headers=headers)
    
    if response.status_code == 200:
        result = response.json()
        status = result['data']['status']
        
        payment.status = 'Success' if status == 'success' else 'Failed'
        payment.verified_at = timezone.now()
        payment.transaction_id = result['data'].get('tx_ref', payment.transaction_id)
        payment.save()
        
        # Trigger Celery task for email
        send_payment_confirmation.delay(payment.id)
        
        return Response({
            'status': 'verified',
            'payment_status': payment.status,
            'data': result['data']
        })
    else:
        payment.status = 'Failed'
        payment.save()
        return Response({'error': 'Verification failed'}, status=status.HTTP_400_BAD_REQUEST)
