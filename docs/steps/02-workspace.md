# <h1black>Step 2 — </h1black><h1blue>Create the Git Workspace</h1blue>

You have an account and repository access now. A Git workspace brings the lab files into Snowsight, where you can run the setup scripts and open the notebook.

### <h1sub>Create the Workspace From the Repository</h1sub>

!!! action "Create a workspace from the lab repository"

    1. In Snowsight, go to **Projects > Workspaces**.
    2. Open the **Workspaces** menu and select **From Git repository**.
    3. In **Repository URL**, paste this URL.

        ```text
        https://github.com/sfc-gh-nsengupta/vhol-online-feature-store
        ```

    4. Keep the default workspace name.
    5. In **API Integration**, select `LAB_GIT_API`.
    6. Under authentication, select **Public repository**.
    7. Select **Create**.

**What to expect.** The workspace opens with the `scripts` and `notebooks` folders in the file list.
