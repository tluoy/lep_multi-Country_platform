from django.contrib import admin

from .models import BeneficiaryRecord, Country, CountryConfiguration, CountryMembership


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "is_active")
    search_fields = ("code", "name")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(CountryConfiguration)
class CountryConfigurationAdmin(admin.ModelAdmin):
    list_display = ("country",)


@admin.register(CountryMembership)
class CountryMembershipAdmin(admin.ModelAdmin):
    list_display = ("user", "country", "role")
    list_filter = ("role", "country")
    search_fields = ("user__username", "user__email")


@admin.register(BeneficiaryRecord)
class BeneficiaryRecordAdmin(admin.ModelAdmin):
    list_display = ("reference", "country", "district", "program", "status", "registered_at")
    list_filter = ("country", "status", "program")
    search_fields = ("reference", "district", "program")
