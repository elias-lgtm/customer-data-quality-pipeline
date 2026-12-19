# IT Service Desk & Asset Lifecycle API

An ASP.NET Core 8 minimal API for tracking support tickets, SLA targets, comments, and company equipment.

## Features
- Create and filter IT support tickets
- Priority-based target response/resolution windows
- Ticket comments and controlled status transitions
- Track open, in-progress, resolved, closed, and cancelled states
- Register IT assets with unique asset tags
- Assign/unassign assets and track availability
- EF Core persistence with SQLite

## Stack
C# 12, .NET 8, ASP.NET Core Minimal APIs, EF Core, SQLite, Swagger.

## Run
Requires .NET 8 SDK.

```bash
dotnet restore
dotnet run
```
Open the URL printed by the app and add `/swagger`.

## Main endpoints
- POST/GET /tickets
- GET /tickets/{id}
- POST /tickets/{id}/comments
- PATCH /tickets/{id}/status
- POST/GET /assets
- PATCH /assets/{id}/assignment

## Scope
Educational service desk backend. It does not implement authentication/authorization, email delivery, a real SLA calendar, CMDB integrations, or background escalation jobs. Add identity, audit policy, and migrations before production use.

## Author
Elias Abdu — https://github.com/elias-lgtm
