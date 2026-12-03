# <h1black>Clean Up — </h1black><h1blue>Reset the Lab</h1blue>

The online service and the model service keep running, and billing, until you drop them. Use the reset to stop them and return the lab to the state your event account was in, so you can run it again from the start.

### <h1sub>Step 3.1: Reset the Lab</h1sub>

!!! action "Run the cell under 3.1"

    ???+ abstract "The code"

        --8<-- "snippets/nb_41.md"

**What to expect.** The cell prints one line for each object it removes, such as `Feature view CUSTOMER_TXN_AGG/V1: done`, then `Reset complete`. A line that says `skipped` means the object was already gone. That is not an error.

**What the reset removes.** The three feature views, the online service, the entity `CUSTOMER`, the stream source `TXN_EVENTS`, the model `FRAUD_DETECTION_MODEL` and its service `FRAUD_SCORING_SVC`, the `TXN_LIVE_` transactions you inserted, the `FEATURE_STORE` and `ML_PIPELINE` schemas, and the token `OFS_LAB_TOKEN`.

**What it keeps.** The database `FRAUD_OFS_DEMO_DB`, the source tables `CUSTOMER_PROFILES` and `TRANSACTIONS`, the warehouse and the compute pools. You do not need to load the data again.

### <h1sub>Step 3.2: Run the Lab Again</h1sub>

To run the lab again, start from **2.2.2 Install the feature store packages**. If the notebook is no longer connected, connect it first (2.2.1). The notebook creates a new token, the feature store and the online service.

You can also run the reset without the notebook. In a terminal with a connection to your lab account, run `notebooks/reset_lab.py` with the connection name in `SNOWFLAKE_CONNECTION_NAME`.

!!! tip "If the reset cell fails"

    Run it again. Each step is safe to repeat, and a step that fails on its own does not stop the others.

[Next: References](references.md){ .md-button .md-button--primary }
