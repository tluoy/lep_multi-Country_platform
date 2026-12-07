from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from .models import BeneficiaryRecord, Country, CountryMembership


User = get_user_model()


class HealthEndpointTests(TestCase):
    def test_health_endpoint_returns_ok(self):
        response = self.client.get(reverse("health"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})


class PlatformAPITests(TestCase):
    def setUp(self):
        self.westeros = Country.objects.get(slug="westeros")
        self.essos = Country.objects.get(slug="essos")
        self.ulthos = Country.objects.get(slug="ulthos")

        self.country_admin = User.objects.create_user(
            username="country-admin", password="test-password"
        )
        CountryMembership.objects.create(
            user=self.country_admin,
            country=self.westeros,
            role=CountryMembership.Role.COUNTRY_ADMIN,
        )

        self.officer = User.objects.create_user(
            username="officer", password="test-password"
        )
        CountryMembership.objects.create(
            user=self.officer,
            country=self.westeros,
            role=CountryMembership.Role.OFFICER,
        )

        self.lep_admin = User.objects.create_user(
            username="lep-admin", password="test-password"
        )
        CountryMembership.objects.create(
            user=self.lep_admin,
            country=None,
            role=CountryMembership.Role.LEP_ADMIN,
        )

    def authenticated_client(self, user):
        token, _ = Token.objects.get_or_create(user=user)
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
        return client

    def test_country_list_requires_authentication(self):
        response = APIClient().get("/api/countries/")
        self.assertEqual(response.status_code, 401)

    def test_country_user_sees_only_assigned_country(self):
        response = self.authenticated_client(self.country_admin).get(
            "/api/countries/"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [item["slug"] for item in response.json()["results"]],
            ["westeros"],
        )

    def test_country_user_cannot_view_another_country(self):
        response = self.authenticated_client(self.country_admin).get(
            "/api/countries/essos/"
        )
        self.assertEqual(response.status_code, 404)

    def test_country_user_cannot_view_central_dashboard(self):
        response = self.authenticated_client(self.country_admin).get(
            "/api/dashboard/"
        )
        self.assertEqual(response.status_code, 403)

    def test_lep_admin_can_view_central_dashboard(self):
        response = self.authenticated_client(self.lep_admin).get(
            "/api/dashboard/"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["country_count"], 3)

    def test_country_admin_can_create_record_for_assigned_country(self):
        response = self.authenticated_client(self.country_admin).post(
            "/api/countries/westeros/records/",
            {
                "reference": "WES-001",
                "district": "North",
                "program": "Food Security",
                "status": "active",
                "registered_at": "2026-12-07",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["country"], "westeros")
        self.assertTrue(
            BeneficiaryRecord.objects.filter(
                country=self.westeros, reference="WES-001"
            ).exists()
        )

    def test_officer_cannot_create_record(self):
        response = self.authenticated_client(self.officer).post(
            "/api/countries/westeros/records/",
            {
                "reference": "WES-002",
                "district": "North",
                "program": "Food Security",
                "status": "active",
                "registered_at": "2026-12-07",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 403)

    def test_record_list_filters_by_status(self):
        BeneficiaryRecord.objects.create(
            country=self.westeros,
            reference="WES-ACTIVE",
            district="North",
            program="Food Security",
            status=BeneficiaryRecord.Status.ACTIVE,
            registered_at="2026-12-07",
        )
        BeneficiaryRecord.objects.create(
            country=self.westeros,
            reference="WES-COMPLETE",
            district="South",
            program="Education",
            status=BeneficiaryRecord.Status.COMPLETED,
            registered_at="2026-12-06",
        )

        response = self.authenticated_client(self.country_admin).get(
            "/api/countries/westeros/records/?status=active"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 1)
        self.assertEqual(
            response.json()["results"][0]["reference"], "WES-ACTIVE"
        )
