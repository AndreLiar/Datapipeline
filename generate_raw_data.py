#!/usr/bin/env python3
"""
Raw Data Generator for Ecommerce Business
Generates realistic ecommerce raw data and loads it into PostgreSQL
for Data Engineering Agent ETL pipeline creation.
"""

import os
import sys
import pandas as pd
import numpy as np
import psycopg2
from datetime import datetime, timedelta
import random
from faker import Faker
import json
from pathlib import Path

# Add src to path for database config
sys.path.append(str(Path(__file__).parent / "src"))

try:
    from data_pipeline_agents.config.settings import get_settings
    USE_CONFIG = True
except ImportError:
    USE_CONFIG = False
    print("⚠️  Using fallback database configuration")

# Initialize Faker for realistic data
fake = Faker(['en_US', 'en_GB', 'fr_FR', 'de_DE', 'es_ES'])
Faker.seed(42)
np.random.seed(42)
random.seed(42)

class EcommerceDataGenerator:
    """Generate realistic ecommerce raw data for ETL pipeline testing."""
    
    def __init__(self):
        self.customers_count = 5000
        self.products_count = 200
        self.orders_count = 15000
        self.reviews_count = 8000
        self.website_events_count = 50000
        
        # Product categories for ecommerce
        self.categories = [
            'Electronics', 'Clothing', 'Home & Garden', 'Sports & Outdoors',
            'Books', 'Health & Beauty', 'Toys & Games', 'Automotive',
            'Jewelry', 'Food & Beverages', 'Pet Supplies', 'Office Supplies'
        ]
        
        # Country codes and currencies
        self.countries = {
            'US': 'USD', 'CA': 'CAD', 'GB': 'GBP', 'DE': 'EUR', 
            'FR': 'EUR', 'ES': 'EUR', 'IT': 'EUR', 'AU': 'AUD',
            'JP': 'JPY', 'BR': 'BRL', 'IN': 'INR', 'MX': 'MXN'
        }
        
    def generate_customers(self) -> pd.DataFrame:
        """Generate raw customer data with data quality issues."""
        print("📊 Generating customer data...")
        
        customers = []
        for i in range(self.customers_count):
            # Introduce data quality issues
            missing_email = random.random() < 0.05  # 5% missing emails
            invalid_phone = random.random() < 0.08  # 8% invalid phones
            duplicate_chance = random.random() < 0.03  # 3% potential duplicates
            
            customer = {
                'customer_id': f"CUST_{i+1:06d}",
                'first_name': fake.first_name(),
                'last_name': fake.last_name(),
                'email': None if missing_email else fake.email(),
                'phone': "INVALID" if invalid_phone else fake.phone_number(),
                'date_of_birth': fake.date_of_birth(minimum_age=18, maximum_age=80),
                'gender': random.choice(['M', 'F', 'Other', None]),
                'country_code': random.choice(list(self.countries.keys())),
                'city': fake.city(),
                'postal_code': fake.postcode(),
                'registration_date': fake.date_between(start_date='-3y', end_date='today'),
                'customer_tier': random.choice(['Bronze', 'Silver', 'Gold', 'Platinum']),
                'marketing_opt_in': random.choice([True, False, None]),
                'last_login': fake.date_between(start_date='-6m', end_date='today') if random.random() > 0.1 else None,
                'account_status': random.choice(['Active', 'Inactive', 'Suspended']) if random.random() > 0.02 else None
            }
            
            # Create some duplicates (data quality issue)
            if duplicate_chance and i > 100:
                # Copy data from a previous customer
                prev_customer = customers[random.randint(0, i-1)]
                customer['email'] = prev_customer['email']
                customer['phone'] = prev_customer['phone']
            
            customers.append(customer)
        
        df = pd.DataFrame(customers)
        print(f"✅ Generated {len(df)} customers with intentional data quality issues")
        return df
    
    def generate_products(self) -> pd.DataFrame:
        """Generate raw product catalog data."""
        print("📦 Generating product data...")
        
        products = []
        for i in range(self.products_count):
            # Introduce data quality issues
            missing_description = random.random() < 0.1  # 10% missing descriptions
            invalid_price = random.random() < 0.05  # 5% invalid prices
            
            product = {
                'product_id': f"PROD_{i+1:05d}",
                'product_name': fake.catch_phrase(),
                'category': random.choice(self.categories),
                'brand': fake.company(),
                'description': None if missing_description else fake.text(max_nb_chars=200),
                'price': -1 if invalid_price else round(random.uniform(5.99, 999.99), 2),
                'cost': round(random.uniform(2.99, 500.00), 2),
                'weight_kg': round(random.uniform(0.1, 50.0), 2),
                'dimensions': f"{random.randint(5,50)}x{random.randint(5,50)}x{random.randint(2,30)}cm",
                'stock_quantity': random.randint(-5, 1000),  # Some negative stock (data issue)
                'supplier_id': f"SUP_{random.randint(1, 50):03d}",
                'created_date': fake.date_between(start_date='-2y', end_date='today'),
                'last_updated': fake.date_between(start_date='-1m', end_date='today'),
                'is_active': random.choice([True, False]),
                'rating_avg': round(random.uniform(1.0, 5.0), 1) if random.random() > 0.15 else None,
                'review_count': random.randint(0, 500)
            }
            products.append(product)
        
        df = pd.DataFrame(products)
        print(f"✅ Generated {len(df)} products")
        return df
    
    def generate_orders(self, customers_df: pd.DataFrame, products_df: pd.DataFrame) -> pd.DataFrame:
        """Generate raw orders data."""
        print("🛒 Generating orders data...")
        
        orders = []
        order_details = []
        
        for i in range(self.orders_count):
            # Introduce data quality issues
            missing_customer = random.random() < 0.02  # 2% missing customer references
            invalid_date = random.random() < 0.03  # 3% invalid dates
            
            customer_id = None if missing_customer else random.choice(customers_df['customer_id'].values)
            order_date = fake.date_between(start_date='-1y', end_date='today')
            
            # Some orders have invalid future dates
            if invalid_date:
                order_date = fake.date_between(start_date='today', end_date='+30d')
            
            order = {
                'order_id': f"ORD_{i+1:08d}",
                'customer_id': customer_id,
                'order_date': order_date,
                'order_status': random.choice(['Pending', 'Processing', 'Shipped', 'Delivered', 'Cancelled', 'Returned']),
                'payment_method': random.choice(['Credit Card', 'PayPal', 'Bank Transfer', 'Cash', None]),
                'shipping_address': fake.address(),
                'billing_address': fake.address(),
                'currency': random.choice(list(self.countries.values())),
                'exchange_rate': round(random.uniform(0.5, 2.0), 4),
                'tax_amount': round(random.uniform(0, 50), 2),
                'shipping_cost': round(random.uniform(0, 25.99), 2),
                'discount_amount': round(random.uniform(0, 100), 2),
                'notes': fake.sentence() if random.random() > 0.7 else None
            }
            
            # Generate order items
            num_items = random.randint(1, 8)
            order_total = 0
            
            for j in range(num_items):
                product = random.choice(products_df.to_dict('records'))
                quantity = random.randint(1, 10)
                unit_price = product['price'] if product['price'] > 0 else random.uniform(5, 100)
                line_total = quantity * unit_price
                order_total += line_total
                
                order_detail = {
                    'order_detail_id': f"OD_{i+1:08d}_{j+1:02d}",
                    'order_id': order['order_id'],
                    'product_id': product['product_id'],
                    'quantity': quantity,
                    'unit_price': round(unit_price, 2),
                    'discount_percent': round(random.uniform(0, 20), 1),
                    'line_total': round(line_total, 2)
                }
                order_details.append(order_detail)
            
            order['total_amount'] = round(order_total + order['tax_amount'] + order['shipping_cost'] - order['discount_amount'], 2)
            orders.append(order)
        
        orders_df = pd.DataFrame(orders)
        order_details_df = pd.DataFrame(order_details)
        
        print(f"✅ Generated {len(orders_df)} orders with {len(order_details_df)} order items")
        return orders_df, order_details_df
    
    def generate_customer_reviews(self, customers_df: pd.DataFrame, products_df: pd.DataFrame) -> pd.DataFrame:
        """Generate customer review data."""
        print("⭐ Generating customer reviews...")
        
        reviews = []
        for i in range(self.reviews_count):
            # Some reviews have missing data
            missing_customer = random.random() < 0.05
            missing_rating = random.random() < 0.03
            
            review = {
                'review_id': f"REV_{i+1:08d}",
                'customer_id': None if missing_customer else random.choice(customers_df['customer_id'].values),
                'product_id': random.choice(products_df['product_id'].values),
                'rating': None if missing_rating else random.randint(1, 5),
                'review_title': fake.sentence(nb_words=6),
                'review_text': fake.text(max_nb_chars=500) if random.random() > 0.2 else None,
                'review_date': fake.date_between(start_date='-1y', end_date='today'),
                'verified_purchase': random.choice([True, False]),
                'helpful_votes': random.randint(0, 50),
                'total_votes': random.randint(0, 100)
            }
            reviews.append(review)
        
        df = pd.DataFrame(reviews)
        print(f"✅ Generated {len(df)} customer reviews")
        return df
    
    def generate_website_events(self, customers_df: pd.DataFrame, products_df: pd.DataFrame) -> pd.DataFrame:
        """Generate website event/clickstream data."""
        print("🖱️  Generating website events...")
        
        events = []
        event_types = ['page_view', 'product_view', 'add_to_cart', 'remove_from_cart', 
                      'checkout_start', 'checkout_complete', 'search', 'login', 'logout']
        
        for i in range(self.website_events_count):
            # Some events have missing user IDs (anonymous users)
            anonymous_user = random.random() < 0.3
            
            event = {
                'event_id': f"EVT_{i+1:010d}",
                'session_id': f"SES_{random.randint(1, 20000):08d}",
                'customer_id': None if anonymous_user else random.choice(customers_df['customer_id'].values),
                'event_type': random.choice(event_types),
                'page_url': fake.url(),
                'product_id': random.choice(products_df['product_id'].values) if random.random() > 0.4 else None,
                'timestamp': fake.date_time_between(start_date='-3m', end_date='now'),
                'user_agent': fake.user_agent(),
                'ip_address': fake.ipv4(),
                'country': random.choice(list(self.countries.keys())),
                'device_type': random.choice(['Desktop', 'Mobile', 'Tablet']),
                'browser': random.choice(['Chrome', 'Firefox', 'Safari', 'Edge']),
                'referrer': fake.url() if random.random() > 0.3 else None,
                'search_query': fake.sentence(nb_words=3) if random.random() > 0.8 else None
            }
            events.append(event)
        
        df = pd.DataFrame(events)
        print(f"✅ Generated {len(df)} website events")
        return df
    
    def get_database_connection(self):
        """Get database connection using config or fallback."""
        if USE_CONFIG:
            try:
                settings = get_settings()
                conn = psycopg2.connect(
                    dbname=settings.database.name,
                    user=settings.database.user,
                    password=settings.database.password or "",
                    host=settings.database.host,
                    port=settings.database.port
                )
                return conn
            except Exception as e:
                print(f"⚠️  Config connection failed: {e}")
                
        # Fallback connection
        return psycopg2.connect(
            dbname="northwind",
            user="andreyvanlaurelkanmegnetabouguie",
            password="",
            host="localhost",
            port=5432
        )
    
    def create_raw_data_schema(self):
        """Create schema and tables for raw data."""
        print("🗄️  Creating raw data schema...")
        
        conn = self.get_database_connection()
        cur = conn.cursor()
        
        try:
            # Create raw_data schema
            cur.execute("CREATE SCHEMA IF NOT EXISTS raw_data")
            
            # Create raw tables with intentional data quality issues
            tables_sql = {
                'raw_customers': """
                    CREATE TABLE IF NOT EXISTS raw_data.raw_customers (
                        customer_id VARCHAR(20) PRIMARY KEY,
                        first_name VARCHAR(100),
                        last_name VARCHAR(100),
                        email VARCHAR(200),
                        phone VARCHAR(50),
                        date_of_birth DATE,
                        gender VARCHAR(10),
                        country_code VARCHAR(5),
                        city VARCHAR(100),
                        postal_code VARCHAR(20),
                        registration_date DATE,
                        customer_tier VARCHAR(20),
                        marketing_opt_in BOOLEAN,
                        last_login DATE,
                        account_status VARCHAR(20),
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """,
                'raw_products': """
                    CREATE TABLE IF NOT EXISTS raw_data.raw_products (
                        product_id VARCHAR(20) PRIMARY KEY,
                        product_name VARCHAR(200),
                        category VARCHAR(100),
                        brand VARCHAR(100),
                        description TEXT,
                        price DECIMAL(10,2),
                        cost DECIMAL(10,2),
                        weight_kg DECIMAL(8,2),
                        dimensions VARCHAR(50),
                        stock_quantity INTEGER,
                        supplier_id VARCHAR(20),
                        created_date DATE,
                        last_updated DATE,
                        is_active BOOLEAN,
                        rating_avg DECIMAL(3,1),
                        review_count INTEGER,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """,
                'raw_orders': """
                    CREATE TABLE IF NOT EXISTS raw_data.raw_orders (
                        order_id VARCHAR(20) PRIMARY KEY,
                        customer_id VARCHAR(20),
                        order_date DATE,
                        order_status VARCHAR(20),
                        payment_method VARCHAR(50),
                        shipping_address TEXT,
                        billing_address TEXT,
                        currency VARCHAR(5),
                        exchange_rate DECIMAL(8,4),
                        tax_amount DECIMAL(10,2),
                        shipping_cost DECIMAL(10,2),
                        discount_amount DECIMAL(10,2),
                        total_amount DECIMAL(12,2),
                        notes TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """,
                'raw_order_details': """
                    CREATE TABLE IF NOT EXISTS raw_data.raw_order_details (
                        order_detail_id VARCHAR(30) PRIMARY KEY,
                        order_id VARCHAR(20),
                        product_id VARCHAR(20),
                        quantity INTEGER,
                        unit_price DECIMAL(10,2),
                        discount_percent DECIMAL(5,2),
                        line_total DECIMAL(12,2),
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """,
                'raw_customer_reviews': """
                    CREATE TABLE IF NOT EXISTS raw_data.raw_customer_reviews (
                        review_id VARCHAR(20) PRIMARY KEY,
                        customer_id VARCHAR(20),
                        product_id VARCHAR(20),
                        rating INTEGER,
                        review_title VARCHAR(200),
                        review_text TEXT,
                        review_date DATE,
                        verified_purchase BOOLEAN,
                        helpful_votes INTEGER,
                        total_votes INTEGER,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """,
                'raw_website_events': """
                    CREATE TABLE IF NOT EXISTS raw_data.raw_website_events (
                        event_id VARCHAR(20) PRIMARY KEY,
                        session_id VARCHAR(20),
                        customer_id VARCHAR(20),
                        event_type VARCHAR(50),
                        page_url TEXT,
                        product_id VARCHAR(20),
                        timestamp TIMESTAMP,
                        user_agent TEXT,
                        ip_address INET,
                        country VARCHAR(5),
                        device_type VARCHAR(20),
                        browser VARCHAR(50),
                        referrer TEXT,
                        search_query TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """
            }
            
            for table_name, sql in tables_sql.items():
                print(f"   Creating {table_name}...")
                cur.execute(f"DROP TABLE IF EXISTS raw_data.{table_name} CASCADE")
                cur.execute(sql)
            
            conn.commit()
            print("✅ Raw data schema created successfully")
            
        except Exception as e:
            print(f"❌ Error creating schema: {e}")
            conn.rollback()
            raise
        finally:
            cur.close()
            conn.close()
    
    def load_data_to_database(self, dataframes: dict):
        """Load generated data into PostgreSQL using SQLAlchemy."""
        print("📥 Loading data into PostgreSQL...")
        
        from sqlalchemy import create_engine
        
        # Create SQLAlchemy engine
        if USE_CONFIG:
            try:
                settings = get_settings()
                engine_url = f"postgresql://{settings.database.user}:{settings.database.password or ''}@{settings.database.host}:{settings.database.port}/{settings.database.name}"
            except:
                engine_url = "postgresql://andreyvanlaurelkanmegnetabouguie:@localhost:5432/northwind"
        else:
            engine_url = "postgresql://andreyvanlaurelkanmegnetabouguie:@localhost:5432/northwind"
        
        engine = create_engine(engine_url)
        
        for table_name, df in dataframes.items():
            print(f"   Loading {table_name}: {len(df)} records...")
            
            try:
                # Convert DataFrame to PostgreSQL using SQLAlchemy
                df.to_sql(
                    table_name,
                    engine,
                    schema='raw_data',
                    if_exists='replace',
                    index=False,
                    method='multi',
                    chunksize=1000
                )
                print(f"   ✅ {table_name} loaded successfully")
                
            except Exception as e:
                print(f"   ❌ Error loading {table_name}: {e}")
                # Try bulk insert as fallback
                self.bulk_insert_fallback(table_name, df)
        
        engine.dispose()
        print("✅ All data loaded into PostgreSQL")
    
    def bulk_insert_fallback(self, table_name: str, df: pd.DataFrame):
        """Fallback method for bulk insert using psycopg2."""
        print(f"   🔄 Trying bulk insert fallback for {table_name}...")
        
        conn = self.get_database_connection()
        cur = conn.cursor()
        
        try:
            # Prepare data for bulk insert
            columns = list(df.columns)
            values_list = []
            
            for _, row in df.iterrows():
                values = []
                for col in columns:
                    val = row[col]
                    if pd.isna(val):
                        values.append(None)
                    else:
                        values.append(val)
                values_list.append(tuple(values))
            
            # Create INSERT statement
            placeholders = ','.join(['%s'] * len(columns))
            insert_sql = f"INSERT INTO raw_data.{table_name} ({','.join(columns)}) VALUES ({placeholders})"
            
            # Execute bulk insert in batches
            batch_size = 1000
            for i in range(0, len(values_list), batch_size):
                batch = values_list[i:i + batch_size]
                cur.executemany(insert_sql, batch)
                conn.commit()
            
            print(f"   ✅ {table_name} loaded via bulk insert")
            
        except Exception as e:
            print(f"   ❌ Bulk insert failed for {table_name}: {e}")
            conn.rollback()
        finally:
            cur.close()
            conn.close()
    
    def export_sample_csv_files(self, dataframes: dict):
        """Export sample CSV files for ETL testing."""
        print("📂 Exporting sample CSV files...")
        
        # Create output directory
        output_dir = Path("sample_data")
        output_dir.mkdir(exist_ok=True)
        
        for table_name, df in dataframes.items():
            file_path = output_dir / f"{table_name}.csv"
            df.to_csv(file_path, index=False)
            print(f"   ✅ {file_path}")
        
        print(f"✅ Sample CSV files exported to {output_dir}/")
    
    def generate_data_quality_report(self, dataframes: dict):
        """Generate a data quality report."""
        print("\n📊 DATA QUALITY REPORT")
        print("=" * 50)
        
        total_records = sum(len(df) for df in dataframes.values())
        print(f"Total Records Generated: {total_records:,}")
        
        for table_name, df in dataframes.items():
            print(f"\n{table_name.upper()}:")
            print(f"  Records: {len(df):,}")
            print(f"  Columns: {len(df.columns)}")
            
            # Missing values
            missing = df.isnull().sum()
            if missing.sum() > 0:
                print("  Missing Values:")
                for col, count in missing[missing > 0].items():
                    pct = (count / len(df)) * 100
                    print(f"    {col}: {count} ({pct:.1f}%)")
            
            # Duplicates
            duplicates = df.duplicated().sum()
            if duplicates > 0:
                print(f"  Duplicate Rows: {duplicates}")
        
        print("\n🎯 INTENTIONAL DATA QUALITY ISSUES INTRODUCED:")
        print("  • Missing email addresses in customers")
        print("  • Invalid phone numbers")
        print("  • Negative prices and stock quantities")
        print("  • Future order dates")
        print("  • Missing customer references in orders")
        print("  • Duplicate customer records")
        print("  • Missing review ratings")
        print("  • Anonymous website events")
        print("\n✅ Perfect dataset for ETL pipeline development!")

