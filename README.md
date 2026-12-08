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
> 3.  `dotnet user-secrets set "ConnectionStrings:Database" "(string)"`.
> 4.  If you want to import mocks to database, go to `app/api/Qwizzi/tools/Qwizzi.Seeder` and repeat the same command, add same postgresql secret. For automated script: user secret needs to be in API layer and in Seed project for dev/test environment in order to upload mock data in database.
> 5.  `dotnet user-secrets set "DOTNET_TURNSTILE_SECRET_KEY" "(key)"`.
> 6.  `dotnet user-secrets set "SecurityAlerts:Email:Username" "(usermane)"`.
> 7.  `dotnet user-secrets set "SecurityAlerts:Email:Password" "(password)"`.
> 8.  `dotnet user-secrets set "SecurityAlerts:Email:From" "(from)"`.
> 9.  Go to `app/client/Qwizzi`.

Client side also needs personal data:

> 9. Set `"VITE_TURNSTILE_SITE_KEY=(key)"` in `.env.local`.
> 10. Set `"BASE_URL=(url)"` in `.env`.

## Additional information

__Development seed data is different than testing data.__ 

If you want to change seed mocks environment, you need to go into `app/api/Qwizzi/tools/Qwizzi.Seeder/EnvironmentPicker.cs` and change field to "testing" or "development". Main/Dev branch has "testing" string value as default.

```C#
namespace Qwizzi.Seeder;

public static class EnvironmentPicker
{
    // Edit this value, if you want, to change the environment imgs dataset (ex. from development to testing)
    public const string EnvironmentSelection = "testing/development";
}
```

## How to run?

### Automated usage
> 1. Scripts are implemented both for Unix and Windows environments and both for development and testing environments.
> 2. Execute `scripts/(tester/developer)/(unix/windows)/run.(ps1/sh)`. 

### Manual usage

> 1. Navigate either to `start/development` or `start/testing`.
> 2. In the repo root run `docker compose -f docker-compose.(developer/testing).yml --env-file .env.(developer/testing) up -d --build`.
> 3. Go to `app/api/Qwizzi/src/Qwizzi.Api`.
> 4. Update existing migrations to database, run: `dotnet ef database update`.
> 5. If you want to import mocks to database, go to `app/api/Qwizzi/tools/Qwizzi.Seed` and run seeder: `dotnet run`.
> 5. Run dotnet application: `dotnet run` or for hot-reload: `dotnet watch run`.
> 6. Navigate now to `app/client/Qwizzi`.
> 7. Install dependencies: `npm ci`.
> 8. Run React app: `npm run dev`.

## Potential issues

The following problems were observed during local development
(items 1, 3 and 4 on a fresh Linux / Fedora installation).

### 1. `dotnet ef` is not available

**Symptom**

Running any EF Core command prints:

    Run "dotnet tool restore" to make the "dotnet-ef" command available.

**Cause**

The .NET SDK does not include `dotnet ef`. It is a separate .NET tool that
must be installed either globally or locally in the repository. No additional
system packages are required on Linux; the SDK is sufficient.

**Fix A: the repository declares the tool (preferred)**

If the repository contains a tool manifest (`.config/dotnet-tools.json`),
restore it from the repository root:

```bash
dotnet tool restore
```

Verify:

```bash
dotnet ef --version
```

If the command reports that no manifest file was found, the repository does
not declare the tool; use Fix B or create a manifest (see below).

**Fix B: install the tool globally**

```bash
dotnet tool install --global dotnet-ef --version 10.0.14
export PATH="$PATH:$HOME/.dotnet/tools"
```

Use a tool version that matches the EF Core packages referenced by the
project (check `Qwizzi.Infrastructure.csproj`). Installing the newest
available tool while running an older SDK can fail with a version mismatch
error, and the same can happen if a `global.json` in the repository pins an
older SDK. To keep the setting permanent, add the `PATH` line to `~/.bashrc`.

**Optional: pin the tool in the repository**

So every developer and CI job uses the same version:

```bash
dotnet new tool-manifest
dotnet tool install dotnet-ef --version 10.0.14
```

Commit `.config/dotnet-tools.json`. New clones then only need
`dotnet tool restore`.

### 2. `dotnet ef` fails: startup project does not reference `Microsoft.EntityFrameworkCore.Design`

**Symptom**

