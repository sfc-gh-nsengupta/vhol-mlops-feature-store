# <h1black>Step 3 — </h1black><h1blue>Run the Notebook</h1blue>

The notebook follows the Online Feature Store workflow. It creates the feature store and its online service, registers feature views with online serving enabled, reads and ingests features, and deploys a model for real-time inference with online features.

Run the cells in order, one at a time, in `notebooks/online_feature_store_fraud_detection.ipynb`. Each action below names the notebook section that holds the cell. Expand **The code** to read a cell here.

### <h1sub>Section 0: Install and Connect</h1sub>

!!! action "Install the feature store packages"

    Run the first code cell in the notebook.

    ???+ abstract "The code"

        --8<-- "snippets/nb_01.md"

**What to expect.** pip installs `snowflake-ml-python` with the `feature-store` extra and ends without an error. Packages last until the notebook service restarts. After a restart, run this cell again.

!!! action "Start the session and create a token"

    Run the cell under **0. Connect**.

    ???+ abstract "The code"

        --8<-- "snippets/nb_03.md"

**What to expect.** The cell prints `Session ready: ACCOUNTADMIN / FRAUD_OFS_DEMO_DB`. It also creates a programmatic access token (PAT) and sets it as the `SNOWFLAKE_PAT` environment variable. The REST calls in Sections 6 and 7 authenticate with it. The token stays in memory.

**Why the cell sets the timezone to UTC.** The Feature Store cuts its pre-aggregated time tiles at UTC boundaries, but it resolves a window such as "the last 24 hours" in your session timezone. When the two differ, the window edges and the tile edges don't line up, and a rolling feature can be wrong. Without this line the Feature Store prints a warning that your session isn't in UTC.

### <h1sub>Section 1: Explore the Source Data</h1sub>

The feature views in this lab read from two source tables: `CUSTOMER_PROFILES` and `TRANSACTIONS`. Both are already loaded in `FRAUD_OFS_DEMO_DB.SOURCE_DATA`, so you start by looking at what is in them.

!!! action "Look at the customer profiles"

    Run the first cell under **1. Explore the Source Data**.

    ???+ abstract "The code"

        --8<-- "snippets/nb_05.md"

**What to expect.** The cell prints `Profiles: 2000 rows`, then the first five profiles.

!!! action "Look at the transactions"

    Run the next cell.

    ???+ abstract "The code"

        --8<-- "snippets/nb_06.md"

**What to expect.** The cell prints 100,000 transactions with a fraud rate of about 2%, then the first five transactions. Section 7 trains a model on the `IS_FRAUD` label.

### <h1sub>Section 2: Feature Store and Online Service</h1sub>

A feature store in Snowflake is a schema, here `FRAUD_OFS_DEMO_DB.FEATURE_STORE`. You create it the same way as an offline feature store. Online serving needs no feature-store-level setting.

The online service is a managed serving layer for low-latency online reads. You create it once per feature store, before you register feature views with online serving enabled. `create_online_service` takes the producer role, which creates and operates on feature views, and the consumer role, which reads feature views and entities. This lab uses `ACCOUNTADMIN` for both. The service exposes an ingest endpoint and a query endpoint.

![The online service is a managed serving layer around the online store, which runs on Snowflake Postgres. Batch features reach the online store from the offline pipeline, synchronized on target_lag. Streamed events are ingested through the ingest endpoint and are also written to the offline store. Applications read features through the query endpoint using the Python SDK, the REST API or real-time model inference.](../assets/online-service.svg)

An entity represents the subject matter of a feature. Feature views are organized by entity, and its join keys are the keys for online reads.

!!! action "Create the feature store and the online service"

    Run the first cell under **2. Initialize Feature Store and Online Service**.

    ???+ abstract "The code"

        --8<-- "snippets/nb_08.md"

**What to expect.** The cell checks the status every 30 seconds until it prints `Online service is RUNNING!`, then the query and ingest URLs. The online service can take several minutes to provision on first creation. It serves requests only when its status is `RUNNING`.

