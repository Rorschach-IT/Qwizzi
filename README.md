# Qwizzi

Qwizzi is a web application designed for creating and participating in universe full of quizzes. Quizzes with different topics, with education or adventure purposes.

# Technology stack

Qwizzi runs on ASP.NET REST API Backend with database Postgresql server. All of it is setup on React frontend.

```mermaid
erDiagram
    Clients }o--o{ UIComponents : access
    UIComponents }o--o{ APIControllers : connection
    DataServers }o--o{ APIControllers : connection
```

**The production infrastructure** contains working application on multiple same nodes on kubernetez. The database server is split into multiple ubuntu server virtual machines. Example with 3 nodes and 3 vms per one layer:

```mermaid
erDiagram
    Clients }o--|| AppNode1 : connects_to
    Clients }o--|| AppNode2 : connects_to
    Clients }o--|| AppNode3 : connects_to
    Clients }o--|| PostgresCluster1 : persists_to
    Clients }o--|| PostgresCluster2 : persists_to
    Clients }o--|| PostgresCluster3 : persists_to
```

# Main system requirements

- Unix or Windows operating system.
- System with docker containers and kubernetez support.
- Node.JS minimum 14.0.0 ver.
- .NET 10+.

You can download required runtime environments here:

- Node.JS: https://nodejs.org/en/download/current.
- .NET SDK: https://dotnet.microsoft.com/en-us/download.

# Developer and testing environment

This section describes how to setup developer or testing environment. Here you need to manually add credentians, update database, install dependencies and run two apps: one on backend and one on frontend.

## Requirements

Server side requires configuration data:

> 1.  Go to `app/api/Qwizzi/src/Qwizzi.Api`.
> 2.  Copy developer or tester connection string from `(developer/testing).env.example` or create your own config.
> 3.  `dotnet user-secrets set "ConnectionStrings" "(string)"`.
> 4.  If you want to import mocks to database, go to `app/api/Qwizzi/tools/Qwizzi.Seeder` and repeat the same command, add same postgresql secret.
> 5.  `dotnet user-secrets set "DOTNET_TURNSTILE_SECRET_KEY" "(key)"`.
> 6.  `dotnet user-secrets set "SecurityAlerts:Email:Username" "(usermane)"`.
> 7.  `dotnet user-secrets set "SecurityAlerts:Email:Password" "(password)"`.
> 8.  `dotnet user-secrets set "SecurityAlerts:Email:From" "(from)"`.
> 9.  Go to `app/client/Qwizzi`.

Client side also needs personal data:

> 9. Set `"VITE_TURNSTILE_SITE_KEY=(key)"` in `.env.local`.
> 10. Set `"BASE_URL=(url)"` in `.env`.

## How to run?

> 1. Navigate either to `start/development` or `start/testing`.
> 2. In the repo root run `docker compose -f docker-compose.(developer/testing).yml --env-file .env.(developer/testing) up -d --build`.
> 3. Go to `app/api/Qwizzi/src/Qwizzi.Api`.
> 4. Update existing migrations to database, run: `dotnet ef database update`.
> 5. Run dotnet application: `dotnet run` or for hot-reload: `dotnet watch run`.
> 6. Navigate now to `app/client/Qwizzi`.
> 7. Install dependencies: `npm ci`.
> 8. Run React app: `npm run dev`.
