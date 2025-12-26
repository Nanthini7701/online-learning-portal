from django.db import models
from django.contrib.auth.models import User
from courses.models import Course, Enrollment

class Profile(models.Model):
    ROLE_CHOICES = [('student', 'Student'), ('teacher', 'Teacher'), ('admin', 'Admin')]
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')
    phone = models.CharField(max_length=15, blank=True)
    bio = models.TextField(max_length=500, blank=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self): return f"{self.user.username} - {self.role}"

    @property
    def enrolled_courses(self):
        return Course.objects.filter(enrollment__user=self.user).distinct()

    @property
    def progress_percentage(self):
        enrollments = Enrollment.objects.filter(user=self.user)
        if enrollments.count() == 0:
            return 0
        total_progress = sum(e.progress for e in enrollments)
        return total_progress / enrollments.count()
