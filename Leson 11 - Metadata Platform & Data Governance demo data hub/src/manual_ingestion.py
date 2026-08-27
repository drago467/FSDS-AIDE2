#!/usr/bin/env python3
"""
Manual DataHub Ingestion Script

This script manually creates metadata entities for the DataHub stack components
(Kafka, Elasticsearch, MySQL) and ingests them via the DataHub REST API.
"""

import requests
import json
import time
from typing import Dict, List, Any

class ManualDataHubIngestion:
    def __init__(self, gms_url="http://localhost:8080"):
        self.gms_url = gms_url
        self.session = requests.Session()

    def ingest_entity(self, urn: str, aspect_name: str, aspect_data: Dict[str, Any]):
        """Ingest a single entity aspect into DataHub"""
        url = f"{self.gms_url}/aspects"

        payload = {
            "proposal": {
                "entityType": urn.split(':')[2],
                "entityUrn": urn,
                "aspectName": aspect_name,
                "aspect": {
                    "value": json.dumps(aspect_data),
                    "contentType": "application/json"
                }
            }
        }

        try:
            response = self.session.post(
                url,
                json=payload,
                headers={"Content-Type": "application/json"}
            )

            if response.status_code in [200, 201]:
                print(f"✅ Successfully ingested {aspect_name} for {urn}")
                return True
            else:
                print(f"❌ Failed to ingest {aspect_name} for {urn}: {response.status_code}")
                print(f"Response: {response.text}")
                return False

        except Exception as e:
            print(f"❌ Error ingesting {aspect_name} for {urn}: {e}")
            return False

    def ingest_kafka_metadata(self):
        """Ingest Kafka topics and broker metadata"""
        print("\n🔹 Ingesting Kafka metadata...")

        # Kafka topics from DataHub stack
        kafka_topics = [
            "MetadataAuditEvent_v4",
            "MetadataChangeLog_Versioned_v1",
            "DataHubUsageEvent_v1",
            "MetadataChangeLog_Timeseries_v1"
        ]

        success_count = 0

        for topic in kafka_topics:
            topic_urn = f"urn:li:dataset:(urn:li:dataPlatform:kafka,{topic},PROD)"

            # Dataset properties
            dataset_props = {
                "description": f"Kafka topic {topic} from DataHub infrastructure",
                "name": topic,
                "platform": "urn:li:dataPlatform:kafka",
                "platformInstance": "datahub-kafka",
                "env": "PROD",
                "created": {"time": int(time.time() * 1000), "actor": "urn:li:corpuser:datahub"},
                "lastModified": {"time": int(time.time() * 1000), "actor": "urn:li:corpuser:datahub"}
            }

            if self.ingest_entity(topic_urn, "datasetProperties", dataset_props):
                success_count += 1

            # Schema metadata (simplified)
            schema_metadata = {
                "schemaName": topic,
                "platform": "urn:li:dataPlatform:kafka",
                "version": 0,
                "fields": [
                    {
                        "fieldPath": "key",
                        "nativeDataType": "string",
                        "type": {"type": {"com.linkedin.schema.StringType": {}}},
                        "description": "Message key"
                    },
                    {
                        "fieldPath": "value",
                        "nativeDataType": "string",
                        "type": {"type": {"com.linkedin.schema.StringType": {}}},
                        "description": "Message payload"
                    }
                ]
            }

            if self.ingest_entity(topic_urn, "schemaMetadata", schema_metadata):
                success_count += 1

        print(f"Kafka ingestion: {success_count}/{len(kafka_topics)*2} aspects successful")
        return success_count

    def ingest_elasticsearch_metadata(self):
        """Ingest Elasticsearch indices metadata"""
        print("\n🔹 Ingesting Elasticsearch metadata...")

        # Elasticsearch indices from DataHub
        es_indices = [
            "dataset_datasetprofileaspect_v1",
            "mlmodelaspect_v1",
            "datasetaspect_v1",
            "corpuseraspect_v1",
            "glossarytermaspect_v1"
        ]

        success_count = 0

        for index in es_indices:
            index_urn = f"urn:li:dataset:(urn:li:dataPlatform:elasticsearch,{index},PROD)"

            # Dataset properties
            dataset_props = {
                "description": f"Elasticsearch index {index} from DataHub search infrastructure",
                "name": index,
                "platform": "urn:li:dataPlatform:elasticsearch",
                "platformInstance": "datahub-elasticsearch",
                "env": "PROD",
                "created": {"time": int(time.time() * 1000), "actor": "urn:li:corpuser:datahub"},
                "lastModified": {"time": int(time.time() * 1000), "actor": "urn:li:corpuser:datahub"}
            }

            if self.ingest_entity(index_urn, "datasetProperties", dataset_props):
                success_count += 1

            # Basic schema
            schema_metadata = {
                "schemaName": index,
                "platform": "urn:li:dataPlatform:elasticsearch",
                "version": 0,
                "fields": [
                    {
                        "fieldPath": "urn",
                        "nativeDataType": "keyword",
                        "type": {"type": {"com.linkedin.schema.StringType": {}}},
                        "description": "Entity URN"
                    },
                    {
                        "fieldPath": "lastUpdated",
                        "nativeDataType": "date",
                        "type": {"type": {"com.linkedin.schema.DateType": {}}},
                        "description": "Last updated timestamp"
                    }
                ]
            }

            if self.ingest_entity(index_urn, "schemaMetadata", schema_metadata):
                success_count += 1

        print(f"Elasticsearch ingestion: {success_count}/{len(es_indices)*2} aspects successful")
        return success_count

    def ingest_mysql_metadata(self):
        """Ingest MySQL tables metadata"""
        print("\n🔹 Ingesting MySQL metadata...")

        # MySQL tables from DataHub
        mysql_tables = [
            "metadata_aspect_v2",
            "metadata_index",
            "dataset_properties",
            "corpuser_info",
            "dataset_usage_statistics"
        ]

        success_count = 0

        for table in mysql_tables:
            table_urn = f"urn:li:dataset:(urn:li:dataPlatform:mysql,datahub.{table},PROD)"

            # Dataset properties
            dataset_props = {
                "description": f"MySQL table {table} from DataHub metadata storage",
                "name": table,
                "platform": "urn:li:dataPlatform:mysql",
                "platformInstance": "datahub-mysql",
                "env": "PROD",
                "created": {"time": int(time.time() * 1000), "actor": "urn:li:corpuser:datahub"},
                "lastModified": {"time": int(time.time() * 1000), "actor": "urn:li:corpuser:datahub"}
            }

            if self.ingest_entity(table_urn, "datasetProperties", dataset_props):
                success_count += 1

            # Schema with common fields
            schema_metadata = {
                "schemaName": table,
                "platform": "urn:li:dataPlatform:mysql",
                "version": 0,
                "fields": [
                    {
                        "fieldPath": "id",
                        "nativeDataType": "BIGINT",
                        "type": {"type": {"com.linkedin.schema.NumberType": {}}},
                        "description": "Primary key"
                    },
                    {
                        "fieldPath": "urn",
                        "nativeDataType": "VARCHAR",
                        "type": {"type": {"com.linkedin.schema.StringType": {}}},
                        "description": "Entity URN"
                    },
                    {
                        "fieldPath": "aspect",
                        "nativeDataType": "JSON",
                        "type": {"type": {"com.linkedin.schema.StringType": {}}},
                        "description": "Aspect data"
                    }
                ]
            }

            if self.ingest_entity(table_urn, "schemaMetadata", schema_metadata):
                success_count += 1

        print(f"MySQL ingestion: {success_count}/{len(mysql_tables)*2} aspects successful")
        return success_count

    def create_lineage_relationships(self):
        """Create lineage between DataHub components"""
        print("\n🔹 Creating lineage relationships...")

        # Example: Kafka -> Elasticsearch (DataHub ingests from Kafka to ES)
        lineage_data = {
            "upstreams": [
                {
                    "dataset": "urn:li:dataset:(urn:li:dataPlatform:kafka,MetadataChangeLog_Versioned_v1,PROD)",
                    "type": "TRANSFORMED"
                }
            ]
        }

        downstream_urn = "urn:li:dataset:(urn:li:dataPlatform:elasticsearch,datasetaspect_v1,PROD)"

        success = self.ingest_entity(downstream_urn, "upstreamLineage", lineage_data)
        if success:
            print("✅ Created lineage: Kafka -> Elasticsearch")

        return 1 if success else 0

    def run_full_ingestion(self):
        """Run complete manual ingestion"""
        print("🚀 Starting manual DataHub infrastructure metadata ingestion...")
        print(f"Target DataHub GMS: {self.gms_url}")

        # Check DataHub health
        try:
            health_response = self.session.get(f"{self.gms_url}/health")
            if health_response.status_code != 200:
                print("❌ DataHub GMS is not healthy. Please ensure DataHub is running.")
                return False
        except Exception as e:
            print(f"❌ Cannot connect to DataHub GMS: {e}")
            return False

        print("✅ DataHub GMS is healthy")

        # Run ingestions
        total_success = 0

        total_success += self.ingest_kafka_metadata()
        total_success += self.ingest_elasticsearch_metadata()
        total_success += self.ingest_mysql_metadata()
        total_success += self.create_lineage_relationships()

        print(f"\n🎉 Manual ingestion completed!")
        print(f"Total successful ingestions: {total_success}")
        print(f"\n🌐 View the results in DataHub UI: http://localhost:9002")

        return total_success > 0

def main():
    """Main execution"""
    ingester = ManualDataHubIngestion()
    ingester.run_full_ingestion()

if __name__ == "__main__":
    main()