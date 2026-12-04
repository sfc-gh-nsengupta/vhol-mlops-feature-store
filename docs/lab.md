# <h1black>Lab — </h1black><h1blue>From Features to a Monitored Model</h1blue>

In this part you work through one notebook from top to bottom. Each step on this page has the same number and heading as a step in the notebook, so you can keep the two side by side. Run the cells in order, one at a time. For each one, this page shows the code, explains what it does and tells you what to expect.

### <h1sub>Step 2.1: Open the Notebook</h1sub>

Your lab files are in a workspace named `vhol-online-feature-store`.

!!! action "Do this"

    1. In Snowsight, go to **Projects > Workspaces**.
    2. Open the workspace menu and select `vhol-online-feature-store`.
    3. Open `notebooks/fraud_feature_store_ml.ipynb`.

**What to expect.** The notebook opens, but it isn't connected to any compute yet. Don't run any cells until you finish Step 2.2.1.

!!! tip "If the workspace isn't listed"

    Check that your role is `ACCOUNTADMIN` in the account menu, then open **Projects > Workspaces** again.

### <h1sub>Step 2.2: Prepare the Notebook</h1sub>

You connect the notebook to a Python environment on Snowflake compute, then start the session that the rest of the notebook uses.

#### 2.2.1 Connect the notebook

Runtime v3.0 includes **`snowflake-ml-python` 2.5.0**, XGBoost and scikit-learn, so there is nothing to install.

!!! action "Do this"

    Select **Connect**. In the **Connect your notebook** dialog, set these two fields, leave the others as they are, then select **Create and connect**.

    | Field | Set it to |
    |---|---|
    | Runtime | **v3.0 · Python 3.12** |
    | Compute pool | `FS_DEMO_NOTEBOOK_POOL` |

    ![The Connect your notebook dialog, showing the runtime list](assets/notebook-service-dialog.png){ width="560" }

**What to expect.** The notebook shows as connected to `FS_DEMO_NOTEBOOK_POOL`. The first connection takes a few minutes while the compute pool starts.

#### 2.2.2 Start the Snowflake session

The cell picks up the session the notebook is connected with and points it at the lab warehouse and database. It also sets the session timezone to UTC, so the Feature Store reads every timestamp the same way it was written.

!!! action "Run the cell under 2.2.2"

    ???+ abstract "The code"

        --8<-- "snippets/nb_03.md"

**What to expect.** The cell prints `Session ready: "ACCOUNTADMIN" / FRAUD_OFS_DEMO_DB` and `snowflake-ml-python 2.5.0`.

!!! tip "If a cell fails after the notebook service restarted"

    A restart clears every variable in the notebook. Run 2.2.2 again, then each cell from the start of the step that failed.

### <h1sub>Step 2.3: Explore the Source Data</h1sub>

Every feature in this lab is computed from three tables in `FRAUD_OFS_DEMO_DB.SOURCE_DATA`:

- `CUSTOMER_PROFILES` has one row per customer, with the account age and credit score.
- `TRANSACTIONS` holds 90 days of card transactions, each with an `IS_FRAUD` label. The history ends a week ago.
- `TRANSACTIONS_NEW_WEEK` holds the most recent week. It is kept out of training, and you score it in Step 2.9 as data the model has never seen.

!!! action "Run the cell under 2.3"

    ???+ abstract "The code"

        --8<-- "snippets/nb_05.md"

**What to expect.** The cell prints 2,000 profiles, 100,000 transactions and 8,000 transactions in the new week. The history has a fraud rate of about 1.9%. Fraud is rare, which shapes how you measure the model in Step 2.7.

### <h1sub>Step 2.4: Create the Feature Store and Entity</h1sub>

The cell connects to the feature store in the `FRAUD_OFS_DEMO_DB.FEATURE_STORE` schema, creating it if it doesn't exist yet. It then registers the `CUSTOMER` entity, with the join key `CUSTOMER_ID`. Every feature in this lab describes a customer, and the Feature Store uses that key to join features onto any table of customer events.

!!! action "Run the cell under 2.4"

    ???+ abstract "The code"

        --8<-- "snippets/nb_07.md"

