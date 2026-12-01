# VHOL: Online Feature Store for Real-Time ML

Snowflake Dev Day APAC, Level 200 virtual hands-on lab.

You build a fraud detection workflow on the Snowflake Online Feature Store with Postgres: batch, time-windowed aggregation and stream Feature Views, low-latency online reads, stream ingestion, the REST API, and a model served with automatic feature retrieval.

**Lab instructions:** https://sfc-gh-nsengupta.github.io/vhol-online-feature-store/

## Repo contents

| Path | Purpose |
|---|---|
| `scripts/git_integration.sql` | Step 1. Creates the Git API integration. Run as `ACCOUNTADMIN` in Snowsight. |
| `scripts/setup.sql` | Step 3. Creates the role, warehouse, database, compute pools, network rule and access integration. Run as `ACCOUNTADMIN` from the Git workspace. |
| `notebooks/online_feature_store_fraud_detection.ipynb` | The lab notebook. Starts with a package install, then creates its own token for the REST calls. |
| `scripts/teardown.sql` | Removes everything the lab created. Run as `ACCOUNTADMIN` at the end. |
| `docs/` | Source of the instructions. Code blocks are copied from the notebook and scripts at build time. |
| `scripts/extract_snippets.py` | Copies the notebook cells and scripts into `snippets/` for the site build. |
| `.github/workflows/pages.yml` | Builds the site with MkDocs Material and deploys it to GitHub Pages. |

## Build the site locally

```bash
pip install mkdocs-material
python scripts/extract_snippets.py
mkdocs serve
```

## Requirements

- A paid Snowflake account in an AWS or Azure commercial region.
- `ACCOUNTADMIN` access for steps 1 and 3.
- Container Runtime 3 (`snowflake-ml-python` 2.5.0 or later) for the notebook.

The online service bills while it runs, so finish with step 6.

## Attribution

Adapted from the [Introduction to Online Feature Store in Snowflake](https://www.snowflake.com/en/developers/guides/intro-to-online-feature-store-with-postgres-in-snowflake/) quickstart by Sho Tanaka and Doris Lee, with setup split into a separate script.
