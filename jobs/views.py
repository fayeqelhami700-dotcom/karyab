from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django.http import FileResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .forms import ApplicationForm, JobForm, RegisterForm
from .models import Application, Job, Profile

def require_role(user, role):
    if not Profile.objects.filter(user=user, role=role).exists():
        raise PermissionDenied

def form_page(request, form, title, button):
    return render(request, "form.html", {"form": form, "title": title, "button": button})

def home(request):
    query = request.GET.get("q", "").strip()
    jobs = Job.objects.filter(is_active=True)
    if query:
        jobs = jobs.filter(Q(title__icontains=query) | Q(company__icontains=query) | Q(location__icontains=query))
    return render(request, "home.html", {"jobs": jobs, "query": query})

def register(request):
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.save())
        return redirect("dashboard")
    return form_page(request, form, "ساخت حساب", "ثبت‌نام")

def job_detail(request, pk):
    job = get_object_or_404(Job, pk=pk)
    owner = job.posted_by == request.user
    mine = None
    if request.user.is_authenticated:
        mine = job.applications.filter(applicant=request.user).first()
    if not (job.is_active or owner or mine):
        raise PermissionDenied
    return render(request, "job.html", {"job": job, "owner": owner, "mine": mine})

@login_required
def job_edit(request, pk=None):
    require_role(request.user, "employer")
    job = get_object_or_404(Job, pk=pk, posted_by=request.user) if pk else Job(posted_by=request.user)
    form = JobForm(request.POST or None, instance=job)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "آگهی ذخیره شد.")
        return redirect("job_detail", pk=job.pk)
    return form_page(request, form, "ویرایش آگهی" if pk else "آگهی جدید", "ذخیره آگهی")

@login_required
@require_POST
def job_toggle(request, pk):
    job = get_object_or_404(Job, pk=pk, posted_by=request.user)
    job.is_active = not job.is_active
    job.save()
    return redirect("job_detail", pk=pk)

@login_required
def apply_job(request, pk):
    require_role(request.user, "seeker")
    job = get_object_or_404(Job, pk=pk, is_active=True)
    if job.applications.filter(applicant=request.user).exists():
        return redirect("job_detail", pk=pk)
    application = Application(job=job, applicant=request.user)
    form = ApplicationForm(request.POST or None, request.FILES or None, instance=application)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "درخواست شما ارسال شد.")
        return redirect("dashboard")
    return form_page(request, form, f"درخواست برای {job.title}", "ارسال درخواست")

@login_required
def dashboard(request):
    return render(request, "dashboard.html", {
        "jobs": Job.objects.filter(posted_by=request.user),
        "sent": Application.objects.filter(applicant=request.user).select_related("job"),
        "received": Application.objects.filter(job__posted_by=request.user).select_related("job", "applicant"),
    })

@login_required
def application_detail(request, pk):
    app = get_object_or_404(Application, pk=pk, job__posted_by=request.user)
    if request.method == "POST" and request.POST.get("status") in ("Accepted", "Rejected"):
        app.status = request.POST["status"]
        app.save(update_fields=["status"])
        messages.success(request, "وضعیت درخواست ثبت شد.")
        return redirect("application", pk=pk)
    return render(request, "application.html", {"app": app})

@login_required
def download_cv(request, pk):
    app = get_object_or_404(Application, Q(applicant=request.user) | Q(job__posted_by=request.user), pk=pk)
    return FileResponse(app.cv.open("rb"), as_attachment=True, filename=f"cv-{pk}.pdf")
