# Troubleshooting

| Symptom | Fix |
|---|---|
| The workspace cannot reach the repository | Run [step 1](steps/01-repo-access.md) again and check that `LAB_GIT_API` exists. |
| `setup.sql` fails with an insufficient privileges error | Run it as `ACCOUNTADMIN`, then run it again. It starts the lab over. |
| The environment check cell raises a runtime error | The notebook service is on the wrong runtime. Open the service settings and set **Runtime** to **v3.0 · Python 3.12**. |
| The environment check cell says `h2` is missing and the install fails | Check that **Artifact repositories** is set to `SNOWFLAKE.SNOWPARK.PYPI_SHARED_REPOSITORY`, then run the cell again. |
| A REST cell returns 401 | Run `setup.sql` again to create a new token, restart the notebook service, then run the notebook from the top. If it still fails, ask your account admin to cover your user with a network policy. |
| A cell fails after the notebook service restarted | Run the environment check cell again, then the cell that failed. |
| `create_online_service` says the service already exists | The cell handles this. Wait for the status to read `RUNNING`. |
| Online reads return a 500 right after you register a Feature View | The online store is still syncing. Wait 30 to 60 seconds and run the cell again. |
