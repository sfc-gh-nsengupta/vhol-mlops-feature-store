# <h1black>Lab — </h1black><h1blue>Build and Serve Online Features</h1blue>

The notebook follows the [Online Feature Store](https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/online-feature-store) workflow. It creates the **feature store** and its **online service**, registers **feature views** with online serving enabled, reads and ingests features, and deploys a model for **real-time inference** with online features.

Each step below matches the heading with the same number in the notebook. Run the cells in order, one at a time. Each action shows the code you run and what to expect.

### <h1sub>Step 2.1: Open the Notebook</h1sub>

The lab files sit in a [workspace](https://docs.snowflake.com/en/user-guide/ui-snowsight/workspaces) named `vhol-online-feature-store`.

!!! action "Open the notebook from your workspace"

    1. In Snowsight, go to **Projects > Workspaces**.
    2. Open the workspace menu and select `vhol-online-feature-store`.
    3. Open `notebooks/online_feature_store_fraud_detection.ipynb`.

**What to expect.** The notebook opens, but it isn't connected yet. Don't run any cells until you finish Step 2.2.1.

!!! tip "If the workspace isn't listed"

    Check that your role is `ACCOUNTADMIN` in the account menu, then open **Projects > Workspaces** again.

### <h1sub>Step 2.2: Prepare the Notebook</h1sub>

Before the notebook can run any code, it needs somewhere to run. You connect it to **Container Runtime**, install the feature store packages into that runtime, then start a Snowflake session from it.

#### 2.2.1 Connect the notebook to Container Runtime

The notebook runs as a [**notebook service**](https://docs.snowflake.com/en/user-guide/ui-snowsight/notebooks-in-workspaces/notebooks-in-workspaces-compute-setup) on [**Container Runtime**](https://docs.snowflake.com/en/developer-guide/snowflake-ml/container-runtime-ml). Snowflake runs the Python code on a [compute pool](https://docs.snowflake.com/en/developer-guide/snowpark-container-services/working-with-compute-pool), and each notebook service takes **one whole node** on that pool. The [**external access integration**](https://docs.snowflake.com/en/developer-guide/external-network-access/creating-using-external-network-access) lets the notebook install packages with pip.

!!! action "Create the notebook service"

    Select **Connect**. In the **Connect your notebook** dialog, set each field as below, then select **Create and connect**.

    | Field | Set it to |
    |---|---|
    | Service name | The default |
    | Artifact repositories | `SNOWFLAKE.SNOWPARK.PYPI_SHARED_REPOSITORY` |
    | Enable distributed compute | Off |
    | Runtime | **v3.0 · Python 3.12** |
    | Compute pool | `FS_DEMO_NOTEBOOK_POOL` |
    | External access | `FRAUD_OFS_DEMO_ALLOW_ALL_INTEGRATION` |

    ![The Connect your notebook dialog, showing the runtime list](assets/notebook-service-dialog.png){ width="560" }

**What to expect.** The notebook shows as connected to `FS_DEMO_NOTEBOOK_POOL`. The first connection takes a few minutes while the compute pool starts.

The runtime matters for the lab. The Online Feature Store needs **`snowflake-ml-python` 2.5 or later**, and runtime v3.0 ships version 2.5.0.

#### 2.2.2 Install the feature store packages

The runtime already has `snowflake-ml-python`. This cell adds the `feature-store` extra, which the online reads need.

!!! action "Run the cell under 2.2.2"

    ???+ abstract "The code"

        --8<-- "snippets/nb_01.md"

**What to expect.** pip installs `snowflake-ml-python` with the `feature-store` extra and ends without an error. Packages last until the notebook service restarts. After a restart, run this cell again.

!!! tip "If the install cell fails"

    The notebook service has no artifact repository. Set **Artifact repositories** to `SNOWFLAKE.SNOWPARK.PYPI_SHARED_REPOSITORY` in the notebook service, then run the cell again.

#### 2.2.3 Start the Snowflake session and create a token

!!! action "Run the cell under 2.2.3"

    ???+ abstract "The code"

        --8<-- "snippets/nb_03.md"

**What to expect.** The cell prints `Session ready: ACCOUNTADMIN / FRAUD_OFS_DEMO_DB`. It also creates a [**programmatic access token**](https://docs.snowflake.com/en/user-guide/programmatic-access-tokens) (PAT) and sets it as the `SNOWFLAKE_PAT` environment variable. The REST calls in Steps 2.8 and 2.9 authenticate with it. The token stays in memory.

**Why the cell sets the timezone to UTC.** The Feature Store cuts its pre-aggregated **time tiles at UTC boundaries**, but it resolves a window such as "the last 24 hours" in **your session timezone**. When the two differ, the window edges and the tile edges don't line up, and a rolling feature can be wrong. Without this line the Feature Store prints a warning that your session isn't in UTC.

!!! tip "If a cell fails after the notebook service restarted"

    Installed packages and the token are gone after a restart. Run 2.2.2 and 2.2.3 again, then the cell that failed.

### <h1sub>Step 2.3: Explore the Source Data</h1sub>

The feature views in this lab read from two source tables: `CUSTOMER_PROFILES` and `TRANSACTIONS`. Both are already loaded in `FRAUD_OFS_DEMO_DB.SOURCE_DATA`, so you start by looking at what is in them.

#### 2.3.1 Look at the customer profiles

!!! action "Run the cell under 2.3.1"

    ???+ abstract "The code"

        --8<-- "snippets/nb_05.md"

**What to expect.** The cell prints `Profiles: 2000 rows`, then the first five profiles.

#### 2.3.2 Look at the transactions

!!! action "Run the cell under 2.3.2"

    ???+ abstract "The code"

        --8<-- "snippets/nb_07.md"

**What to expect.** The cell prints 100,000 transactions with a fraud rate of about 2%, then the first five transactions. Step 2.9 trains a model on the `IS_FRAUD` label.

### <h1sub>Step 2.4: Create the Feature Store and Online Service</h1sub>

A feature store in Snowflake is a **schema**, here `FRAUD_OFS_DEMO_DB.FEATURE_STORE`. You create it the same way as an offline [Feature Store](https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/overview). **Online serving needs no feature-store-level setting.**

The **online service** is a managed serving layer for low-latency online reads, backed by [Snowflake Postgres](https://docs.snowflake.com/en/user-guide/snowflake-postgres/about). You create it **once per feature store**, before you register feature views with online serving enabled. `create_online_service` takes the **producer role**, which creates and operates on feature views, and the **consumer role**, which reads feature views and entities. This lab uses `ACCOUNTADMIN` for both. The service exposes an **ingest endpoint** and a **query endpoint**. The [access control guide](https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/rbac) explains the two roles in full.

![The online service is a managed serving layer around the online store, which runs on Snowflake Postgres. Batch features reach the online store from the offline pipeline, synchronized on target_lag. Streamed events are ingested through the ingest endpoint and are also written to the offline store. Applications read features through the query endpoint using the Python SDK, the REST API or real-time model inference.](assets/online-service.svg)

An **entity** represents the subject matter of a feature. Feature views are organized by entity, and its **join keys** are the keys for online reads.

#### 2.4.1 Create the feature store and the online service

!!! action "Run the cell under 2.4.1"

    ???+ abstract "The code"

        --8<-- "snippets/nb_09.md"

**What to expect.** The cell checks the status every 30 seconds until it prints `Online service is RUNNING!`, then the query and ingest URLs. The online service can take several minutes to provision on first creation. It serves requests only when its status is `RUNNING`.

!!! tip "If the cell fails with `Object 'FS_RUNTIME_PG_NR_<id>' already exists`"

    A previous online service creation was interrupted and left in a partial state. Run `fs.drop_online_service()`, then run the cell again.

#### 2.4.2 Register the customer entity

!!! action "Run the cell under 2.4.2"

    ???+ abstract "The code"

        --8<-- "snippets/nb_11.md"

**What to expect.** The entity list shows `CUSTOMER`, with the join key `CUSTOMER_ID`.

### <h1sub>Step 2.5: Register Feature Views</h1sub>

A **feature view** encapsulates a Python or SQL pipeline for transforming raw data into one or more related features. To serve a feature view online, pass an `OnlineConfig` with `enable=True` and `store_type=OnlineStoreType.POSTGRES` when you define it.

The **same feature view definition** supports the offline pipeline and online serving. The offline pipeline keeps **historical values** for training. Online serving keeps the **latest value** for each entity key.

For a batch feature view, two settings act independently:

- `refresh_freq` controls how often the offline [dynamic table](https://docs.snowflake.com/en/user-guide/dynamic-tables/overview) refreshes when source data changes.
- `OnlineConfig.target_lag` controls how often those offline values sync to the online store. The default is 1 minute. It is a staleness target, like the [target lag of a dynamic table](https://docs.snowflake.com/en/user-guide/dynamic-tables/target-lag).

The effective lag from source data to the online store is approximately **`refresh_freq + target_lag`**.

#### 2.5.1 Register the customer profile feature view

!!! action "Run the cell under 2.5.1"

    ???+ abstract "The code"

        --8<-- "snippets/nb_13.md"

**What to expect.** The cell prints `Registered: CUSTOMER_PROFILE_FEATURES/V1`. This batch online feature view serves the latest row per entity key from `CUSTOMER_PROFILES`, with `refresh_freq="1m"` and `target_lag="10s"`.

#### 2.5.2 Register the time-windowed aggregation feature view

!!! action "Run the cell under 2.5.2"

    ???+ abstract "The code"

        --8<-- "snippets/nb_15.md"

**What to expect.** The cell prints `Registered: CUSTOMER_TXN_AGG/V1`. [**Time-windowed aggregation**](https://docs.snowflake.com/developer-guide/snowflake-ml/feature-store/advanced-feature-engineering) computes rolling metrics over recent history. This view defines sums, a count and an average over 1-hour, 24-hour and 7-day windows, with `feature_granularity="1 minute"` as the tile size.

#### 2.5.3 Register the stream source and the stream feature view

!!! action "Run the two cells under 2.5.3"

    ???+ abstract "The code: stream source"

        --8<-- "snippets/nb_17.md"

    ???+ abstract "The code: stream feature view"

        --8<-- "snippets/nb_18.md"

**What to expect.** The first cell prints `Stream source registered: TXN_EVENTS`. A `StreamSource` defines the **schema for events** ingested in real time. The column names and types must **exactly match** what is sent through the REST API.

The second cell prints `Registered: TXN_STREAM_VELOCITY/V1`. A stream feature view uses a `StreamConfig` to link a **stream source**, a **transformation function** and a **backfill DataFrame**. Snowflake applies the transformation to incoming events at ingest time and to the backfill data at registration time. This one sets `IS_HIGH_AMOUNT` for any transaction over 500, and backfills from `TRANSACTIONS`.

### <h1sub>Step 2.6: Online Feature Retrieval</h1sub>

The read uses the entity key to retrieve the latest value from the online store. The notebook reads a registered Feature View through the Python API.

!!! action "Run the cell under 2.6"

    ???+ abstract "The code"

        --8<-- "snippets/nb_20.md"

**What to expect.** The profile view returns values. The aggregation and stream views can show `NaN` or `None` until Step 2.7.

!!! tip "If a read prints `SKIPPED` with a 500 error"

    A `RUNNING` online service doesn't mean every feature view is ready to serve. Each one needs its online feature table to finish setup. Wait 30 to 60 seconds and run the cell again. To check, run `SHOW ONLINE FEATURE TABLES LIKE '<feature_view_name>%';` and look for `SETUP_READY`. The [troubleshooting guide](https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/online-feature-store#label-online-fs-troubleshooting-runtime-status) lists the other runtime statuses.

### <h1sub>Step 2.7: Stream Ingestion</h1sub>

Stream feature views ingest events in real time and serve updated features, with end-to-end freshness typically **under 200 ms at P50**. Data ingested through the streaming API is also written into the offline store in Snowflake, through a **dual-write** path.

The stream path updates the online value **as events arrive**. It does not wait for the batch refresh cycle.

`CUSTOMER_TXN_AGG` is a **batch** feature view. It recomputes its rolling aggregates from `TRANSACTIONS` on `refresh_freq`, then syncs them to the online store on `target_lag`. A new row therefore takes about **`refresh_freq + target_lag`** to appear online, which is roughly two minutes here. Compare that with the seconds the stream path needs. The two paths trade freshness for different things: the stream path updates a feature as each event arrives, while the batch path recomputes from the full table.

#### 2.7.1 Ingest a transaction event and read it back

!!! action "Run the cell under 2.7.1"

    ???+ abstract "The code"

        --8<-- "snippets/nb_22.md"

**What to expect.** The cell ingests a 5,000 crypto transaction for `CUST_000042`, waits 5 seconds, and reads the stream feature view again. The `AFTER` read shows the new amount and `IS_HIGH_AMOUNT` set to `1`.

#### 2.7.2 Watch the time-windowed aggregations update

!!! action "Run the cell under 2.7.2"

    ???+ abstract "The code"

        --8<-- "snippets/nb_24.md"

**What to expect.** The cell inserts the $5,000 transaction into `TRANSACTIONS`, reads the offline store, then polls the online store for up to 3 minutes until it prints `Online store updated` with the windowed values for `CUST_000042`. The stream event from the previous cell never reaches this table, which is why the cell inserts the row itself. The view uses `refresh_freq="1m"` and the default `target_lag` of 1 minute, so the online values trail the source by about two minutes. If the cell times out, run it again.

### <h1sub>Step 2.8: REST API: Query and Ingest</h1sub>

The REST API exposes the same online serving layer to applications outside the Python SDK. The [**query API**](https://docs.snowflake.com/developer-guide/snowflake-ml/feature-store/online-feature-store-query-api-reference) retrieves online features, and the [**ingest API**](https://docs.snowflake.com/developer-guide/snowflake-ml/feature-store/online-feature-store-ingest-api-reference) sends stream events. Both authenticate with the PAT you created in Step 2.2.3.

#### 2.8.1 Print the REST endpoints

!!! action "Run the cell under 2.8.1"

    ???+ abstract "The code"

        --8<-- "snippets/nb_26.md"

**What to expect.** The cell prints the query endpoint and the ingest endpoint.

#### 2.8.2 Query features through the REST query API

!!! action "Run the cell under 2.8.2"

    ???+ abstract "The code"

        --8<-- "snippets/nb_28.md"

**What to expect.** The cell prints `Status: 200` and the features as JSON.

!!! tip "If the cell returns HTTP 401"

    The online service endpoint enforces the network policy that applies to your user, and a PAT needs the user to be subject to one. Run 2.2.3 again, then this cell. If it still fails, ask your account admin to apply a network policy that allows your client IP.

#### 2.8.3 Ingest an event through the REST ingest API

!!! action "Run the cell under 2.8.3"

    ???+ abstract "The code"

        --8<-- "snippets/nb_30.md"

**What to expect.** The cell prints `Status: 200` and the ingest response as JSON.

#### 2.8.4 Optional: call the API with curl

The last cell under 2.8 shows the same two calls with `curl`, for use from your own terminal. You don't need to run it for the lab.

### <h1sub>Step 2.9: Train, Register and Serve a Model</h1sub>

The application supplies the **entity key**. **Automatic feature retrieval** supplies the missing feature columns before prediction. The [real-time inference integration](https://docs.snowflake.com/developer-guide/snowflake-ml/inference/real-time-inference-rest-api#label-real-time-inference-online-feature-store-integration) does this lookup for you.

![An application sends an entity key to a model service. The model service retrieves the missing feature columns from the online store, passes the entity key and features to the model, and returns the prediction to the application.](assets/online-inference.svg)

#### 2.9.1 Generate the training set from the feature view

!!! action "Run the cell under 2.9.1"

    ???+ abstract "The code"

        --8<-- "snippets/nb_33.md"

**What to expect.** The cell prints the training set columns and its first rows. `generate_training_set` joins the profile features to each labelled transaction on `CUSTOMER_ID`.

#### 2.9.2 Train the model and log it to the Model Registry

!!! action "Run the cell under 2.9.2"

    ???+ abstract "The code"

        --8<-- "snippets/nb_35.md"

**What to expect.** The cell prints `Model logged: FRAUD_DETECTION_MODEL/V1`. The [Model Registry](https://docs.snowflake.com/en/developer-guide/snowflake-ml/model-registry/overview) stores the model in `FRAUD_OFS_DEMO_DB.ML_PIPELINE`.

#### 2.9.3 Deploy the model and wait for it to be ready

!!! action "Run the cell under 2.9.3"

    ???+ abstract "The code"

        --8<-- "snippets/nb_37.md"

**What to expect.** The cell prints `Model service deployed with automatic feature retrieval.`, then `Service is RUNNING!`. If it prints that the service is still starting, wait a minute and run the cell again.

#### 2.9.4 Get predictions with the customer ID only

!!! action "Run the cell under 2.9.4"

    ???+ abstract "The code"

        --8<-- "snippets/nb_39.md"

**What to expect.** The request carries only `CUSTOMER_ID` values, with no feature values. The service returns status `200` and a prediction for each customer, because it fetches each customer's features from the online store itself.

!!! tip "If online reads or ingests fail"

    The online service serves requests only when its status is `RUNNING`. Run `fs.get_online_service_status()` and wait for `RUNNING`.

---

### <h1sub>Further reading</h1sub>

| Page | What it covers |
|---|---|
| [Serving online features (Postgres)](https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/online-feature-store) | The online service, online feature views and online reads. |
| [Snowflake Feature Store](https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/overview) | Entities, feature views, training sets and the offline store. |
| [Compute setup for notebooks in Workspaces](https://docs.snowflake.com/en/user-guide/ui-snowsight/notebooks-in-workspaces/notebooks-in-workspaces-compute-setup) | Notebook services, compute pools, idle timeout and credit usage. |
| [Container Runtime for ML](https://docs.snowflake.com/en/developer-guide/snowflake-ml/container-runtime-ml) | The preconfigured environments notebook services run on. |
| [Advanced feature engineering](https://docs.snowflake.com/developer-guide/snowflake-ml/feature-store/advanced-feature-engineering) | Time-windowed aggregations like the one in Step 2.5.2. |
| [Snowflake Model Registry](https://docs.snowflake.com/en/developer-guide/snowflake-ml/model-registry/overview) | Logging, versioning and serving models. |

[Next: Clean up](clean-up.md){ .md-button .md-button--primary }
