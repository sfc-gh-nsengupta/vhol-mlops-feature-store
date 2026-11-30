# VHOL: Online Feature Store for Real-Time ML

Snowflake Dev Day APAC, Level 200 virtual hands-on lab.

You build a fraud detection workflow on the Snowflake Online Feature Store with Postgres: batch, time-windowed aggregation and stream Feature Views, low-latency online reads, stream ingestion, the REST API, and a model served with automatic feature retrieval.

**Lab instructions:** https://sfc-gh-nsengupta.github.io/vhol-online-feature-store/

## Repo contents

| Path | Purpose |
|---|---|
| `scripts/setup.sql` | Creates the role, warehouse, database, compute pool and external access integration. Run once as `ACCOUNTADMIN` before the notebook. |
| `notebooks/online_feature_store_fraud_detection.ipynb` | The lab notebook. Starts at synthetic data generation. |
| `scripts/teardown.sql` | Removes everything the lab created. Run as `ACCOUNTADMIN` at the end. |
| `docs/` | Source of the GitHub Pages instructions site. |

## Quick start

1. Run `scripts/setup.sql` in a Snowsight SQL worksheet as `ACCOUNTADMIN`.
2. Upload the notebook in Snowsight under Projects > Workspaces, set role `FS_DEMO_ROLE` and warehouse `FS_DEMO_WH`, and attach the `FRAUD_OFS_DEMO_ALLOW_ALL_INTEGRATION` external access integration.
3. Create a Programmatic Access Token and paste it into the first notebook cell.
4. Run the notebook top to bottom, then run `scripts/teardown.sql`.

Requires a non-trial Snowflake account in an AWS or Azure commercial region and `snowflake-ml-python` 1.41 or later.

The online service bills while it runs, so always finish with the clean up steps.

## Attribution

Adapted from the [Introduction to Online Feature Store in Snowflake](https://www.snowflake.com/en/developers/guides/intro-to-online-feature-store-with-postgres-in-snowflake/) quickstart by Sho Tanaka and Doris Lee, with setup split into a separate script.
