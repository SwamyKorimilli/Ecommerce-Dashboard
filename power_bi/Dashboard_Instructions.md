# Power BI Dashboard Instructions

## E-Commerce Sales & Customer Analytics Dashboard

This guide will help you create an interactive Power BI dashboard using the cleaned data and SQL analysis from previous steps.

## Prerequisites

- Power BI Desktop (latest version)
- Cleaned data CSV file: `data/cleaned/cleaned_data.csv`
- SQLite database: `data/ecommerce_database.db`

## Step-by-Step Instructions

### Step 1: Connect Data Source

1. **Open Power BI Desktop**
2. Click on **Home** → **Get Data**
3. Select **More** → **Other** → **SQLite Database** (or CSV)
4. Browse to your data file location
   - For database: `data/ecommerce_database.db`
   - For CSV: `data/cleaned/cleaned_data.csv`
5. Click **Load**

### Step 2: Data Transformation (Power Query)

Once data is loaded:

1. Go to **Home** → **Transform Data** (Power Query Editor)
2. Verify column types:
   - `invoicedate` → Date/Time
   - `quantity` → Whole Number
   - `unitprice` → Decimal Number
   - `total_price` → Decimal Number
   - `customerid` → Text
   - `country` → Text

3. Create calculated columns:
   ```
   Month = FORMAT([invoicedate], "yyyy-MM")
   Quarter = QUARTER([invoicedate])
   Year = YEAR([invoicedate])
   ```

4. Click **Close & Apply**

### Step 3: Build Dashboard Pages

#### **Page 1: Executive Summary**

Create the following visualizations:

1. **Revenue KPI Card**
   - Field: `total_price`
   - Aggregation: Sum
   - Format: Currency (£)
   - Size: Large

2. **Customer Count KPI Card**
   - Field: `customerid`
   - Aggregation: Count (Distinct)
   - Format: Whole Number

3. **Average Order Value Card**
   - Create measure: `= SUM([total_price]) / DISTINCTCOUNT([invoiceno])`
   - Format: Currency (£)

4. **Repeat Customer Rate Card**
   - Create measure: `= DIVIDE(CALCULATE(DISTINCTCOUNT([customerid]), FILTER(VALUES([customerid]), CALCULATE(COUNTROWS(sales)) > 1)), DISTINCTCOUNT([customerid]))`
   - Format: Percentage

5. **Revenue Trend Line Chart**
   - X-axis: `Month`
   - Y-axis: `total_price` (Sum)
   - Add trend line

#### **Page 2: Product Performance**

1. **Top 20 Products Bar Chart**
   - X-axis: `description` (Top 20 by revenue)
   - Y-axis: `total_price` (Sum)
   - Sort: Descending by revenue

2. **Product Count by Category**
   - Pie/Donut chart
   - Field: `stockcode`
   - Count: Distinct

3. **Revenue vs Quantity Scatter Plot**
   - X-axis: `quantity`
   - Y-axis: `total_price`
   - Size: Total transactions

#### **Page 3: Customer Analysis**

1. **Customer Segmentation Pie Chart**
   - Create RFM segments (from Python analysis)
   - Show: VIP, Active, Regular, At-Risk customers

2. **Top 20 Customers Table**
   - Fields: `customerid`, Total Spent, Order Count, Country
   - Sort: Descending by Total Spent

3. **Customer Lifetime Value Distribution**
   - Histogram or Bar chart
   - Distribution of spending by customer

#### **Page 4: Geographic Performance**

1. **Revenue by Country Map/Bar Chart**
   - Top 15 countries by revenue
   - Visual: Map (if available) or horizontal bar chart

2. **Regional Performance Table**
   - Fields: Country, Revenue, Orders, Customers, Avg Order Value
   - Sort: By revenue descending

3. **Revenue Concentration**
   - 100% stacked bar chart
   - Show top 10 countries vs others

#### **Page 5: Sales Trends & Seasonal Analysis**

1. **Monthly Revenue Trend**
   - Line chart with area fill
   - Add forecasting (optional)

