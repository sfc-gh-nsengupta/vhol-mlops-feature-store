# Troubleshooting

| Symptom | Fix |
|---|---|
| The workspace cannot reach the repository | Run [step 1](steps/01-repo-access.md) again and check that `LAB_GIT_API` exists. |
| `setup.sql` fails with an insufficient privileges error | Run it as `ACCOUNTADMIN`, then run it again. It starts the lab over. |
| The install cell fails | Check that **Artifact repositories** is set to `SNOWFLAKE.SNOWPARK.PYPI_SHARED_REPOSITORY`, then run the cell again. |
| A REST cell returns 401 | Run the **Connect** cell again to create a new token, then the REST cell. If it still fails, ask your account admin to cover your user with a network policy. |
| A cell fails after the notebook service restarted | Run the install cell and the **Connect** cell again, then the cell that failed. |
| `create_online_service` says the service already exists | The cell handles this. Wait for the status to read `RUNNING`. |
| Online reads return a 500 right after you register a Feature View | The online store is still syncing. Wait 30 to 60 seconds and run the cell again. |