def main():
    """Main function to generate and load ecommerce data."""
    print("🚀 ECOMMERCE RAW DATA GENERATOR")
    print("=" * 50)
    print("Generating realistic ecommerce data with intentional quality issues")
    print("for Data Engineering Agent ETL pipeline development.\n")
    
    generator = EcommerceDataGenerator()
    
    # Create database schema
    generator.create_raw_data_schema()
    
    # Generate all datasets
    print("\n📊 GENERATING DATASETS")
    print("-" * 30)
    
    customers_df = generator.generate_customers()
    products_df = generator.generate_products()
    orders_df, order_details_df = generator.generate_orders(customers_df, products_df)
    reviews_df = generator.generate_customer_reviews(customers_df, products_df)
    events_df = generator.generate_website_events(customers_df, products_df)
    
    # Prepare dataframes for loading
    dataframes = {
        'raw_customers': customers_df,
        'raw_products': products_df,
        'raw_orders': orders_df,
        'raw_order_details': order_details_df,
        'raw_customer_reviews': reviews_df,
        'raw_website_events': events_df
    }
    
    # Load data into PostgreSQL
    print(f"\n📥 LOADING DATA TO POSTGRESQL")
    print("-" * 35)
    generator.load_data_to_database(dataframes)
    
    # Export CSV samples
    print(f"\n📂 EXPORTING CSV SAMPLES")
    print("-" * 25)
    generator.export_sample_csv_files(dataframes)
    
    # Generate quality report
    generator.generate_data_quality_report(dataframes)
    
    print(f"\n🎉 DATA GENERATION COMPLETE!")
    print("=" * 50)
    print("Your PostgreSQL database now contains rich ecommerce raw data")
    print("with intentional data quality issues for ETL pipeline development.")
    print("\n🔧 NEXT STEPS:")
    print("1. Use your Data Engineering Agent to analyze data quality")
    print("2. Create ETL pipelines to clean and transform the data")
    print("3. Use Data Analyst Agent to create dashboards")
    print("4. Use Data Scientist Agent to build ML models")
    print("\n🗄️  DATABASE SCHEMA: raw_data")
    print("📊 TABLES: raw_customers, raw_products, raw_orders, raw_order_details, raw_customer_reviews, raw_website_events")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 Data generation cancelled by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)