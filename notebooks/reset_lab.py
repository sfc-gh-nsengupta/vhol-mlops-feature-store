"""Reset the Feature Store lab to the state DataOps provisioned.

Removes everything the notebook creates (feature views, entity, Dataset, experiment,
model, scored tables and model monitor) and keeps the source data in SOURCE_DATA.

Run from a notebook cell:
    from reset_lab import reset_lab
    reset_lab(session)

Or from a terminal, with a connection defined in ~/.snowflake/connections.toml:
    SNOWFLAKE_CONNECTION_NAME=<connection> python notebooks/reset_lab.py
"""

import os

from snowflake.snowpark import Session

DATABASE = "FRAUD_OFS_DEMO_DB"


def reset_lab(session, database=DATABASE):
    print(f"Resetting the lab in {database}")
    session.sql(f"DROP MODEL MONITOR IF EXISTS {database}.ML_PIPELINE.FRAUD_MODEL_MONITOR").collect()
    print("  Model monitor removed")
    # Replacing the two schemas removes every object the notebook created in them.
    session.sql(f"CREATE OR REPLACE SCHEMA {database}.FEATURE_STORE").collect()
    print("  FEATURE_STORE emptied: feature views, entity and Dataset removed")
    session.sql(f"CREATE OR REPLACE SCHEMA {database}.ML_PIPELINE").collect()
    print("  ML_PIPELINE emptied: experiment, model and scored tables removed")
    print("Reset complete. To run the lab again, start from 2.2.2.")


if __name__ == "__main__":
    session = Session.builder.config("connection_name", os.environ.get("SNOWFLAKE_CONNECTION_NAME")).create()
    try:
        reset_lab(session, os.environ.get("LAB_DATABASE", DATABASE))
    finally:
        session.close()
