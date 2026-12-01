# <h1black>Step 3 — </h1black><h1blue>Run the Setup Script</h1blue>

The setup script creates everything the notebook needs:

- the role `FS_DEMO_ROLE`, granted to you
- the warehouse `FS_DEMO_WH`
- the database `FRAUD_OFS_DEMO_DB` with three schemas
- a compute pool for the notebook and one for the model service
- a network rule and an external access integration, so the notebook can install packages and call the REST API

### <h1sub>Run setup.sql</h1sub>

!!! action "Run `scripts/setup.sql` from your workspace"

    1. In your workspace, open `scripts/setup.sql`.
    2. Select **Run All**. If Snowsight asks for a warehouse, choose any warehouse.

    ??? abstract "The script"

        --8<-- "snippets/setup_sql.md"

**What to expect.** The last result reads `Setup complete`. The script switches roles itself, starting as `ACCOUNTADMIN`.

!!! tip "Running it again starts the lab over"

    Running `setup.sql` again deletes the lab database, including any data the notebook wrote, and creates it again. Run it again when you want a clean start.
