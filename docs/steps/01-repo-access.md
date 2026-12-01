# 1. Allow repository access

Snowflake needs permission to read the lab repository before it can create a workspace from it. You run this once, as `ACCOUNTADMIN`.

1. In Snowsight, go to **Projects > Workspaces**.
2. Click **+ Add New**, then choose **SQL File**.
3. Paste the statement below.
4. Select **Run All**.

The statement sets its own role, so you do not need to change the role picker.

--8<-- "snippets/git_integration_sql.md"

!!! success "Done when"

    The result reads `Integration LAB_GIT_API successfully created`.
