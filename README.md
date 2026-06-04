# E-Commerce Sales & Customer Analytics

Data analytics project analyzing e-commerce transactions, customer behavior, and sales performance.

## Project Structure

```
ecommerce-analytics/
├── data/
│   ├── raw/                     # Raw dataset from Kaggle
│   └── cleaned/                 # Processed data
├── scripts/
│   ├── data_cleaning.py         # Data cleaning pipeline
│   ├── load_to_sql.py           # Load data to SQLite database
│   └── requirements.txt         # Python dependencies
├── sql/
│   └── queries.sql              # SQL analysis queries
├── notebooks/
│   └── eda_analysis.ipynb       # Python EDA and visualizations
├── power_bi/
│   └── Dashboard_Instructions.md # Dashboard setup guide
└── reports/
    └── Business_Report.md       # Analysis findings
```

## Setup & Installation

### Prerequisites
- Python 3.8+
- Jupyter Notebook (optional)
- Power BI Desktop (optional)

### 1. Install Dependencies
```bash
cd scripts
pip install -r requirements.txt
```

### 2. Download Dataset
1. Download from Kaggle: [Online Retail Dataset](https://www.kaggle.com/datasets/tunguz/online-retail)
2. Place CSV in `data/raw/` folder as `online_retail.csv`

## Running the Project

### Step 1: Clean Data
```bash
cd scripts
python data_cleaning.py
```
Outputs cleaned data to `data/cleaned/cleaned_data.csv`

### Step 2: Load to Database
```bash
python load_to_sql.py
```
Configure your database credentials in the script first.

### 3. Run SQL Queries
Execute queries from `sql/queries.sql` in your SQL client to get business insights.

### 4. Explore with Python
Open `notebooks/eda_analysis.ipynb` in Jupyter and run the analysis cells.

### 5. Build Power BI Dashboard
Follow instructions in `power_bi/Dashboard_Instructions.md` to create the interactive dashboard.

## Technologies Used

- **Python**: Pandas, NumPy, Matplotlib, Seaborn, SQLAlchemy
- **SQL**: Database queries and analysis
- **Power BI**: Dashboard creation
- **Jupyter**: Interactive analysis and documentation

## Expected Outcomes

- ✅ Clean dataset (99%+ data quality)
- ✅ 10+ SQL queries providing business insights
- ✅ 8+ visualization charts from EDA
- ✅ Interactive Power BI dashboard with 6+ pages
- ✅ Business report with actionable recommendations

## Key Metrics to Track

- **Revenue**: Total sales value
- **Profit**: Net profit after costs
- **AOV**: Average Order Value
- **Customer Count**: Total unique customers
- **Repeat Rate**: Percentage of repeat customers
- **Top Products**: By revenue and quantity
- **Regional Performance**: Sales by location

## Time Estimate

- Data Cleaning: 2-3 hours
- SQL Analysis: 1-2 hours
- Python EDA: 2-3 hours
- Power BI Dashboard: 2-3 hours
- **Total**: 7-11 hours

## Tips for Success

1. **Data Quality First**: Spend time understanding data issues in cleaning step
2. **SQL Queries**: Test queries incrementally and validate results
3. **Visualizations**: Focus on telling a story with your charts
4. **Dashboard Design**: Keep it simple and user-focused
5. **Documentation**: Document your assumptions and data definitions

## Troubleshooting

- **Missing data**: Check data/raw/ for the CSV file
- **SQL errors**: Verify database connection and table names
- **Python errors**: Check requirements.txt and install packages
- **Power BI issues**: Ensure data types are correctly mapped

## Next Steps (Advanced)

- Add machine learning for sales forecasting
- Implement RFM (Recency, Frequency, Monetary) analysis
- Create predictive churn model
- Automate dashboard refresh
- Deploy dashboard to cloud (Power BI Service)

---

**Happy Analyzing! 📊**
