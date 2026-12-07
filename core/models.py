from django.conf import settings
from django.db import models
from django.db.models import Q


class Country(models.Model):
    code = models.CharField(max_length=3, unique=True)
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class CountryConfiguration(models.Model):
    country = models.OneToOneField(
        Country, on_delete=models.CASCADE, related_name="configuration"
    )
    settings = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return f"{self.country} configuration"


class CountryMembership(models.Model):
    class Role(models.TextChoices):
        LEP_ADMIN = "lep_admin", "LEP Administrator"
        COUNTRY_ADMIN = "country_admin", "Country Administrator"
        OFFICER = "officer", "Country Officer"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="country_memberships"
    )
    # LEP administrators have no country; other roles must have one.
    country = models.ForeignKey(
        Country, null=True, blank=True, on_delete=models.CASCADE, related_name="memberships"
    )
    role = models.CharField(max_length=20, choices=Role.choices)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(role="lep_admin", country__isnull=True)
                    | Q(role__in=["country_admin", "officer"], country__isnull=False)
                ),
                name="membership_role_country_consistent",
            ),
            models.UniqueConstraint(
                fields=["user", "country"],
                condition=Q(country__isnull=False),
                name="unique_user_country_membership",
            ),
        ]

    def __str__(self):
        return f"{self.user} — {self.get_role_display()}"


class BeneficiaryRecord(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        INACTIVE = "inactive", "Inactive"
        COMPLETED = "completed", "Completed"

    country = models.ForeignKey(
        Country, on_delete=models.PROTECT, related_name="beneficiary_records"
    )
    reference = models.CharField(max_length=40)
    district = models.CharField(max_length=100)
    program = models.CharField(max_length=120)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.ACTIVE)
    registered_at = models.DateField()

    class Meta:
        ordering = ["-registered_at", "reference"]
        constraints = [
            models.UniqueConstraint(
                fields=["country", "reference"], name="unique_record_reference_per_country"
            )
        ]
        indexes = [
            models.Index(fields=["country", "status"], name="record_country_status_idx"),
            models.Index(fields=["country", "registered_at"], name="record_country_date_idx"),
        ]

    def __str__(self):
        return f"{self.country.code}:{self.reference}"
