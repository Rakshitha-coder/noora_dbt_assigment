#!/usr/bin/env python3
"""
Setup script for Noora Health WhatsApp Data Pipeline
This script helps users set up the environment and run the complete pipeline.
"""

import os
import sys
import subprocess
import logging
from pathlib import Path

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def check_python_version():
    """Check if Python version is 3.8 or higher"""
    if sys.version_info < (3, 8):
        logger.error("Python 3.8 or higher is required")
        return False
    logger.info(f"Python version: {sys.version}")
    return True

def install_dependencies():
    """Install required Python packages"""
    logger.info("Installing Python dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        logger.info("Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to install dependencies: {e}")
        return False

def check_environment_variables():
    """Check if required environment variables are set"""
    required_vars = ['GCP_PROJECT_ID', 'BIGQUERY_DATASET']
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        logger.warning(f"Missing environment variables: {', '.join(missing_vars)}")
        logger.info("Please set the following environment variables:")
        for var in missing_vars:
            logger.info(f"  export {var}='your-value'")
        return False
    
    logger.info("Environment variables are properly set")
    return True

def check_files():
    """Check if required files exist"""
    required_files = [
        'dbt_project.yml',
        'profiles.yml',
        'etl_load.py',
        'visualize.py',
        'messages.csv',
        'statuses.csv',
        'requirements.txt'
    ]
    
    missing_files = []
    for file in required_files:
        if not Path(file).exists():
            missing_files.append(file)
    
    if missing_files:
        logger.error(f"Missing required files: {', '.join(missing_files)}")
        return False
    
    logger.info("All required files are present")
    return True

def run_etl():
    """Run the ETL process"""
    logger.info("Running ETL process...")
    try:
        subprocess.check_call([sys.executable, "etl_load.py"])
        logger.info("ETL process completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"ETL process failed: {e}")
        return False

def run_dbt():
    """Run dbt models"""
    logger.info("Running dbt models...")
    try:
        # Install dbt dependencies
        subprocess.check_call(["dbt", "deps"])
        logger.info("dbt dependencies installed")
        
        # Run models
        subprocess.check_call(["dbt", "run"])
        logger.info("dbt models executed successfully")
        
        # Run tests
        subprocess.check_call(["dbt", "test"])
        logger.info("dbt tests passed")
        
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"dbt process failed: {e}")
        return False

def run_visualizations():
    """Run visualization script"""
    logger.info("Generating visualizations...")
    try:
        subprocess.check_call([sys.executable, "visualize.py"])
        logger.info("Visualizations generated successfully")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Visualization generation failed: {e}")
        return False

def main():
    """Main setup function"""
    logger.info("Starting Noora Health WhatsApp Data Pipeline Setup")
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Check required files
    if not check_files():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        sys.exit(1)
    
    # Check environment variables
    if not check_environment_variables():
        logger.warning("Please set the required environment variables and run the script again")
        sys.exit(1)
    
    # Run the pipeline
    logger.info("Starting data pipeline execution...")
    
    # Step 1: ETL
    if not run_etl():
        logger.error("Pipeline failed at ETL step")
        sys.exit(1)
    
    # Step 2: dbt
    if not run_dbt():
        logger.error("Pipeline failed at dbt step")
        sys.exit(1)
    
    # Step 3: Visualizations
    if not run_visualizations():
        logger.error("Pipeline failed at visualization step")
        sys.exit(1)
    
    logger.info("🎉 Pipeline completed successfully!")
    logger.info("Check the generated HTML files for visualizations:")
    logger.info("  - user_activity_over_time.html")
    logger.info("  - read_rate_gauge.html")
    logger.info("  - response_time_distribution.html")
    logger.info("  - message_status_distribution.html")

if __name__ == "__main__":
    main()
