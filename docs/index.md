# <h0black>Online Feature Store — </h0black><h0blue>Hands-On Lab</h0blue>

### <h1sub>Why Are We Here?</h1sub>

Batch feature views power training and offline analytics, but real-time ML applications need the latest feature values in milliseconds at inference time.

Online feature serving stores the latest feature values keyed by entity, so applications can fetch features in milliseconds without running warehouse queries. The Online Feature Store uses a managed Snowflake Postgres serving layer for low-latency reads, typically under 10 ms at P50. It stays integrated with your batch feature pipeline for training, and serves the same feature values at inference time.

The Online Feature Store receives feature data in two ways:

- **From the offline store.** Feature values computed in the offline pipeline are synchronized to the online store on a schedule you configure with `target_lag`.
- **From a stream or request source.** For features that must reflect the latest events or request context, features are computed as events arrive or at request time.

![The Online Feature Store architecture: source data feeds Feature Views, which synchronize to the offline and online stores for training and low-latency retrieval.](assets/feature-store-architecture.png)

![The offline store holds feature values over time for each entity key, for training and offline analysis. The online store holds the latest feature value for each entity key, for low-latency retrieval, and stays in sync with the offline pipeline automatically.](assets/offline-vs-online.svg)

### <h1sub>The Building Blocks</h1sub>

| Concept | Definition |
|---|---|
| **Feature store** | A schema. All feature store objects are stored in it. |
| **Entity** | A higher-level abstraction that represents the subject matter of a feature. Feature views are organized by entity, and online reads look features up by its join keys. This lab uses `CUSTOMER`, keyed by `CUSTOMER_ID`. |
| **Feature view** | A Python or SQL pipeline that transforms raw data into one or more related features. All features in a feature view are refreshed from the source data at the same time. |
| **Online service** | A managed serving layer for low-latency online reads. You create it once per feature store. It lets you ingest data into the online store and read features from it through a REST API. |
| **Stream source** | The schema for events that are ingested in real time. |

The Postgres online store supports these capabilities. This lab uses every one except real-time feature views and feature groups.

| Capability | Description |
|---|---|
| Batch online feature views | Serve the latest row per entity key from batch feature views. |
| Stream feature views | Ingest events in real time and serve updated features with end-to-end freshness typically under 200 ms at P50. Includes stream sources, transformations and backfill. |
| Real-time feature views | Compute features at query time from request inputs and upstream feature views. |
| REST ingest and query API | HTTP endpoints for streaming data ingestion and online feature retrieval. |
| Feature groups | Bundle multiple feature views into one versioned set for online reads and training. |
| Real-time model inference | Retrieve online features automatically when you call a model deployed for real-time inference. |

### <h1sub>What You Build</h1sub>

The lab uses synthetic customer and transaction data. On it you:

1. Create a feature store and its online service.
2. Register two batch feature views, one of them with time-windowed aggregations, and a stream feature view.
3. Read the latest feature values from the online store by entity key.
4. Ingest events and read the updated features.
5. Query and ingest features through the REST API.
6. Train a model on a training set from the feature store, and deploy it for real-time inference with online features.

### <h1sub>The Lab Environment</h1sub>

You run the whole lab in [Snowsight](https://docs.snowflake.com/en/user-guide/ui-snowsight), as a user with `ACCOUNTADMIN`. The setup script creates these objects.

!!! info "Your lab objects"

    - **Role**: `FS_DEMO_ROLE`
    - **Warehouse**: `FS_DEMO_WH`
    - **Database**: `FRAUD_OFS_DEMO_DB`
    - **Schemas**: `SOURCE_DATA`, `FEATURE_STORE`, `ML_PIPELINE`
    - **Compute pools**: `FS_DEMO_NOTEBOOK_POOL`, `FS_DEMO_INFERENCE_POOL`

### <h1sub>Lab Exercise</h1sub>

Run the steps in order. Each action ends with a **What to expect** check. When the check matches your screen, move on.

<div class="grid cards" markdown>

-   :material-source-branch: **[Step 1: Allow repository access](steps/01-repo-access.md)**

    ---

    Run one SQL statement so Snowflake can read the lab repository.

-   :material-folder-open: **[Step 2: Create the Git workspace](steps/02-workspace.md)**

    ---

    Copy the lab repository into a workspace in your account.

-   :material-database-cog: **[Step 3: Run the setup script](steps/03-setup.md)**

    ---

    Create the role, warehouse, database, compute pools and access integration.

-   :material-server: **[Step 4: Create the notebook service](steps/04-notebook-service.md)**

    ---

    Connect the notebook to Container Runtime.

-   :material-notebook: **[Step 5: Run the notebook](steps/05-run-notebook.md)**

    ---

    Build the feature store, serve features online and deploy a model with online features.

-   :material-broom: **[Step 6: Clean up](steps/06-clean-up.md)**

    ---

    Drop the services and remove every lab object.

</div>

If a check does not match your screen, see [Troubleshooting](troubleshooting.md).
