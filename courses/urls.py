from django.urls import path
from . import views

app_name = 'courses'

urlpatterns = [
    path("", views.home, name="home"),
    path("list/", views.course_list, name="course_list"),
    path("course/<slug:slug>/", views.course_detail, name="course_detail"),
    path("checkout/<slug:slug>/", views.checkout, name="checkout"),
    path("add/", views.add_course, name="add_course"),
    path("payment-success/", views.payment_success, name="payment_success"),
]
