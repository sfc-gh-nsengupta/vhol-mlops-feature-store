-- ============================================================================
-- VHOL: Online Feature Store with Postgres - Teardown
-- ============================================================================
-- Run this AFTER the notebook's Clean Up section (which drops the online
-- service and model service). Run as ACCOUNTADMIN.
-- ============================================================================

USE ROLE ACCOUNTADMIN;

SET MY_USER = (SELECT CURRENT_USER());
ALTER USER IDENTIFIER($MY_USER) REMOVE PAT IF EXISTS OFS_LAB_TOKEN;

ALTER COMPUTE POOL IF EXISTS FS_DEMO_INFERENCE_POOL STOP ALL;
ALTER COMPUTE POOL IF EXISTS FS_DEMO_NOTEBOOK_POOL STOP ALL;
DROP COMPUTE POOL IF EXISTS FS_DEMO_INFERENCE_POOL;
DROP COMPUTE POOL IF EXISTS FS_DEMO_NOTEBOOK_POOL;

DROP INTEGRATION IF EXISTS FRAUD_OFS_DEMO_ALLOW_ALL_INTEGRATION;
DROP INTEGRATION IF EXISTS LAB_GIT_API;

-- Dropping the database also drops its schemas, tables, feature views and network rule
DROP DATABASE IF EXISTS FRAUD_OFS_DEMO_DB;
DROP WAREHOUSE IF EXISTS FS_DEMO_WH;

SELECT 'Teardown complete. All lab resources have been removed.' AS STATUS;
