# <h1black>Step 2 — </h1black><h1blue>Open the Lab Workspace</h1blue>

Your account already holds everything the notebook needs. The lab database `FRAUD_OFS_DEMO_DB` has the customer and transaction tables loaded, and the warehouse, compute pools and external access integration are in place. The lab files sit in a workspace named `vhol-online-feature-store`.

### <h1sub>Open the notebook</h1sub>

!!! action "Find the workspace and open the notebook"

    1. In Snowsight, go to **Projects > Workspaces**.
    2. Open the workspace menu and select `vhol-online-feature-store`.
    3. Open `notebooks/online_feature_store_fraud_detection.ipynb`.

**What to expect.** The notebook opens with the role `ACCOUNTADMIN`. You don't need to change the role or the warehouse; the first code cell sets the warehouse for you.

### <h1sub>Create the notebook service</h1sub>

The notebook runs as a notebook service on **Container Runtime**. Snowflake runs the Python code on a compute pool, so the notebook gets the packages and processing capacity it needs without any local setup.

!!! action "Connect the notebook"

    Select **Connect**. In the **Connect your notebook** dialog, set each field as below, then select **Create and connect**.

    | Field | Set it to |
    |---|---|
    | Service name | The default |
    | Artifact repositories | `SNOWFLAKE.SNOWPARK.PYPI_SHARED_REPOSITORY` |
    | Enable distributed compute | Off |
    | Runtime | **v3.0 · Python 3.12** |
    | Compute pool | `FS_DEMO_NOTEBOOK_POOL` |
    | External access | `FRAUD_OFS_DEMO_ALLOW_ALL_INTEGRATION` |

    ![The Connect your notebook dialog, showing the runtime list](../assets/notebook-service-dialog.png){ width="560" }

**What to expect.** The notebook shows as connected to `FS_DEMO_NOTEBOOK_POOL`. The first connection takes a few minutes while the compute pool starts.

The runtime matters for the lab. The Online Feature Store needs `snowflake-ml-python` 2.5 or later, and runtime v3.0 ships version 2.5.0. The first notebook cell adds the `feature-store` extra for online reads.
