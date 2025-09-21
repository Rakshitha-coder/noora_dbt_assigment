# Noora Health WhatsApp Data Pipeline

This project implements an end-to-end data pipeline for analyzing WhatsApp-based intervention data from Noora Health. The pipeline extracts, transforms, and loads data into BigQuery, then creates comprehensive visualizations for business insights.

## 🎯 Assignment Overview

This project addresses the Noora Health Data Engineer hiring assignment, implementing:

1. **Data Extraction & Loading**: ETL pipeline to ingest WhatsApp message data into BigQuery
2. **Data Transformation**: dbt models to combine messages and statuses into a unified dataset
3. **Data Validation**: Comprehensive quality checks and duplicate detection
4. **Visualization**: Interactive charts for user activity, read rates, and response times
5. **Documentation**: Complete setup and usage instructions

## 📁 Project Structure

```
noora_dbt_assignment/
├── .gitignore                   # Git ignore rules
├── dbt_project.yml              # dbt project configuration
├── profiles.yml                 # BigQuery connection configuration
├── requirements.txt             # Python dependencies (cleaned)
├── etl_load.py                 # ETL script for BigQuery data loading
├── visualize.py                # Visualization script using Plotly
├── setup.py                    # Automated setup and pipeline execution
├── messages.csv                # WhatsApp messages data (sample)
├── statuses.csv                # WhatsApp statuses data (sample)
├── macros/                     # dbt macros for reusable logic
│   ├── get_user_id.sql         # Macro to derive user ID
│   └── get_message_content.sql # Macro to derive message content
├── models/
│   ├── sources.yml             # Source table definitions for BigQuery
│   ├── staging/                # Staging models (simplified)
│   │   ├── stg_messages.sql    # Cleaned messages data
│   │   └── stg_statuses.sql    # Cleaned statuses data
│   ├── marts/                  # Final transformed models
│   │   ├── messages_transformed.sql  # Combined messages + statuses (uses macros)
│   │   └── schema.yml          # Model documentation
│   └── analyses/               # Data validation queries
│       ├── data_validation.sql # Comprehensive quality checks
│       └── duplicate_analysis.sql # Duplicate detection
├── tests/                      # dbt tests
│   └── test_messages_transformed.sql # Basic data quality test
├── seeds/                      # dbt seeds directory
├── snapshots/                  # dbt snapshots directory
└── README.md                   # This file
```

## ✨ Recent Improvements

### **Code Quality Enhancements:**
- ✅ **Simplified Models**: Removed unnecessary derived columns, focused on essentials
- ✅ **Reusable Macros**: Created macros for common logic (`get_user_id`, `get_message_content`)
- ✅ **Clean Dependencies**: Removed unused packages from requirements.txt
- ✅ **Proper dbt Structure**: Added all required directories (tests, macros, seeds, snapshots)
- ✅ **Git Ready**: Added comprehensive .gitignore file
- ✅ **Basic Testing**: Added data quality test for transformed model

### **Performance Optimizations:**
- ✅ **Streamlined Staging**: Minimal processing in staging models
- ✅ **Efficient Joins**: Optimized message-status joins with proper deduplication
- ✅ **Focused Transformations**: Only essential derived fields in final model

## 🚀 Quick Start

### Prerequisites

1. **Google Cloud Platform Account** with BigQuery enabled
2. **Service Account** with BigQuery permissions
3. **Python 3.8+** with pip
4. **dbt CLI** installed

### 1. Environment Setup

   ```bash
# Clone the repository
git clone <repository-url>
cd noora_dbt_assignment

# Install Python dependencies
   pip install -r requirements.txt

# Install dbt BigQuery adapter
pip install dbt-bigquery
```

### 2. Configure BigQuery Connection

Update `profiles.yml` with your GCP project details:

```yaml
noora_dbt_assignment:
  target: dev
  outputs:
    dev:
      type: bigquery
      method: service-account
      project: your-gcp-project-id  # Replace with your project ID
      dataset: noora_health_data
      keyfile: /path/to/service-account-key.json  # Replace with your key path
      location: US
```

