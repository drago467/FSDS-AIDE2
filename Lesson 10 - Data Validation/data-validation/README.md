## How-to guide

1. Create and install `conda` environment

    ```shell
    conda create -n data-validation python=3.9
    conda activate data-validation
    pip install -r requirements.txt
    ```

2. Start the docker compose

    ```shell
    docker compose -f docker-compose.yaml
    ```

3. Ingest a parquet file to PostgreSQL
    ```shell
    python utils/initialize_db.py
    ```
4. Profile data with `Deequ`
    ```
    python scripts/data_profiling.py
    ```

    Note: Please install Java if you don't have it following this link: https://docs.aws.amazon.com/corretto/latest/corretto-11-ug/generic-linux-install.html#debian-install-instruct. You can check if you have it already using the command `java -version`. 
5. Data validation with `GX`:
    Please check the notebooks in the `notebooks/` folder.

## Data

The data is taken from [this website](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)