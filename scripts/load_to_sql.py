import pandas as pd
import sqlite3
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Define paths
CLEANED_DATA_PATH = Path('../data/cleaned')
DB_PATH = Path('../data/ecommerce_database.db')  # SQLite database


class SQLDataLoader:
    """Handle database operations"""
    
    def __init__(self, db_path=DB_PATH):
        """Initialize database connection"""
        self.db_path = db_path
        self.conn = None
        self.cursor = None
        
    def connect(self):
        """Create database connection"""
        logger.info(f"Connecting to database: {self.db_path}")
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
        logger.info("✅ Database connection successful")
        return self
    
    def create_sales_table(self):
        """Create main sales table"""
        logger.info("\n--- Creating Sales Table ---")
        
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoiceno TEXT NOT NULL,
            stockcode TEXT NOT NULL,
            description TEXT,
            quantity INTEGER,
            invoicedate TIMESTAMP,
            unitprice REAL,
            customerid TEXT,
            country TEXT,
            total_price REAL,
            year INTEGER,
            month INTEGER,
            quarter INTEGER,
            weekday TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        
        self.cursor.execute(create_table_sql)
        self.conn.commit()
        logger.info("✅ Sales table created successfully")
        return self
    
    def load_data(self, csv_file='cleaned_data.csv'):
        """Load cleaned data into database"""
        logger.info(f"\n--- Loading Data from {csv_file} ---")
        
        file_path = CLEANED_DATA_PATH / csv_file
        
        if not file_path.exists():
            logger.error(f"❌ File not found: {file_path}")
            return self
        
        # Read CSV
        df = pd.read_csv(file_path)
        logger.info(f"Loaded {len(df)} rows from CSV")
        
        # Insert into database
        df.to_sql('sales', self.conn, if_exists='append', index=False)
        logger.info(f"✅ Inserted {len(df)} rows into database")
        
        self.conn.commit()
        return self
    
    def create_indexes(self):
        """Create indexes for better query performance"""
        logger.info("\n--- Creating Indexes ---")
        
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_invoiceno ON sales(invoiceno);",
            "CREATE INDEX IF NOT EXISTS idx_customerid ON sales(customerid);",
            "CREATE INDEX IF NOT EXISTS idx_stockcode ON sales(stockcode);",
            "CREATE INDEX IF NOT EXISTS idx_invoicedate ON sales(invoicedate);",
            "CREATE INDEX IF NOT EXISTS idx_country ON sales(country);",
        ]
        
        for idx_sql in indexes:
            self.cursor.execute(idx_sql)
            logger.info(f"✅ {idx_sql.split('ON')[0].strip()}")
        
        self.conn.commit()
        return self
    
    def verify_data(self):
        """Verify data integrity"""
        logger.info("\n--- Verifying Data ---")
        
        # Count records
        self.cursor.execute("SELECT COUNT(*) FROM sales;")
        total_records = self.cursor.fetchone()[0]
        logger.info(f"Total records in database: {total_records}")
        
        # Check unique values
        self.cursor.execute("SELECT COUNT(DISTINCT invoiceno) FROM sales;")
        unique_invoices = self.cursor.fetchone()[0]
        logger.info(f"Unique invoices: {unique_invoices}")
        
        self.cursor.execute("SELECT COUNT(DISTINCT customerid) FROM sales;")
        unique_customers = self.cursor.fetchone()[0]
        logger.info(f"Unique customers: {unique_customers}")
        
        self.cursor.execute("SELECT COUNT(DISTINCT stockcode) FROM sales;")
        unique_products = self.cursor.fetchone()[0]
        logger.info(f"Unique products: {unique_products}")
        
        self.cursor.execute("SELECT COUNT(DISTINCT country) FROM sales;")
        unique_countries = self.cursor.fetchone()[0]
        logger.info(f"Unique countries: {unique_countries}")
        
        # Data quality metrics
        self.cursor.execute("SELECT COUNT(*) FROM sales WHERE customerid IS NULL OR customerid = '';")
        null_customers = self.cursor.fetchone()[0]
        logger.info(f"Records with missing customer ID: {null_customers}")
        
        self.cursor.execute("SELECT COUNT(*) FROM sales WHERE total_price IS NULL;")
        null_prices = self.cursor.fetchone()[0]
        logger.info(f"Records with missing price: {null_prices}")
        
        logger.info("✅ Data verification complete")
        return self
    
    def show_sample_data(self):
        """Display sample data from database"""
        logger.info("\n--- Sample Data from Database ---")
        
        df = pd.read_sql_query("SELECT * FROM sales LIMIT 10;", self.conn)
        logger.info(f"\nFirst 10 records:\n{df.to_string()}")
        
        return self
    
    def close_connection(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            logger.info("Database connection closed")
        return self


def main():
    """Main execution function"""
    
    logger.info("\n" + "=" * 60)
    logger.info("LOADING DATA TO SQL DATABASE")
    logger.info("=" * 60 + "\n")
    
    try:
        loader = SQLDataLoader()
        
        # Execute pipeline
        (loader.connect()
         .create_sales_table()
         .load_data('cleaned_data.csv')
         .create_indexes()
         .verify_data()
         .show_sample_data()
         .close_connection())
        
        logger.info("\n" + "=" * 60)
        logger.info("✅ DATA LOADED SUCCESSFULLY!")
        logger.info(f"Database location: {DB_PATH}")
        logger.info("=" * 60)
        
        logger.info("\nNext steps:")
        logger.info("1. Run SQL queries from sql/queries.sql")
        logger.info("2. Run Python EDA from notebooks/eda_analysis.ipynb")
        logger.info("3. Create Power BI dashboard using power_bi/Dashboard_Instructions.md")
        
    except Exception as e:
        logger.error(f"❌ Error loading data: {str(e)}")
        raise


if __name__ == '__main__':
    main()
