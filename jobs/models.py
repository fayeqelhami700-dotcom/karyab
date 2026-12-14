from django.contrib.auth.models import User
from django.core.validators import FileExtensionValidator
from django.db import models

class Profile(models.Model):
    ROLES = [("seeker", "کارجو"), ("employer", "کارفرما")]
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField("نقش", max_length=10, choices=ROLES)

class Job(models.Model):
    TYPES = [("Full-time", "تمام‌وقت"), ("Part-time", "نیمه‌وقت"),
             ("Contract", "قراردادی"), ("Internship", "کارآموزی")]
    title = models.CharField("عنوان وظیفه", max_length=180)
    company = models.CharField("شرکت یا اداره", max_length=140)
    location = models.CharField("موقعیت", max_length=120)
    employment_type = models.CharField("نوع همکاری", max_length=20, choices=TYPES, default="Full-time")
    salary = models.CharField("معاش", max_length=100, blank=True)
    description = models.TextField("شرح وظیفه")
    requirements = models.TextField("شرایط", blank=True)
    posted_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name="posted_jobs")
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField("فعال", default=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} - {self.company}"

class Application(models.Model):
    STATUS = [("Pending", "در انتظار"), ("Accepted", "قبول شد"), ("Rejected", "رد شد")]
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="applications")
    applicant = models.ForeignKey(User, on_delete=models.CASCADE, related_name="applications")
    cover_letter = models.TextField("متن درخواست")
    cv = models.FileField("خلص سوانح (PDF، حداکثر ۲ مگابایت)", upload_to="cv/",
                          validators=[FileExtensionValidator(["pdf"])])
    status = models.CharField(max_length=20, choices=STATUS, default="Pending")
    applied_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-applied_at"]
        constraints = [models.UniqueConstraint(fields=["job", "applicant"], name="unique_job_application")]
