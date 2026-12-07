# Database Schema

```mermaid
erDiagram
    AUTH_USER ||--o{ COUNTRY_MEMBERSHIP : has
    COUNTRY ||--o{ COUNTRY_MEMBERSHIP : assigned
    COUNTRY ||--|| COUNTRY_CONFIGURATION : configures
    COUNTRY ||--o{ BENEFICIARY_RECORD : contains

    AUTH_USER {
        bigint id PK
        string username
    }
    COUNTRY {
        bigint id PK
        string code UK
        string name
        string slug UK
        boolean is_active
    }
    COUNTRY_MEMBERSHIP {
        bigint id PK
        bigint user_id FK
        bigint country_id FK "nullable for LEP admin"
        string role
    }
    COUNTRY_CONFIGURATION {
        bigint id PK
        bigint country_id FK, UK
        string settings "JSONField"
    }
    BENEFICIARY_RECORD {
        bigint id PK
        bigint country_id FK
        string reference
        string district
        string program
        string status
        date registered_at
    }
```

## Constraints and indexes

- Country code and slug are unique.
- A country configuration is unique per country.
- A user's country membership is unique per country.
- A LEP Administrator membership has no country; country roles require a country.
- A beneficiary reference is unique within a country.
- Beneficiary records are indexed by `(country, status)` and `(country, registered_at)`.