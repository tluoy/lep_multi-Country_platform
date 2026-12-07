from django.db.models import Count
from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import BeneficiaryRecord, Country, CountryMembership
from .serializers import BeneficiaryRecordSerializer, CountrySerializer


def is_lep_admin(user):
    return user.is_superuser or user.country_memberships.filter(
        role=CountryMembership.Role.LEP_ADMIN
    ).exists()


def visible_countries(user):
    countries = Country.objects.filter(is_active=True)
    if is_lep_admin(user):
        return countries
    return countries.filter(memberships__user=user).distinct()


class CountryList(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = CountrySerializer

    def get_queryset(self):
        return visible_countries(self.request.user)


class CountryDetail(generics.RetrieveAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = CountrySerializer
    lookup_field = "slug"

    def get_queryset(self):
        return visible_countries(self.request.user)


class CentralDashboard(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        if not is_lep_admin(request.user):
            raise PermissionDenied("LEP Administrator access is required.")
        countries = Country.objects.filter(is_active=True).annotate(
            record_count=Count("beneficiary_records")
        ).values("code", "name", "slug", "record_count")
        return Response({
            "country_count": countries.count(),
            "record_count": BeneficiaryRecord.objects.count(),
            "countries": list(countries),
        })


class CountryDashboard(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, slug):
        country = get_object_or_404(visible_countries(request.user), slug=slug)
        counts = BeneficiaryRecord.objects.filter(country=country).values(
            "status"
        ).annotate(count=Count("id")).order_by("status")
        return Response({
            "country": CountrySerializer(country).data,
            "record_count": BeneficiaryRecord.objects.filter(country=country).count(),
            "by_status": list(counts),
        })


class CountryRecordListCreate(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = BeneficiaryRecordSerializer

    @property
    def country(self):
        return get_object_or_404(
            visible_countries(self.request.user),
            slug=self.kwargs["slug"],
        )

    def get_queryset(self):
        records = BeneficiaryRecord.objects.filter(country=self.country)
        for field in ("status", "district", "program"):
            value = self.request.query_params.get(field)
            if value:
                records = records.filter(**{field: value})
        return records

    def create(self, request, *args, **kwargs):
        country = self.country
        can_write = is_lep_admin(request.user) or request.user.country_memberships.filter(
            country=country,
            role=CountryMembership.Role.COUNTRY_ADMIN,
        ).exists()
        if not can_write:
            raise PermissionDenied("Country Administrator access is required to create records.")
        return super().create(request, *args, **kwargs)

    def perform_create(self, serializer):
        serializer.save(country=self.country)

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render


@login_required
def dashboard(request):
    # Starter illustration only; these are not persisted beneficiary data.
    context = {
        "countries": [
            {"name": "Westeros", "beneficiaries": 120},
            {"name": "Essos", "beneficiaries": 85},
            {"name": "Ulthos", "beneficiaries": 95},
        ]
    }
    return render(request, "core/dashboard.html", context)


def health(request):
    return JsonResponse({"status": "ok"})
