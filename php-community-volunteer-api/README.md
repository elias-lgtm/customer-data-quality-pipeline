# Community Volunteer & Resource Coordination API

A PHP 8.2+ and SQLite API for registering volunteers, publishing community needs, assigning volunteers, and tracking completion.

## Features
- Volunteer registration and skill-area directory
- Publish community needs with locations and volunteer capacity
- Assign active volunteers to open needs
- Prevent duplicate volunteer-to-need assignments
- Enforce assignment capacity within a transaction
- Complete assignments and generate a needs dashboard
- Prepared SQL statements and foreign-key enforcement

## Run
Requires PHP 8.2+ with PDO SQLite enabled.

```bash
php -S 127.0.0.1:8080 -t public
```

The SQLite database is created under `data/community.sqlite`.

## Endpoints
- GET /health
- POST/GET /volunteers
- POST/GET /needs
- POST /assignments
- POST /assignments/{id}/complete
- GET /dashboard

JSON examples:
```json
{"full_name":"Marta Bekele","email":"marta@example.org","skill_area":"First aid"}
```
```json
{"title":"Community food distribution","description":"Organize a local distribution day","location":"Addis Ababa","required_volunteers":8}
```

## Scope
A small community coordination API. It does not store sensitive beneficiary case notes, medical details, or identity documents. Add authentication, authorization, audit controls and a reviewed privacy policy before real deployment.

## Author
Elias Abdu — https://github.com/elias-lgtm
