# VHOL: Online Feature Store for Real-Time ML

Snowflake Dev Day APAC, Level 200 virtual hands-on lab.

This repository contains the lab notebook and the participant instructions. The GitHub Pages site is the single participant entry point, covering account redemption, opening the notebook and the lab walkthrough.

## Contents

| Path | Purpose |
|---|---|
| `notebooks/online_feature_store_fraud_detection.ipynb` | The lab notebook that participants run in their provisioned workspace. |
| `notebooks/reset_lab.py` | Resets the lab to its provisioned state. The notebook calls it in 3.1, and it can also run on its own. |
| `docs/`, `mkdocs.yml` | The participant guide, published to GitHub Pages. |
| `scripts/extract_snippets.py` | Copies the notebook's code cells into the guide when the site builds. |

## Event delivery

The DataOps event configuration provisions each attendee account, creates the source tables and infrastructure, and copies the `notebooks/` folder into the participant workspace. GitHub Pages hosts the participant instructions.

## Attribution

Adapted from the [Introduction to Online Feature Store in Snowflake](https://www.snowflake.com/en/developers/guides/intro-to-online-feature-store-with-postgres-in-snowflake/) quickstart by Sho Tanaka and Doris Lee.
