# Platform, compute, configuration, and runtimes

**Research baseline:** official live documentation retrieved 2026-12-13. Exact versions and limits below are snapshots, not permanent guarantees. Recheck linked pages before a production design or runtime upgrade.

## Execution model

Square Cloud runs applications in isolated containers. Bots, static sites, APIs, workers, scheduled-job processes, and long-running services use the same application resource. Static sites are website applications; they still use a website subdomain and the web edge. An application is not a VM: the public operations surface is app lifecycle, files, configuration, logs, status, and metrics. The dashboard console is output, not an interactive shell. Do not design around root access, SSH, arbitrary inbound ports, a user-managed OS, a Docker daemon, or sidecars unless current product documentation explicitly adds that capability.

A plan is one RAM pool shared by its applications and databases. Each application reserves its configured RAM even while stopped. Applications do not sleep when idle. There is no separate project-count cap documented; plan RAM, minimum allocations, CPU, and other limits determine capacity.

| Project type | Current documented minimum RAM |
| --- | ---: |
| Bot or non-website worker | 256 MB |
| Website or API | 512 MB |
| Redis cache database | 512 MB |
| PostgreSQL, MySQL, or MongoDB | 1 GB |

An application's RAM allocation also influences CPU and bandwidth. Adding RAM can provide more CPU under the published allocation rules, but the amount depends on plan size; verify the current allocation table before using RAM as a CPU scaling control. Short-term CPU elasticity is not guaranteed. Every application and database currently has a fixed 10 GB disk. Database minimums and storage limits are separate from app plan allocation.

