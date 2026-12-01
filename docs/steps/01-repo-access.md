# <h1black>Step 1 — </h1black><h1blue>Allow Repository Access</h1blue>

Snowflake reads the lab repository from GitHub through an API integration. You create it once, as `ACCOUNTADMIN`.

### <h1sub>Create the Git API Integration</h1sub>

!!! action "Create the `LAB_GIT_API` integration in a new SQL file"

    1. In Snowsight, go to **Projects > Workspaces**.
    2. Select **+ Add New**, then **SQL File**.
    3. Paste the SQL below, then select **Run All**.

    --8<-- "snippets/git_integration_sql.md"

**What to expect.** The result reads `Integration LAB_GIT_API successfully created`. The statement sets its own role, so the role picker can stay as it is.
