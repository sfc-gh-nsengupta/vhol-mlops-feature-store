# 5. Run the notebook

Open `notebooks/online_feature_store_fraud_detection.ipynb` in your workspace. Connect it to your notebook service from step 4. Run the cells in order, one at a time. Each cell is shown below in the order it runs.

## Check the environment

Run this cell first. It confirms the runtime has the right library and installs `h2` if it is missing. Installed packages are lost when the notebook service restarts, so run this cell again after a restart.

--8<-- "snippets/nb_01.md"

!!! success "Done when"

    The cell prints `snowflake-ml-python 2.5.0` and finishes without an error.

## Connect

This cell reads the token from the secret that `setup.sql` created, then starts the session.

--8<-- "snippets/nb_03.md"

!!! success "Done when"

    The cell prints `Session ready: FS_DEMO_ROLE / FRAUD_OFS_DEMO_DB`.

## Section 1: generate data

Creates 2,000 customer profiles and 100,000 transactions. About 2% of the transactions are fraud. The data is written to `FRAUD_OFS_DEMO_DB.SOURCE_DATA`.

--8<-- "snippets/nb_05.md"

--8<-- "snippets/nb_06.md"

## Section 2: Feature Store and online service

Creates the Feature Store and the online service. The service takes several minutes to start the first time. Wait for the cell to print both endpoint URLs before you run the next cell.

--8<-- "snippets/nb_08.md"

Registers the `CUSTOMER` entity. Feature Views are looked up by this key.

--8<-- "snippets/nb_09.md"

## Section 3: three Feature Views

Registers the batch customer profile view.

--8<-- "snippets/nb_11.md"

Registers the time-windowed transaction aggregation view.

--8<-- "snippets/nb_13.md"

Registers the stream source for transaction events.

--8<-- "snippets/nb_15.md"

Registers the stream velocity view, with its transformation and backfill.

--8<-- "snippets/nb_16.md"

## Section 4: read features online

--8<-- "snippets/nb_18.md"

!!! note "Empty values are expected here"

    The aggregation and stream views show `NaN` or `None` until events arrive in Section 5.

## Section 5: stream ingestion

Sends a 5,000 crypto transaction for `CUST_000042` and reads the stream view before and after. `IS_HIGH_AMOUNT` changes to `1`.

--8<-- "snippets/nb_21.md"

Polls the aggregation view for up to 3 minutes. It updates from the `TRANSACTIONS` table every minute.

--8<-- "snippets/nb_23.md"

## Section 6: REST API

Prints the query and ingest endpoints, then calls both with your token.

--8<-- "snippets/nb_25.md"

--8<-- "snippets/nb_26.md"

--8<-- "snippets/nb_27.md"

## Section 7: train, register and serve a model

Builds the training set from the Feature Views.

--8<-- "snippets/nb_30.md"

Trains the XGBoost classifier.

--8<-- "snippets/nb_31.md"

Logs the model to the Model Registry.

--8<-- "snippets/nb_32.md"

Deploys the model as a service. The service looks up features itself, so callers send only a customer ID. The service takes a few minutes to start.

--8<-- "snippets/nb_34.md"

Waits for the service to be ready.

--8<-- "snippets/nb_36.md"

Sends a prediction request.

--8<-- "snippets/nb_37.md"

!!! success "Done when"

    The last cell prints a prediction response for three customers.
