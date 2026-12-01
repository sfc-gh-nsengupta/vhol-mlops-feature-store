# <h1black>Help — </h1black><h1blue>Troubleshooting</h1blue>

Find the symptom on your screen, then apply the fix. The causes come from the [Online Feature Store troubleshooting guide](https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/online-feature-store#label-online-fs-troubleshooting-runtime-status).

| Symptom | Cause | Fix |
|---|---|---|
| The workspace cannot reach the repository | The API integration is missing. | Run [Step 1](steps/01-repo-access.md) again and check that `LAB_GIT_API` exists. |
| `setup.sql` fails with an insufficient privileges error | The script ran without `ACCOUNTADMIN`. | Run it as a user with `ACCOUNTADMIN`. It starts the lab over. |
| The install cell fails | The notebook service has no artifact repository. | Set **Artifact repositories** to `SNOWFLAKE.SNOWPARK.PYPI_SHARED_REPOSITORY`, then run the cell again. |
| A cell fails after the notebook service restarted | Installed packages and the token are gone. | Run the install cell and **0. Connect** again, then the cell that failed. |
| Online reads or ingests fail | The online service isn't `RUNNING`. The online service can serve requests only when its status is `RUNNING`. | Run `fs.get_online_service_status()` and wait for `RUNNING`. |
| Online reads return a 500 right after you register a feature view | A `RUNNING` online service doesn't mean every feature view is ready to serve. Each one needs its online feature table to finish setup. | Wait 30 to 60 seconds and run the cell again. To check, run `SHOW ONLINE FEATURE TABLES LIKE '<feature_view_name>%';` |
| `create_online_service` fails with `Object 'FS_RUNTIME_PG_NR_<id>' already exists` | A previous online service creation was interrupted or left in a partial state. | Run `fs.drop_online_service()`, then run the cell again. |
| A REST cell returns HTTP 401 | The online service endpoint enforces the network policy that applies to your user. PATs also require the user to be subject to a network policy. | Run **0. Connect** again, then the REST cell. If it still fails, ask your account admin to apply a network policy to your user that allows the client IP. |
