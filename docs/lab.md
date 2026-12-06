# <h1black>Lab — </h1black><h1blue>From Features to a Monitored Model</h1blue>

In this part you work through one notebook from top to bottom. Each step on this page has the same number and heading as a step in the notebook, so you can keep the two side by side. Run the cells in order, one at a time. For each one, this page shows the code, explains what it does and tells you what to expect.

### <h1sub>Step 2.1: Open the Notebook</h1sub>

Your lab files are in a workspace named `vhol-mlops-feature-store`.

!!! action "Do this"

    1. In Snowsight, go to **Projects > Workspaces**.
    2. Open the workspace menu and select `vhol-mlops-feature-store`.
    3. Open `notebooks/fraud_feature_store_ml.ipynb`.

**What to expect.** The notebook opens, but it isn't connected to any compute yet. Don't run any cells until you finish Step 2.2.1.

!!! tip "If the workspace isn't listed"

    Check that your role is `ACCOUNTADMIN` in the account menu, then open **Projects > Workspaces** again.

### <h1sub>Step 2.2: Prepare the Notebook</h1sub>

You connect the notebook to a Python environment on Snowflake compute, then start the session that the rest of the notebook uses.

#### 2.2.1 Connect the notebook

The notebook runs on a small compute node in your account. The default runtime already includes `snowflake-ml-python`, XGBoost, scikit-learn and the charting libraries the notebook uses, so **there is nothing to install**.

!!! action "Do this"

    1. Select **Connect**. The **Connect your notebook** dialog opens.
    2. Check that **Runtime** shows **v3.1 · Python 3.12** and **Artifact repositories** shows `SNOWFLAKE.SNOWPARK.PYPI_SHARED_REPOSITORY`.
    3. Open **Service settings** and set **Idle timeout** to **1 hour**. **This is the only field you change.** It stops the notebook an hour after you finish, instead of leaving it running for a day.
    4. Select **Create and connect**.

    ![The Connect your notebook dialog with Service settings open. The Idle timeout field, set to 1 hour, is outlined in red.](assets/notebook-service-dialog.png){ width="560" }

**What to expect.** The notebook shows as connected. The first connection takes a few minutes while the compute starts.

#### 2.2.2 Start the Snowflake session

The cell picks up the session the notebook is connected with and points it at the lab warehouse and database.

!!! action "Run the cell under 2.2.2"

    ??? abstract "The code"

        --8<-- "snippets/nb_03.md"

**What to expect.** The cell prints `Session ready: "ACCOUNTADMIN" / FRAUD_OFS_DEMO_DB` and the `snowflake-ml-python` version of the runtime.

!!! tip "If a cell fails after the notebook service restarted"

    A restart clears every variable in the notebook. Run 2.2.2 again, then each cell from the start of the step that failed.

### <h1sub>Step 2.3: Explore the Source Data</h1sub>

??? info "Where this step fits in the MLOps flow"

    ![The MLOps architecture from the Welcome page. Explore the data is highlighted. Parts from earlier steps are faded blue, and later or uncovered parts are grey.](assets/flow-2-3.svg)

Every feature in this lab is computed from two tables in `FRAUD_OFS_DEMO_DB.SOURCE_DATA`:

- `CUSTOMER_PROFILES` has one row per customer, with the account age and credit score.
- `TRANSACTIONS` holds card transactions from 1 September to 6 December 2026, each with an `IS_FRAUD` label.

The lab uses the transactions up to 29 November for training and testing, and the last week, from 30 November, as the holdout for prediction.

!!! action "Run the cell under 2.3"

    ??? abstract "The code"

        --8<-- "snippets/nb_05.md"

**What to expect.** The cell prints the number of customer profiles, then one row each for the training period and the holdout week, with the number of transactions, the fraud rate, the average amount and the first and last dates. Fraud is rare, which shapes how you measure the model in Step 2.7.

### <h1sub>Step 2.4: Create the Feature Store and Entity</h1sub>

??? info "Where this step fits in the MLOps flow"

    ![The MLOps architecture from the Welcome page. The Feature Store is highlighted. Parts from earlier steps are faded blue, and later or uncovered parts are grey.](assets/flow-2-5.svg)

