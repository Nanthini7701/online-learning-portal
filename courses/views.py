from django.shortcuts import render, get_object_or_404
from django.shortcuts import  redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Avg
from .models import Course, Enrollment, Review, Category
from django.conf import settings
import razorpay
from django.contrib import messages
from .models import Course
from django.utils.text import slugify
client = razorpay.Client(
    auth=(settings.RAZOR_KEY_ID, settings.RAZOR_KEY_SECRET)
)
def home(request):
    return render(request, "home.html")


def course_list(request):
    courses = Course.objects.all()
    return render(request, "courses/course_list.html", {
        "courses": courses
    })
@login_required
def course_detail(request, slug):
    course = get_object_or_404(Course, slug=slug)
    return render(request, "courses/course_detail.html", {"course": course})



def checkout(request, slug):
    course = get_object_or_404(Course, slug=slug)

    order = client.order.create({
        "amount": int(course.price * 100),
        "currency": "INR",
        "payment_capture": 1
    })

    context = {
        "course": course,
        "order_id": order["id"],
        "razorpay_key": settings.RAZOR_KEY_ID,
        "amount": int(course.price * 100),
    }

    # ✅ FIXED TEMPLATE PATH
    return render(request, "courses/checkout.html", context)
def payment_success(request):
    return render(request, "courses/payment_success.html")
@login_required
def add_course(request):
    if request.method == "POST":
        title = request.POST.get("title")
        short_description = request.POST.get("short_description")
        description = request.POST.get("description")
        price = request.POST.get("price")
        thumbnail = request.FILES.get("thumbnail")

        Course.objects.create(
            title=title,
            slug=slugify(title),
            short_description=short_description,
            description=description,
            price=price,
            thumbnail=thumbnail,
        )

        messages.success(request, "Course added successfully")
        return redirect("users:teacher_dashboard")

    return render(request, "courses/add_course.html")