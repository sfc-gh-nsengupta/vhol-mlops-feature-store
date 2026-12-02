# <h1black>Step 3 — </h1black><h1blue>Run the Setup Script</h1blue>

The notebook needs somewhere to store data, somewhere to run, and permission to use both. The setup script creates those resources in one pass, as `ACCOUNTADMIN`. After it runs, the rest of the lab works under one role, `FS_DEMO_ROLE`.

The script creates:

- the role `FS_DEMO_ROLE`, and grants it to you
- the warehouse `FS_DEMO_WH`, which runs the SQL in the notebook
- the database `FRAUD_OFS_DEMO_DB`, with the schemas `SOURCE_DATA`, `FEATURE_STORE` and `ML_PIPELINE`
- two compute pools: one for the notebook, and one for the model service you deploy in Step 5
- a network rule and an external access integration, which let the notebook call the online service's REST endpoints

### <h1sub>Run setup.sql</h1sub>

!!! action "Run `scripts/setup.sql` from your workspace"

    1. In your workspace, open `scripts/setup.sql`.
    2. Select **Run All**. If Snowsight asks for a warehouse, choose any warehouse.

    ???+ abstract "The script"

        --8<-- "snippets/setup_sql.md"

**What to expect.** The last result reads `Setup complete`. The script switches roles itself, starting as `ACCOUNTADMIN`.

!!! tip "Running it again starts the lab over"

    Running `setup.sql` again deletes the lab database, including any data the notebook wrote, and creates it again. Run it again when you want a clean start.
