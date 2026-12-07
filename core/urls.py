from django.contrib.auth import views as auth_views
from django.urls import path
from rest_framework.authtoken.views import obtain_auth_token

from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("health/", views.health, name="health"),
    path("accounts/login/", auth_views.LoginView.as_view(
        template_name="registration/login.html"
    ), name="login"),
    path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),

    path("api/token/", obtain_auth_token, name="api-token"),
    path("api/countries/", views.CountryList.as_view(), name="api-countries"),
    path("api/countries/<slug:slug>/", views.CountryDetail.as_view(), name="api-country"),
    path("api/dashboard/", views.CentralDashboard.as_view(), name="api-dashboard"),
    path("api/countries/<slug:slug>/dashboard/",
         views.CountryDashboard.as_view(), name="api-country-dashboard"),
    path("api/countries/<slug:slug>/records/",
         views.CountryRecordListCreate.as_view(), name="api-country-records"),
]
