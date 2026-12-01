-- ============================================================================
-- VHOL: Step 1. Allow Snowflake to read the lab repository.
-- Run as ACCOUNTADMIN in a SQL file in Snowsight, before creating the workspace.
-- ============================================================================

USE ROLE ACCOUNTADMIN;

CREATE API INTEGRATION IF NOT EXISTS LAB_GIT_API
  API_PROVIDER = git_https_api
  API_ALLOWED_PREFIXES = ('https://github.com/sfc-gh-nsengupta/')
  ENABLED = TRUE;

GRANT USAGE ON INTEGRATION LAB_GIT_API TO ROLE PUBLIC;
