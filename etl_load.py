#!/usr/bin/env python3
"""
ETL Script for Noora Health WhatsApp Data
This script loads CSV data into BigQuery tables for the data pipeline.
"""

import pandas as pd
import os
from google.cloud import bigquery
from google.oauth2 import service_account
import logging
from datetime import datetime

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class BigQueryETL:
    def __init__(self, project_id, dataset_id, credentials_path=None):
        """
        Initialize BigQuery ETL client
        
        Args:
            project_id (str): GCP project ID
            dataset_id (str): BigQuery dataset ID
            credentials_path (str): Path to service account key file (optional)
        """
        self.project_id = project_id
        self.dataset_id = dataset_id
        
        # Initialize BigQuery client
        if credentials_path and os.path.exists(credentials_path):
            credentials = service_account.Credentials.from_service_account_file(credentials_path)
            self.client = bigquery.Client(credentials=credentials, project=project_id)
        else:
            # Use default credentials (e.g., from environment or gcloud auth)
            self.client = bigquery.Client(project=project_id)
        
        logger.info(f"Initialized BigQuery client for project: {project_id}")
    
    def create_dataset(self):
        """Create BigQuery dataset if it doesn't exist"""
        dataset_ref = self.client.dataset(self.dataset_id)
        
        try:
            dataset = self.client.get_dataset(dataset_ref)
            logger.info(f"Dataset {self.dataset_id} already exists")
        except Exception:
            dataset = bigquery.Dataset(dataset_ref)
            dataset.location = "US"
            dataset = self.client.create_dataset(dataset, timeout=30)
            logger.info(f"Created dataset {self.dataset_id}")
    
    def load_csv_to_bigquery(self, csv_file_path, table_name, schema=None):
        """
        Load CSV data into BigQuery table
        
        Args:
            csv_file_path (str): Path to CSV file
            table_name (str): Name of the BigQuery table
            schema (list): Optional schema definition
        """
        try:
            # Read CSV file
            logger.info(f"Reading CSV file: {csv_file_path}")
            df = pd.read_csv(csv_file_path)
            
            # Convert timestamp columns to datetime
            timestamp_columns = ['external_timestamp', 'last_status_timestamp', 'inserted_at', 'updated_at', 'timestamp']
            for col in timestamp_columns:
                if col in df.columns:
                    df[col] = pd.to_datetime(df[col], errors='coerce')
            
            # Define table reference
            table_ref = self.client.dataset(self.dataset_id).table(table_name)
            
            # Configure load job
            job_config = bigquery.LoadJobConfig(
                source_format=bigquery.SourceFormat.CSV,
                skip_leading_rows=1,
                autodetect=True,
                write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE  # Overwrite existing data
            )
            
            if schema:
                job_config.schema = schema
            
            # Load data
            logger.info(f"Loading data into table: {table_name}")
            job = self.client.load_table_from_dataframe(df, table_ref, job_config=job_config)
            job.result()  # Wait for job to complete
            
            # Get table info
            table = self.client.get_table(table_ref)
            logger.info(f"Loaded {table.num_rows} rows into {table_name}")
            
        except Exception as e:
            logger.error(f"Error loading {csv_file_path} to {table_name}: {str(e)}")
            raise
    
    def run_etl(self, messages_csv_path="messages.csv", statuses_csv_path="statuses.csv"):
        """
        Run the complete ETL process
        
        Args:
            messages_csv_path (str): Path to messages CSV file
            statuses_csv_path (str): Path to statuses CSV file
        """
        try:
            logger.info("Starting ETL process...")
            
            # Create dataset
            self.create_dataset()
            
            # Load messages data
            if os.path.exists(messages_csv_path):
                self.load_csv_to_bigquery(messages_csv_path, "raw_messages")
            else:
                logger.error(f"Messages CSV file not found: {messages_csv_path}")
                return False
            
            # Load statuses data
            if os.path.exists(statuses_csv_path):
                self.load_csv_to_bigquery(statuses_csv_path, "raw_statuses")
            else:
                logger.error(f"Statuses CSV file not found: {statuses_csv_path}")
                return False
            
            logger.info("ETL process completed successfully!")
            return True
            
        except Exception as e:
            logger.error(f"ETL process failed: {str(e)}")
            return False

def main():
    """Main function to run the ETL process"""
    
    # Configuration - Update these values for your environment
    PROJECT_ID = os.getenv('GCP_PROJECT_ID', 'your-gcp-project-id')
    DATASET_ID = os.getenv('BIGQUERY_DATASET', 'noora_health_data')
    CREDENTIALS_PATH = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
    
    if PROJECT_ID == 'your-gcp-project-id':
        logger.warning("Please set GCP_PROJECT_ID environment variable or update the script")
        logger.info("You can also update the PROJECT_ID variable directly in this script")
    
    # Initialize ETL client
    etl = BigQueryETL(PROJECT_ID, DATASET_ID, CREDENTIALS_PATH)
    
    # Run ETL process
    success = etl.run_etl()
    
    if success:
        logger.info("ETL process completed successfully!")
        logger.info("You can now run dbt to transform the data:")
        logger.info("  dbt deps")
        logger.info("  dbt run")
    else:
        logger.error("ETL process failed!")
        exit(1)

if __name__ == "__main__":
    main()