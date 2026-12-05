# <h0black>MLOps with the </h0black><h0blue>Snowflake Feature Store</h0blue>

Learn how to take a machine learning model from raw data to production in Snowflake. You'll define features in the Snowflake Feature Store, build point-in-time correct training data, compare models with Experiments, promote the best one in the Model Registry, and monitor it for drift, all in a single notebook. It is a Level 200 hands-on lab for Snowflake Dev Day APAC.

### <h1sub>MLOps and the Path to Production</h1sub>

Data scientists can train an ML model that performs well on an offline holdout dataset. However, the real challenge isn't building an ML model. The challenge is building an integrated ML system and continuously operating it in production. Only a small fraction of a real-world ML system is the ML code. The surrounding elements, such as data collection, data verification, feature extraction, serving infrastructure and monitoring, are vast and complex.

**MLOps** is an ML engineering culture and practice that aims at unifying ML system development and ML system operation. Practicing MLOps means that you advocate for automation and monitoring at all steps of ML system construction, including integration, testing, releasing, deployment and infrastructure management.

An ML system is a software system, but it differs from other software in these ways:

- **Development.** ML is experimental. You try different features, algorithms and parameter configurations to find what works best. The challenge is tracking what worked and what didn't, and keeping results reproducible.
- **Testing.** In addition to the usual code tests, you need to validate the data, evaluate the quality of the trained model, and validate the model before it is deployed.
- **Deployment.** Deploying an ML system isn't as simple as deploying a trained model as a prediction service. You often deploy a pipeline that retrains and redeploys models automatically.
- **Production.** ML models can lose performance not only because of bad code, but also because the data they see keeps changing. You need to track summary statistics of your data and monitor the performance of your model, so you can act when values move away from what you expect.

Every model follows the same path from data to production. When monitoring shows that the data has drifted, the model is retrained and the path starts again.

![Five steps in order: features, experiment, promote, serve and monitor. When monitoring shows drift, the path starts again with features. Lineage connects every step.](assets/mlops-path.svg)

The path starts with features, and every later step depends on them. That is why this lab begins with the Feature Store.

### <h1sub>The Feature Store</h1sub>

*Features* are data elements used as inputs to a machine learning model. Many columns in a dataset can be used as features as-is. In other cases, a column can be made more useful for training via preprocessing and transformation. *Feature engineering* is the process of deciding what features are needed by your models and defining how they will be derived from the raw data.

A *feature store* lets you standardize commonly used feature transformations in a central repository. This enables reuse and helps reduce duplication of data and effort. A feature store also maintains features by updating them on new source data, always providing correct, consistent, and fresh features in a single source of truth.

Feature stores are a silent workhorse of a mature MLOps setup. They are essential to how teams take ML from a handful of models to many models running reliably in production. If you build ML systems, some of the problems below will sound familiar. The right column shows how the Snowflake Feature Store solves each one.

| Without a feature store | With the Snowflake Feature Store |
|---|---|
| **Rebuilt features.** One team builds a feature, another team needs the same thing a month later, and because nobody can find the first version, it gets built again with slightly different logic. | **Reuse.** Feature views and their features are searchable in Snowsight, so teams can find and reuse features instead of rebuilding them. |
| **Stale features.** Backfill and refresh jobs need constant attention, and a missed run means stale features in production. | **Managed refresh.** Snowflake-managed feature views refresh automatically and incrementally as new data arrives. |
| **Leaked data.** A training set quietly leaks future data, and you only find out once the model underperforms in production. | **Point-in-time correctness.** Training data is built with point-in-time correct features, using ASOF JOIN, so no example sees values from its future. |
| **Unknown impact.** Someone changes the logic behind a feature, and you spend the next week tracking down every pipeline and model that depends on it. | **Lineage.** ML Lineage traces data from source, to feature, to dataset, to trained model, so the impact of a change is visible. |
| **Training-serving skew.** The data scientist computes a feature one way in the training notebook, and the production pipeline computes it slightly differently. The model receives different inputs from the ones it was trained on, and its predictions get worse without any error. | **Consistency.** Training and inference read the same feature definitions, so the model receives the same inputs in production as in training. |

