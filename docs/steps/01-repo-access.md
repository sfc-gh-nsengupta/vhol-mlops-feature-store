# <h1black>Step 1 — </h1black><h1blue>Create and Activate Your Account</h1blue>

Before you open the lab workspace, create the Snowflake trial account provided for this lab. The trial stays active for 30 days and includes $400 in credits. The account also has the AI features needed for the lab enabled.

### <h1sub>Sign up for the trial account</h1sub>

!!! action "Create your Snowflake account"

    1. Open the [Snowflake sign-up page](https://signup.snowflake.com/?t=e65e15be0f93373b8708fd8753118a8b72aa636a6876fbb3b00c5393c8791b83&cloud=aws&region=ap-northeast-1).
    2. Complete the first page with your name, work email and reason for signing up.
    3. On the account setup page, select **Enterprise (Most popular)**, **Amazon Web Services**, and **Asia Pacific (Tokyo)**.
    4. Accept the Snowflake Self-Service On Demand Terms, then select **Get started**.

### <h1sub>Activate your account</h1sub>

!!! action "Activate the account from your email"

    1. Open the activation email sent to the email address you used to sign up.
    2. Select **Click to activate**.
    3. Set your password when Snowflake asks you to do so.
    4. Wait for the **Welcome to Snowflake** email. It contains your username and a dedicated login URL.
    5. Select **Log in to Snowflake** in that email, or open the dedicated login URL directly.

**What to expect.** Snowsight opens after you sign in. You are ready to continue when you can see the Snowflake interface and can select your account role.

### <h1sub>Allow repository access</h1sub>

The lab files are stored in GitHub. Snowflake reads them through an API integration that you create once as `ACCOUNTADMIN`.

!!! action "Create the `LAB_GIT_API` integration in a new SQL file"

    1. In Snowsight, go to **Projects > Workspaces**.
    2. Select **+ Add New**, then **SQL File**.
    3. Paste the SQL below, then select **Run All**.

    --8<-- "snippets/git_integration_sql.md"

**What to expect.** The result reads `Integration LAB_GIT_API successfully created`. The statement sets its own role, so the role picker can stay as it is.
