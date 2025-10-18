# ClickHouse Data Warehouse Setup

This guide explains how to set up and use the ClickHouse data warehouse integration with the DataEngineer agent.

## 🚀 Quick Start with Docker

### 1. Start the Data Stack

```bash
# Start PostgreSQL and ClickHouse together
docker-compose up -d

# Check services are running
docker-compose ps
```

### 2. Configure Environment

```bash
# Copy and update environment file
cp .env.example .env

# Edit .env with your settings
nano .env
```

Required ClickHouse configuration in `.env`:
```bash
# ClickHouse Data Warehouse Configuration
CLICKHOUSE_HOST=localhost
CLICKHOUSE_PORT=9000
CLICKHOUSE_HTTP_PORT=8123
CLICKHOUSE_DATABASE=analytics
CLICKHOUSE_USER=default
CLICKHOUSE_PASSWORD=password
```

### 3. Install Dependencies

```bash
# Install with ClickHouse support
pip install -e .

# Or install development dependencies
pip install -e .[dev]
```

### 4. Test the Setup

```bash
# Test ClickHouse connection
python -c "from data_pipeline_agents.config.clickhouse import test_clickhouse_connection; test_clickhouse_connection()"

# Test full configuration
python -c "from data_pipeline_agents.config import get_settings; print('✅ Configuration loaded:', get_settings().clickhouse.host)"
```

## 🏗️ Data Warehouse Architecture

The ClickHouse integration provides three database layers:

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   PostgreSQL    │    │   raw_data      │    │   analytics     │
│  (Operational)  │───▶│  (ClickHouse)   │───▶│  (ClickHouse)   │
│                 │    │                 │    │                 │
│ • Live data     │    │ • Raw extracts  │    │ • Fact tables   │
│ • OLTP          │    │ • Staging       │    │ • Aggregations  │
│ • Normalized    │    │ • Historical    │    │ • Optimized     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### Database Schemas

- **`raw_data`**: Raw data extracts and staging tables
- **`analytics`**: Processed fact tables and analytical views
- **`staging`**: Temporary processing tables

## 🔧 DataEngineer Warehouse Tools

The DataEngineer agent now includes 5 new ClickHouse tools:

### 1. Extract to ClickHouse
```python
# Extract data from PostgreSQL to ClickHouse
extract_to_clickhouse(
    source_query="SELECT * FROM customers WHERE country = 'USA'",
    target_table="customers_usa",
    database="raw_data"
)
```

### 2. Bulk Load to Warehouse
```python
# Load CSV files directly to ClickHouse
bulk_load_to_warehouse(
    csv_file_path="/path/to/sales_data.csv",
    target_table="sales_raw",
    database="raw_data"
)
```

### 3. Create Analytical Tables
```python
# Transform raw data into analytical tables
create_analytical_tables(
    source_table="sales_raw",
    target_table="sales_fact",
    aggregation_config='''{
        "select": [
            "customer_id",
            "product_id", 
            "sum(quantity) as total_quantity",
            "sum(amount) as total_revenue",
            "toYear(order_date) as year",
            "toMonth(order_date) as month"
        ],
        "group_by": ["customer_id", "product_id", "year", "month"],
        "order_by": ["year", "month", "customer_id"]
    }'''
)
```

### 4. Warehouse Data Quality Check
```python
# Assess data quality in warehouse
warehouse_data_quality_check(
    table_name="customers_raw",
    database="raw_data"
)
```

### 5. Optimize Warehouse Table
```python
# Optimize table performance
optimize_warehouse_table(
    table_name="sales_fact",
    database="analytics"
)
```

## 📊 Usage Examples

### Example 1: Complete E&L Pipeline

```bash
# Using the DataEngineer agent
data-pipeline-agents "Extract all customer data from PostgreSQL to ClickHouse raw storage, then create an analytical customer fact table"
```

### Example 2: Bulk Data Loading

```bash
# Load CSV files into warehouse
data-pipeline-agents "Load the sales data CSV file into ClickHouse warehouse and perform data quality checks"
```

### Example 3: Create Analytics Tables

```bash
data-pipeline-agents "Create analytical tables for sales analysis with monthly aggregations by customer and product"
```

## 🔍 Monitoring and Management

### ClickHouse Web Interface
- **URL**: http://localhost:8123/play
- **User**: default
- **Password**: (as configured in .env)

### Adminer Database Tool
- **URL**: http://localhost:8080
- **Server**: clickhouse:8123
- **Username**: default
- **Password**: (as configured)

### Docker Management

```bash
# View logs
docker-compose logs clickhouse
docker-compose logs postgres

# Stop services
docker-compose down

# Stop and remove data
docker-compose down -v
```

## 🚀 Advanced Configuration

### Custom ClickHouse Settings

Edit `clickhouse/config/docker_related_config.xml` for custom configurations:

```xml
<!-- Increase memory for large datasets -->
<max_memory_usage>20000000000</max_memory_usage>

<!-- Enable additional query logging -->
<query_log>
    <database>system</database>
    <table>query_log</table>
    <flush_interval_milliseconds>5000</flush_interval_milliseconds>
</query_log>
```

### Performance Tuning

For production workloads:

```bash
# Add to docker-compose.yml under clickhouse service
ulimits:
  nofile:
    soft: 262144
    hard: 262144
  memlock:
    soft: -1
    hard: -1
```

## 🐛 Troubleshooting

### Common Issues

**Connection Failed:**
```bash
# Check if ClickHouse is running
docker-compose ps

# Check logs
docker-compose logs clickhouse

# Test connection manually
curl http://localhost:8123/ping
```

**Permission Errors:**
```bash
# Reset ClickHouse data directory
docker-compose down -v
docker-compose up -d
```

**Memory Issues:**
```bash
# Increase Docker memory limits
# Docker Desktop: Settings > Resources > Memory > 8GB+
```

### Debug Commands

```bash
# Test ClickHouse connection
python -c "from data_pipeline_agents.config.clickhouse import test_clickhouse_connection; test_clickhouse_connection()"

# Check available databases
python -c "
from data_pipeline_agents.config.clickhouse import get_clickhouse_client
client = get_clickhouse_client()
if client:
    print('Databases:', client.execute('SHOW DATABASES'))
"

# Check table sizes
python -c "
from data_pipeline_agents.config.clickhouse import get_clickhouse_client
client = get_clickhouse_client()
if client:
    result = client.execute('SELECT database, table, formatReadableSize(sum(bytes_on_disk)) as size FROM system.parts WHERE active GROUP BY database, table ORDER BY sum(bytes_on_disk) DESC')
    for row in result:
        print(f'{row[0]}.{row[1]}: {row[2]}')
"
```

## ✅ Success Verification

After setup, you should be able to:

1. ✅ Connect to ClickHouse: `test_clickhouse_connection()` returns True
2. ✅ Access web interface: http://localhost:8123/play loads
3. ✅ Run DataEngineer commands with warehouse tools
4. ✅ Extract data from PostgreSQL to ClickHouse
5. ✅ Create analytical tables and perform optimizations

Your DataEngineer agent now has enterprise-grade data warehouse capabilities! 🎉