### 3. Set Environment Variables

   ```bash
export GCP_PROJECT_ID="your-gcp-project-id"
export BIGQUERY_DATASET="noora_health_data"
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/service-account-key.json"
   ```

### 4. Run the Complete Pipeline

**Option A: Automated Setup (Recommended)**
```bash
# Run the complete pipeline with one command
python setup.py
```

**Option B: Manual Steps**
```bash
# Step 1: Load data into BigQuery
python etl_load.py

# Step 2: Install dbt dependencies
dbt deps

# Step 3: Run data transformations
dbt run

# Step 4: Run data quality tests
dbt test

# Step 5: Generate visualizations
python visualize.py
```

## 📊 Data Pipeline Details

### ETL Process (`etl_load.py`)

The ETL script performs the following operations:

1. **Connects to BigQuery** using service account credentials
2. **Creates dataset** if it doesn't exist
3. **Loads CSV data** into BigQuery tables:
   - `raw_messages`: WhatsApp message data
   - `raw_statuses`: Message status tracking data
4. **Handles data types** and timestamp conversions
5. **Provides logging** and error handling

**Key Features:**
- Automatic schema detection
- Data type conversion (timestamps, booleans)
- Overwrite existing data (configurable)
- Comprehensive error handling and logging

### Data Transformation (dbt Models)

#### Staging Models

**`stg_messages.sql`**
- Cleans and standardizes message data
- Preserves all original fields from the source
- Filters out records with missing UUIDs
- Minimal processing to maintain data integrity

**`stg_statuses.sql`**
- Cleans and standardizes status data
- Adds essential boolean flags (is_read, is_delivered, is_failed)
- Filters out records with missing status or message_uuid
- Focuses only on fields needed for the final model

#### Mart Model

**`messages_transformed.sql`**
- **Combines messages and statuses** into a unified dataset
- **Preserves all status information** (not just latest)
- **Uses reusable macros** for consistent logic (`get_user_id`, `get_message_content`)
- **Essential derived fields only** for optimal performance
- **Proper deduplication** to ensure one row per message
- **Clean, maintainable code** with clear business logic

### Data Validation

#### Duplicate Detection (`duplicate_analysis.sql`)
- Identifies messages with identical content and similar timestamps
- Classifies duplicates by confidence level (exact, near, possible)
- Provides risk assessment for manual review

#### Quality Checks (`data_validation.sql`)
- **Missing critical fields**: UUIDs, user IDs, timestamps
- **Inconsistent status information**: Failed but delivered, read but not delivered
- **Timestamp issues**: Future timestamps, invalid sequences
- **Unusual patterns**: Very long messages, test messages, bot anomalies

### dbt Macros

#### Reusable Logic (`macros/`)
- **`get_user_id.sql`**: Standardizes user ID derivation logic
- **`get_message_content.sql`**: Unified message content handling
- **DRY Principle**: Eliminates code duplication across models
- **Maintainable**: Single source of truth for business logic

### Testing

#### Data Quality Tests (`tests/`)
- **`test_messages_transformed.sql`**: Validates essential fields are not null
- **Extensible**: Easy to add more comprehensive tests
- **Automated**: Runs with `dbt test` command

## 📈 Visualizations

The visualization script (`visualize.py`) creates four interactive HTML charts:

### 1. User Activity Over Time
- **Total users** vs **Active users** (last 6 months)
- Weekly aggregation showing user engagement trends
- Interactive line chart with hover details

### 2. Read Rate Gauge
- **Fraction of non-failed outbound messages** that were read
- Gauge visualization with color-coded performance zones
- Benchmark comparison and delta indicators

### 3. Response Time Distribution
- **Time between sent and read** for outbound messages
- Bucketed into meaningful time ranges (0-5 min, 5-15 min, etc.)
- Bar chart showing user response patterns

### 4. Message Status Distribution
- **Outbound message statuses** for the last week
- Pie chart showing sent, delivered, read, failed percentages
- Real-time status tracking visualization

## 🔍 Data Schema