**What to expect.** The entity list shows `CUSTOMER`, with the join key `CUSTOMER_ID` and the description `A card holder`.

### <h1sub>Step 2.5: Register Feature Views</h1sub>

Each feature view in this step is **Snowflake-managed**: because it sets `refresh_freq`, Snowflake runs it as a [dynamic table](https://docs.snowflake.com/en/user-guide/dynamic-tables/overview) and refreshes it as the source data changes, so no one has to schedule the pipeline.

A feature view's definition is fixed for each version. To change how a feature is computed, you register a new **version** of the view, and models trained on the old version keep a record of exactly what they used. The cells below pass `overwrite=True`, so running them again replaces `V1` with the same definition instead of failing.

#### 2.5.1 Register the customer profile feature view

The profile view passes `ACCOUNT_AGE_DAYS` and `CREDIT_SCORE` from `CUSTOMER_PROFILES` straight through. `timestamp_col="UPDATED_AT"` tells the Feature Store when each value became true, which it needs for the point-in-time join in Step 2.6.

`attach_feature_desc` adds a description to each feature. Descriptions make features easy to find through Snowsight search, so other teams can reuse them without reading the pipeline code.

!!! action "Run the cell under 2.5.1"

    ???+ abstract "The code"

        --8<-- "snippets/nb_09.md"

**What to expect.** The cell prints `Registered: CUSTOMER_PROFILE/V1`.

#### 2.5.2 Register the time-windowed aggregation feature view

Fraud often shows up as a change in recent behavior: a burst of transactions, or spending far above a customer's usual amount. [**Time-windowed aggregation**](https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/advanced-feature-engineering) describes that behavior as rolling metrics over a window of time.

You declare each aggregate with the `Feature` class instead of writing window SQL. This view defines a count and a sum over 24 hours, and an average, a maximum and a sum over 7 days. One more sum uses `offset="7d"`, which shifts the window into the past: `SPEND_PREV_7D` covers the 7 days **before** the last 7 days, so the model can compare this week with last week.

The Feature Store pre-computes partial aggregates over short, fixed intervals, called **tiles**, and combines them for each window. `feature_granularity="1h"` sets the tile size.

!!! action "Run the cell under 2.5.2"

    ???+ abstract "The code"

        --8<-- "snippets/nb_11.md"

**What to expect.** The cell prints `Registered: CUSTOMER_TXN_WINDOWS/V1`.

#### 2.5.3 Look at the feature views

!!! action "Run the cell under 2.5.3"

    ???+ abstract "The code"

        --8<-- "snippets/nb_13.md"

**What to expect.** The list shows `CUSTOMER_PROFILE` and `CUSTOMER_TXN_WINDOWS`, both at version `V1` with a refresh frequency of `1 day`.

**In Snowsight.** Go to **AI & ML > Features** to browse the feature views by entity, with their features and descriptions.

### <h1sub>Step 2.6: Build a Point-in-Time Training Dataset</h1sub>

To train a fraud model, each labelled transaction needs its feature values **as they were at the moment of that transaction**. If you joined today's values instead, the model would learn from information it couldn't have had at the time. This is **data leakage**, and it makes a model look better in training than it is in production.

The Feature Store prevents it. You describe the events you want features for with a **spine**: one row per transaction, with the customer key, the timestamp and the label. For each row, the Feature Store joins the **latest feature value at or before that row's timestamp**.

![A feature value for one entity changes over time. Each labelled event in the spine is joined to the latest feature value at or before its timestamp. A value recorded after an event is never joined to it.](assets/point-in-time.svg)

`generate_dataset` runs that join and saves the result as a [**Dataset**](https://docs.snowflake.com/en/developer-guide/snowflake-ml/dataset): an immutable, versioned snapshot of the training data, which also records the feature views that built it. You can always reproduce exactly what a model was trained on. Each run of this cell creates a new version, named after the time it ran.

The spine also carries `TRANSACTION_AMOUNT` and `IS_RISKY_MERCHANT`, which describe the transaction itself rather than the customer.

!!! action "Run the cell under 2.6"

    ???+ abstract "The code"

        --8<-- "snippets/nb_15.md"

**What to expect.** The cell prints the Dataset name and version, such as `FRAUD_TRAINING_DATA/V20261204_191531`, with 100,000 rows, then five rows with all ten features. Some window features are empty, for customers with no transactions in that window.

### <h1sub>Step 2.7: Compare Models with Experiments</h1sub>

Model building is trial and error: you try settings, compare results and keep the best. [**Experiments**](https://docs.snowflake.com/en/developer-guide/snowflake-ml/experiments) record each attempt as a **run**, with its parameters, its metrics and the model it produced, so you can compare them later.

The Dataset is split into **train** (80%) and **test** (20%) at random, keeping the same fraud rate in both. The new week in `TRANSACTIONS_NEW_WEEK` is the **holdout**: later data that isn't in the Dataset at all.

The cell trains two XGBoost classifiers, a shallow one and a deeper one, each in its own run. A callback logs the parameters and the evaluation metric at every boosting round. After training, the cell logs two test metrics: **AUC**, which measures how well the model ranks fraud above non-fraud, and **average precision**, which focuses on the rare fraud cases. XGBoost handles the empty window features itself.

Each run then registers its model as a new **version** of `FRAUD_MODEL` in the Model Registry.

!!! action "Run the cell under 2.7"

    ???+ abstract "The code"

        --8<-- "snippets/nb_17.md"

**What to expect.** The cell takes about two minutes, most of it registering the two models. It prints one line for each candidate, with a generated version name, its AUC and its average precision, such as `shallow: version AERIAL_PUG_1, AUC 0.99, average precision 0.83`. It ends with a table of both runs, their metrics and their parameters.

**In Snowsight.** Go to **AI & ML > Experiments** and open `FRAUD_DETECTION`. Open a run to see its metric charts, or select both runs and select **Compare** to see them side by side.

### <h1sub>Step 2.8: Promote and Explain the Best Model</h1sub>

Each run in 2.7 registered its model as a version of `FRAUD_MODEL` in the [**Model Registry**](https://docs.snowflake.com/en/developer-guide/snowflake-ml/model-registry/overview). A registered version carries what another team needs to use it safely:

- **Signatures**: the inputs and named outputs of each function. `predict_proba` returns `PROB_LEGIT` and `PROB_FRAUD` instead of anonymous columns.
- **Task**: binary classification, which tells monitoring and evaluation tools how to treat the outputs.
- **Metrics** and a **comment**: how good the version is and which Dataset version it was trained on.

Versions never change once they are logged, and training only adds new ones. The next question is which version applications should use.

#### 2.8.1 Promote the best version

Applications shouldn't hard-code a version name. A **model version alias** gives a stable name to one version at a time, and you can use it anywhere a version name is expected. Promoting a better version then means moving the alias, and everything that refers to the alias picks up the new version without a code change.

![A model holds many immutable versions. An alias points at one version at a time, and inference refers to the alias. When a better version is trained, the alias moves to it.](assets/model-alias.svg)

The cell compares every version of `FRAUD_MODEL` on its test average precision. If a version beats the one that `PRODUCTION` points at, the cell moves `PRODUCTION` to it and makes it the model's **default version**. Otherwise production stays as it is.

!!! action "Run the cell under 2.8.1"

    ???+ abstract "The code"

        --8<-- "snippets/nb_20.md"

**What to expect.** The cell prints `Promoted <version> ..., replacing None`, then `PRODUCTION -> <version>, task TABULAR_BINARY_CLASSIFICATION`. It lists three functions: `EXPLAIN`, `PREDICT` with the output `IS_FRAUD_PRED`, and `PREDICT_PROBA` with `PROB_LEGIT` and `PROB_FRAUD`. The version table shows which version holds the `PRODUCTION` alias. If you run the notebook again and no new version scores higher, the cell prints `Kept <version>` instead.

#### 2.8.2 Explain the model's predictions

A fraud score is only useful if an analyst can see why a transaction was flagged. [**Model explainability**](https://docs.snowflake.com/en/developer-guide/snowflake-ml/model-registry/model-explainability) answers that with **Shapley values**: how much each feature moved a prediction up or down, compared with an average input. The average comes from **background data**, a random sample of 1,000 Dataset rows logged with the model.

The cell runs `explain` on that sample and averages the absolute Shapley values for each feature, which shows the features the model relies on most.

!!! action "Run the cell under 2.8.2"

    ???+ abstract "The code"

        --8<-- "snippets/nb_22.md"

**What to expect.** A table of the ten features, sorted by `MEAN_ABS_SHAP`, from the most important to the least.

### <h1sub>Step 2.9: Score the Holdout Week on a Warehouse</h1sub>

Scoring and monitoring follow the [ML Observability](https://docs.snowflake.com/en/developer-guide/snowflake-ml/model-registry/model-observability) workflow. A model from the Model Registry scores an inference dataset, and its predictions can be explained. The predictions and the inference data are stored as **monitoring logs**, which the model monitor in Step 2.11 observes.

![The ML Observability workflow: the Snowflake Model Registry and an inference dataset feed inference, which can be explained. The predictions and the inference data are written to monitoring logs, which feed observability.](assets/ml-observability-workflow.png)

*Source: [ML Observability](https://docs.snowflake.com/en/developer-guide/snowflake-ml/model-registry/model-observability) documentation.*

#### 2.9.1 Score the holdout week

To score the new week, the model needs the **same features it was trained on, computed the same way**. `load_feature_views_from_dataset` returns the feature view versions recorded in the training Dataset. `retrieve_feature_values` then takes the new transactions as a spine and joins those feature views point-in-time, as `generate_dataset` did for training. `mv.run` scores the result on the warehouse, through the `PRODUCTION` alias.

The cell saves two monitoring logs:

- `FRAUD_BASELINE` is the **test** split, scored by the production model. The model never trained on these rows, so they show what normal looks like.
- `FRAUD_SCORES` is the **holdout** week. It is labelled, so you can also see how the model performs on later data.

A model monitor can't read empty values, so the logs fill empty counts and sums with 0 and leave out the averages and maxima.

!!! action "Run the cell under 2.9.1"

    ???+ abstract "The code"

        --8<-- "snippets/nb_24.md"

**What to expect.** The cell prints the two feature views recorded in the Dataset, `CUSTOMER_PROFILE/V1` and `CUSTOMER_TXN_WINDOWS/V1`, then a summary of each log:

- `FRAUD_BASELINE`: 20,000 rows, a fraud rate of about 1.9% and an average amount of about 165.
- `FRAUD_SCORES`: 8,000 rows, a fraud rate of about 7.2% and an average amount of about 417.

The new week looks very different from the training period, with larger amounts and more fraud, and the average `PROB_FRAUD` rises from about 0.05 to about 0.33. The cell ends with the five highest-scored transactions of the week.

#### 2.9.2 Explain a single flagged transaction

An analyst reviewing one case needs to know why that transaction was flagged. The `explain` function answers it for a single prediction: each Shapley value is how much that feature moved this transaction's score away from an average one.

!!! action "Run the cell under 2.9.2"

    ???+ abstract "The code"

        --8<-- "snippets/nb_26.md"

**What to expect.** A table for the highest-scored transaction of the week, with each feature's value and its Shapley value, sorted by size. The features at the top are the reasons the transaction was flagged.

### <h1sub>Step 2.10: Trace the Lineage</h1sub>

When a model behaves unexpectedly, the first question is what it was trained on. [**ML Lineage**](https://docs.snowflake.com/en/developer-guide/snowflake-ml/ml-lineage) records the links between ML objects automatically as you work: source tables feed feature views, feature views feed Datasets, and Datasets feed models.

![ML Lineage tracks the flow of data from source tables, views and stages through feature views and Datasets to models and the services that deploy them.](assets/ml-lineage-pipeline.png)

*Source: [ML Lineage](https://docs.snowflake.com/en/developer-guide/snowflake-ml/ml-lineage) documentation.*

The cell calls [`GET_LINEAGE`](https://docs.snowflake.com/en/sql-reference/functions/get_lineage-snowflake-core) on the production version of `FRAUD_MODEL` and walks up to three steps upstream.

!!! action "Run the cell under 2.10"

    ???+ abstract "The code"

        --8<-- "snippets/nb_28.md"

**What to expect.** Three distances, each one step further upstream:

| Distance | What it shows |
|---|---|
| 1 | The model comes from the Dataset `FRAUD_TRAINING_DATA` and from its experiment run. |
| 2 | The Dataset comes from the feature views `CUSTOMER_PROFILE$V1` and `CUSTOMER_TXN_WINDOWS$V1`, and from the `TRANSACTIONS` table that supplied the spine. |
| 3 | The feature views come from the source tables `CUSTOMER_PROFILES` and `TRANSACTIONS`. |

**In Snowsight.** Go to **AI & ML > Models**, open `FRAUD_MODEL`, then the version that holds the `PRODUCTION` alias, and select the **Lineage** tab.

### <h1sub>Step 2.11: Monitor the Model for Drift</h1sub>

A model is trained on one period and used on the next. When the data shifts, for example to larger amounts or a different merchant mix, the model's scores can stop meaning what they did. A [**model monitor**](https://docs.snowflake.com/en/developer-guide/snowflake-ml/model-registry/model-observability) watches one model version. It compares a monitoring log against a **baseline** and reports the difference as **drift**, for each feature and for the predictions. When the log also holds the actual labels, it reports **performance** as well.

#### 2.11.1 Create the model monitor

The monitor watches the holdout week in `FRAUD_SCORES` against the baseline in `FRAUD_BASELINE`, for the version `PRODUCTION` points at. Its settings tell it how to read the log:

| Setting | Value | What it means |
|---|---|---|
| `TIMESTAMP_COLUMN` | `TRANSACTION_TS` | When each prediction was made |
| `ID_COLUMNS` | `TRANSACTION_ID` | What identifies each row |
| `PREDICTION_SCORE_COLUMNS` | `PROB_FRAUD` | The model's output |
| `ACTUAL_CLASS_COLUMNS` | `IS_FRAUD` | The true label, for performance metrics |
| `AGGREGATION_WINDOW` | `1 day` | The time granularity of the metrics |
| `REFRESH_INTERVAL` | `1 day` | How often the monitor reads new rows from the log |

The other columns in the log are monitored as features.

!!! action "Run the cell under 2.11.1"

    ???+ abstract "The code"

        --8<-- "snippets/nb_30.md"

**What to expect.** The cell prints `Model monitor FRAUD_MODEL_MONITOR created for version <version>`. The aggregation status shows `ACTIVE` for both `SOURCE_AGGREGATED` and `ACCURACY_AGGREGATED`, and the monitored columns list the eight features in the log.

#### 2.11.2 Query the drift

[`MODEL_MONITOR_DRIFT_METRIC`](https://docs.snowflake.com/en/sql-reference/functions/model-monitor-drift-metric) returns one drift value per day for a column. **Difference of means** is the easiest to read: how far that day's average is from the baseline average.

!!! action "Run the cell under 2.11.2"

    ???+ abstract "The code"

        --8<-- "snippets/nb_32.md"

**What to expect.** Two tables, one row per day of the holdout week. The drift in `PROB_FRAUD` is about +0.3 every day: the model flags far more transactions than it did in the baseline period. The drift in `TRANSACTION_AMOUNT` is about +250, which explains why.

#### 2.11.3 Query the performance

Drift tells you the data has changed. It doesn't tell you whether the model got worse. Because the log also holds the actual label, [`MODEL_MONITOR_PERFORMANCE_METRIC`](https://docs.snowflake.com/en/sql-reference/functions/model-monitor-performance-metric) can compute the daily **ROC AUC** from the predicted score and the actual class. In production, labels arrive later, as cases are confirmed, and the monitor picks them up on its next refresh.

!!! action "Run the cell under 2.11.3"

    ???+ abstract "The code"

        --8<-- "snippets/nb_34.md"

**What to expect.** One row per day, with a ROC AUC of about 0.97 and the number of transactions it used. Despite the drift, the model still separates fraud from non-fraud well on the new week.

**In Snowsight.** Go to **AI & ML > Models**, open `FRAUD_MODEL` and select `FRAUD_MODEL_MONITOR` in the **Monitors** list. The dashboard shows the drift and performance metrics as charts over time.

[Next: Clean up](clean-up.md){ .md-button .md-button--primary }
