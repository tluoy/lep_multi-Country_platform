# Architecture

## Overview

```mermaid
flowchart LR
    U[Browser or API client] -->|Session or token| D[Django application]
    D --> A[Authentication and role checks]
    A --> C[Country-scoped querysets]
    C --> P[(PostgreSQL)]
    D --> H[Health endpoint]
```

The application is a Django monolith backed by PostgreSQL. The browser uses Django sessions. API clients authenticate with DRF tokens. Both paths use Django users; API data access is restricted according to country memberships and role.

## Multi-tenancy

The application uses a shared PostgreSQL schema. Each `BeneficiaryRecord` has a required foreign key to `Country`. `CountryMembership` links a user to one country and role. A LEP Administrator membership has no country; a Country Administrator or Country Officer membership must name a country.

API country lists and record querysets are filtered by the authenticated user's membership. A request for an unassigned country returns 404, so the API does not confirm that country to an unauthorized user. A Country Administrator can create records only for a country they can access. Officers have read access. A LEP Administrator or Django superuser can view central aggregates.

## Country customization and aggregation

`CountryConfiguration` provides a one-to-one JSON settings field for country-specific options without creating separate tables per country. Configuration is currently managed through Django admin; the API does not expose configuration editing.

The central dashboard aggregates persisted record counts by country. Country dashboards aggregate records by status. These API responses use database queries over the shared schema. The browser dashboard still contains the starter's illustrative counts.

## Local runtime

Docker Compose starts PostgreSQL and the Django development server. The project is bind-mounted into the web container so migrations and code edits are saved in the repository. PostgreSQL data persists in the named `postgres_data` volume.

This Compose setup is for local development and assessment review, not production deployment.