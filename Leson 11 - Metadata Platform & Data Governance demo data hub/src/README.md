# DataHub Metadata Platform Setup Guide

## Quick Installation

How to install DataHub:

```shell
conda create -n dh python=3.9
pip install -r requirements.txt
datahub docker quickstart
```

After running the command `datahub docker quickstart`, you can also see the `docker-compose` file under `$YOUR-HOME-DIR/.datahub/quickstart`.

Please refer more to [this tutorial](https://datahubproject.io/docs/quickstart/) for installation.

You should see the following image if everything goes well.
![Successful Installation](./imgs/successful_installation.png)

## Alternative Setup with Podman

If you prefer using Podman instead of Docker:

### 1. Start DataHub Stack with Podman

```bash
# Start DataHub using podman-compose
podman-compose -f datahub-docker-compose.yml up -d

# Check running containers
podman ps

# Verify all services are healthy (wait ~2-3 minutes)
podman ps --format "table {{.Names}}\t{{.Status}}"
```

### 2. Install DataHub CLI

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install DataHub CLI
pip install acryl-datahub

# Verify installation
datahub version
```

### 3. Data Ingestion Setup

#### A. Demo Data Ingestion

Ingest sample data to explore DataHub features:

```bash
# Create demo data config
cat > sample_data_config.yml << EOF
source:
  type: "demo-data"
  config: {}

sink:
  type: "datahub-rest"
  config:
    server: "http://localhost:8080"
EOF

# Ingest demo data
datahub ingest -c sample_data_config.yml

# Expected output: ~103 entities ingested (datasets, ML models, dashboards, etc.)
```

#### B. PostgreSQL Setup and Ingestion

```bash
# Start PostgreSQL
POSTGRES_USER=postgres POSTGRES_PASSWORD=changeme podman-compose -f postgresql-docker-compose.yaml up -d

# Wait for PostgreSQL to be ready
sleep 15

# Initialize database with sample data
pip install psycopg2-binary numpy
python utils/init_db.py

# Expected: Creates 'sensor_data' table with 1000 rows of random data
```

#### C. DataHub Infrastructure Ingestion

Create ingestion configs for DataHub's own infrastructure components:

**Kafka Ingestion:**
```bash
# Create kafka_ingestion.yml
cat > kafka_ingestion.yml << EOF
source:
  type: "kafka"
  config:
    connection:
      bootstrap: "localhost:9092"
      schema_registry_url: "http://localhost:8081"
    topic_patterns:
      allow:
        - ".*"
    platform_instance: "datahub-kafka"
    env: "PROD"

sink:
  type: "datahub-rest"
  config:
    server: "http://localhost:8080"
EOF
```

**MySQL Ingestion:**
```bash
# Create mysql_ingestion.yml
cat > mysql_ingestion.yml << EOF
source:
  type: "mysql"
  config:
    host_port: "localhost:3306"
    username: "datahub"
    password: "datahub"
    database: "datahub"
    schema_pattern:
      allow:
        - "datahub"
    table_pattern:
      allow:
        - ".*"
    platform_instance: "datahub-mysql"
    env: "PROD"
    profiling:
      enabled: true
    include_table_lineage: true

sink:
  type: "datahub-rest"
  config:
    server: "http://localhost:8080"
EOF
```

**Elasticsearch Ingestion:**
```bash
# Create elasticsearch_ingestion.yml
cat > elasticsearch_ingestion.yml << EOF
source:
  type: "elasticsearch"
  config:
    host: "localhost"
    port: 9200
    protocol: "http"
    index_pattern:
      allow:
        - ".*"
    platform_instance: "datahub-elasticsearch"
    env: "PROD"

sink:
  type: "datahub-rest"
  config:
    server: "http://localhost:8080"
EOF
```

**Install Required Dependencies:**
```bash
# Install connector dependencies
pip install 'acryl-datahub[mysql,kafka,elasticsearch]'
pip install pymysql 'sqlalchemy<2.0'

# Run ingestion (if dependencies work correctly)
datahub ingest -c mysql_ingestion.yml
datahub ingest -c kafka_ingestion.yml
datahub ingest -c elasticsearch_ingestion.yml
```

### 4. Demo and Exploration Scripts

#### DataHub Features Demo Script

Run the comprehensive demo to explore DataHub features:

```bash
# Run feature demonstration
python datahub_demo_script.py

# This script demonstrates:
# - Metadata search & discovery
# - Data lineage exploration
# - Schema introspection
# - Tags & business glossary
# - Data profiling capabilities
# - ML model management
# - Dashboard cataloging
```

#### Manual Infrastructure Ingestion (Alternative)

If CLI connectors have issues, use the manual REST API approach:

```bash
# Run manual metadata ingestion
python manual_ingestion.py

# Creates metadata for:
# - Kafka topics (MetadataAuditEvent_v4, MetadataChangeLog_Versioned_v1, etc.)
# - Elasticsearch indices (dataset_datasetprofileaspect_v1, etc.)
# - MySQL tables (metadata_aspect_v2, metadata_index, etc.)
# - Lineage relationships between components
```

### 5. Access DataHub UI

Once everything is running:

```bash
# DataHub Frontend
http://localhost:9002

# DataHub GMS API
http://localhost:8080

# Check health
curl http://localhost:8080/health
```

### 6. Available Services and Ports

| Service | Port | Purpose |
|---------|------|---------|
| DataHub Frontend | 9002 | Web UI |
| DataHub GMS | 8080 | Metadata API |
| MySQL | 3306 | Metadata Storage |
| Elasticsearch | 9200 | Search Index |
| Kafka | 9092 | Event Streaming |
| Schema Registry | 8081 | Schema Management |
| PostgreSQL | 5432 | Sample Data |

### 7. Troubleshooting

**Container Issues:**
```bash
# Check container logs
podman logs <container-name>

# Restart services
podman-compose -f datahub-docker-compose.yml restart

# Clean restart
podman-compose -f datahub-docker-compose.yml down
podman-compose -f datahub-docker-compose.yml up -d
```

**Dependency Issues:**
```bash
# Use compatible versions
pip install 'acryl-datahub==0.13.2'
pip install 'sqlalchemy<2.0'

# Alternative: Use DataHub UI for ingestion
# Go to http://localhost:9002 -> Ingestion -> Sources
```

**Memory Issues:**
```bash
# Increase container memory limits in docker-compose file
# Or reduce services if running on limited hardware
```

## Files Created

- `sample_data_config.yml` - Demo data ingestion config
- `kafka_ingestion.yml` - Kafka metadata ingestion config
- `mysql_ingestion.yml` - MySQL metadata ingestion config
- `elasticsearch_ingestion.yml` - Elasticsearch metadata ingestion config
- `datahub_demo_script.py` - Comprehensive feature demonstration script
- `manual_ingestion.py` - Manual REST API ingestion script

## Concepts

There are some concepts of DataHub you should keep in mind: https://github.com/datahub-project/datahub/blob/master/docs/what-is-datahub/datahub-concepts.md