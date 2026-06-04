import pandas as pd
import numpy as np
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Define paths
RAW_DATA_PATH = Path('../data/raw')
CLEANED_DATA_PATH = Path('../data/cleaned')

class DataCleaner:
    """Handle all data cleaning operations"""
    
    def __init__(self, csv_file):
        """Initialize with path to raw CSV file"""
        self.raw_file = RAW_DATA_PATH / csv_file
        self.df = None
        self.initial_rows = 0
        self.final_rows = 0
        
    def load_data(self):
        """Load raw CSV file"""
        logger.info(f"Loading data from {self.raw_file}")
        try:
            # Try UTF-8 first (most common)
            self.df = pd.read_csv(self.raw_file, encoding='utf-8')
        except UnicodeDecodeError:
            # Fallback to Latin-1 (handles most European characters like £)
            logger.info("UTF-8 encoding failed, trying Latin-1 encoding...")
            self.df = pd.read_csv(self.raw_file, encoding='latin-1')
        
        self.initial_rows = len(self.df)
        logger.info(f"Data loaded: {self.initial_rows} rows, {len(self.df.columns)} columns")
        return self.df
    
    def explore_data(self):
        """Initial data exploration"""
        logger.info("=" * 50)
        logger.info("DATA EXPLORATION")
        logger.info("=" * 50)
        
        logger.info(f"\nDataFrame Info:\n{self.df.info()}")
        logger.info(f"\nFirst few rows:\n{self.df.head()}")
        logger.info(f"\nMissing values:\n{self.df.isnull().sum()}")
        logger.info(f"\nBasic statistics:\n{self.df.describe()}")
        
    def remove_duplicates(self):
        """Remove exact duplicate rows"""
        logger.info("\n--- STEP 1: Removing Duplicates ---")
        before = len(self.df)
        self.df = self.df.drop_duplicates()
        after = len(self.df)
        logger.info(f"Removed {before - after} duplicate rows")
        return self
    
    def handle_missing_values(self):
        """Handle missing values intelligently"""
        logger.info("\n--- STEP 2: Handling Missing Values ---")
        
        # For numeric columns: fill with median
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            if self.df[col].isnull().sum() > 0:
                self.df[col].fillna(self.df[col].median(), inplace=True)
                logger.info(f"Filled {col} with median value")
        
        # For categorical columns: fill with mode or 'Unknown'
        categorical_cols = self.df.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            if self.df[col].isnull().sum() > 0:
                self.df[col].fillna('Unknown', inplace=True)
                logger.info(f"Filled {col} with 'Unknown'")
        
        # Drop rows if still critical columns have NaN
        self.df = self.df.dropna(subset=['InvoiceNo', 'StockCode'], how='any')
        logger.info(f"Remaining rows after removing critical NaNs: {len(self.df)}")
        return self
    
    def correct_invalid_records(self):
        """Remove or correct invalid records"""
        logger.info("\n--- STEP 3: Correcting Invalid Records ---")
        
        before = len(self.df)
        
        # Remove negative quantities (likely returns/cancellations)
        self.df = self.df[self.df['Quantity'] > 0]
        logger.info(f"Removed records with Quantity <= 0: {before - len(self.df)}")
        
        before = len(self.df)
        # Remove negative or zero prices
        self.df = self.df[self.df['UnitPrice'] > 0]
        logger.info(f"Removed records with UnitPrice <= 0: {before - len(self.df)}")
        
        before = len(self.df)
        # Remove records with invalid dates (future dates)
        if 'InvoiceDate' in self.df.columns:
            self.df['InvoiceDate'] = pd.to_datetime(self.df['InvoiceDate'], errors='coerce')
            self.df = self.df[self.df['InvoiceDate'].notna()]
            logger.info(f"Fixed date format issues: {before - len(self.df)} records")
        
        return self
    
    def standardize_data(self):
        """Standardize data formats and values"""
        logger.info("\n--- STEP 4: Standardizing Data ---")
        
        # Standardize column names (lowercase, remove spaces)
        self.df.columns = self.df.columns.str.lower().str.strip()
        
        # Ensure data types
        if 'invoiceno' in self.df.columns:
            self.df['invoiceno'] = self.df['invoiceno'].astype(str)
        
        if 'stockcode' in self.df.columns:
            self.df['stockcode'] = self.df['stockcode'].astype(str)
        
        if 'quantity' in self.df.columns:
            self.df['quantity'] = self.df['quantity'].astype(int)
        
        if 'unitprice' in self.df.columns:
            self.df['unitprice'] = self.df['unitprice'].astype(float)
        
        # Create useful derived columns
        if 'quantity' in self.df.columns and 'unitprice' in self.df.columns:
            self.df['total_price'] = self.df['quantity'] * self.df['unitprice']
            logger.info("Created 'total_price' column")
        
        if 'invoicedate' in self.df.columns:
            self.df['invoicedate'] = pd.to_datetime(self.df['invoicedate'])
            self.df['year'] = self.df['invoicedate'].dt.year
            self.df['month'] = self.df['invoicedate'].dt.month
            self.df['quarter'] = self.df['invoicedate'].dt.quarter
            self.df['weekday'] = self.df['invoicedate'].dt.day_name()
            logger.info("Created date-related columns (year, month, quarter, weekday)")
        
        # Standardize country names (uppercase)
        if 'country' in self.df.columns:
            self.df['country'] = self.df['country'].str.upper().str.strip()
        
        logger.info("Data standardization complete")
        return self
    
    def remove_outliers(self):
        """Remove extreme outliers using IQR method"""
        logger.info("\n--- STEP 5: Removing Outliers ---")
        
        # Focus on quantity and unitprice
        for col in ['quantity', 'unitprice']:
            if col in self.df.columns:
                Q1 = self.df[col].quantile(0.25)
                Q3 = self.df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 3 * IQR  # 3 * IQR for mid-level tolerance
                upper_bound = Q3 + 3 * IQR
                
                before = len(self.df)
                self.df = self.df[(self.df[col] >= lower_bound) & (self.df[col] <= upper_bound)]
                logger.info(f"Removed {before - len(self.df)} outliers from {col}")
        
        return self
    
    def generate_summary(self):
        """Generate data quality summary"""
        logger.info("\n" + "=" * 50)
        logger.info("DATA QUALITY SUMMARY")
        logger.info("=" * 50)
        logger.info(f"Initial rows: {self.initial_rows}")
        logger.info(f"Final rows: {len(self.df)}")
        logger.info(f"Rows removed: {self.initial_rows - len(self.df)}")
        logger.info(f"Data quality: {(len(self.df) / self.initial_rows * 100):.2f}%")
        logger.info(f"Columns: {len(self.df.columns)}")
        logger.info(f"\nFinal columns:\n{list(self.df.columns)}")
        logger.info(f"\nData types:\n{self.df.dtypes}")
        logger.info(f"\nFinal missing values:\n{self.df.isnull().sum().sum()} (Total)")
        
        return self
    
    def save_cleaned_data(self, output_filename='cleaned_data.csv'):
        """Save cleaned data to CSV"""
        logger.info("\n--- SAVING CLEANED DATA ---")
        
        CLEANED_DATA_PATH.mkdir(exist_ok=True)
        output_path = CLEANED_DATA_PATH / output_filename
        
        self.df.to_csv(output_path, index=False)
        self.final_rows = len(self.df)
        logger.info(f"Cleaned data saved to: {output_path}")
        logger.info(f"File size: {output_path.stat().st_size / (1024*1024):.2f} MB")
        
        return output_path
    
    def run_full_pipeline(self, csv_file, output_filename='cleaned_data.csv'):
        """Run complete cleaning pipeline"""
        logger.info("\n" + "=" * 60)
        logger.info("STARTING DATA CLEANING PIPELINE")
        logger.info("=" * 60 + "\n")
        
        try:
            self.load_data()
            self.explore_data()
            self.remove_duplicates()
            self.handle_missing_values()
            self.correct_invalid_records()
            self.standardize_data()
            self.remove_outliers()
            self.generate_summary()
            output_path = self.save_cleaned_data(output_filename)
            
            logger.info("\n" + "=" * 60)
            logger.info("✅ DATA CLEANING COMPLETED SUCCESSFULLY!")
            logger.info("=" * 60)
            
            return self.df, output_path
            
        except Exception as e:
            logger.error(f"❌ Error during data cleaning: {str(e)}")
            raise


def main():
    """Main execution function"""
    
    # NOTE: Replace 'online_retail.csv' with your actual CSV filename
    CSV_FILENAME = 'online_retail.csv'  # Change this to your dataset name
    
    # Check if raw data file exists
    raw_file_path = RAW_DATA_PATH / CSV_FILENAME
    if not raw_file_path.exists():
        logger.error(f"❌ Raw data file not found: {raw_file_path}")
        logger.info("\nPlease download the dataset from Kaggle and place it in 'data/raw/' folder")
        logger.info("Kaggle links:")
        logger.info("1. Online Retail: https://www.kaggle.com/datasets/tunguz/online-retail")
        logger.info("2. Superstore: https://www.kaggle.com/datasets/jr2ngwnicholiask/superstore-data")
        return
    
    # Run the cleaning pipeline
    cleaner = DataCleaner(CSV_FILENAME)
    df_cleaned, output_path = cleaner.run_full_pipeline(
        CSV_FILENAME, 
        output_filename='cleaned_data.csv'
    )
    
    # Display final data preview
    logger.info("\nFinal cleaned data (first 10 rows):")
    logger.info(df_cleaned.head(10).to_string())


if __name__ == '__main__':
    main()