You will see each of these in the lab.

The following illustration shows how the Snowflake Feature Store fits into a machine learning pipeline:

![The Snowflake Feature Store workflow: batch and streaming data sources feed feature definitions, which Snowflake refreshes continuously and incrementally into a feature table. The feature table provides training datasets for feature engineering and model training, and inference datasets for batch predictions.](assets/feature-store-managed-feature-view.png)

- Raw data can be obtained in batch from tables or views, or from streaming data sources.
- The raw data is then transformed by the features you define, resulting in a feature table.
- The feature table can be used to generate training datasets for training models, or to enrich data that the model uses to make predictions.

A feature store in Snowflake is simply a schema. In it, you work with three kinds of object:

- **Entity.** The subject that features describe, such as a customer. In this lab, the entity is `CUSTOMER`, identified by `CUSTOMER_ID`.
- **Feature view.** A Python or SQL pipeline for transforming raw data into one or more related features. All features in a feature view are refreshed from the source data at the same time.
- **Dataset.** An immutable, versioned snapshot of training data. It records the feature views that built it, so you can reproduce what a model was trained on.

### <h1sub>What You'll Learn</h1sub>

[Snowflake ML](https://docs.snowflake.com/en/developer-guide/snowflake-ml/overview) is an integrated set of capabilities for end-to-end machine learning in a single platform on top of your governed data. Each step of the path has a capability, and in this lab you use each one to take a fraud detection model from raw data to production:

| Step | Snowflake ML capability | What you do in this lab |
|---|---|---|
| **Features** | **Feature Store**: an integrated solution for defining, managing, storing and discovering ML features derived from your data. | Define a customer profile feature view and a rolling transaction aggregates feature view, then build a point-in-time correct training Dataset from them. |
| **Experiment** | **Experiments**: record the results of your model training, and help you select the best model for production. | Train two candidate models and compare their runs. |
| **Promote** | **Model Registry**: logs and manages all your ML models. An alias marks the version in production. | Log each model with signatures and metrics, and point a `PRODUCTION` alias at the better version. |
| **Serve** | **Model Registry**: run inference at scale with registered models. **Explainability** computes Shapley values for each prediction. | Score a holdout week of transactions with the same features the model was trained on, and explain why a transaction was flagged. |
| **Monitor** | **ML Observability**: tracks models in production and monitors performance and drift metrics. | Create a model monitor that compares the holdout week with the test data, and query its drift and performance. |
| **Lineage** | **ML Lineage**: traces ML artifacts end to end, from source data to features, datasets and models. | Trace the production model back to its source tables. |

The boxes in the diagram below mark the parts of Snowflake ML that you use in this lab.

![The Snowflake ML platform. Data comes in as batch data, streams or any model. Cortex Code, Snowflake Notebooks and external IDEs sit on top of five groups of capabilities: Develop and Iterate, Orchestrate and Automate, Manage, Deploy and Serve, and Monitor. They run on Container Runtime and ML-optimized warehouses, and serve apps, dashboards and APIs. This lab uses batch data, Snowflake Notebooks, Develop and Iterate, Manage, Monitor, Container Runtime and the warehouse.](assets/snowflake-ml-overview.svg)

*Source: Snowflake ML documentation.*

### <h1sub>Before You Start</h1sub>

**You need** a computer with a web browser and the email address you register with for the event. **You should know** basic Python and SQL, and machine learning ideas such as features, training and inference.

The lab has three parts:

1. **[Setup](setup.md):** register for the event and sign in to your Snowflake account.
2. **[Lab](lab.md):** run the notebook one step at a time. Each step ends with a **What to expect** check. When it matches your screen, move on.
3. **[Clean up](clean-up.md):** optional. Reset the lab to run it again from a clean slate.

[Start: Setup](setup.md){ .md-button .md-button--primary }
