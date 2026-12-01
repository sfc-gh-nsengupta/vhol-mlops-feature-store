# 4. Create the notebook service

A notebook service is your personal compute for running the notebook. You create one for yourself.

1. In your workspace, open `notebooks/online_feature_store_fraud_detection.ipynb`.
2. At the top left of the notebook, set the role to `FS_DEMO_ROLE` and the warehouse to `FS_DEMO_WH`.
3. Select **Connect**. The **Connect your notebook** dialog opens.
4. Set the fields as in the table below.
5. Select **Create and connect**.

![The Connect your notebook dialog, showing the runtime list](../assets/notebook-service-dialog.png)

| Field | Set it to |
|---|---|
| Service name | The default |
| Artifact repositories | `SNOWFLAKE.SNOWPARK.PYPI_SHARED_REPOSITORY` |
| Enable distributed compute | Off |
| Runtime | **v3.0 · Python 3.12** |
| Compute pool | `FS_DEMO_NOTEBOOK_POOL` |
| External access | `FRAUD_OFS_DEMO_ALLOW_ALL_INTEGRATION` |
| Secrets | `FRAUD_OFS_DEMO_DB.SOURCE_DATA.OFS_PAT` |

!!! note "Secrets field"

    The **Secrets** field is where the notebook gets the token from. If you cannot find it in the dialog, check the service settings after the service is created.

The runtime ships `snowflake-ml-python` 2.5.0, which includes the online store. You do not install it yourself.

!!! success "Done when"

    The notebook shows as connected to `FS_DEMO_NOTEBOOK_POOL`.
