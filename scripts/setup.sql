-- ============================================================================
-- VHOL: Online Feature Store with Postgres - Environment Setup
-- ============================================================================
-- Run this whole script ONCE, as ACCOUNTADMIN. Select all, then Run All.
-- The last result reads "Setup complete".
--
-- It creates:
--   Warehouse            FS_DEMO_WH
--   Database + schemas   FRAUD_OFS_DEMO_DB (SOURCE_DATA, FEATURE_STORE, ML_PIPELINE)
--   Compute pools        FS_DEMO_NOTEBOOK_POOL  (runs the notebook)
--                        FS_DEMO_INFERENCE_POOL (runs the model service at the end)
--   Network rule         FRAUD_OFS_DEMO_ALLOW_ALL_RULE
--   Access integration   FRAUD_OFS_DEMO_ALLOW_ALL_INTEGRATION (attach to the notebook service)
-- ============================================================================

USE ROLE ACCOUNTADMIN;

CREATE OR REPLACE WAREHOUSE FS_DEMO_WH
  WAREHOUSE_SIZE = 'XSMALL'
  AUTO_SUSPEND = 300
  AUTO_RESUME = TRUE
  INITIALLY_SUSPENDED = TRUE;

CREATE OR REPLACE DATABASE FRAUD_OFS_DEMO_DB;
CREATE OR REPLACE SCHEMA FRAUD_OFS_DEMO_DB.SOURCE_DATA;
CREATE OR REPLACE SCHEMA FRAUD_OFS_DEMO_DB.FEATURE_STORE;
CREATE OR REPLACE SCHEMA FRAUD_OFS_DEMO_DB.ML_PIPELINE;

-- The notebook service takes one whole node, so MAX_NODES is 2 to allow a restart.
CREATE COMPUTE POOL IF NOT EXISTS FS_DEMO_NOTEBOOK_POOL
  MIN_NODES = 1
  MAX_NODES = 2
  INSTANCE_FAMILY = CPU_X64_S
  AUTO_SUSPEND_SECS = 600
  AUTO_RESUME = TRUE;

CREATE COMPUTE POOL IF NOT EXISTS FS_DEMO_INFERENCE_POOL
  MIN_NODES = 1
  MAX_NODES = 2
  INSTANCE_FAMILY = CPU_X64_S
  AUTO_SUSPEND_SECS = 1800
  AUTO_RESUME = TRUE;

CREATE OR REPLACE NETWORK RULE FRAUD_OFS_DEMO_DB.SOURCE_DATA.FRAUD_OFS_DEMO_ALLOW_ALL_RULE
  MODE = EGRESS
  TYPE = HOST_PORT
  VALUE_LIST = ('0.0.0.0:443', '0.0.0.0:80');

CREATE OR REPLACE EXTERNAL ACCESS INTEGRATION FRAUD_OFS_DEMO_ALLOW_ALL_INTEGRATION
  ALLOWED_NETWORK_RULES = (FRAUD_OFS_DEMO_DB.SOURCE_DATA.FRAUD_OFS_DEMO_ALLOW_ALL_RULE)
  ENABLED = TRUE;

SELECT 'Setup complete' AS STATUS;
