# <h1black>Step 1 — </h1black><h1blue>Get Your Lab Account</h1blue>

You run this lab in a Snowflake account that is created just for you. [DataOps.live](https://dataops.live) runs the Snowflake hands-on labs: it creates your account, loads the lab data and prepares the workspace before you sign in. To get your account, you register for the event and sign in to DataOps.live.

### <h1sub>Register for the event</h1sub>

!!! action "Register with your email address"

    1. Open the [Online Feature Store event page](https://go.dataops.live/online-feature-store-apac-dev-d/instructions).
    2. Enter your email address, then select **Register**.

    ![The event registration page, with an email field and a Register button.](../assets/dataops-register.png){ width="640" }

If you have attended a Snowflake lab on DataOps.live before, you already have an account. Select **Sign-in** instead, and use the password you set last time. If you don't remember it, select **Forgotten your password?** on the sign-in page to reset it.

### <h1sub>Sign in to DataOps.live</h1sub>

DataOps.live sends you an email with your account information. It can take a minute to arrive, and it sometimes lands in the spam folder.

!!! action "Follow the email, then sign in"

    1. Open the email from DataOps.live and follow its instructions to sign in.
    2. Back on the event page, select **Sign in** and use your email address and password.

    ![The sign-in step of the event page, asking you to check your email and sign in to DataOps.live.](../assets/dataops-sign-in.png){ width="640" }

### <h1sub>Find your Snowflake account details</h1sub>

After you sign in, the event page moves to **Event instructions**. Under **Snowflake Account Details** you will find your temporary Snowflake account: its URL, the username and a password.

![The event instructions page, showing the Snowflake account URL, username and password. The values are hidden in this picture.](../assets/dataops-event-instructions.png){ width="640" }

Keep this page open. You need the URL and the password for your first sign-in.

### <h1sub>Sign in to Snowflake for the first time</h1sub>

The first time you sign in, Snowflake asks you to replace the temporary password and to set up multi-factor authentication (MFA). MFA is required for this account.

!!! action "Sign in, set your password and set up MFA"

    1. Open the account URL from the event page.
    2. Sign in with the username and the password shown on the event page.
    3. Set a new password when Snowflake asks you to.
    4. On **Set up MFA**, choose **Passkey**, **Authenticator** or **Duo**, then follow the prompts. Passkey is the recommended option.

    ![The Set up MFA screen, offering Passkey, Authenticator and Duo.](../assets/snowflake-mfa-setup.png){ width="480" }

**What to expect.** Snowsight opens in your new account, with `ACCOUNTADMIN` as your role. Everything the lab needs is already there.
