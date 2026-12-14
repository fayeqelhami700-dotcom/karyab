from django.contrib.auth import views as auth
from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("register/", views.register, name="register"),
    path("login/", auth.LoginView.as_view(template_name="form.html",
         extra_context={"title": "ورود به حساب", "button": "ورود"}), name="login"),
    path("logout/", auth.LogoutView.as_view(), name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("jobs/create/", views.job_edit, name="create_job"),
    path("jobs/<int:pk>/", views.job_detail, name="job_detail"),
    path("jobs/<int:pk>/edit/", views.job_edit, name="edit_job"),
    path("jobs/<int:pk>/toggle/", views.job_toggle, name="toggle_job"),
    path("jobs/<int:pk>/apply/", views.apply_job, name="apply_job"),
    path("applications/<int:pk>/", views.application_detail, name="application"),
    path("applications/<int:pk>/cv/", views.download_cv, name="cv"),
]
