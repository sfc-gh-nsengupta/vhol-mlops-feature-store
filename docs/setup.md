# <h1black>Setup — </h1black><h1blue>Get Your Snowflake Lab Account</h1blue>

Your **Snowflake lab account**, data and workspace are prepared before you sign in. Follow these steps to register for the event and sign in to your account.

### <h1sub>Step 1.1: Register for the Event</h1sub>

!!! action "Open the event page and register"

    1. Open the [Online Feature Store event page](https://go.dataops.live/online-feature-store-apac-dev-d/instructions).
    2. Enter your email address, then select **Register**.

    ![The event registration page, with an email field and a Register button.](assets/dataops-register.png){ width="640" }

If you have attended a Snowflake lab on DataOps.live before, you already have an account. You may not receive a new email. Select **Sign-in** and use your existing password.

!!! tip "If you don't remember your existing password"

    Select **Forgotten your password?** on the sign-in page and reset it.

### <h1sub>Step 1.2: Sign in to DataOps.live</h1sub>

DataOps.live sends you an email with your account information if you are registering for the first time. It can take a minute to arrive, and it sometimes lands in the spam folder.

!!! action "Follow the email, then sign in"

    1. Open the email from DataOps.live and follow its instructions to sign in.
    2. Back on the event page, select **Sign in** and use your email address and password.

    ![The sign-in step of the event page, asking you to check your email and sign in to DataOps.live.](assets/dataops-sign-in.png){ width="640" }

### <h1sub>Step 1.3: Find Your Snowflake Account Details</h1sub>

After you sign in, the event page moves to **Event instructions**.

!!! action "Note your account details"

    1. Scroll to **Snowflake Account Details**.
    2. Note your temporary account **URL**, the **Username** and the **Password**.
    3. Keep this page open. You need all three for your first sign-in.

    ![The event instructions page, showing the Snowflake account URL, username and password. The values are hidden in this picture.](assets/dataops-event-instructions.png){ width="640" }

### <h1sub>Step 1.4: Sign in to Snowflake for the First Time</h1sub>

The first time you sign in, Snowflake asks you to replace the temporary password and to set up [**multi-factor authentication (MFA)**](https://docs.snowflake.com/en/user-guide/security-mfa). **MFA is required** for this account.

!!! action "Sign in to your Snowflake account"

    1. Open the account URL from the event page.
    2. Sign in with the username and the password shown on the event page.
    3. Set a new password when Snowflake asks you to.
    4. On **Set up MFA**, choose **Passkey**, **Authenticator** or **Duo**, then follow the prompts. Snowflake [recommends **passkeys**](https://docs.snowflake.com/en/user-guide/security-mfa) for their security and usability.

    ![The Set up MFA screen, offering Passkey, Authenticator and Duo.](assets/snowflake-mfa-setup.png){ width="480" }

**What to expect.** Snowsight opens in your new account, with `ACCOUNTADMIN` as your role. Everything the lab needs is already there.

!!! info "Your lab objects"

    - **Role**: `ACCOUNTADMIN`
    - **Warehouse**: `FS_DEMO_WH`
    - **Database**: `FRAUD_OFS_DEMO_DB`, with the schemas `SOURCE_DATA`, `FEATURE_STORE` and `ML_PIPELINE`
    - **Compute pools**: `FS_DEMO_NOTEBOOK_POOL`, `FS_DEMO_INFERENCE_POOL`
    - **Workspace**: `vhol-online-feature-store`

[Next: Lab](lab.md){ .md-button .md-button--primary }
