#!/usr/bin/env python3
"""
DataHub Demo Script - Showcasing Key Features with Demo Data

This script demonstrates DataHub's core features using the ingested demo data.
Run this after ingesting sample data with: datahub ingest -c sample_data_config.yml

Prerequisites:
- DataHub stack running (datahub-frontend on localhost:9002)
- Demo data ingested
- Python packages: requests, json, time
"""

import requests
import json
import time
from typing import Dict, List, Any

class DataHubDemo:
    def __init__(self, gms_url="http://localhost:8080", frontend_url="http://localhost:9002"):
        self.gms_url = gms_url
        self.frontend_url = frontend_url
        self.session = requests.Session()

    def print_header(self, title: str):
        """Print a formatted header for demo sections"""
        print("\n" + "="*60)
        print(f"  {title}")
        print("="*60)

    def print_step(self, step: str):
        """Print a formatted step"""
        print(f"\n🔹 {step}")

    def check_datahub_health(self):
        """Check if DataHub is running and healthy"""
        self.print_header("DATAHUB HEALTH CHECK")

        try:
            # Check GMS health
            gms_response = self.session.get(f"{self.gms_url}/health")
            gms_healthy = gms_response.status_code == 200
            print(f"GMS Health: {'✅ Healthy' if gms_healthy else '❌ Unhealthy'}")

            # Check Frontend
            frontend_response = self.session.get(f"{self.frontend_url}", timeout=5)
            frontend_healthy = frontend_response.status_code == 200
            print(f"Frontend: {'✅ Available' if frontend_healthy else '❌ Unavailable'}")

            return gms_healthy and frontend_healthy

        except Exception as e:
            print(f"❌ Error checking DataHub health: {e}")
            return False

    def search_entities(self, query: str = "*", entity_types: List[str] = None):
        """Demonstrate DataHub's search capabilities"""
        self.print_step(f"Searching for: '{query}'")

        search_payload = {
            "input": query,
            "start": 0,
            "count": 10
        }

        if entity_types:
            search_payload["filters"] = {
                "or": [{"field": "entity", "values": entity_types}]
            }

        try:
            response = self.session.post(
                f"{self.gms_url}/entities?action=search",
                json=search_payload,
                headers={"Content-Type": "application/json"}
            )

            if response.status_code == 200:
                results = response.json()
                entities = results.get('value', {}).get('entities', [])
                print(f"Found {len(entities)} entities:")

                for entity in entities[:5]:  # Show first 5
                    urn = entity.get('urn', 'Unknown')
                    entity_type = urn.split(':')[2] if ':' in urn else 'Unknown'
                    name = self._extract_name_from_urn(urn)
                    print(f"  - {entity_type}: {name}")

                return entities
            else:
                print(f"Search failed: {response.status_code}")
                return []

        except Exception as e:
            print(f"Error during search: {e}")
            return []

    def demonstrate_lineage(self):
        """Show data lineage capabilities"""
        self.print_header("DATA LINEAGE EXPLORATION")

        # Search for datasets with lineage
        self.print_step("Finding datasets with lineage relationships")
        datasets = self.search_entities("*", ["dataset"])

        if not datasets:
            print("No datasets found for lineage demo")
            return

        # Pick a dataset that likely has lineage
        sample_dataset = None
        for dataset in datasets:
            urn = dataset.get('urn', '')
            if 'hive' in urn.lower() or 'fct_users' in urn.lower():
                sample_dataset = urn
                break

        if not sample_dataset:
            sample_dataset = datasets[0].get('urn')

        self.print_step(f"Exploring lineage for: {self._extract_name_from_urn(sample_dataset)}")

        try:
            lineage_payload = {
                "urn": sample_dataset,
                "direction": "UPSTREAM",
                "start": 0,
                "count": 10
            }

            response = self.session.post(
                f"{self.gms_url}/relationships?action=findRelatedEntities",
                json=lineage_payload,
                headers={"Content-Type": "application/json"}
            )

            if response.status_code == 200:
                lineage_data = response.json()
                relationships = lineage_data.get('value', {}).get('entities', [])

                if relationships:
                    print(f"Found {len(relationships)} upstream dependencies:")
                    for rel in relationships:
                        related_urn = rel.get('urn', '')
                        name = self._extract_name_from_urn(related_urn)
                        print(f"  ⬅️  {name}")
                else:
                    print("No upstream lineage found for this dataset")
            else:
                print(f"Lineage query failed: {response.status_code}")

        except Exception as e:
            print(f"Error exploring lineage: {e}")

    def demonstrate_schema_discovery(self):
        """Show schema and metadata discovery"""
        self.print_header("SCHEMA & METADATA DISCOVERY")

        # Find a dataset with schema
        self.print_step("Finding datasets with schema information")
        datasets = self.search_entities("Sample", ["dataset"])

        if not datasets:
            print("No sample datasets found")
            return

        dataset_urn = datasets[0].get('urn')
        dataset_name = self._extract_name_from_urn(dataset_urn)

        self.print_step(f"Examining schema for: {dataset_name}")

        try:
            # Get dataset aspects including schema
            response = self.session.get(
                f"{self.gms_url}/entities/{dataset_urn}?aspects=schemaMetadata,datasetProperties"
            )

            if response.status_code == 200:
                entity_data = response.json()
                aspects = entity_data.get('aspects', {})

                # Show schema metadata
                schema_metadata = aspects.get('schemaMetadata')
                if schema_metadata:
                    fields = schema_metadata.get('fields', [])
                    print(f"Schema has {len(fields)} fields:")

                    for field in fields[:10]:  # Show first 10 fields
                        field_name = field.get('fieldPath', 'Unknown')
                        field_type = field.get('nativeDataType', 'Unknown')
                        description = field.get('description', 'No description')
                        print(f"  📊 {field_name}: {field_type}")
                        if description != 'No description':
                            print(f"      └─ {description}")

                # Show dataset properties
                dataset_props = aspects.get('datasetProperties')
                if dataset_props:
                    description = dataset_props.get('description', 'No description available')
                    print(f"\nDataset Description: {description}")

            else:
                print(f"Failed to get dataset details: {response.status_code}")

        except Exception as e:
            print(f"Error examining schema: {e}")

    def demonstrate_tags_and_glossary(self):
        """Show tags and business glossary features"""
        self.print_header("TAGS & BUSINESS GLOSSARY")

        # Search for tags
        self.print_step("Exploring available tags")
        tags = self.search_entities("*", ["tag"])

        if tags:
            print(f"Found {len(tags)} tags:")
            for tag in tags[:5]:
                tag_name = self._extract_name_from_urn(tag.get('urn', ''))
                print(f"  🏷️  {tag_name}")

        # Search for glossary terms
        self.print_step("Exploring business glossary")
        glossary_terms = self.search_entities("*", ["glossaryTerm"])

        if glossary_terms:
            print(f"Found {len(glossary_terms)} glossary terms:")
            for term in glossary_terms:
                term_name = self._extract_name_from_urn(term.get('urn', ''))
                print(f"  📚 {term_name}")

        # Show entities with tags
        self.print_step("Finding tagged datasets")
        tagged_datasets = self.search_entities("Legacy", ["dataset"])

        if tagged_datasets:
            print("Datasets tagged as 'Legacy':")
            for dataset in tagged_datasets:
                dataset_name = self._extract_name_from_urn(dataset.get('urn', ''))
                print(f"  🏷️  {dataset_name}")

    def demonstrate_data_profiles(self):
        """Show data profiling and quality features"""
        self.print_header("DATA PROFILING & QUALITY")

        self.print_step("Looking for datasets with data profiles")

        # Search for datasets that might have profiles
        datasets = self.search_entities("Hive", ["dataset"])

        if not datasets:
            print("No datasets found for profiling demo")
            return

        for dataset in datasets[:3]:
            dataset_urn = dataset.get('urn')
            dataset_name = self._extract_name_from_urn(dataset_urn)

            try:
                response = self.session.get(
                    f"{self.gms_url}/entities/{dataset_urn}?aspects=datasetProfile"
                )

                if response.status_code == 200:
                    entity_data = response.json()
                    profile = entity_data.get('aspects', {}).get('datasetProfile')

                    if profile:
                        print(f"\n📊 Profile for {dataset_name}:")
                        row_count = profile.get('rowCount')
                        column_count = profile.get('columnCount')

                        if row_count:
                            print(f"   Rows: {row_count:,}")
                        if column_count:
                            print(f"   Columns: {column_count}")

                        # Show field profiles
                        field_profiles = profile.get('fieldProfiles', [])
                        if field_profiles:
                            print("   Field Statistics:")
                            for field_profile in field_profiles[:3]:
                                field_path = field_profile.get('fieldPath', 'Unknown')
                                nulls = field_profile.get('nullCount', 0)
                                unique = field_profile.get('uniqueCount', 0)
                                print(f"     • {field_path}: {nulls} nulls, {unique} unique values")
                        break

            except Exception as e:
                print(f"Error getting profile for {dataset_name}: {e}")

    def demonstrate_ml_features(self):
        """Show ML model and feature management"""
        self.print_header("ML MODEL & FEATURE MANAGEMENT")

        # Search for ML models
        self.print_step("Exploring ML models")
        ml_models = self.search_entities("*", ["mlModel"])

        if ml_models:
            print(f"Found {len(ml_models)} ML models:")
            for model in ml_models:
                model_name = self._extract_name_from_urn(model.get('urn', ''))
                print(f"  🤖 {model_name}")

        # Search for feature tables
        self.print_step("Exploring feature tables")
        feature_tables = self.search_entities("*", ["mlFeatureTable"])

        if feature_tables:
            print(f"Found {len(feature_tables)} feature tables:")
            for table in feature_tables[:5]:
                table_name = self._extract_name_from_urn(table.get('urn', ''))
                print(f"  🎯 {table_name}")

        # Search for individual features
        self.print_step("Exploring individual features")
        features = self.search_entities("*", ["mlFeature"])

        if features:
            print(f"Found {len(features)} features:")
            for feature in features[:5]:
                feature_name = self._extract_name_from_urn(feature.get('urn', ''))
                print(f"  ⚡ {feature_name}")

    def demonstrate_dashboards_and_charts(self):
        """Show BI dashboard and chart discovery"""
        self.print_header("DASHBOARD & CHART DISCOVERY")

        # Search for dashboards
        self.print_step("Finding dashboards")
        dashboards = self.search_entities("*", ["dashboard"])

        if dashboards:
            print(f"Found {len(dashboards)} dashboards:")
            for dashboard in dashboards:
                dashboard_name = self._extract_name_from_urn(dashboard.get('urn', ''))
                print(f"  📊 {dashboard_name}")

        # Search for charts
        self.print_step("Finding charts")
        charts = self.search_entities("*", ["chart"])

        if charts:
            print(f"Found {len(charts)} charts:")
            for chart in charts:
                chart_name = self._extract_name_from_urn(chart.get('urn', ''))
                print(f"  📈 {chart_name}")

    def _extract_name_from_urn(self, urn: str) -> str:
        """Extract readable name from URN"""
        if not urn:
            return "Unknown"

        parts = urn.split(':')
        if len(parts) >= 3:
            # For dataset URNs like urn:li:dataset:(platform,name,env)
            if '(' in parts[-1]:
                inner = parts[-1].strip('()')
                name_parts = inner.split(',')
                if len(name_parts) >= 2:
                    return name_parts[1]  # Return the dataset name
            else:
                return parts[-1]

        return urn.split(':')[-1] if ':' in urn else urn

    def run_full_demo(self):
        """Run the complete DataHub feature demonstration"""
        print("🚀 DataHub Features Demo Starting...")
        print(f"Frontend URL: {self.frontend_url}")
        print(f"GMS API URL: {self.gms_url}")

        # Health check first
        if not self.check_datahub_health():
            print("\n❌ DataHub is not healthy. Please ensure your DataHub stack is running.")
            return

        # Run all demonstrations
        self.demonstrate_search_discovery()
        self.demonstrate_lineage()
        self.demonstrate_schema_discovery()
        self.demonstrate_tags_and_glossary()
        self.demonstrate_data_profiles()
        self.demonstrate_ml_features()
        self.demonstrate_dashboards_and_charts()

        # Final summary
        self.print_header("DEMO COMPLETE")
        print("🎉 DataHub demo completed successfully!")
        print(f"\n🌐 Visit the DataHub UI at: {self.frontend_url}")
        print("\n📝 Key features demonstrated:")
        print("   • Metadata Search & Discovery")
        print("   • Data Lineage Tracking")
        print("   • Schema Management")
        print("   • Tags & Business Glossary")
        print("   • Data Profiling & Quality")
        print("   • ML Model Management")
        print("   • Dashboard & Chart Discovery")

        print("\n💡 Next steps:")
        print("   • Explore the web UI for interactive features")
        print("   • Set up ingestion from your own data sources")
        print("   • Configure data quality rules and monitoring")
        print("   • Set up notifications and data governance workflows")

    def demonstrate_search_discovery(self):
        """Demonstrate search and discovery capabilities"""
        self.print_header("METADATA SEARCH & DISCOVERY")

        # General search
        self.search_entities("*")

        # Search by entity type
        self.print_step("Searching datasets only")
        self.search_entities("*", ["dataset"])

        # Search by keyword
        self.print_step("Searching for 'user' related entities")
        self.search_entities("user")

def main():
    """Main demo runner"""
    demo = DataHubDemo()
    demo.run_full_demo()

if __name__ == "__main__":
    main()