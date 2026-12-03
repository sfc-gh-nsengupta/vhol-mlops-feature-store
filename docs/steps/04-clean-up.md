# <h1black>Step 4 — </h1black><h1blue>Clean Up</h1blue>

The online service and the model service keep running, and billing, until you drop them. Cleanup has an order: the online service cannot be dropped while feature views still exist in the feature store. So the notebook deletes the feature views first, then drops both services.

### <h1sub>Drop the Services</h1sub>

!!! action "Delete the Feature Views and drop both services"

    Run the cell under **8. Clean Up** in the notebook.

    ???+ abstract "The code"

        --8<-- "snippets/nb_37.md"

**What to expect.** The cell prints each deleted Feature View, then `Online service dropped.` and `Model service FRAUD_SCORING_SVC dropped.`

You don't need to remove anything else. Your lab account, with its database, warehouse and compute pools, is removed when the event ends.
