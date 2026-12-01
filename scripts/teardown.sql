-- ============================================================================
-- VHOL: Online Feature Store with Postgres - Teardown
-- ============================================================================
-- Run this AFTER the notebook's Clean Up section (which drops the online
-- service and model service). Run as ACCOUNTADMIN.
-- Also delete the personal access token you created for the lab in
-- Snowsight > profile > Settings > Authentication.
-- ============================================================================

USE ROLE ACCOUNTADMIN;

ALTER COMPUTE POOL IF EXISTS FS_DEMO_INFERENCE_POOL STOP ALL;
ALTER COMPUTE POOL IF EXISTS FS_DEMO_NOTEBOOK_POOL STOP ALL;
DROP COMPUTE POOL IF EXISTS FS_DEMO_INFERENCE_POOL;
DROP COMPUTE POOL IF EXISTS FS_DEMO_NOTEBOOK_POOL;

DROP INTEGRATION IF EXISTS FRAUD_OFS_DEMO_ALLOW_ALL_INTEGRATION;
DROP INTEGRATION IF EXISTS LAB_GIT_API;

-- Dropping the database also drops its schemas, tables, feature views and network rule
DROP DATABASE IF EXISTS FRAUD_OFS_DEMO_DB;
DROP WAREHOUSE IF EXISTS FS_DEMO_WH;

REVOKE CREATE DATABASE        ON ACCOUNT FROM ROLE FS_DEMO_ROLE;
REVOKE CREATE WAREHOUSE       ON ACCOUNT FROM ROLE FS_DEMO_ROLE;
REVOKE CREATE COMPUTE POOL    ON ACCOUNT FROM ROLE FS_DEMO_ROLE;
REVOKE BIND SERVICE ENDPOINT  ON ACCOUNT FROM ROLE FS_DEMO_ROLE;
REVOKE IMPORT SHARE           ON ACCOUNT FROM ROLE FS_DEMO_ROLE;
REVOKE EXECUTE TASK           ON ACCOUNT FROM ROLE FS_DEMO_ROLE;
REVOKE EXECUTE MANAGED TASK   ON ACCOUNT FROM ROLE FS_DEMO_ROLE;

DROP ROLE IF EXISTS FS_DEMO_ROLE;

SELECT 'Teardown complete. All lab resources have been removed.' AS STATUS;
