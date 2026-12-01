# <h1black>Step 4 — </h1black><h1blue>Create the Notebook Service</h1blue>

A notebook service runs the notebook on Container Runtime. Each attendee creates their own.

### <h1sub>Connect the Notebook</h1sub>

!!! action "Open the notebook and set its role and warehouse"

    1. In your workspace, open `notebooks/online_feature_store_fraud_detection.ipynb`.
    2. At the top left of the notebook, set the role to `FS_DEMO_ROLE` and the warehouse to `FS_DEMO_WH`.
    3. Select **Connect**. The **Connect your notebook** dialog opens.

!!! action "Create the service in the Connect your notebook dialog"

    Set each field as below, then select **Create and connect**.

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

The Online Feature Store needs `snowflake-ml-python` 2.5 or later. Runtime v3.0 ships 2.5.0. The first notebook cell adds the `feature-store` extra for online reads.
