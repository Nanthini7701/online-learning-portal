from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('create/<int:course_id>/', views.create_payment, name='create_payment'),
    path('handler/', views.payment_handler, name='payment_handler'),
]
