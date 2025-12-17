import os

class Config:    
    # Database configuration
    gcp_project_id = os.getenv("GCP_PROJECT_ID")
    bigquery_dataset = os.getenv("BIGQUERY_DATASET", "wishlist_dataset")
    bigquery_table = os.getenv("BIGQUERY_TABLE", "wishlist_table")

    gcp_key_path = os.getenv("GCP_KEY_PATH", "gcp_key.json")