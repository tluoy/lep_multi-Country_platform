# API

All API routes are under `/api/`. Except for token issuance, requests require authentication. Send the token in the `Authorization` header:

```http
Authorization: Token <token>
```

Obtain a token by posting valid Django credentials to `POST /api/token/`. The response contains a token; keep it secret.

## Endpoints

| Method and path | Access | Behaviour |
|---|---|---|
| `POST /api/token/` | Valid username and password | Issues the user's DRF token. |
| `GET /api/countries/` | Authenticated | Lists active countries visible to the user. |
| `GET /api/countries/{slug}/` | Authenticated, assigned country or LEP Administrator | Country details. Out-of-scope countries return 404. |
| `GET /api/dashboard/` | LEP Administrator or Django superuser | Central record totals and per-country counts. |
| `GET /api/countries/{slug}/dashboard/` | Authenticated, assigned country or LEP Administrator | Record total and counts by status for that country. |
| `GET /api/countries/{slug}/records/` | Authenticated, assigned country or LEP Administrator | Paginated records. |
| `POST /api/countries/{slug}/records/` | Country Administrator for that country, LEP Administrator, or Django superuser | Creates a record scoped to the URL country. |

Country Officers can list and read records for their assigned country but cannot create them. Country Administrators can create records but cannot manage users through this API.

## Listing, filters, and pagination

Record lists accept `status`, `district`, and `program` query parameters. Results use page-number pagination with a default page size of 20. Use `page` to request another page.

Example:

```http
GET /api/countries/westeros/records/?status=active&page=1
```

## Examples

Issue a token:

```bash
curl -X POST http://localhost:8000/api/token/ \
  -H 'Content-Type: application/json' \
  -d '{"username":"YOUR_USERNAME","password":"YOUR_PASSWORD"}'
```

List visible countries:

```bash
curl http://localhost:8000/api/countries/ \
  -H 'Authorization: Token YOUR_TOKEN'
```

Create a country record:

```bash
curl -X POST http://localhost:8000/api/countries/westeros/records/ \
  -H 'Authorization: Token YOUR_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{
    "reference":"WES-001",
    "district":"North",
    "program":"Food Security",
    "status":"active",
    "registered_at":"2026-12-07"
  }'
```

The country is taken from the URL and cannot be supplied in the request body.

## Response and error conventions

Successful list responses contain `count`, `next`, `previous`, and `results`. Create requests return the created record with HTTP 201.

- `400`: invalid fields or missing required fields.
- `401`: missing or invalid authentication.
- `403`: authenticated user lacks the required role.
- `404`: country not found or outside the user's country scope.
- `429`: configured API throttle limit exceeded.

Default throttle rates are 60 requests/minute for anonymous clients and 120 requests/minute for authenticated users. Most API views require authentication, so the authenticated rate applies to normal data requests.