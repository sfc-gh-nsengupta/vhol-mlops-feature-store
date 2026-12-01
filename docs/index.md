# Online Feature Store for Real-Time ML

Snowflake Dev Day APAC · Level 200 · Virtual hands-on lab

Build a fraud detection workflow on the Snowflake Online Feature Store with Postgres: key-based, low-latency feature retrieval for real-time inference.

**Live session:** 5:30 PM AEDT · 7:30 PM NZDT · 2:30 PM SGT · 12:00 PM IST

![Online Feature Store architecture](assets/feature-store-architecture.png)

## What you build

- A Feature Store with three online Feature Views: batch customer profile, time-windowed aggregation and stream velocity.
- A stream ingestion pipeline with 2 to 3 second end-to-end freshness.
- REST calls to query and ingest features.
- A fraud model served with automatic feature retrieval.

## Before you start

- A paid Snowflake account in an AWS or Azure commercial region.
- `ACCOUNTADMIN` access, for steps 1 and 3.
- A browser, with Snowsight open to your account.

!!! warning "This lab bills while it runs"

    The online service is a managed Postgres instance. Finish with [step 6](steps/06-clean-up.md) so it stops.

## How the steps fit together

Each step ends with a check. Do not start the next step until the check passes.

| Step | You do | Done when |
|---|---|---|
| [1](steps/01-repo-access.md) | Run one SQL statement as `ACCOUNTADMIN` | The result reads `Integration LAB_GIT_API successfully created` |
| [2](steps/02-workspace.md) | Create a Git workspace from the repo | The workspace shows `scripts/` and `notebooks/` |
| [3](steps/03-setup.md) | Run `setup.sql` | The last result reads `Setup complete` |
| [4](steps/04-notebook-service.md) | Create the notebook service | The notebook shows as connected |
| [5](steps/05-run-notebook.md) | Run the notebook top to bottom | Every cell finishes without an error |
| [6](steps/06-clean-up.md) | Delete the online service and run `teardown.sql` | The last result reads `Teardown complete` |

If a check fails, go to [Troubleshooting](troubleshooting.md) before you continue.
