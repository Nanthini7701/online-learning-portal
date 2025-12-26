import razorpay
from django.shortcuts import render, redirect, get_object_or_404
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponseBadRequest, JsonResponse
from django.contrib import messages
from .models import Order
from courses.models import Course, Enrollment
from django.contrib.auth.decorators import login_required  
client = razorpay.Client(auth=(settings.RAZOR_KEY_ID, settings.RAZOR_KEY_SECRET))

@login_required
def create_payment(request, course_id):
    course = get_object_or_404(Course, id=course_id, is_published=True)
    amount = int(course.price * 100)  # paise
    
    order = client.order.create({
        'amount': amount,
        'currency': 'INR',
        'receipt': f'course_{course.id}_{request.user.id}'
    })
    
    Order.objects.create(
        user=request.user,
        course=course,
        razorpay_order_id=order['id'],
        amount=amount
    )
    
    return render(request, 'payments/checkout.html', {
        'order': order,
        'course': course,
        'key': settings.RAZOR_KEY_ID,
        'amount': amount
    })

@csrf_exempt
def payment_handler(request):
    if request.method == 'POST':
        try:
            payment_id = request.POST['razorpay_payment_id']
            order_id = request.POST['razorpay_order_id']
            signature = request.POST['razorpay_signature']
            
            order = Order.objects.get(razorpay_order_id=order_id)
            
            # Verify payment
            client.utility.verify_payment_signature({
                'razorpay_order_id': order_id,
                'razorpay_payment_id': payment_id,
                'razorpay_signature': signature
            })
            
            # Capture payment
            client.payment.capture(payment_id, order.amount)
            
            # Update order
            order.razorpay_payment_id = payment_id
            order.razorpay_signature = signature
            order.status = 'paid'
            order.save()
            
            # Create enrollment
            Enrollment.objects.get_or_create(user=order.user, course=order.course)
            
            messages.success(request, 'Payment successful!')
            return JsonResponse({'status': 'success'})
            
        except Exception as e:
            order = Order.objects.get(razorpay_order_id=order_id)
            order.status = 'failed'
            order.save()
            return JsonResponse({'status': 'failed', 'error': str(e)})
    
    return HttpResponseBadRequest()
