# Technical Decisions

## Shared schema with country foreign keys

**Choice:** Store all countries and operational records in one PostgreSQL schema, with every record linked to a country.

**Reasoning:** This keeps migrations and central aggregation simple for the assessment's small multi-country platform. Separate databases or schemas would increase operational complexity without a stated need.

**Trade-off:** Tenant isolation depends on application query scoping. The API filters country and record querysets through memberships and enforces membership roles for writes. PostgreSQL row-level security is not configured.

## Membership roles

**Choice:** Use `CountryMembership` to associate a user with a country and one role: LEP Administrator, Country Administrator, or Country Officer. LEP Administrator memberships have no country.

**Reasoning:** A separate membership model supports country-specific roles without replacing Django's built-in authentication.

**Trade-off:** A user has at most one membership per country in this version. Membership assignment is performed by trusted staff in Django admin; a country-user management API is not implemented.

## Operational records

**Choice:** Store a beneficiary reference, country, district, program, status, and registration date. References are unique within a country.

**Reasoning:** A reference avoids putting beneficiary names or other unnecessary personal information into this assessment project. The country/status and country/date indexes support common scoped lists and dashboard queries.

**Trade-off:** District and program are text fields rather than normalized catalogs. They are easy to extend for the prototype, but production data governance may require controlled vocabularies.

## Country configuration

**Choice:** Store country-specific options in a one-to-one JSON field.

**Reasoning:** It allows small country settings to vary without adding a column for every future option.

**Trade-off:** The current model does not validate a formal configuration schema, and configuration is not exposed through the API.

## Authentication and throttling

**Choice:** Keep Django session login for the browser and use DRF's built-in token authentication for API clients. Require authentication by default and configure anonymous and authenticated API throttle rates.

**Reasoning:** This uses familiar Django components and keeps browser and API authentication explicit.

**Trade-off:** Built-in DRF tokens do not expire automatically. The configured throttle rates use Django's default local-memory cache, which is suitable only for this single-process development setup. A deployment should use HTTPS and a shared cache, and define token rotation or expiry.

## Database and local environment

**Choice:** Use PostgreSQL in Docker Compose and retain SQLite as the settings fallback when `DB_ENGINE` is not set to `postgres`.

**Reasoning:** PostgreSQL matches the target deployment database while Compose makes the assessment reproducible in WSL.

**Trade-off:** The included Compose credentials and Django development server are local-only. They are not production security settings.