!!! action "Register the customer entity"

    Run the next cell.

    ???+ abstract "The code"

        --8<-- "snippets/nb_09.md"

**What to expect.** The entity list shows `CUSTOMER`, with the join key `CUSTOMER_ID`.

### <h1sub>Section 3: Register Feature Views</h1sub>

A feature view encapsulates a Python or SQL pipeline for transforming raw data into one or more related features. To serve a feature view online, pass an `OnlineConfig` with `enable=True` and `store_type=OnlineStoreType.POSTGRES` when you define it.

The same Feature View definition supports the offline pipeline and online serving. The offline pipeline keeps historical values for training. Online serving keeps the latest value for each entity key.

For a batch feature view, two settings act independently:

- `refresh_freq` controls how often the offline dynamic table refreshes when source data changes.
- `OnlineConfig.target_lag` controls how often those offline values sync to the online store. The default is 1 minute.

The effective lag from source data to the online store is approximately `refresh_freq + target_lag`.

!!! action "Register the customer profile feature view"

    Run the first cell under **3. Register Feature Views**.

    ???+ abstract "The code"

        --8<-- "snippets/nb_11.md"

**What to expect.** The cell prints `Registered: CUSTOMER_PROFILE_FEATURES/V1`. This batch online feature view serves the latest row per entity key from `CUSTOMER_PROFILES`, with `refresh_freq="1m"` and `target_lag="10s"`.

!!! action "Register the time-windowed aggregation feature view"

    Run the cell under **3.2 Time-Windowed Aggregation Feature View**.

    ???+ abstract "The code"

        --8<-- "snippets/nb_13.md"

**What to expect.** The cell prints `Registered: CUSTOMER_TXN_AGG/V1`. Time-windowed aggregation computes rolling metrics over recent history. This view defines sums, a count and an average over 1-hour, 24-hour and 7-day windows, with `feature_granularity="1 minute"` as the tile size.

!!! action "Register the transaction event stream source"

    Run the first cell under **3.3 Stream Feature View: Transaction Velocity**.

    ???+ abstract "The code"

        --8<-- "snippets/nb_15.md"

**What to expect.** The cell prints `Stream source registered: TXN_EVENTS`. A `StreamSource` defines the schema for events ingested in real time. The column names and types must exactly match what is sent through the REST API.

!!! action "Register the stream feature view"

    Run the next cell.

    ???+ abstract "The code"

        --8<-- "snippets/nb_16.md"

**What to expect.** The cell prints `Registered: TXN_STREAM_VELOCITY/V1`. A stream feature view uses a `StreamConfig` to link a stream source, a transformation function and a backfill DataFrame. Snowflake applies the transformation to incoming events at ingest time and to the backfill data at registration time. This one sets `IS_HIGH_AMOUNT` for any transaction over 500, and backfills from `TRANSACTIONS`.

### <h1sub>Section 4: Online Feature Retrieval</h1sub>

The read uses the entity key to retrieve the latest value from the online store. The notebook reads a registered Feature View through the Python API.

!!! action "Read features from the online store"

    Run the cell under **4. Online Feature Retrieval**.

    ???+ abstract "The code"

        --8<-- "snippets/nb_18.md"

**What to expect.** The profile view returns values. The aggregation and stream views can show `NaN` or `None` until Section 5. If a read prints `SKIPPED` with a 500 error, wait 30 to 60 seconds and run the cell again. A `RUNNING` online service doesn't mean every feature view is ready to serve: each one needs its online feature table to finish setup.

### <h1sub>Section 5: Stream Ingestion</h1sub>

Stream feature views ingest events in real time and serve updated features, with end-to-end freshness typically under 200 ms at P50. Data ingested through the streaming API is also written into the offline store in Snowflake, through a dual-write path.

The stream path updates the online value as events arrive. It does not wait for the batch refresh cycle.

