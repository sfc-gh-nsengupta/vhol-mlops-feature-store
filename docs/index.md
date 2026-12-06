# <h0black>MLOps with the </h0black><h0blue>Snowflake Feature Store</h0blue>

Learn how to build, deploy and monitor machine learning models in Snowflake. You'll create features with the Snowflake Feature Store, track and compare models with Experiments, manage them in the Model Registry, and monitor them in production with ML Observability. This is a Level 200 hands-on lab for Snowflake Dev Day APAC.

### <h1sub>MLOps on Snowflake</h1sub>

When you train a machine learning model, getting it to perform well in a controlled environment is usually **just the starting point**. **The real value comes when the model runs in production**, and that is where most of the engineering rigour and thought needs to go. How do you **keep its data fresh**? How do you **know exactly what it was trained on**? How do you **release a better version** without breaking the applications that depend on it? And how do you **notice when the model quietly stops performing**?

That is what **MLOps** is about. It's the set of practices that makes machine learning **repeatable, governed and scalable in production**. In a mature setup, you can **trace every model version** back to the code, data, features and evaluation results that produced it. A new version only reaches production after it **passes automated checks and someone approves it**. And once it's there, you can **watch it, reproduce it, and roll it back** if you need to.

Most teams don't get there in one step. They start by **training models by hand** in notebooks, then **automate the training pipeline** so it retrains on a schedule, and finally **automate how new versions are released**: tested, approved and deployed, just like application code.

Here is what that looks like on Snowflake. At the top, data scientists **explore data and experiment** with models. Below the line, **the same steps run in production**: a pipeline builds a Dataset from the Feature Store, trains and checks a new model, and registers it. The **Model Registry serves the approved version** to applications, and a **monitor watches its predictions**. When the monitor spots a problem, or the schedule says it's time, **the pipeline retrains and the loop starts again**.

**The parts in blue are the ones you'll use in this lab.** You'll run each of them yourself, by hand, so you can see what they do. As your setup matures, **a task graph and a CI/CD pipeline run the same steps for you**.

![An MLOps architecture on Snowflake. In development, you explore the data in Notebooks, train and compare models with Experiments, and explain them with Explainability; the code then goes to Git and CI/CD. In production, the Feature Store feeds a training pipeline run by a task graph: build a Dataset, train, evaluate and validate. The model goes to the Model Registry, which serves predictions to applications, and ML Observability monitors drift and performance and triggers retraining. ML Lineage records every run. The parts used in this lab are highlighted in blue.](assets/mlops-architecture.svg)