### Messages Table
| Field | Type | Description |
|-------|------|-------------|
| `id` | INTEGER | Unique message identifier (not primary key) |
| `content` | STRING | Message text content (inbound only) |
| `message_type` | STRING | Type of message (text, interactive, button) |
| `masked_addressee` | STRING | Recipient identifier |
| `masked_from_addr` | STRING | Sender identifier |
| `direction` | STRING | inbound/outbound |
| `external_timestamp` | TIMESTAMP | WhatsApp processing time |
| `is_deleted` | BOOLEAN | Deletion status |
| `last_status` | STRING | Latest message status |
| `rendered_content` | STRING | Formatted content (outbound only) |
| `uuid` | STRING | **PRIMARY KEY** - Universal unique identifier |
| `inserted_at` | TIMESTAMP | Database insertion time |

### Statuses Table
| Field | Type | Description |
|-------|------|-------------|
| `id` | INTEGER | **PRIMARY KEY** - Unique status identifier (auto-incremented) |
| `status` | STRING | Message status (sent, delivered, read, failed, deleted) |
| `timestamp` | TIMESTAMP | Status change time |
| `uuid` | STRING | Unique identifier for the status record |
| `message_uuid` | STRING | **FOREIGN KEY** - Links to message.uuid |
| `number_id` | STRING | Phone number identifier |
| `inserted_at` | TIMESTAMP | Database insertion time |

## 🧪 Testing & Validation

### dbt Tests
```bash
# Run all tests
dbt test

# Run specific test categories
dbt test --select test_type:singular
dbt test --select test_type:generic
```

### Data Quality Checks
```bash
# Run validation queries
dbt run-operation data_validation
dbt run-operation duplicate_analysis
```

### Manual Validation
1. **Check data completeness**: Ensure all messages have corresponding statuses
2. **Verify timestamps**: Confirm logical time sequences
3. **Validate user counts**: Cross-check with expected user base
4. **Review edge cases**: Handle deleted messages, failed deliveries

## 🛠️ Troubleshooting

### Common Issues

**BigQuery Connection Errors**
```bash
# Verify service account permissions
gcloud auth application-default login

# Check project ID and dataset
bq ls --project_id=your-project-id
```

**dbt Model Errors**
```bash
# Check model compilation
dbt compile

# Run with debug logging
dbt run --debug
```

**Visualization Issues**
```bash
# Verify data exists in transformed table
bq query --use_legacy_sql=false "SELECT COUNT(*) FROM your-project.noora_health_data.messages_transformed"
```

### Performance Optimization

1. **Partition large tables** by date
2. **Cluster by user_id** for user-specific queries
3. **Use incremental models** for large datasets
4. **Optimize query patterns** in visualizations

## 📋 Assignment Requirements Checklist

- ✅ **Extract and load data**: ETL script loads CSV data into BigQuery
- ✅ **Transform data**: dbt models combine messages and statuses preserving all information
- ✅ **Detect duplicates**: Comprehensive duplicate detection with confidence scoring
- ✅ **Data validation**: Multiple quality checks for consistency and completeness
- ✅ **Visualizations**: All four required charts with interactive features
- ✅ **Documentation**: Complete setup instructions and code documentation
- ✅ **Code organization**: Clear structure with proper documentation

### **Bonus Improvements:**
- ✅ **Automated Setup**: One-command pipeline execution with `setup.py`
- ✅ **Reusable Macros**: DRY principle with dbt macros
- ✅ **Clean Dependencies**: Optimized requirements.txt
- ✅ **Git Ready**: Comprehensive .gitignore and proper structure
- ✅ **Basic Testing**: Data quality tests for validation
- ✅ **Performance Optimized**: Streamlined models and efficient queries

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is created for the Noora Health Data Engineer assignment.

## 📞 Support

For questions about this implementation:
1. Check the troubleshooting section
2. Review the dbt documentation
3. Consult BigQuery documentation for connection issues

---

**Note**: This pipeline is designed for the Noora Health WhatsApp intervention data and follows the specific requirements outlined in the assignment. The implementation prioritizes data quality, comprehensive analysis, and clear documentation.