2. **Quarterly Performance**
   - Bar chart comparing quarters
   - Show both revenue and order count

3. **Day-of-Week Analysis**
   - Column chart showing average revenue by day

4. **Year-over-Year Comparison**
   - Multi-line chart or combo chart

### Step 4: Apply Formatting

1. **Theme & Colors**
   - Go to **View** → **Themes**
   - Choose a professional theme or create custom colors

2. **Consistent Styling**
   - Use consistent fonts: Arial 11pt for labels
   - Card backgrounds: Light gray (#f5f5f5)
   - Chart colors: Use a 5-color palette

3. **Add Titles & Descriptions**
   - Add text boxes with metric definitions
   - Add Last Refresh date

### Step 5: Add Interactivity

1. **Slicers** (Filters)
   - Add date range slicer for `invoicedate`
   - Add country slicer
   - Add year slicer

2. **Cross-Filtering**
   - Enable cross-filter between charts
   - Hold Ctrl + Click to select multiple values in slicers

3. **Drill-Through**
   - Right-click chart → **Drill Through** → Configure

### Step 6: Performance Optimization

1. **Remove Unnecessary Columns** from data model
2. **Create Measures** instead of calculated columns when possible
3. **Hide** fields not needed in visualizations
4. **Optimize** report size (Compress model)

### Step 7: Publish Dashboard

#### Local File
- **File** → **Save** → Choose location

#### Cloud Publishing (Optional)
- **File** → **Publish**
- Sign in to Power BI Service account
- Select workspace
- Dashboard will be available online

### Measures to Create (DAX Formulas)

```DAX
// Total Revenue
Total Revenue = SUM('sales'[total_price])

// Average Order Value
AOV = DIVIDE(SUM('sales'[total_price]), DISTINCTCOUNT('sales'[invoiceno]))

// Revenue Per Customer
Revenue Per Customer = DIVIDE(SUM('sales'[total_price]), DISTINCTCOUNT('sales'[customerid]))

// Repeat Customer Rate
Repeat Rate = DIVIDE(
    CALCULATE(DISTINCTCOUNT('sales'[customerid]), 
        FILTER(VALUES('sales'[customerid]), 
            CALCULATE(DISTINCTCOUNT('sales'[invoiceno])) > 1
        )
    ),
    DISTINCTCOUNT('sales'[customerid])
)

// Total Units Sold
Total Units = SUM('sales'[quantity])

// Average Units per Order
Avg Units per Order = DIVIDE(SUM('sales'[quantity]), DISTINCTCOUNT('sales'[invoiceno]))

// Customer Count
Customer Count = DISTINCTCOUNT('sales'[customerid])

// Order Count
Order Count = DISTINCTCOUNT('sales'[invoiceno])

// Product Count
Product Count = DISTINCTCOUNT('sales'[stockcode])
```

## Dashboard Tips & Best Practices

1. **Keep it Simple**: Avoid cluttering with too many visualizations
2. **Mobile Optimized**: Test dashboard on mobile views
3. **Color Coding**: Use colors meaningfully (red for issues, green for positives)
4. **Drill-Down**: Provide hierarchy drill-down for detailed analysis
5. **Regular Updates**: Set refresh schedules if using cloud
6. **Documentation**: Add tooltips explaining each metric

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Data not loading | Check file path and format |
| Slow performance | Reduce data range or optimize queries |
| Missing values | Verify data cleaning step |
| Formatting issues | Refresh dashboard (Ctrl+R) |

## Export & Share

- **Export Report**: File → Export → PDF/PowerPoint
- **Share with Team**: Publish to Power BI Service
- **Embed in Website**: Use Power BI Embedded feature

## Next Steps

1. ✅ Validate dashboard with business stakeholders
2. ✅ Collect feedback and iterate
3. ✅ Set up automated refresh schedule
4. ✅ Create mobile-optimized view
5. ✅ Add more advanced analytics (forecasting, what-if analysis)

---

**Dashboard Complete! 🎉**

Your E-Commerce Analytics Dashboard is now ready for business insights and reporting!
