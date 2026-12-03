"""Reset the Online Feature Store lab to the state DataOps provisioned.

Removes everything the notebook creates and keeps what DataOps loads: the
database, the source tables, the warehouse and the compute pools.

Run from a notebook cell:
    from reset_lab import reset_lab
    reset_lab(session)

Or from a terminal, with a connection defined in ~/.snowflake/connections.toml:
    SNOWFLAKE_CONNECTION_NAME=demo-aws-key python notebooks/reset_lab.py
"""

import os

from snowflake.ml.feature_store import FeatureStore, CreationMode
from snowflake.ml.registry import Registry
from snowflake.snowpark import Session

DATABASE = "FRAUD_OFS_DEMO_DB"
FEATURE_STORE = "FEATURE_STORE"
ML_SCHEMA = "ML_PIPELINE"
FEATURE_VIEWS = [
    ("CUSTOMER_PROFILE_FEATURES", "V1"),
    ("CUSTOMER_TXN_AGG", "V1"),
    ("TXN_STREAM_VELOCITY", "V1"),
]
MODEL_NAME = "FRAUD_DETECTION_MODEL"
MODEL_SERVICE = "FRAUD_SCORING_SVC"
PAT_NAME = "OFS_LAB_TOKEN"


def _step(label, fn):
    try:
        fn()
        print(f"  {label}: done")
    except Exception as e:
        print(f"  {label}: skipped ({e})")


def reset_lab(session):
    session.sql("USE ROLE ACCOUNTADMIN").collect()
    session.sql(f"USE DATABASE {DATABASE}").collect()
    session.sql("USE WAREHOUSE FS_DEMO_WH").collect()
    print("Resetting the lab")

    fs = FeatureStore(
        session=session,
        database=DATABASE,
        name=FEATURE_STORE,
        default_warehouse="FS_DEMO_WH",
        creation_mode=CreationMode.CREATE_IF_NOT_EXIST,
    )
    registry = Registry(session=session, database_name=DATABASE, schema_name=ML_SCHEMA)

    _step(f"Model service {MODEL_SERVICE}", lambda: registry.get_model(MODEL_NAME).version("V1").delete_service(MODEL_SERVICE))

    for name, version in FEATURE_VIEWS:
        _step(
            f"Feature view {name}/{version}",
            lambda n=name, v=version: fs.delete_feature_view(fs.get_feature_view(n, v)),
        )

    _step("Online service", lambda: fs.drop_online_service())
    _step("Entity CUSTOMER", lambda: fs.delete_entity("CUSTOMER"))
    _step("Stream source TXN_EVENTS", lambda: fs.delete_stream_source("TXN_EVENTS"))
    _step(f"Model {MODEL_NAME}", lambda: registry.delete_model(MODEL_NAME))

    session.sql(
        f"DELETE FROM {DATABASE}.SOURCE_DATA.TRANSACTIONS "
        "WHERE TRANSACTION_ID LIKE 'TXN_LIVE_%'"
    ).collect()
    print("  Lab transactions (TXN_LIVE_%) removed")

    session.sql(f"DROP SCHEMA IF EXISTS {DATABASE}.{FEATURE_STORE} CASCADE").collect()
    session.sql(f"CREATE OR REPLACE SCHEMA {DATABASE}.{ML_SCHEMA}").collect()
    print("  Schema FEATURE_STORE dropped, schema ML_PIPELINE emptied")

    session.sql(f"ALTER USER REMOVE PAT IF EXISTS {PAT_NAME}").collect()
    print("  Programmatic access token removed")
    print("Reset complete. To run the lab again, start from 2.2.2.")


if __name__ == "__main__":
    session = Session.builder.config("connection_name", os.environ.get("SNOWFLAKE_CONNECTION_NAME", "demo-aws-key")).create()
    try:
        reset_lab(session)
    finally:
        session.close()
