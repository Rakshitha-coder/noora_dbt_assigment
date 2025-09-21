#!/usr/bin/env python3
"""
Visualization Script for Noora Health WhatsApp Data
This script creates the required visualizations for the data engineering assignment.
"""

import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime, timedelta
import os
from google.cloud import bigquery
from google.oauth2 import service_account
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class WhatsAppDataVisualizer:
    def __init__(self, project_id, dataset_id, credentials_path=None):
        """
        Initialize the visualizer with BigQuery connection
        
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
            self.client = bigquery.Client(project=project_id)
        
        logger.info(f"Initialized BigQuery client for project: {project_id}")
    
    def execute_query(self, query):
        """Execute a BigQuery query and return results as DataFrame"""
        try:
            query_job = self.client.query(query)
            results = query_job.result()
            df = results.to_dataframe()
            logger.info(f"Query executed successfully, returned {len(df)} rows")
            return df
        except Exception as e:
            logger.error(f"Error executing query: {str(e)}")
            raise
    
    def get_user_activity_data(self, weeks_back=26):
        """
        Get user activity data for visualization
        Returns total and active users over time
        """
        query = f"""
        with weekly_activity as (
            select 
                date_trunc(inserted_at, week) as week_start,
                count(distinct user_id) as total_users,
                count(distinct case when direction = 'inbound' then user_id end) as active_users
            from `{self.project_id}.{self.dataset_id}.messages_transformed`
            where inserted_at >= date_sub(current_date(), interval {weeks_back} week)
            group by week_start
            order by week_start
        )
        select 
            week_start,
            total_users,
            active_users,
            round(active_users / nullif(total_users, 0) * 100, 2) as active_user_percentage
        from weekly_activity
        """
        return self.execute_query(query)
    
    def get_read_rate_data(self):
        """
        Get read rate data for outbound messages
        """
        query = f"""
        with outbound_messages as (
            select 
                message_uuid,
                latest_status,
                is_latest_read,
                is_latest_delivered,
                is_latest_failed
            from `{self.project_id}.{self.dataset_id}.messages_transformed`
            where direction = 'outbound'
              and is_latest_failed = 0
        )
        select 
            count(*) as total_non_failed_outbound,
            sum(is_latest_read) as read_messages,
            round(sum(is_latest_read) / count(*) * 100, 2) as read_rate_percentage
        from outbound_messages
        """
        return self.execute_query(query)
    
    def get_response_time_data(self):
        """
        Get response time data for read outbound messages
        """
        query = f"""
        with read_outbound_messages as (
            select 
                message_uuid,
                inserted_at as sent_time,
                latest_status_timestamp as read_time,
                timestamp_diff(latest_status_timestamp, inserted_at, minute) as response_time_minutes
            from `{self.project_id}.{self.dataset_id}.messages_transformed`
            where direction = 'outbound'
              and is_latest_failed = 0
              and is_latest_read = 1
              and latest_status_timestamp is not null
              and inserted_at is not null
        )
        select 
            response_time_minutes,
            case 
                when response_time_minutes <= 5 then '0-5 min'
                when response_time_minutes <= 15 then '5-15 min'
                when response_time_minutes <= 30 then '15-30 min'
                when response_time_minutes <= 60 then '30-60 min'
                when response_time_minutes <= 240 then '1-4 hours'
                when response_time_minutes <= 1440 then '4-24 hours'
                else '24+ hours'
            end as time_bucket
        from read_outbound_messages
        where response_time_minutes is not null
        """
        return self.execute_query(query)
    
    def get_weekly_status_data(self):
        """
        Get message status data for the last week
        """
        query = f"""
        with weekly_messages as (
            select 
                latest_status,
                count(*) as message_count
            from `{self.project_id}.{self.dataset_id}.messages_transformed`
            where inserted_at >= date_sub(current_date(), interval 7 day)
              and direction = 'outbound'
            group by latest_status
        )
        select 
            coalesce(latest_status, 'unknown') as status,
            message_count
        from weekly_messages
        order by message_count desc
        """
        return self.execute_query(query)
    
    def create_user_activity_chart(self, df):
        """Create user activity over time chart"""
        fig = go.Figure()
        
        # Add total users line
        fig.add_trace(go.Scatter(
            x=df['week_start'],
            y=df['total_users'],
            mode='lines+markers',
            name='Total Users',
            line=dict(color='#1f77b4', width=3),
            marker=dict(size=8)
        ))
        
        # Add active users line
        fig.add_trace(go.Scatter(
            x=df['week_start'],
            y=df['active_users'],
            mode='lines+markers',
            name='Active Users',
            line=dict(color='#ff7f0e', width=3),
            marker=dict(size=8)
        ))
        
        fig.update_layout(
            title='User Activity Over Time (Last 6 Months)',
            xaxis_title='Week',
            yaxis_title='Number of Users',
            hovermode='x unified',
            template='plotly_white',
            height=500
        )
        
        return fig
    
    def create_read_rate_chart(self, df):
        """Create read rate visualization"""
        read_rate = df['read_rate_percentage'].iloc[0]
        total_messages = df['total_non_failed_outbound'].iloc[0]
        read_messages = df['read_messages'].iloc[0]
        
        fig = go.Figure(go.Indicator(
            mode = "gauge+number+delta",
            value = read_rate,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "Read Rate (%)"},
            delta = {'reference': 80},  # Assuming 80% is a good benchmark
            gauge = {
                'axis': {'range': [None, 100]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, 50], 'color': "lightgray"},
                    {'range': [50, 80], 'color': "yellow"},
                    {'range': [80, 100], 'color': "green"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 90
                }
            }
        ))
        
        fig.update_layout(
            title=f'Read Rate for Non-Failed Outbound Messages<br><sub>Total: {total_messages:,} messages | Read: {read_messages:,} messages</sub>',
            height=400
        )
        
        return fig
    
    def create_response_time_chart(self, df):
        """Create response time distribution chart"""
        # Group by time buckets
        time_distribution = df.groupby('time_bucket').size().reset_index(name='count')
        
        # Define order for time buckets
        bucket_order = ['0-5 min', '5-15 min', '15-30 min', '30-60 min', '1-4 hours', '4-24 hours', '24+ hours']
        time_distribution['time_bucket'] = pd.Categorical(time_distribution['time_bucket'], categories=bucket_order, ordered=True)
        time_distribution = time_distribution.sort_values('time_bucket')
        
        fig = go.Figure(data=[
            go.Bar(
                x=time_distribution['time_bucket'],
                y=time_distribution['count'],
                marker_color=['#2E8B57', '#4169E1', '#FF6347', '#FFD700', '#FF8C00', '#DC143C', '#8B0000']
            )
        ])
        
        fig.update_layout(
            title='Response Time Distribution for Read Outbound Messages',
            xaxis_title='Time to Read',
            yaxis_title='Number of Messages',
            template='plotly_white',
            height=500
        )
        
        return fig
    
    def create_status_distribution_chart(self, df):
        """Create message status distribution for last week"""
        fig = go.Figure(data=[
            go.Pie(
                labels=df['status'],
                values=df['message_count'],
                hole=0.3,
                textinfo='label+percent+value'
            )
        ])
        
        fig.update_layout(
            title='Outbound Message Status Distribution (Last Week)',
            template='plotly_white',
            height=500
        )
        
        return fig
    
    def generate_all_visualizations(self):
        """Generate all required visualizations"""
        logger.info("Starting visualization generation...")
        
        try:
            # 1. User activity over time
            logger.info("Generating user activity chart...")
            user_activity_df = self.get_user_activity_data()
            user_activity_fig = self.create_user_activity_chart(user_activity_df)
            user_activity_fig.write_html("user_activity_over_time.html")
            logger.info("User activity chart saved as user_activity_over_time.html")
            
            # 2. Read rate
            logger.info("Generating read rate chart...")
            read_rate_df = self.get_read_rate_data()
            read_rate_fig = self.create_read_rate_chart(read_rate_df)
            read_rate_fig.write_html("read_rate_gauge.html")
            logger.info("Read rate chart saved as read_rate_gauge.html")
            
            # 3. Response time distribution
            logger.info("Generating response time chart...")
            response_time_df = self.get_response_time_data()
            response_time_fig = self.create_response_time_chart(response_time_df)
            response_time_fig.write_html("response_time_distribution.html")
            logger.info("Response time chart saved as response_time_distribution.html")
            
            # 4. Status distribution
            logger.info("Generating status distribution chart...")
            status_df = self.get_weekly_status_data()
            status_fig = self.create_status_distribution_chart(status_df)
            status_fig.write_html("message_status_distribution.html")
            logger.info("Status distribution chart saved as message_status_distribution.html")
            
            logger.info("All visualizations generated successfully!")
            
        except Exception as e:
            logger.error(f"Error generating visualizations: {str(e)}")
            raise

def main():
    """Main function to run the visualization script"""
    
    # Configuration - Update these values for your environment
    PROJECT_ID = os.getenv('GCP_PROJECT_ID', 'your-gcp-project-id')
    DATASET_ID = os.getenv('BIGQUERY_DATASET', 'noora_health_data')
    CREDENTIALS_PATH = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
    
    if PROJECT_ID == 'your-gcp-project-id':
        logger.warning("Please set GCP_PROJECT_ID environment variable or update the script")
        logger.info("You can also update the PROJECT_ID variable directly in this script")
        return
    
    # Initialize visualizer
    visualizer = WhatsAppDataVisualizer(PROJECT_ID, DATASET_ID, CREDENTIALS_PATH)
    
    # Generate all visualizations
    visualizer.generate_all_visualizations()

if __name__ == "__main__":
    main()
