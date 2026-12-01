# <h1black>Reference — </h1black><h1blue>Online Feature Store Terms</h1blue>

### <h1sub>Feature store</h1sub>

A feature store in Snowflake is a schema that contains feature views and their related objects.

### <h1sub>Entity</h1sub>

An entity represents the subject matter of a feature. An entity's join keys identify the rows used for feature retrieval. This lab uses `CUSTOMER` with `CUSTOMER_ID` as its join key.

### <h1sub>Feature</h1sub>

A feature is a column that describes an entity for machine learning. Examples include account age, transaction count and credit score.

### <h1sub>Feature view</h1sub>

A feature view encapsulates a Python or SQL pipeline that transforms raw data into one or more related features. A feature view can be enabled for online serving with `OnlineStoreType.POSTGRES`.

### <h1sub>Offline store</h1sub>

The offline store contains feature values over time. Training sets and offline analytics use this historical data.

### <h1sub>Online store</h1sub>

The online store contains the latest feature values for entity keys. Applications retrieve these values at inference time without running warehouse queries.

### <h1sub>Online service</h1sub>

The online service is the managed serving layer for the Postgres-backed online store. It provides endpoints for online feature retrieval and stream ingestion.

### <h1sub>Target lag</h1sub>

`target_lag` controls how often values from the offline pipeline synchronize to the online store. For batch feature views, the effective lag also includes the source refresh interval.

### <h1sub>Stream feature view</h1sub>

A stream feature view ingests events in real time. A `StreamSource` defines the event schema, and a `StreamConfig` connects the source to transformation logic and historical backfill data.

### <h1sub>Automated feature retrieval</h1sub>

When a model service is configured with `feature_sources_per_function`, the service retrieves missing feature columns from the online store before it invokes the model. The application can send the entity keys instead of assembling every feature value.