Running the migration command with only `--project` pointing at the Domain
project:

```bash
dotnet ef database update --project ./src/Qwizzi.Domain/
```

fails with:

    Your startup project 'Qwizzi.Domain' doesn't reference
    Microsoft.EntityFrameworkCore.Design. This package is required for the
    Entity Framework Core Tools to work.

**Cause**

When `--startup-project` is omitted, EF Core tools use the project passed in
`--project` as the startup project. The tools build and run the startup
project to read its configuration (including the connection string), so it
must reference `Microsoft.EntityFrameworkCore.Design`. The Domain project
should not depend on EF Core, so the package must not be added there.

**Fix**

Always pass both projects explicitly. Run the command from the backend root
(the directory containing `Qwizzi.slnx`):

```bash
dotnet ef database update \
  --project src/Qwizzi.Infrastructure \
  --startup-project src/Qwizzi.Api \
  --context AppDbContext
```

- `--project`: the project containing `AppDbContext` and the migrations
  (`Qwizzi.Infrastructure`).
- `--startup-project`: the project that provides configuration
  (`Qwizzi.Api`).

If the error names `Qwizzi.Api` instead, add the package to the API project:

```bash
dotnet add src/Qwizzi.Api package Microsoft.EntityFrameworkCore.Design
```

The same two parameters apply to every other `dotnet ef` command, for example
`migrations add`.

### 3. `dotnet watch` fails with "inotify instances" limit

**Symptom**

`dotnet watch run` stops with an error similar to:

    System.IO.IOException: The configured user limit (128) on the number of
    inotify instances has been reached, or the per-process limit on the number
    of open file descriptors has been reached.

After the API process exits, the Vite dev server reports `ECONNREFUSED` for
requests such as `/api/auth/me`. This is a side effect of the API not running.

**Cause**

`dotnet watch` monitors a large number of files. Other tools running at the
same time (IDE, Vite, a second `dotnet watch`) also consume inotify instances,
so the default user limit is exhausted.

**Fix (recommended): raise the limit permanently**

```bash
echo fs.inotify.max_user_instances=1024 | sudo tee -a /etc/sysctl.conf
sudo sysctl -p
```

Verify the new value:

```bash
cat /proc/sys/fs/inotify/max_user_instances
```

**Alternative: use polling (slower, no root required)**

```bash
export DOTNET_USE_POLLING_FILE_WATCHER=1
dotnet watch run
```

### 4. ASP.NET Core developer certificate is not trusted

**Symptom**

Kestrel logs the warning:

    The ASP.NET Core developer certificate is not trusted.

The browser may show a certificate warning for `https://localhost:7275`.
This matters for Qwizzi because the authentication and CSRF cookies use the
`Secure` flag and the `__Host-` prefix, which require HTTPS.

**Cause**

On Linux, `dotnet dev-certs https --trust` does not automatically trust the
certificate on every distribution, because there is no single system-wide
certificate store.

**Fix**

Install and run the `linux-dev-certs` tool:

```bash
dotnet tool install -g linux-dev-certs
export PATH="$PATH:$HOME/.dotnet/tools"
dotnet-linux-dev-certs install
```

Then verify and restart the browser (Firefox and Chrome use their own
certificate stores):

```bash
dotnet dev-certs https --check --trust
```

**Troubleshooting**

- **`You must install .NET to run this application`**: .NET was probably
  installed with `dotnet-install.sh` into `~/.dotnet`, and the tool cannot
  locate it. Set `DOTNET_ROOT` (add it to `~/.bashrc` to make it permanent):

  ```bash
  export DOTNET_ROOT="$HOME/.dotnet"
  ```

  If .NET was installed with `dnf`, use `/usr/lib64/dotnet` instead.

- **Missing .NET 9 framework**: the tool targets .NET 9. If only .NET 10 is
  installed, allow roll-forward:

  ```bash
  DOTNET_ROLL_FORWARD=Major dotnet-linux-dev-certs install
  ```

  or reinstall the tool with `--allow-roll-forward`.

> Note: the Data Protection warning (`No XML encryptor configured`) is
> acceptable in Development. In Staging, keys must be persisted and protected.

# Staging environment

## Requirements

## How to run?

### Automated usage

### Manual usage

# Production environment

## Requirements

## How to run?

### Automated usage

### Manual usage