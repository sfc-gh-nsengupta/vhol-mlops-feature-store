# 3. Run setup.sql

This one script creates everything the lab needs: a role, a warehouse, a database with three schemas, two compute pools, a network rule, an access integration, and a personal access token. The token is stored in a secret, so you never copy it.

1. In your workspace, open `scripts/setup.sql`.
2. Select **Run All**.

The script sets its own role. If Snowsight asks you to choose a warehouse, choose any warehouse.

!!! tip "Running it again starts the lab over"

    Running `setup.sql` again deletes the lab database, including any data the notebook wrote, and creates it again. Run it again only when you want a clean start.

The script, for reference:

--8<-- "snippets/setup_sql.md"

!!! success "Done when"

    The last result reads `Setup complete`.
