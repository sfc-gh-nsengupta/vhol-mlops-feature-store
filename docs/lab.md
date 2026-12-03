# <h1black>Lab — </h1black><h1blue>Build and Serve Online Features</h1blue>

In this part you work through one notebook from top to bottom. It follows the [Online Feature Store](https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/online-feature-store) workflow: you connect to the **feature store** and its **online service**, register three **feature views** with online serving enabled, read and stream features, and finish with a model that scores a customer for **real-time inference** from the customer ID alone.

Each step on this page has the same number and heading as a step in the notebook, so you can keep the two side by side. Run the cells in order, one at a time. For each one, this page shows the code, explains what it does and tells you what to expect.

### <h1sub>Step 2.1: Open the Notebook</h1sub>

Your lab files are already in your account, in a [workspace](https://docs.snowflake.com/en/user-guide/ui-snowsight/workspaces) named `vhol-online-feature-store`.

!!! action "Open the notebook from your workspace"

    1. In Snowsight, go to **Projects > Workspaces**.
    2. Open the workspace menu and select `vhol-online-feature-store`.
    3. Open `notebooks/online_feature_store_fraud_detection.ipynb`.

**What to expect.** The notebook opens, but it isn't connected to any compute yet. Don't run any cells until you finish Step 2.2.1.

!!! tip "If the workspace isn't listed"

    Check that your role is `ACCOUNTADMIN` in the account menu, then open **Projects > Workspaces** again.

### <h1sub>Step 2.2: Prepare the Notebook</h1sub>

Before the notebook can run any code, it needs somewhere to run. You first connect it to **Snowflake Container Runtime**, which gives it a Python environment on Snowflake compute. Then you install the feature store packages into that environment, and finally you start a Snowflake session that the rest of the notebook uses.

#### 2.2.1 Connect the notebook to Container Runtime

A notebook in a workspace runs as a [**notebook service**](https://docs.snowflake.com/en/user-guide/ui-snowsight/notebooks-in-workspaces/notebooks-in-workspaces-compute-setup) on [**Container Runtime**](https://docs.snowflake.com/en/developer-guide/snowflake-ml/container-runtime-ml). The service runs on a [compute pool](https://docs.snowflake.com/en/developer-guide/snowpark-container-services/working-with-compute-pool), and each notebook service takes **one whole node** of that pool. Your account has a pool for this, `FS_DEMO_NOTEBOOK_POOL`. The notebook also needs to reach the internet to install packages with pip, and the [**external access integration**](https://docs.snowflake.com/en/developer-guide/external-network-access/creating-using-external-network-access) `FRAUD_OFS_DEMO_ALLOW_ALL_INTEGRATION` allows that.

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

**What to expect.** The notebook shows as connected to `FS_DEMO_NOTEBOOK_POOL`. The first connection takes a few minutes while the compute pool starts a node.

The runtime version matters. The Online Feature Store needs **`snowflake-ml-python` 2.5 or later**, and runtime v3.0 is the first runtime that ships version 2.5.0.

#### 2.2.2 Install the feature store packages

The runtime already includes `snowflake-ml-python`. This cell installs it with the `feature-store` extra, which adds the HTTP client packages (`httpx`, `h2` and `websocket-client`) that the feature store uses to talk to the online service.

!!! action "Run the cell under 2.2.2"

    ???+ abstract "The code"

        --8<-- "snippets/nb_01.md"

**What to expect.** pip prints the packages it installs and ends without an error. The packages stay installed until the notebook service restarts. After a restart, run this cell again.

!!! tip "If the install cell fails"

    Check the notebook service settings. **Artifact repositories** must be `SNOWFLAKE.SNOWPARK.PYPI_SHARED_REPOSITORY` and **External access** must be `FRAUD_OFS_DEMO_ALLOW_ALL_INTEGRATION`. Fix the setting, then run the cell again.

#### 2.2.3 Start the Snowflake session and create a token

This cell does three things. It starts a Snowflake session as `ACCOUNTADMIN` on the lab warehouse and database, it sets the session timezone to UTC, and it creates a token for the REST calls later in the lab.

The token is a [**programmatic access token**](https://docs.snowflake.com/en/user-guide/programmatic-access-tokens) (PAT) named `OFS_LAB_TOKEN`. It is added to your user in Snowflake and expires after one day. Its secret is shown only once, when it is created, so the cell keeps it in the notebook's memory as the `SNOWFLAKE_PAT` environment variable. The REST calls in Steps 2.8 and 2.9 send it to authenticate.

By default, a user can authenticate with a PAT only if a [network policy](https://docs.snowflake.com/en/user-guide/network-policies) applies to that user. The cell creates the token with `MINS_TO_BYPASS_NETWORK_POLICY_REQUIREMENT = 1440`, which lifts that requirement for 24 hours.

**Why the session uses UTC.** The [feature views documentation](https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/feature-views) lists this as a known limitation: offline reads through the Python SDK can interpret timestamp columns in the session timezone, while the Postgres online store treats timestamps as UTC. In another timezone, an offline read can return different values from an online read for the same customer. With the session in UTC, the two agree.

!!! action "Run the cell under 2.2.3"

    ???+ abstract "The code"

        --8<-- "snippets/nb_03.md"

**What to expect.** The cell prints `Session ready: ACCOUNTADMIN / FRAUD_OFS_DEMO_DB`.

!!! tip "If a cell fails after the notebook service restarted"

    A restart clears the installed packages and the token secret held in memory. Run 2.2.2 and 2.2.3 again, then the cell that failed.

### <h1sub>Step 2.3: Explore the Source Data</h1sub>

Every feature in this lab is computed from two tables in `FRAUD_OFS_DEMO_DB.SOURCE_DATA`. They were loaded when your account was provisioned, so you start by looking at what is in them.

#### 2.3.1 Look at the customer profiles

`CUSTOMER_PROFILES` has one row per customer, with attributes such as how long the account has been open. These become the profile features in Step 2.5.1.

!!! action "Run the cell under 2.3.1"

    ???+ abstract "The code"

        --8<-- "snippets/nb_05.md"

**What to expect.** The cell prints `Profiles: 2000 rows`, then the first five profiles.

#### 2.3.2 Look at the transactions

`TRANSACTIONS` holds the transaction history. Each row has a customer, an amount, a merchant category, a timestamp and an `IS_FRAUD` label. The time-windowed and stream features come from this table, and Step 2.9 trains the model on its label.

!!! action "Run the cell under 2.3.2"

    ???+ abstract "The code"

        --8<-- "snippets/nb_07.md"

**What to expect.** The cell prints 100,000 transactions with a fraud rate of about 2%, then the first five transactions.

### <h1sub>Step 2.4: Create the Feature Store and Online Service</h1sub>

A feature store in Snowflake is a **schema** that holds the feature store objects. Here it is `FRAUD_OFS_DEMO_DB.FEATURE_STORE`. You create it the same way as an offline [feature store](https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/overview), and online serving doesn't need any extra setting at this level.

Online serving does need an **online service**. This is the managed serving layer that holds the latest feature values in [Snowflake Postgres](https://docs.snowflake.com/en/user-guide/snowflake-postgres/about) and answers low-latency reads. A feature store has one online service, and it must exist before you register feature views with online serving enabled. The service also exposes an **ingest endpoint** for streaming events and a **query endpoint** for reads.

When you create the service, you name two roles. The **producer role** creates and operates on feature views, and the **consumer role** reads feature views and entities. This lab uses `ACCOUNTADMIN` for both. The [access control guide](https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/rbac) explains the two roles in full.

![The online service is a managed serving layer around the online store, which runs on Snowflake Postgres. Batch features reach the online store from the offline pipeline, synchronized on target_lag. Streamed events are ingested through the ingest endpoint and are also written to the offline store. Applications read features through the query endpoint using the Python SDK, the REST API or real-time model inference.](assets/online-service.svg)

**Your online service is already running.** A new online service can take several minutes to provision, so it was created when your account was set up. The cell in 2.4.1 still calls `create_online_service`, so the same cell works in a new account. In your account it finds the existing service and moves straight on to checking its status. The online service bills for every hour it exists, whether or not it is serving traffic.

#### 2.4.1 Create the feature store and the online service

!!! action "Run the cell under 2.4.1"

    ???+ abstract "The code"

        --8<-- "snippets/nb_09.md"

**What to expect.** The cell prints `Feature Store initialized.` and `Online service already exists. Checking status...`, then `Online service is RUNNING!` and the query and ingest URLs. The service can serve requests only when its status is `RUNNING`. After a reset (Step 3.1) the service no longer exists, so this cell creates a new one and checks its status every 30 seconds until it is `RUNNING`, which takes several minutes.

!!! tip "If the cell fails with `Object 'FS_RUNTIME_PG_NR_<id>' already exists`"

    A previous online service creation was interrupted and left in a partial state. Run `fs.drop_online_service()`, then run the cell again.

#### 2.4.2 Register the customer entity

Feature views are organized by **entity**. An entity is the subject a feature describes, and its **join keys** identify one instance of it. Every feature view in this lab describes a customer, so you register one entity, `CUSTOMER`, with the join key `CUSTOMER_ID`. Online reads then look up features by `CUSTOMER_ID`.

!!! action "Run the cell under 2.4.2"

    ???+ abstract "The code"

        --8<-- "snippets/nb_11.md"

**What to expect.** The entity list shows `CUSTOMER`, with the join key `CUSTOMER_ID`.

### <h1sub>Step 2.5: Register Feature Views</h1sub>

A **feature view** holds the Python or SQL pipeline that turns raw data into related features. You register three of them, one for each way the online store can receive values: a batch view of customer profiles, a batch view of time-windowed transaction aggregates, and a stream view of individual transactions.

To serve a feature view online, you pass an `OnlineConfig` with `enable=True` and `store_type=OnlineStoreType.POSTGRES` when you define it. The **same definition** then feeds two stores. The offline store keeps **historical values**, which you use for training in Step 2.9. The online store keeps only the **latest value** for each customer, which is what a live prediction needs.

A batch feature view reaches the online store in two stages, and two settings control them independently:

- `refresh_freq` sets how often the offline [dynamic table](https://docs.snowflake.com/en/user-guide/dynamic-tables/overview) refreshes when the source data changes.
- `OnlineConfig.target_lag` sets how often those offline values sync to the online store. The default is 1 minute. Like the [target lag of a dynamic table](https://docs.snowflake.com/en/user-guide/dynamic-tables/target-lag), it is a target for how stale the values may get.

A change in the source table therefore takes about **`refresh_freq + target_lag`** to reach the online store. You will see this delay for yourself in Step 2.7.2.

#### 2.5.1 Register the customer profile feature view

The profile view passes columns from `CUSTOMER_PROFILES` straight through to the online store, which serves the latest row for each customer. It uses `refresh_freq="1m"` and `target_lag="10s"`, so a profile change reaches the online store in a little over a minute.

!!! action "Run the cell under 2.5.1"

    ???+ abstract "The code"

        --8<-- "snippets/nb_13.md"

**What to expect.** The cell prints `Registered: CUSTOMER_PROFILE_FEATURES/V1`.

#### 2.5.2 Register the time-windowed aggregation feature view

A fraud check often asks how a customer has been spending recently, not just what their profile says. [**Time-windowed aggregation**](https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/advanced-feature-engineering) computes rolling metrics like that. This view defines sums, a count and an average of the transaction amount over 1-hour, 24-hour and 7-day windows.

Rather than scanning every transaction in a window at read time, the Feature Store pre-computes partial aggregates over short time intervals, called **tiles**, and combines them when you read. `feature_granularity="1 minute"` sets the tile size. This view keeps the default `target_lag` of 1 minute.

!!! action "Run the cell under 2.5.2"

    ???+ abstract "The code"

        --8<-- "snippets/nb_15.md"

**What to expect.** The cell prints `Registered: CUSTOMER_TXN_AGG/V1`.

#### 2.5.3 Register the stream source and the stream feature view

A batch view only changes after its source table changes and the refresh runs. A **stream feature view** takes events directly instead. Each event you send updates the online value as it arrives.

A stream feature view needs two parts. The first is a **stream source**, a `StreamSource` that defines the schema of the events. The column names and types must **exactly match** the events you send later. The second is the feature view itself, which uses a `StreamConfig` to link the stream source, a **transformation function** and a **backfill DataFrame**. Snowflake applies the transformation to each incoming event at ingest time, and to the backfill data once at registration time. The **backfill** loads existing history into the online store, so the view has values before any live event arrives.

In this lab the stream source is `TXN_EVENTS`. The transformation adds `IS_HIGH_AMOUNT`, which is `1` for any transaction over 500, and the backfill comes from `TRANSACTIONS`.

!!! action "Run the two cells under 2.5.3"

    ???+ abstract "The code: stream source"

        --8<-- "snippets/nb_17.md"

    ???+ abstract "The code: stream feature view"

        --8<-- "snippets/nb_18.md"

**What to expect.** The first cell prints `Stream source registered: TXN_EVENTS`. The second prints `Registered: TXN_STREAM_VELOCITY/V1`.

### <h1sub>Step 2.6: Online Feature Retrieval</h1sub>

With the three views registered, you can read them back the way an application would at prediction time. An online read takes entity keys, here customer IDs, and returns the latest values for those customers from the online store. The cell reads each view through the Python API with `store_type="online"`.

!!! action "Run the cell under 2.6"

    ???+ abstract "The code"

        --8<-- "snippets/nb_20.md"

**What to expect.** The cell prints one table for each view. The profile view returns a row for `CUST_000001` and `CUST_000042`. The aggregation view returns a row for `CUST_000001`, and a window shows `NaN` if the customer had no transactions in it. The stream view returns that customer's latest backfilled transaction.

!!! tip "If a read prints `SKIPPED`"

    A `RUNNING` online service doesn't mean every feature view is ready to serve. Each view needs its online feature table to finish setup, which usually takes a few seconds after registration. Wait a moment and run the cell again. To check a view, run `SHOW ONLINE FEATURE TABLES LIKE '<feature_view_name>%';` and look for `SETUP_READY`. The [troubleshooting guide](https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/online-feature-store#label-online-fs-troubleshooting-runtime-status) explains the other statuses.

### <h1sub>Step 2.7: Stream Ingestion</h1sub>

Now you send new data and watch how quickly each kind of view picks it up. You send a suspicious $5,000 crypto transaction for `CUST_000042` twice: first as a stream event, then as a new row in the source table.

The two paths behave very differently. A stream event updates the stream view as soon as it arrives, with end-to-end freshness typically **under 200 ms at P50**. P50 is the median, so half of all events are faster than that. Snowflake also writes each streamed event to the offline store through a **dual-write** path, so the event is available for training too.

A batch view never sees the stream event. It changes only when its source table changes, and even then the new values reach the online store only after the next refresh and sync.

#### 2.7.1 Ingest a transaction event and read it back

The cell waits 10 seconds for the online store to sync after registration, then reads `TXN_STREAM_VELOCITY` for `CUST_000042`. It sends the $5,000 crypto transaction with `fs.stream_ingest()`, waits 5 seconds and reads the view again.

!!! action "Run the cell under 2.7.1"

    ???+ abstract "The code"

        --8<-- "snippets/nb_22.md"

**What to expect.** The `BEFORE` read shows the customer's latest backfilled transaction. The `AFTER` read shows the new $5,000 `crypto_exchange` transaction with `IS_HIGH_AMOUNT` set to `1`.

#### 2.7.2 Watch the time-windowed aggregations update

The stream event from 2.7.1 never reaches `TRANSACTIONS`, so `CUSTOMER_TXN_AGG` doesn't know about it. This cell inserts the same $5,000 transaction into `TRANSACTIONS` as a new row. The view uses `refresh_freq="1m"` and the default `target_lag` of 1 minute, so the new row should reach the online store in about two minutes. Compare that with the 5 seconds the stream path needed.

!!! action "Run the cell under 2.7.2"

    ???+ abstract "The code"

        --8<-- "snippets/nb_24.md"

**What to expect.** The cell first prints an offline read for `CUST_000042`. That read runs straight after the insert, before any refresh, so it doesn't include the new row yet. The cell then checks the online store every 10 seconds, for up to 3 minutes. When the aggregates update, it prints `Online store updated after ~<n>s!` and the windowed values (`SUM_AMT_1H`, `SUM_AMT_24H`, `TXN_COUNT_24H` and `AVG_AMT_7D`). If the cell finishes without an update, run it again. The insert only happens once.

### <h1sub>Step 2.8: REST API: Query and Ingest</h1sub>

So far you have used the Python SDK. Applications written in other languages reach the same online service over HTTP. The [**query API**](https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/online-feature-store-query-api-reference) reads online features, and the [**ingest API**](https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/online-feature-store-ingest-api-reference) sends stream events. Both authenticate with the PAT you created in Step 2.2.3, sent in the `Authorization` header.

#### 2.8.1 Print the REST endpoints

!!! action "Run the cell under 2.8.1"

    ???+ abstract "The code"

        --8<-- "snippets/nb_26.md"

**What to expect.** The cell prints the query endpoint and the ingest endpoint. These are the same URLs that 2.4.1 printed.

#### 2.8.2 Query features through the REST query API

The request names a feature view and version, and lists the entity keys to look up. This one asks for `CUSTOMER_TXN_AGG` for `CUST_000001` and `CUST_000042`.

!!! action "Run the cell under 2.8.2"

    ???+ abstract "The code"

        --8<-- "snippets/nb_28.md"

**What to expect.** The cell prints `Status: 200` and the response as JSON, with the windowed features for both customers.

!!! tip "If the cell returns HTTP 401"

    The online service checks each request against the network policy that applies to the token's user, and by default a PAT needs a network policy to authenticate. The token from 2.2.3 bypasses that requirement for 24 hours. If the notebook service restarted, or the token has expired, run 2.2.3 again, then this cell. If it still fails, ask a lab helper.

#### 2.8.3 Ingest an event through the REST ingest API

This request sends a $3,200 jewelry transaction for `CUST_000042` to the `TXN_EVENTS` stream source. It is the same kind of event you sent with `fs.stream_ingest()` in 2.7.1, so it updates `TXN_STREAM_VELOCITY` in the same way.

!!! action "Run the cell under 2.8.3"

    ???+ abstract "The code"

        --8<-- "snippets/nb_30.md"

**What to expect.** The cell prints `Status: 200` and the ingest response as JSON.

#### 2.8.4 Optional: call the API with curl

The last part of 2.8 is a text cell, not a code cell. It shows the same two calls as `curl` commands for your own terminal. To use them, you need the endpoint URLs from 2.8.1 and a PAT whose secret you have copied. You don't need it for the lab.

### <h1sub>Step 2.9: Train, Register and Serve a Model</h1sub>

The last step brings the pieces together. When an application asks for a fraud score, it usually knows only the customer ID, not that customer's features. With the [real-time inference integration](https://docs.snowflake.com/en/developer-guide/snowflake-ml/inference/real-time-inference-rest-api#label-real-time-inference-online-feature-store-integration), the model service does the lookup itself. The application sends the **entity key**, and **automatic feature lookup** fetches the missing feature columns from the online store before the model makes its prediction.

You train a fraud classifier on the profile features, log it to the Model Registry and deploy it with automatic feature lookup. The model uses only the profile features, so the service has one feature view to look up for each request.

![An application sends an entity key to a model service. The model service retrieves the missing feature columns from the online store, passes the entity key and features to the model, and returns the prediction to the application.](assets/online-inference.svg)

#### 2.9.1 Generate the training set from the feature view

Training uses the offline store, because a model needs examples from the past. `generate_training_set` takes each labelled transaction and joins the profile features for that customer on `CUSTOMER_ID`.

!!! action "Run the cell under 2.9.1"

    ???+ abstract "The code"

        --8<-- "snippets/nb_33.md"

**What to expect.** The cell prints the training set columns and its first rows.

#### 2.9.2 Train the model and log it to the Model Registry

The cell trains an XGBoost classifier. Fraud is rare in this data, at about 2% of transactions, so the cell weights the fraud cases more heavily during training. It then logs the model to the [Model Registry](https://docs.snowflake.com/en/developer-guide/snowflake-ml/model-registry/overview), which stores it in `FRAUD_OFS_DEMO_DB.ML_PIPELINE`.

!!! action "Run the cell under 2.9.2"

    ???+ abstract "The code"

        --8<-- "snippets/nb_35.md"

**What to expect.** The cell prints the model's `AUC` and `F1` scores on the held-out test data, then `Model logged: FRAUD_DETECTION_MODEL/V1`.

#### 2.9.3 Deploy the model and wait for it to be ready

`create_service` deploys the model as a service on the compute pool `FS_DEMO_INFERENCE_POOL`. The `feature_sources_per_function` argument connects the model's `predict` function to the profile feature view. That connection is what lets the service fetch features from the online store for each request. Like the online service, the model service keeps running and billing until you remove it in Step 3.1.

!!! action "Run the cell under 2.9.3"

    ???+ abstract "The code"

        --8<-- "snippets/nb_37.md"

**What to expect.** The cell prints `Model service deployed with automatic feature retrieval.`, then the service status every 10 seconds until it prints `Service is RUNNING!`. A first deployment can take longer than the 2 minutes the cell waits. If it prints `Service is still starting`, wait a minute and run the cell again. The cell only creates the service if it doesn't exist yet, so running it again just checks the status.

#### 2.9.4 Get predictions with the customer ID only

The request contains only a `CUSTOMER_ID` column, for `CUST_000001`, `CUST_000042` and `CUST_000099`, with no feature values. The notebook calls the service's internal endpoint, which is reachable from inside Snowflake, and authenticates with your PAT.

!!! action "Run the cell under 2.9.4"

    ???+ abstract "The code"

        --8<-- "snippets/nb_39.md"

**What to expect.** The cell prints the request, `Status: 200` and the response body, with a prediction for each of the three customers. The service fetched each customer's profile features from the online store to make those predictions.

!!! tip "If online reads or ingests fail"

    The online service serves requests only when its status is `RUNNING`. Run `fs.get_online_service_status()` and wait for `RUNNING`.

---

### <h1sub>Further reading</h1sub>

| Page | What it covers |
|---|---|
| [Serving online features](https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/online-feature-store) | The online service, online feature views and online reads. |
| [Snowflake Feature Store](https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/overview) | Entities, feature views, training sets and the offline store. |
| [Compute setup for notebooks in Workspaces](https://docs.snowflake.com/en/user-guide/ui-snowsight/notebooks-in-workspaces/notebooks-in-workspaces-compute-setup) | Notebook services, compute pools, idle timeout and credit usage. |
| [Snowflake Container Runtime for ML](https://docs.snowflake.com/en/developer-guide/snowflake-ml/container-runtime-ml) | The preconfigured environments notebook services run on. |
| [Advanced feature engineering](https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/advanced-feature-engineering) | Time-windowed aggregations like the one in Step 2.5.2. |
| [Snowflake Model Registry](https://docs.snowflake.com/en/developer-guide/snowflake-ml/model-registry/overview) | Logging, versioning and serving models. |

[Next: Clean up](clean-up.md){ .md-button .md-button--primary }
