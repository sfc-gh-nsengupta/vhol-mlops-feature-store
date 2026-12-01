# <h1black>Step 6 — </h1black><h1blue>Clean Up</h1blue>

Drop the online service and the model service first, then remove the rest of the lab objects.

### <h1sub>Drop the Services</h1sub>

!!! action "Delete the Feature Views and drop both services"

    Run the cell under **8. Clean Up** in the notebook.

    ??? abstract "The code"

        --8<-- "snippets/nb_37.md"

**What to expect.** The cell prints each deleted Feature View, then `Online service dropped.` and `Model service FRAUD_SCORING_SVC dropped.`

### <h1sub>Remove the Lab Objects</h1sub>

!!! action "Run `scripts/teardown.sql` from your workspace"

    1. In your workspace, open `scripts/teardown.sql`.
    2. Select **Run All**.

    ??? abstract "The script"

        --8<-- "snippets/teardown_sql.md"

**What to expect.** The last result reads `Teardown complete. All lab resources have been removed.` The script removes the token, the compute pools, both integrations, the database, the warehouse and the role.
