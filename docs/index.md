# <h0black>Online Feature Store — </h0black><h0blue>Hands-On Lab</h0blue>

In this lab you build a fraud detection pipeline on the Snowflake [**Online Feature Store**](https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/online-feature-store). You define features once, serve their **latest values with low latency** from a managed [Snowflake Postgres](https://docs.snowflake.com/en/user-guide/snowflake-postgres/about) layer, keep them fresh from both **batch and streaming data**, and use them in a model that scores a customer from the **customer ID alone**.

It is a Level 200 lab, for Snowflake Dev Day APAC. You run it in a Snowflake account that is created for you, so you install nothing and load no data.

### <h1sub>What You'll Learn</h1sub>

- How to create a Snowflake [Feature Store](https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/overview) with a **Postgres-backed online service**
- How to register **batch**, **time-windowed aggregation** and **stream** feature views with online serving enabled
- How to read online features with low latency from Python
- How to ingest streaming events and query features through the **REST API**
- How to train a model, log it to the [Model Registry](https://docs.snowflake.com/en/developer-guide/snowflake-ml/model-registry/overview) and deploy it with **automatic online feature retrieval**

### <h1sub>What You'll Build</h1sub>

- A feature store with **three online feature views**: a batch customer profile, a time-windowed transaction aggregation and a stream transaction velocity
- A **stream ingestion** path that updates a feature as each event arrives
- REST API calls that query features and ingest events
- A **fraud model** that returns a prediction from a customer ID, because the model service fetches the features from the online store itself

### <h1sub>What You'll Need</h1sub>

- A computer with a web browser
- The email address you register with for the event, to receive your account details
- A way to set up [multi-factor authentication](https://docs.snowflake.com/en/user-guide/security-mfa) when you first sign in: a **passkey**, an authenticator app or Duo
- Basic knowledge of Python and SQL
- Familiarity with machine learning concepts, such as features, training and inference

**You don't need your own Snowflake account.** The account, the `ACCOUNTADMIN` role, the lab data, the compute and the `snowflake-ml-python` version the lab needs are all prepared for you. The notebook creates the [programmatic access token](https://docs.snowflake.com/en/user-guide/programmatic-access-tokens) (PAT) that authenticates the REST calls.

### <h1sub>How the Lab Runs</h1sub>

You run the lab in [Snowsight](https://docs.snowflake.com/en/user-guide/ui-snowsight), in a Snowflake account created for you through [DataOps.live](https://dataops.live). There are three parts, and you do them in order. Each action ends with a **What to expect** check. When the check matches your screen, move on.

<div class="grid cards" markdown>

-   :material-account-plus: **[Setup](setup.md)**

    ---

    Register for the event, sign in to your Snowflake account and connect the notebook.

-   :material-notebook: **[Lab](lab.md)**

    ---

    Build the feature store, serve features online and deploy a model with online features.

-   :material-broom: **[Clean up](clean-up.md)**

    ---

    Drop the online service and the model service.

-   :material-book-open-variant: **[References](references.md)**

    ---

    Documentation, guides and courses for going further.

</div>

### <h1sub>Why Online Serving?</h1sub>

Training can use feature history. A live prediction has a different requirement. While the application is waiting for a response, it needs the latest feature values for the entity in that request. A warehouse query is not designed for that serving path.

The [**Online Feature Store**](https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/online-feature-store) provides that path. It keeps the **latest value of each feature** in a managed [Snowflake Postgres](https://docs.snowflake.com/en/user-guide/snowflake-postgres/about) serving layer. Applications can retrieve those values with low latency, typically **under 10 ms at P50**.

The offline and online stores work together. The **offline store** keeps the history used for training and analysis. The **online store** keeps the latest values used for serving. Both stores use the same feature definitions.

The online store receives values from the two paths you will try in this lab.

**From the offline pipeline.** A batch feature view refreshes from its source table, as a [dynamic table](https://docs.snowflake.com/en/user-guide/dynamic-tables/overview) does. Its values then sync to the online store on the `target_lag` you set.

**From a stream.** A stream feature view ingests events as they arrive. Its values reach the online store with end-to-end freshness typically **under 200 ms at P50**. Each event is also written to the offline store.

![The Online Feature Store architecture: source data feeds Feature Views, which synchronize to the offline and online stores for training and low-latency retrieval.](assets/feature-store-architecture.png)

![The offline store holds feature values over time for each entity key, for training and offline analysis. The online store holds the latest feature value for each entity key, for low-latency retrieval, and stays in sync with the offline pipeline automatically.](assets/offline-vs-online.svg)

### <h1sub>The Building Blocks</h1sub>

You will use five ideas throughout the lab.

**[Feature store](https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/overview).** In Snowflake, a feature store is a schema. It is where the feature store objects live.

**[Entity](https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/overview).** An entity is the subject a feature describes, such as a customer. Feature views are organized by entity, and online reads use the entity's join keys. In this lab, the entity is `CUSTOMER`, keyed by `CUSTOMER_ID`.

**[Feature view](https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/overview).** A feature view contains the Python or SQL pipeline that turns raw data into related features. The features in one view refresh together.

**[Online service](https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/online-feature-store).** The online service is the managed serving layer for low-latency reads. You create one service for the feature store, then use it to ingest and retrieve feature values through the REST API.

**[Stream source](https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/online-feature-store).** A stream source defines the schema of the events you ingest in real time.

The Postgres online store supports several ways to build and use features. This lab uses batch online feature views, stream feature views, the REST ingest and query APIs, and real-time model inference. Real-time feature views and feature groups are outside this lab.

| Capability | Description |
|---|---|
| Batch online feature views | Serve the latest row per entity key from batch feature views. |
| Stream feature views | Ingest events in real time and serve updated features, with end-to-end freshness typically under 200 ms at P50. Includes stream sources, transformations and backfill. |
| Real-time feature views | Compute features at query time from request inputs and upstream feature views. |
| REST ingest and query API | HTTP endpoints for streaming data ingestion and online feature retrieval. |
| Feature groups | Bundle multiple feature views into one versioned set for online reads and training. |
| Real-time model inference | Retrieve online features automatically when you call a model deployed for real-time inference. |
