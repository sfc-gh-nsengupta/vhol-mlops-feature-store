# <h0black>Online Feature Store — </h0black><h0blue>Hands-On Lab</h0blue>

### <h1sub>Why Are We Here?</h1sub>

When you build a machine learning model, it can only make useful predictions from the input data it receives. In machine learning, these inputs are called features. For example, a model could use a customer's account age, transaction count or credit score. Some features come directly from source data. Others are created by transforming, aggregating or time-shifting that data.

A useful feature is only useful if the model sees it the same way every time. The calculation used to create the feature during training must also be available when the model makes a prediction in production. Otherwise, the model can receive different inputs from the ones it learned from.

This is where a feature store helps. It gives data scientists and ML engineers one place to define, maintain and reuse features. Snowflake-managed feature views refresh those definitions from source data. The resulting features can generate training datasets, enrich inference inputs and support online serving.

The feature store sits between your data and your model. Raw data arrives from tables, views or streaming sources. Feature definitions turn that data into values for an entity, such as a customer. Historical values can support training. Current values can support inference. The feature store keeps those values tied to the definitions that produced them.

That connection continues through the rest of the ML workflow. You can trace the path from source data, through features and a training dataset, to the model that uses them. Snowflake's Feature Store integrates with the Model Registry and ML Lineage, so the features used by a model remain connected to the model after training.

### <h1sub>Why Online Serving?</h1sub>

Training can use feature history. A live prediction has a different requirement. While the application is waiting for a response, it needs the latest feature values for the entity in that request. A warehouse query is not designed for that serving path.

The **Online Feature Store** provides that path. It keeps the latest value of each feature in a managed Snowflake Postgres serving layer. Applications can retrieve those values with low latency, typically under 10 ms at P50.

The offline and online stores work together. The offline store keeps the history used for training and analysis. The online store keeps the latest values used for serving. Both stores use the same feature definitions.

The online store receives values from the two paths you will try in this lab.

**From the offline pipeline.** A batch feature view refreshes from its source table. Its values then sync to the online store on the `target_lag` you set.

**From a stream.** A stream feature view ingests events as they arrive. Its values reach the online store with end-to-end freshness typically under 200 ms at P50. Each event is also written to the offline store.

![The Online Feature Store architecture: source data feeds Feature Views, which synchronize to the offline and online stores for training and low-latency retrieval.](assets/feature-store-architecture.png)

![The offline store holds feature values over time for each entity key, for training and offline analysis. The online store holds the latest feature value for each entity key, for low-latency retrieval, and stays in sync with the offline pipeline automatically.](assets/offline-vs-online.svg)

### <h1sub>The Building Blocks</h1sub>

You will use five ideas throughout the lab.

**Feature store.** In Snowflake, a feature store is a schema. It is where the feature store objects live.

**Entity.** An entity is the subject a feature describes, such as a customer. Feature views are organized by entity, and online reads use the entity's join keys. In this lab, the entity is `CUSTOMER`, keyed by `CUSTOMER_ID`.

**Feature view.** A feature view contains the Python or SQL pipeline that turns raw data into related features. The features in one view refresh together.

**Online service.** The online service is the managed serving layer for low-latency reads. You create one service for the feature store, then use it to ingest and retrieve feature values through the REST API.

**Stream source.** A stream source defines the schema of the events you ingest in real time.

The Postgres online store supports several ways to build and use features. This lab uses batch online feature views, stream feature views, the REST ingest and query APIs, and real-time model inference. Real-time feature views and feature groups are outside this lab.

| Capability | Description |
|---|---|
| Batch online feature views | Serve the latest row per entity key from batch feature views. |
| Stream feature views | Ingest events in real time and serve updated features, with end-to-end freshness typically under 200 ms at P50. Includes stream sources, transformations and backfill. |
| Real-time feature views | Compute features at query time from request inputs and upstream feature views. |
| REST ingest and query API | HTTP endpoints for streaming data ingestion and online feature retrieval. |
| Feature groups | Bundle multiple feature views into one versioned set for online reads and training. |
| Real-time model inference | Retrieve online features automatically when you call a model deployed for real-time inference. |

### <h1sub>What You Build</h1sub>

The lab uses synthetic customer and transaction data. You will start by creating the feature store and its online service. Then you will register feature views, read the values they produce, and send a new event through the stream path.

Once you have seen the feature store working, you will use the REST API to query and ingest features. At the end, you will generate a training set, log a model to the Model Registry and deploy it with automatic feature retrieval. The final request sends a customer ID without feature values. The model service retrieves the missing features from the online store before it makes the prediction.

Each step builds on the previous one, so run them in order.

### <h1sub>The Lab Environment</h1sub>

You run the whole lab in [Snowsight](https://docs.snowflake.com/en/user-guide/ui-snowsight), as a user with `ACCOUNTADMIN`. The setup script creates these objects.

!!! info "Your lab objects"

    - **Role**: `FS_DEMO_ROLE`
    - **Warehouse**: `FS_DEMO_WH`
    - **Database**: `FRAUD_OFS_DEMO_DB`
    - **Schemas**: `SOURCE_DATA`, `FEATURE_STORE`, `ML_PIPELINE`
    - **Compute pools**: `FS_DEMO_NOTEBOOK_POOL`, `FS_DEMO_INFERENCE_POOL`

### <h1sub>Lab Exercise</h1sub>

Run the steps in order, because each one builds on the last. Each action ends with a **What to expect** check. When the check matches your screen, move on.

<div class="grid cards" markdown>

-   :material-account-plus: **[Step 1: Create and activate your account](steps/01-repo-access.md)**

    ---

    Create the Snowflake trial account and allow Snowflake to read the lab repository.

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