The cell connects to the feature store in the `FRAUD_OFS_DEMO_DB.FEATURE_STORE` schema, creating it if it doesn't exist yet. It then registers the `CUSTOMER` entity, with the join key `CUSTOMER_ID`. Every feature in this lab describes a customer, and the Feature Store uses that key to join features onto any table of customer events.

!!! action "Run the cell under 2.4"

    ??? abstract "The code"

        --8<-- "snippets/nb_07.md"

**What to expect.** The entity list shows `CUSTOMER`, with the join key `CUSTOMER_ID` and the description `A card holder`.

### <h1sub>Step 2.5: Register Feature Views</h1sub>

Each feature view in this step is **Snowflake-managed**: because it sets `refresh_freq`, Snowflake runs it as a [dynamic table](https://docs.snowflake.com/en/user-guide/dynamic-tables/overview) and refreshes it as the source data changes, so no one has to schedule the pipeline.

A feature view's definition is fixed for each version. To change how a feature is computed, you register a new **version** of the view, and models trained on the old version keep a record of exactly what they used. The cells below pass `overwrite=True`, so running them again replaces `V1` with the same definition instead of failing.

#### 2.5.1 Register the customer profile feature view

The profile view passes `ACCOUNT_AGE_DAYS` and `CREDIT_SCORE` from `CUSTOMER_PROFILES` straight through. `timestamp_col="UPDATED_AT"` tells the Feature Store when each value became true, which it needs for the point-in-time join in Step 2.6.

`attach_feature_desc` adds a description to each feature. Descriptions make features easy to find through Snowsight search, so other teams can reuse them without reading the pipeline code.

!!! action "Run the cell under 2.5.1"

    ??? abstract "The code"

        --8<-- "snippets/nb_09.md"

**What to expect.** The cell prints `Registered: CUSTOMER_PROFILE/V1`.

#### 2.5.2 Register the time-windowed aggregation feature view

Fraud often shows up as a change in recent behavior: a burst of transactions, or spending far above a customer's usual amount. [**Time-windowed aggregation**](https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/advanced-feature-engineering) describes that behavior as rolling metrics over a window of time.

You declare each aggregate with the `Feature` class instead of writing window SQL. This view defines a count and a sum over 24 hours, and an average, a maximum and a sum over 7 days. One more sum uses `offset="7d"`, which shifts the window into the past: `SPEND_PREV_7D` covers the 7 days **before** the last 7 days, so the model can compare this week with last week.

The Feature Store pre-computes partial aggregates over short, fixed intervals, called **tiles**, and combines them for each window. `feature_granularity="1h"` sets the tile size.

!!! action "Run the cell under 2.5.2"

    ??? abstract "The code"

        --8<-- "snippets/nb_11.md"

**What to expect.** The cell prints `Registered: CUSTOMER_TXN_WINDOWS/V1`.

#### 2.5.3 Look at the feature views

!!! action "Run the cell under 2.5.3"

    ??? abstract "The code"

        --8<-- "snippets/nb_13.md"

**What to expect.** The list shows `CUSTOMER_PROFILE` and `CUSTOMER_TXN_WINDOWS`, both at version `V1` with a refresh frequency of `1 day`.

**In Snowsight.** Go to **AI & ML > Features** to browse the feature views by entity, with their features and descriptions.

### <h1sub>Step 2.6: Build a Point-in-Time Training Dataset</h1sub>

??? info "Where this step fits in the MLOps flow"

    ![The MLOps architecture from the Welcome page. Build a Dataset is highlighted. Parts from earlier steps are faded blue, and later or uncovered parts are grey.](assets/flow-2-6.svg)

There's one trap to avoid when you build training data. Each row is a transaction from the past. It should only use what you could have known **at the moment that transaction happened**. If a row picks up a value recorded later, the model gets to peek at the future. That's **data leakage**. It makes a model look far better in training than it will ever be in production. Training data that avoids it is **point-in-time correct**.

The Feature Store takes care of this when it builds your training dataset. You start with a **spine**: the list of events you want to train on. Here, that's one row per transaction, with the customer, the time, the label and details such as the amount. `generate_dataset` then adds the features to every row, **using the latest value of each feature at or before that row's time**. Under the hood, this is an ASOF join. The result shows **every feature as it was when the transaction happened**.

The picture shows this for one customer. Features change at different speeds. Spend in the last 24 hours moves with every purchase, while a credit score barely changes. The training row takes a slice through all of them at the moment of the transaction, and nothing after it.

![Three timelines for one customer. The credit score changes rarely: 720, then lowered to 410 after a fraud is confirmed. Spend in the last 24 hours changes all the time. Transactions are dots, one moment each: the spine. A vertical line marks one transaction, on 12 November at 14:05, and everything after it is fogged as the future. Where the line crosses each timeline gives that feature's value, and together they form the training row: amount 2,300, risky merchant, spend 450, credit score 720, IS_FRAUD 1. Using 410, a value from after the moment, would be data leakage.](assets/point-in-time.svg)

`generate_dataset` runs that join and saves the result as a [**Dataset**](https://docs.snowflake.com/en/developer-guide/snowflake-ml/dataset): an **immutable, versioned snapshot** of the training data that also records the feature views that built it, so you can **always reproduce exactly what a model was trained on**. Each run of this cell creates a new version, named after the time it ran.

![The first stage of the lifecycle: an immutable, versioned Dataset. Version 2 is the newest.](assets/lifecycle-1.svg)

The cell then prepares the model's inputs from the Dataset: a window with no transactions becomes 0, and every feature is read as a decimal number. **Training, scoring and monitoring all use these same inputs.**

!!! action "Run the cell under 2.6"

    ??? abstract "The code"

        --8<-- "snippets/nb_15.md"

**What to expect.** The cell prints the Dataset name and its new version, named after the time it ran, and the number of rows. It then shows five rows with all ten features.

### <h1sub>Step 2.7: Compare Models with Experiments</h1sub>

??? info "Where this step fits in the MLOps flow"

    ![The MLOps architecture from the Welcome page. Train and compare models, Train and Evaluate are highlighted. Parts from earlier steps are faded blue, and later or uncovered parts are grey.](assets/flow-2-7.svg)

To find the best model, you **train several candidates and compare them** on the same test data. [**Experiments**](https://docs.snowflake.com/en/developer-guide/snowflake-ml/experiments) record each candidate as a **run**, with its settings, its scores and the model it produced, so you can **compare the runs side by side** in Snowflake. Each run also logs its model as a new **version** in the Model Registry.

![The Dataset version trains two experiment runs. Each run logs its model as an immutable model version.](assets/lifecycle-2.svg)

The cell does this in four parts:

- **Split the data.** The Dataset is split into **train** and **test** rows. The model learns from the train rows and is scored on the test rows, which it has never seen. The holdout week is kept out entirely and scored in Step 2.9, to see how the model does on later data.
- **Train two candidates.** There is no single model that is best for every problem, so the way to find a good one is to try several. In practice this is done with a hyperparameter search that tries many combinations of settings. Here you train two XGBoost models with two sets of hyperparameters, each in its own run.
- **Record each run.** Each run records its hyperparameters and how well its model did on the test rows. Fraud is rare, so plain accuracy is misleading: a model that calls everything legitimate is almost always right. The runs use two measures that look at the fraud cases instead:
    - **ROC AUC**: how well the model ranks fraud above legitimate transactions.
    - **Average precision**: how many of the transactions the model flags are really fraud. It is the stricter of the two when fraud is rare, so Step 2.8 uses it to choose the production version.
- **Register each model.** Each run logs its model as a new version of `FRAUD_MODEL` in the Model Registry. ML Lineage links the version to the Dataset version it was trained on and to its run, so you can always trace a model back to its data and its experiment.

!!! action "Run the cell under 2.7"

    ??? abstract "The code"

        --8<-- "snippets/nb_17.md"

**What to expect.** The cell takes a couple of minutes, most of it registering the two models. It prints one line for each candidate, with its generated version name, its ROC AUC and its average precision. It ends with a table of both runs, their metrics and their settings.

**In Snowsight.** Go to **AI & ML > Experiments** and open `FRAUD_DETECTION`. Open a run to see its metric charts, or select both runs and select **Compare** to see them side by side.

### <h1sub>Step 2.8: Promote and Explain the Best Model</h1sub>

??? info "Where this step fits in the MLOps flow"

    ![The MLOps architecture from the Welcome page. Validate, the Model Registry and Explain models are highlighted. Parts from earlier steps are faded blue, and later or uncovered parts are grey.](assets/flow-2-8.svg)

Both runs in 2.7 registered their model as a version of `FRAUD_MODEL` in the [**Model Registry**](https://docs.snowflake.com/en/developer-guide/snowflake-ml/model-registry/overview). Each version carries what another team needs to **use it safely**:

- **Signatures**: the inputs and named outputs of each function. `predict_proba` returns `PROB_LEGIT` and `PROB_FRAUD`.
- **Task**: binary classification, which tells monitoring and evaluation tools how to treat the outputs.
- **Metrics** and a **comment**: how good the version is and which Dataset version it was trained on.

Versions never change once they're logged. So the question is: **which version should applications use?**

#### 2.8.1 Promote the best version

Applications shouldn't hard-code a version name. Instead they use a **model version alias**: a stable name that points at one version at a time. Promoting a better version then just means **moving the alias**, and everything that uses it picks up the new version **without a code change**.

![A PRODUCTION alias points at model version B. The alias moves only to a better version.](assets/lifecycle-3.svg)

The cell compares every version of `FRAUD_MODEL` on its test average precision. **If a version beats the one `PRODUCTION` points at**, the cell moves `PRODUCTION` to it and makes it the model's **default version**. Otherwise production stays as it is.

!!! action "Run the cell under 2.8.1"

    ??? abstract "The code"

        --8<-- "snippets/nb_20.md"

**What to expect.**

- `Promoted <version> ..., replacing None`. If you run the notebook again and no new version scores higher, it prints `Kept <version>` instead.
- `PRODUCTION -> <version>, task TABULAR_BINARY_CLASSIFICATION`.
- Three functions: `EXPLAIN`, `PREDICT` with the output `IS_FRAUD_PRED`, and `PREDICT_PROBA` with `PROB_LEGIT` and `PROB_FRAUD`.
- A version table showing which version holds the `PRODUCTION` alias.

#### 2.8.2 Explain the model's predictions

A fraud score is only useful if an analyst can see **why a transaction was flagged**. [**Model explainability**](https://docs.snowflake.com/en/developer-guide/snowflake-ml/model-registry/model-explainability) answers that with **Shapley values**: for each prediction, how much each feature contributed compared with an average input. The contributions add up to the difference between this prediction and the average one. The average comes from **background data**: a sample of training rows logged with each model version in Step 2.7.

The cell explains every transaction in that sample and plots them together, so you see **which features the model relies on** across many transactions, not just one.

!!! action "Run the cell under 2.8.2"

    ??? abstract "The code"

        --8<-- "snippets/nb_22.md"

**What to expect.** A beeswarm plot with one row per feature, the most important at the top. Each dot is one transaction: its position is how far that feature pushed the score, toward fraud on the right and toward legitimate on the left. Its colour is the feature's value, from low (blue) to high (red). For example, red dots on the right of a row mean high values of that feature push toward fraud.

### <h1sub>Step 2.9: Score the Holdout Week on a Warehouse</h1sub>

??? info "Where this step fits in the MLOps flow"

    ![The MLOps architecture from the Welcome page. Serve predictions and Applications are highlighted. Parts from earlier steps are faded blue, and later or uncovered parts are grey.](assets/flow-2-9.svg)

Now the model goes to work. You score the holdout week **through the `PRODUCTION` alias**, and save the inputs and scores as **monitoring logs** that the model monitor in Step 2.11 will watch.

![Batch scoring reads the model through the PRODUCTION alias, not a version name.](assets/lifecycle-4.svg)

??? info "Learn more: the ML Observability workflow"

    In [ML Observability](https://docs.snowflake.com/en/developer-guide/snowflake-ml/model-registry/model-observability), a model from the Model Registry scores an inference dataset, and its predictions can be explained. The predictions and the inference data are stored as monitoring logs, which a model monitor observes.

    ![The ML Observability workflow: the Snowflake Model Registry and an inference dataset feed inference, which can be explained. The predictions and the inference data are written to monitoring logs, which feed observability.](assets/ml-observability-workflow.png)

    *Source: [ML Observability](https://docs.snowflake.com/en/developer-guide/snowflake-ml/model-registry/model-observability) documentation.*

#### 2.9.1 Score the holdout week

To score the holdout week, the model needs the **same features it was trained on, computed the same way**. `load_feature_views_from_dataset` returns the feature view versions recorded in the training Dataset. `retrieve_feature_values` then joins those feature views onto the holdout transactions **point-in-time, just as `generate_dataset` did for training**. `mv.run` scores the result on the warehouse, through the `PRODUCTION` alias.

The cell saves two monitoring logs:

- `FRAUD_BASELINE` is the **test** split, scored by the production model. The model never trained on these rows, and they come from the same period as the training data, so they show the model's normal inputs and scores. The monitor in Step 2.11 compares the holdout week against them.
- `FRAUD_SCORES` is the **holdout** week. It is labelled, so you can also see how the model performs on later data.

Each log holds the ten features, the score `PROB_FRAUD` and the label `IS_FRAUD`.

!!! action "Run the cell under 2.9.1"

    ??? abstract "The code"

        --8<-- "snippets/nb_24.md"

**What to expect.** The cell prints the two feature views recorded in the Dataset, `CUSTOMER_PROFILE/V1` and `CUSTOMER_TXN_WINDOWS/V1`, then a summary of each log:

- `FRAUD_BASELINE`: the rows, fraud rate and average amount of the test split.
- `FRAUD_SCORES`: the same for the holdout week.

Compare the two. The holdout week has larger amounts and more fraud than the training period, and the model's average `PROB_FRAUD` is much higher. The cell ends with the five highest-scored transactions of the week.

#### 2.9.2 Explain a single flagged transaction

An analyst reviewing one case needs to know **why that transaction was flagged**. The cell uses the same `explain` function as 2.8.2, this time **for a single transaction and in SQL**, through the `PRODUCTION` alias, as any SQL user or dashboard could.

!!! action "Run the cell under 2.9.2"

    ??? abstract "The code"

        --8<-- "snippets/nb_26.md"

**What to expect.** A bar chart for the highest-scored transaction of the week. Each bar is one feature, labelled with its value in this transaction and sorted by size. Bars to the right are the reasons the transaction was flagged; bars to the left held its score down.

### <h1sub>Step 2.10: Trace the Lineage</h1sub>

??? info "Where this step fits in the MLOps flow"

    ![The MLOps architecture from the Welcome page. Lineage and run history is highlighted. Parts from earlier steps are faded blue, and later or uncovered parts are grey.](assets/flow-2-10.svg)

![ML Lineage runs under every step, linking the Dataset version, the run, the model version and its consumers.](assets/lifecycle-5.svg)

When a model behaves unexpectedly, the first question is **what it was trained on**. [**ML Lineage**](https://docs.snowflake.com/en/developer-guide/snowflake-ml/ml-lineage) **records the links between ML objects automatically** as you work: source tables feed feature views, feature views feed Datasets, and Datasets feed models.

??? info "Learn more: how ML Lineage tracks data"

    ![ML Lineage tracks the flow of data from source tables, views and stages through feature views and Datasets to models and the services that deploy them.](assets/ml-lineage-pipeline.png)

    *Source: [ML Lineage](https://docs.snowflake.com/en/developer-guide/snowflake-ml/ml-lineage) documentation.*

The cell calls [`GET_LINEAGE`](https://docs.snowflake.com/en/sql-reference/functions/get_lineage-snowflake-core) on the production version of `FRAUD_MODEL` and walks up to three steps upstream.

!!! action "Run the cell under 2.10"

    ??? abstract "The code"

        --8<-- "snippets/nb_28.md"

**What to expect.** Three distances, each one step further upstream:

| Distance | What it shows |
|---|---|
| 1 | The model comes from the Dataset `FRAUD_TRAINING_DATA` and from its experiment run. |
| 2 | The Dataset comes from the feature views `CUSTOMER_PROFILE$V1` and `CUSTOMER_TXN_WINDOWS$V1`, and from the `TRANSACTIONS` table that supplied the spine. |
| 3 | The feature views come from the source tables `CUSTOMER_PROFILES` and `TRANSACTIONS`. |

**In Snowsight.** Go to **AI & ML > Models**, open `FRAUD_MODEL`, then the version that holds the `PRODUCTION` alias, and select the **Lineage** tab.

### <h1sub>Step 2.11: Monitor the Model for Drift</h1sub>

??? info "Where this step fits in the MLOps flow"

    ![The MLOps architecture from the Welcome page. Monitor drift and performance is highlighted. Parts from earlier steps are faded blue, and later or uncovered parts are grey.](assets/flow-2-11.svg)

A model is trained on one period and used on the next, and the world doesn't stand still. The true labels often arrive weeks later, so **the first warning is usually a change in the inputs or the scores**.

A [**model monitor**](https://docs.snowflake.com/en/developer-guide/snowflake-ml/model-registry/model-observability) watches one model version. It **compares a monitoring log against a baseline** and reports the difference as **drift**, for each feature and for the predictions. When the log also holds the actual labels, it reports **performance** too.

![The complete lifecycle: the model monitor watches the production version through the alias, next to batch scoring.](assets/lifecycle-6.svg)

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

    ??? abstract "The code"

        --8<-- "snippets/nb_30.md"

**What to expect.** The cell prints `Model monitor FRAUD_MODEL_MONITOR created for version <version>`. The aggregation status shows `ACTIVE` for both `SOURCE_AGGREGATED` and `ACCURACY_AGGREGATED`, and the monitored columns list the ten features in the log.

#### 2.11.2 Query the drift

[`MODEL_MONITOR_DRIFT_METRIC`](https://docs.snowflake.com/en/sql-reference/functions/model-monitor-drift-metric) returns one drift value per day for a column. The cell uses **difference of means**: that day's average minus the baseline average. It is in the column's own units, so it is easy to read. The function also offers Jensen-Shannon distance, Wasserstein distance and the population stability index.

!!! action "Run the cell under 2.11.2"

    ??? abstract "The code"

        --8<-- "snippets/nb_32.md"

**What to expect.** Two tables, one row per day of the holdout week. The drift in `PROB_FRAUD` is positive every day: the model gives higher fraud scores than in the baseline period. The drift in `TRANSACTION_AMOUNT` is positive too: the transactions themselves are larger.

#### 2.11.3 Query the performance

**Drift tells you the data has changed. It doesn't tell you whether the model got worse.** Because the log also holds the actual label, [`MODEL_MONITOR_PERFORMANCE_METRIC`](https://docs.snowflake.com/en/sql-reference/functions/model-monitor-performance-metric) can compute the daily **ROC AUC** from the predicted score and the actual class. In production, labels arrive later, as cases are confirmed, and the monitor picks them up on its next refresh.

!!! action "Run the cell under 2.11.3"

    ??? abstract "The code"

        --8<-- "snippets/nb_34.md"

**What to expect.** One row per day, with the day's ROC AUC and the number of transactions it used. The model still ranks fraud above legitimate transactions well despite the drift. Ranking isn't everything, though: if the scores rise across the board, a fixed alert cut-off flags more transactions, so the cut-off needs to be reviewed when the data changes.

**In Snowsight.** Go to **AI & ML > Models**, open `FRAUD_MODEL` and select `FRAUD_MODEL_MONITOR` in the **Monitors** list. The dashboard shows the drift and performance metrics as charts over time.

[Next: Clean up](clean-up.md){ .md-button .md-button--primary }