??? info "See the multi-environment reference architecture"

    In a real deployment, each step runs in its own environment. Data scientists experiment in `DEV`, CI/CD trains and checks candidate models in `STAGE`, and only an approved version reaches `PROD`, where it serves predictions and is monitored. Every environment has its own database, Feature Store and Model Registry, under one set of governance controls. The parts you'll use in this lab are in blue.

    ![The MLOps reference architecture on Snowflake. Git and CI/CD deploy to DEV, STAGE and PROD environments. DEV has notebooks, the Feature Store and Experiments. STAGE trains, gates and registers candidate models. PROD promotes the approved model, scores in batch or in real time, and monitors the model. Governance covers roles, sign-in, approval gates, and lineage and audit. The parts used in this lab are highlighted in blue.](assets/mlops-reference-architecture.svg)

    *Adapted from the [MLOps on Snowflake](https://docs.snowflake.com/en/developer-guide/snowflake-ml/mlops) documentation.*

??? info "See where this fits in the Snowflake ML platform"

    Snowflake ML covers the whole machine learning lifecycle, from developing and training models to deploying, serving and monitoring them. The boxes mark the parts you'll use in this lab.

    ![The Snowflake ML platform. Data comes in as batch data, streams or any model. Cortex Code, Snowflake Notebooks and external IDEs sit on top of five groups of capabilities: Develop and Iterate, Orchestrate and Automate, Manage, Deploy and Serve, and Monitor. They run on Container Runtime and ML-optimized warehouses, and serve apps, dashboards and APIs. This lab uses batch data, Snowflake Notebooks, Develop and Iterate, Manage, Monitor, Container Runtime and the warehouse.](assets/snowflake-ml-overview.svg)

    *Source: Snowflake ML documentation.*

Notice where everything starts: **the Feature Store**. Training reads features, scoring reads the same features, and monitoring watches them. **If the features are wrong, everything downstream is wrong too**, which is why this lab starts there.

### <h1sub>The Feature Store</h1sub>

**Features** are the inputs a machine learning model learns from. Some columns in your data can be used as features just as they are. Others become far more useful once you transform them, for example by turning a list of transactions into "how much did this customer spend in the last 24 hours?". **Feature engineering** is the work of deciding which features your models need and how to derive them from the raw data.

A **feature store** gives those features a home. Instead of every team writing its own version of the same transformation, you **define it once in a central place, and everyone reuses it**. The feature store also keeps the features up to date as new data arrives, so models always get **correct, consistent and fresh values from a single source of truth**.

Feature stores are a silent workhorse of a mature MLOps setup. They are essential to how teams take ML from a handful of models to many models running reliably in production. If you build ML systems, some of the problems below will sound familiar. The right column shows how the Snowflake Feature Store solves each one.

| Without a feature store | With the Snowflake Feature Store |
|---|---|
| **Rebuilt features.** One team builds a feature, another team needs the same thing a month later, and because nobody can find the first version, it gets built again with slightly different logic. | **Reuse.** Feature views and their features are searchable in Snowsight, so teams can find and reuse features instead of rebuilding them. |
| **Stale features.** Backfill and refresh jobs need constant attention, and a missed run means stale features in production. | **Managed refresh.** Snowflake-managed feature views refresh automatically and incrementally as new data arrives. |
| **Leaked data.** A training set quietly leaks future data, and you only find out once the model underperforms in production. | **Point-in-time correctness.** Training data is built with point-in-time correct features, using ASOF JOIN, so no example sees values from its future. |
| **Silent changes.** Someone changes the logic behind a feature, the models that depend on it start behaving differently, and you spend the next week tracking down every pipeline and model it touched. | **Versioning and lineage.** You change a feature by registering a new version of its feature view, so models keep using the version they were trained on. ML Lineage shows every Dataset and model that depends on a feature view, so you know what a change will affect before you make it. |
| **Training-serving skew.** The data scientist computes a feature one way in the training notebook, and the production pipeline computes it slightly differently. The model receives different inputs from the ones it was trained on, and its predictions get worse without any error. | **Consistency.** Training and inference read the same feature definitions, so the model receives the same inputs in production as in training. |

You'll see every one of these in the lab.

Here's how the Snowflake Feature Store fits into a machine learning pipeline:

![The Snowflake Feature Store workflow: batch and streaming data sources feed feature definitions, which Snowflake refreshes continuously and incrementally into a feature table. The feature table provides training datasets for feature engineering and model training, and inference datasets for batch predictions.](assets/feature-store-managed-feature-view.png)

- **Raw data comes in**, either in batches from tables and views or as a stream.
- **The features you define** transform that raw data into a **feature table**, which Snowflake keeps refreshed for you.
- From the feature table you build **training datasets** to train your models, and you **enrich new data with the same features** when the model makes predictions.

In Snowflake, **a feature store is simply a schema**. Inside it, you work with three kinds of object:

- **Entity.** The thing your features describe. In this lab it's a customer, the `CUSTOMER` entity, identified by `CUSTOMER_ID`.
- **Feature view.** A pipeline, written in Python or SQL, that turns raw data into a set of related features. All the features in a view refresh together.
- **Dataset.** A snapshot of training data that never changes once it's created, and gets a new version each time you build it. Because it remembers which feature views built it, you can always reproduce exactly what a model was trained on.

### <h1sub>What You'll Learn</h1sub>

[Snowflake ML](https://docs.snowflake.com/en/developer-guide/snowflake-ml/overview) brings everything you need for end-to-end machine learning into one platform, right next to your governed data. In this lab you'll build, deploy and monitor a fraud detection model, and along the way you'll use a Snowflake ML capability at every step:

| Step | Snowflake ML capability | What you do in this lab |
|---|---|---|
| **Features** | **Feature Store**: an integrated solution for defining, managing, storing and discovering ML features derived from your data. | Define a customer profile feature view and a rolling transaction aggregates feature view, then build a point-in-time correct training Dataset from them. |
| **Experiment** | **Experiments**: record the results of your model training, and help you select the best model for production. | Train two candidate models and compare their runs. |
| **Promote** | **Model Registry**: logs and manages all your ML models. An alias marks the version in production. | Log each model with signatures and metrics, and point a `PRODUCTION` alias at the better version. |
| **Serve** | **Model Registry**: run inference at scale with registered models. **Explainability** computes Shapley values for each prediction. | Score a holdout week of transactions with the same features the model was trained on, and explain why a transaction was flagged. |
| **Monitor** | **ML Observability**: tracks models in production and monitors performance and drift metrics. | Create a model monitor that compares the holdout week with the test data, and query its drift and performance. |
| **Lineage** | **ML Lineage**: traces ML artifacts end to end, from source data to features, datasets and models. | Trace the production model back to its source tables. |

### <h1sub>Before You Start</h1sub>

**All you need is a computer with a web browser** and the email address you registered with for the event. It helps to know **some basic Python and SQL**, and to be familiar with machine learning ideas such as features, training and inference.

The lab has three parts:

1. **[Setup](setup.md):** register for the event and sign in to your Snowflake account.
2. **[Lab](lab.md):** work through the notebook one step at a time. Each step ends with a **What to expect** check, so you know you're on track before you move on.
3. **[Clean up](clean-up.md):** optional. Reset the lab if you want to run it again from a clean slate.

[Start: Setup](setup.md){ .md-button .md-button--primary }