`CUSTOMER_TXN_AGG` is a batch feature view. It recomputes its rolling aggregates from `TRANSACTIONS` on `refresh_freq`, then syncs them to the online store on `target_lag`. A new row therefore takes about `refresh_freq + target_lag` to appear online, which is roughly two minutes here. Compare that with the seconds the stream path needs. The two paths trade freshness for different things: the stream path updates a feature as each event arrives, while the batch path recomputes from the full table.

!!! action "Ingest a transaction event and read it back"

    Run the first cell under **5. Stream Ingestion**.

    ???+ abstract "The code"

        --8<-- "snippets/nb_21.md"

**What to expect.** The cell ingests a 5,000 crypto transaction for `CUST_000042`, waits 5 seconds, and reads the stream feature view again. The `AFTER` read shows the new amount and `IS_HIGH_AMOUNT` set to `1`.

!!! action "Watch the time-windowed aggregations update"

    Run the cell under **Batch Feature View Update Verification**.

    ???+ abstract "The code"

        --8<-- "snippets/nb_23.md"

**What to expect.** The cell inserts the $5,000 transaction into `TRANSACTIONS`, reads the offline store, then polls the online store for up to 3 minutes until it prints `Online store updated` with the windowed values for `CUST_000042`. The stream event from the previous cell never reaches this table, which is why the cell inserts the row itself. The view uses `refresh_freq="1m"` and the default `target_lag` of 1 minute, so the online values trail the source by about two minutes. If the cell times out, run it again.

### <h1sub>Section 6: REST API</h1sub>

The REST API exposes the same online serving layer to applications outside the Python SDK. Query requests retrieve online features, and ingest requests send stream events.

!!! action "Print the REST endpoints"

    Run the first cell under **6. REST API: Query and Ingest**.

    ???+ abstract "The code"

        --8<-- "snippets/nb_25.md"

**What to expect.** The cell prints the query endpoint and the ingest endpoint.

!!! action "Query features through the REST query API"

    Run the next cell.

    ???+ abstract "The code"

        --8<-- "snippets/nb_26.md"

**What to expect.** The cell prints `Status: 200` and the features as JSON. An HTTP 401 means the client IP isn't allowed by the network policy that applies to your user. See [Troubleshooting](../troubleshooting.md).

!!! action "Ingest an event through the REST ingest API"

    Run the next cell.

    ???+ abstract "The code"

        --8<-- "snippets/nb_27.md"

**What to expect.** The cell prints `Status: 200` and the ingest response as JSON.

### <h1sub>Section 7: Train, Register and Serve a Model</h1sub>

The application supplies the entity key. Automated feature retrieval supplies the missing feature columns before prediction.
![An application sends an entity key to a model service. The model service retrieves the missing feature columns from the online store, passes the entity key and features to the model, and returns the prediction to the application.](../assets/online-inference.svg)

!!! action "Generate the training set from the feature view"

    Run the first cell under **7. Model Training and Registry Integration**.

    ???+ abstract "The code"

        --8<-- "snippets/nb_30.md"

**What to expect.** The cell prints the training set columns and its first rows. `generate_training_set` joins the profile features to each labelled transaction on `CUSTOMER_ID`.

!!! action "Train the model and log it to the Model Registry"

    Run the next cell.

    ???+ abstract "The code"

        --8<-- "snippets/nb_31.md"

**What to expect.** The cell prints `Model logged: FRAUD_DETECTION_MODEL/V1`. The model is stored in `FRAUD_OFS_DEMO_DB.ML_PIPELINE`.

!!! action "Deploy the model and wait for it to be ready"

    Run the cell under **Deploy with Automatic Feature Retrieval**.

    ???+ abstract "The code"

        --8<-- "snippets/nb_33.md"

**What to expect.** The cell prints `Model service deployed with automatic feature retrieval.`, then `Service is RUNNING!`. If it prints that the service is still starting, wait a minute and run the cell again.

!!! action "Get predictions with the customer ID only"

    Run the next cell.

    ???+ abstract "The code"

        --8<-- "snippets/nb_35.md"

**What to expect.** The request carries only `CUSTOMER_ID` values, with no feature values. The service returns status `200` and a prediction for each customer, because it fetches each customer's features from the online store itself.
