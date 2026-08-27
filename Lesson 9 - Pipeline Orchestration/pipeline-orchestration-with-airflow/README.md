# How-to Guide
## Set up the environment
1. Start the docker compose for Airflow
    ```shell
    docker compose -f airflow-docker-compose.yaml up -d
    ```
<!-- 2. Start the docker compose for PostgreSQL database
    ```shell
    docker compose -f postgresql-docker-compose.yaml up -d
    ``` -->

<!-- ## Setup PostgreSQL connection
Set up connection in Airflow as follows:
![postgresql-connection](./imgs/postgresql-connection.png) -->

## DAGs

```shell
.
├── demo.py: A hello world dag
├── lightgbm
│   ├── build.sh
│   ├── Dockerfile
│   ├── docker.py: DAG using DockerOperator
│   ├── requirements.txt
│   └── train.py
├── python.py: DAG using Python code
└── sklearn.py: DAG using Python code running in a virtualenv
```