from datetime import datetime
from google.cloud import bigquery
from google.api_core import exceptions
from google.oauth2.service_account import Credentials

from config import Config



class BigQueryDatabase():
    """BigQuery-based database for production use"""
    
    def __init__(self):
        self.project_id = Config.gcp_project_id
        self.dataset_id = Config.bigquery_dataset
        self.table_id = Config.bigquery_table
        credentials = Credentials.from_service_account_file(Config.gcp_key_path)
        self.client = bigquery.Client(project=self.project_id, credentials=credentials)
        self.full_table_id = f"{self.project_id}.{self.dataset_id}.{self.table_id}"
    
    def initialize(self) -> bool:
        """Create BigQuery dataset and table if they don't exist"""
        try:
            # Create dataset if it doesn't exist
            dataset_ref = self.client.dataset(self.dataset_id)
            try:
                self.client.get_dataset(dataset_ref)
                print(f"Dataset {self.dataset_id} already exists")
            except exceptions.NotFound:
                dataset = bigquery.Dataset(dataset_ref)
                dataset.location = "US"
                self.client.create_dataset(dataset)
                print(f"Created dataset {self.dataset_id}")
            
            # Create table if it doesn't exist
            schema = [
                bigquery.SchemaField("email", "STRING", mode="REQUIRED"),
                bigquery.SchemaField("feature_requested", "STRING", mode="NULLABLE"),
                bigquery.SchemaField("timestamp", "TIMESTAMP", mode="REQUIRED"),
            ]

            table_ref = dataset_ref.table(self.table_id)
            try:
                self.client.get_table(table_ref)
                print(f"Table {self.table_id} already exists")
            except exceptions.NotFound:
                table = bigquery.Table(table_ref, schema=schema)
                self.client.create_table(table)
                print(f"Created table {self.table_id}")
            
            return True
            
        except Exception as e:
            print(f"Error initializing BigQuery database: {e}")
            return False
    
    def get_existing_features(self, email: str) -> list:
        """Get all features requested by a specific email"""
        try:
            query = f"""
                SELECT feature_requested
                FROM `{self.full_table_id}`
                WHERE email = @email
            """
            job_config = bigquery.QueryJobConfig(
                query_parameters=[
                    bigquery.ScalarQueryParameter("email", "STRING", email)
                ]
            )
            query_job = self.client.query(query, job_config=job_config)
            results = query_job.result()
            return [row.feature_requested for row in results]
        except Exception as e:
            print(f"Error querying existing features: {e}")
            return []
    
    def insert_record(self, email: str, feature_requested: str) -> bool:
        """Insert a record into the BigQuery table"""
        try:
            # Check if this email and feature combination already exists
            existing_features = self.get_existing_features(email)
            
            if feature_requested in existing_features:
                print(f"Email {email} already requested feature: {feature_requested}")
                return True  # Return success as the record already exists
            
            rows_to_insert = [
                {
                    "email": email,
                    "feature_requested": feature_requested,
                    "timestamp": datetime.utcnow().isoformat()
                }
            ]
            errors = self.client.insert_rows_json(self.full_table_id, rows_to_insert)
            if errors:
                print(f"Errors occurred while inserting rows: {errors}")
                return False
            
            if existing_features:
                print(f"Added new feature '{feature_requested}' for existing email: {email}")
            else:
                print(f"Inserted new record for email: {email}")
            return True
        except Exception as e:
            print(f"Error inserting record into BigQuery: {e}")
            return False
        
        
def get_database():
    db = BigQueryDatabase()
    db.initialize()
    return db