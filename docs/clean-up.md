# <h1black>Clean Up — </h1black><h1blue>Start Over (Optional)</h1blue>

You don't need to reset to run the lab again. Run the notebook from **2.2.2** and it adds a new Dataset version, new experiment runs and new model versions. `PRODUCTION` moves only if a new version is better.

### <h1sub>Step 3.1: Start Over</h1sub>

Reset when you want a clean slate, with no earlier Dataset versions, runs or model versions.

!!! action "Run the cell under 3.1"

    ???+ abstract "The code"

        --8<-- "snippets/nb_36.md"

**What to expect.** The cell prints `Resetting the lab in FRAUD_OFS_DEMO_DB`, one line for each part it removes (the model monitor, then the `FEATURE_STORE` and `ML_PIPELINE` schemas), and finally `Reset complete. To run the lab again, start from 2.2.2.`

**What the reset removes.** It drops the model monitor `FRAUD_MODEL_MONITOR`, then replaces the `FEATURE_STORE` and `ML_PIPELINE` schemas with empty ones. That removes the entity, the feature views and their dynamic tables, the Dataset, the experiment and its runs, the model and all its versions, and the scored tables `FRAUD_BASELINE` and `FRAUD_SCORES`.

**What it keeps.** The database `FRAUD_OFS_DEMO_DB`, the source tables in `SOURCE_DATA`, the warehouse, the compute pool and your workspace. The notebook stays connected, so you can run it again from **2.2.2**.

[Next: References](references.md){ .md-button .md-button--primary }