The current platform reference describes per-app resource limits, disk-full behavior, LACK_OF_RAM, LACK_OF_CPU, CONTAINER_TEMPORARILY_SUSPENDED, and Square Shield actions. Thresholds conflict with the dated changelog; see [source conflicts](provider-changelog.md#known-conflicts-and-resolution-rules) and use current logs/status as incident evidence.

## Application types and inbound traffic

SUBDOMAIN makes an application a website. Set it at first upload; a non-website app cannot later be changed into a website, and a website cannot remove its website identity. A web app needs a server bound to 0.0.0.0:80. The runtime supplies PORT and HOST, currently corresponding to those values. Visitors use HTTPS at the Square Cloud edge; the origin app receives ordinary HTTP on port 80.

Without SUBDOMAIN, an application is not an internet-facing website. Use this mode for bots, workers, and outbound-only processes. A persistent worker stays running; the platform does not document a general-purpose scheduled-task resource. For scheduled database work, PostgreSQL includes pg_cron (schedules use UTC). For application jobs, use an always-on worker and an explicit scheduler, or use one chosen worker with a distributed lock if the job must run once.

## Lifecycle and persistence

- A first upload creates an app ID. A commit updates the existing app and preserves its identity, settings, environment variables, and domain.
- Restarts and stop/start cycles preserve application files. A commit overwrites paths that are sent and leaves other remote paths in place. A snapshot restore replaces app files.
- Files written on persistent app disk survive restarts. A deploy can replace a same-named file, and a snapshot restore can replace the entire saved file set. Keep authoritative state in a database or Blob when multiple apps must share it.
- Dependencies are installed inside the runtime container before each start as documented for that runtime. Node.js node_modules from an upload is discarded; Node dependency installation is skipped when there is already a runtime-created node_modules directory. Build artifacts needed at launch must be present in the upload.
- There is no separate generic build stage. START is executed on every start; it is not a one-time build hook. Build locally or perform a repeatable build in START only when its time, CPU, memory, and idempotency are acceptable.
- AUTORESTART defaults to false. Current config docs describe narrow restart conditions (for example a qualifying exit code, enough uptime, and cooldown) and exclude many startup/install errors. It is not a health supervisor or a fix for a broken release.

## Configuration

A file named squarecloud.app (or squarecloud.config) belongs at the project root and at the ZIP root. Syntax is one uppercase KEY=VALUE per line, no spaces around equals, and values are not shell-quoted. Unknown optional keys may be ignored.

| Field | Use and constraint |
| --- | --- |
| MAIN | Entry file; required unless RUNTIME identifies a runtime. Not editable after creation. |
| MEMORY | Reserved RAM in MB; editable later within account capacity and minimum. |
| VERSION | Required runtime channel: recommended or latest; exact version numbers are not accepted. |
| DISPLAY_NAME | Required dashboard name, up to 32 characters. |
| DESCRIPTION | Optional description, up to 280 characters. |
| AUTORESTART | Optional true or false; defaults to false. |
| SUBDOMAIN | Optional website hostname; choose on first upload. |
| RUNTIME | Optional runtime selector when MAIN extension is insufficient; not editable on an existing application. |
| START | Optional custom start command, up to 256 characters; runs on each start. |

Minimal Node website example:

~~~text
MAIN=server.js
MEMORY=512
VERSION=recommended
DISPLAY_NAME=Example API
SUBDOMAIN=example-api
AUTORESTART=true
~~~

No credentials belong in this file. Confirm the exact runtime value and field constraints in the current [configuration reference](https://docs.squarecloud.app/en/getting-started/config-file.md).

## Runtime and dependency behavior

The current docs list JavaScript/TypeScript (Node.js), Python, Java, Rust, Elixir, PHP, Go, .NET/C#, Ruby, and static HTML. Bun and Deno run through the Node runtime using documented launch patterns. Languages and versions are platform-managed. The runtime table retrieved on 2026-12-13 listed:

| Runtime | recommended and latest at retrieval |
| --- | --- |
| Node.js | 26.15.0 |
| Python | 3.14.11 |
| Java | JDK 25 |
| Rust | 1.100.1 |
| Elixir | 1.20.5 |
| PHP | 8.5.13 |
| Go | 1.27.5 |
| .NET | 10.0.16 |
| Ruby | 4.0.10 |

These replace earlier dated runtime snapshots such as the November 11 versions. Use recommended unless a documented feature requires the newest channel; exact runtime versions are not selectable via VERSION.

Dependency and build notes:

- Node.js/TypeScript: root package.json; server installs dependencies; build output such as dist/ must be included if START uses it.
- Python: requirements.txt or pyproject.toml at the upload root.
- Go: go.mod or go.work; Rust: Cargo.toml; Ruby: Gemfile; Elixir: mix.exs.
- Java: upload a built executable JAR; default command runs java -jar MAIN.
- Rust, Go, .NET, and Elixir may compile or fetch packages at runtime as their runtime docs specify. Budget startup time and resources accordingly.
- CLI/VS Code deploy tooling excludes node_modules, .git, .github, .vscode, and common Node package lockfiles by default. Add a negation such as !package-lock.json when a lockfile must be included. .gitignore is not a substitute for squarecloud.ignore.

## Limits that shape operations

- App disk writes and files compete for 10 GB. Cap logs and caches; do not use app disk as a durable shared file store.
- Square Shield can stop or suspend an app for resource or abuse conditions. A memory stop is documented differently from a CPU/abuse suspension; a start may be possible in one case and rejected in another. Inspect actual status and log markers.
- A site requires the SUBDOMAIN architecture at creation and port 80; direct-origin or alternate-port assumptions are unsafe.
- Provider-managed runtime images receive updates. Announcements describe short restarts with app files and environment variables preserved, but app dependencies still need their own updates.
- There is no documented autoscaling resource or scheduler. Use separate applications and the native load balancer for a website when appropriate, then implement shared state and leader/scheduler behavior at the application layer.

## Sources

- [How Square Cloud works](https://docs.squarecloud.app/en/platform/how-it-works.md)
- [Configuration file](https://docs.squarecloud.app/en/getting-started/config-file.md)
- [Resource limits](https://docs.squarecloud.app/en/platform/limitations-and-restrictions.md)
- [Runtimes](https://docs.squarecloud.app/en/runtimes/introduction.md)
- [Environment variables](https://docs.squarecloud.app/en/platform/environment-variables.md)
- [Square Cloud ignore rules](https://docs.squarecloud.app/en/getting-started/squarecloud-ignore.md)

