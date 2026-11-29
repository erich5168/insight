import pandas as pd
import numpy as np
from pathlib import Path
from insight.utils.paths import get_project_root

# EXECUTE: uv run python src/insight/sandbox/data_wrangling/load.py    

# Get the absolute path of the current file
current_file = Path(__file__).resolve()

# Return project root path
PROJECT_ROOT = get_project_root()

# Construct path of your data folder
DATA_FOLDER = PROJECT_ROOT / "data" / "processed"
FILE_BAL = DATA_FOLDER / "2024Q1_balance.xlsx"
FILE_INC = DATA_FOLDER / "2024q1_income.xlsx"

# Define Business Column Mapping : Business Key -> List of possible label
ROW_MAP = {
    'total_revenue': ['Total Operating Revenue', 'Revenue', 'Net Sales'],
    'total_opt_cost': ['Total Operating Costs', 'Operating Cost'],
    'gross_profit':   ['Gross Profit', 'Total Gross Profit'],
    'total_opt_exp':  ['Total Operating Expenses', 'Operating Expense'],
    'net_income' : ['Net Income', 'Pre-tax Profit (Loss)'],
    'opt_income' : ['Operating Income (Loss)', 'Operating net income (Loss)']
}

COL_MAP = {
    'actual_amount': ['Actual Amount'],
    'budget_amount': ['Budgeted Amount'],
    'actual_percent': ['% (Actual)'],
    'budget_percent': ['% (Budget)']
}

#-- Business Logic --#

# 2. Sanitization layer (Vectorization) - Making sure data is clean when imported. 
# Make sure there are no empty spaces, $, in the numbers
# Convert () to -(negative)
def sanitize_financial_value(df: pd.DataFrame, col_name: str) -> pd.DataFrame:
    
    if col_name in df.columns:
        df[col_name] = (
            df[col_name]
            .astype(str)                                   # Convert to string
            .str.replace(r'[$,]', '', regex=True)          # Find $ sign or , comma replace with nothing
            .str.replace(r'\((.*?)\)', r'-\1', regex=True) # Handles (100) -> -100 across whole column
            .pipe(pd.to_numeric, errors='coerce')          # .pipe() pass clean string directly into `pd.to_numeric` converts entire column to float64.
        )
    return df
    
# 1. Load raw data -> sanitize data
def load_income_statement(file_name) -> pd.DataFrame:
    
    target_path = DATA_FOLDER / file_name
    # print(target_path)
    
    # 1. Check: Does the file actually exist?
    if not target_path.exists(): 
        raise FileNotFoundError(f"Critical Error: Could not find {file_name} at {target_path}")
    # print(f"Found file :{target_path}")
    
    # 2. Load faile to DataFrame obj
    df = pd.read_excel(
        target_path,
        skiprows=1,        # Skip "Table 1"
        index_col=0        # Set "English Description" as the index
        )
    
    # 3. sanitization to entire column
    sanitize_financial_value(df, "Actual Amount")
    sanitize_financial_value(df, "Budgeted Amount")
    
    return df
# 3. From the clean DF find value
# (Slow) Find value looping column name
def find_value(df, key) -> float:
    # Each name in METRIC_MAP under this `key`
    for name in COL_MAP[key]:
        # If name is in column
        if name in df.index:
            # Return value as float
            return float(df.loc[name, "Actual Amount"])
    
    # Else
    print(f"Table does not contain the name in {key}")
    return 0.0

# 3. From the clean DF find value
# (Fast) Find value through Pandas' Set Logic (Vectorized Index Intersection)
def find_value_index(df: pd.DataFrame, row_key: str, col_key: str) -> float:
    # print(f"The key: {key}") : total_revenue
    
    df_copy = df.copy()
    
    # Get all Column Names
    col_aliases = COL_MAP.get(col_key, [])
    col = df_copy.columns.intersection(col_aliases)
    
    # Get all possible Row Names
    row_aliases = ROW_MAP.get(row_key,[])
    #print(f"LOG: Print what aliases contain{aliases}") 
    # : ['Total Operating Revenue', 'Revenue', 'Net Sales']
    row = df_copy.index.intersection(row_aliases)
    # This is significantly faster than loops
    #print(f"LOG: Print what is common: {common}") 
    # : Index(['Total Operating Revenue'], dtype='str', name='English Description')
    
    if not row.empty and not col.empty:
        return float(df_copy.loc[row[0], col[0]])
    
    print(f"Table does not contain the name in {row_key}")
    return 0.0

#============= Extract ===========#
# 2. Leverage & Solvency
# Debtg-to-Equity Ratio
# Debt Ratio = Liabilities / Asset

# Equity Growth


# 3. Liquidity
# Current Ratio = Asets / Liabilities
# Quick Ratio = (Assets - Inventory) / Liabilities

# Cash Buffer (in months) =
# Cash + Cash Equivalents / Average Monthly Operating Expenses

# Cash Buffer (in months) =
# Cash + Cash Equivalents / 
# ( Quarter Operating Expenses / 3)



# --- Execution ----
try:
    df = load_income_statement("2024q1_income.xlsx")
        # Basic validation before accessing numbers
        # print(df.head(10))      # Check: Does the top look like a clean table
        # print(df.tail(10))
        #print(df.dtypes)        # Check: Actual Ammount now a number/float instead of an object
        #print(df.isna().sum())  # Are there any Nans    
except Exception as e:
    print(e)
    
# --- Utility ---    
def safe_extract(df: pd.DataFrame, metric_name, col_key="actual_amount"):
    val = find_value_index(df, metric_name, col_key)
    if pd.isna(val) or val == 0:
        raise ValueError(f"Missing or Zero value for critical metric: {metric_name}")
    
    return val


def validate_math(key, calc, raw_data) -> bool:
    is_valid = np.isclose(calc, raw_data, atol=1e-3)
    if is_valid:
        print(f"{key} calculation validated")
        return True
    else:
        print(f"{key} calculation does not match. Calculated {calc} and raw data {raw_data} does not match.")
        return False

# --- Object Class? ---

# A. Init global variable
metrics = {}
# A.1 Load value into `metrics` global variable
def extract_financial_metic(df):
    
    # 1. Converty the entire column to numeric
    #df["Actual Amount"] = pd.to_numeric(df["Actual Amount"], errors='coerce')
    
    # 2. Extract & simple math
    metrics['total_revenue'] = safe_extract(df, 'total_revenue')
    metrics['total_opt_cost'] = safe_extract(df, 'total_opt_cost')
    metrics['gross_porofit'] = safe_extract(df, 'gross_profit')
    metrics['total_opt_expense'] = safe_extract(df, 'total_opt_exp')
    metrics['opt_income'] = metrics['gross_porofit'] - metrics['total_opt_expense']
    metrics['net_income'] = safe_extract(df, 'net_income')
    metrics['net_profit_margin'] = metrics['net_income'] / metrics['total_revenue']
    
    # metrics = {k: float(v) for k, v in metrics.items()}
    print(f"Extract_metric: {metrics}")

# Extract all necessary values into a KV pair
extract_financial_metic(df)


# --- Metrics ---

# 1.A. Revenue Growth Rate: YoY: comparen same quater in previous year

# 1.B. Operating Leverage


# 2. Profitability & Margin

# 2.a. Grossprofit Margin
def grossprofit_margin():
    # Get value from df
    # Formula Gross Profit / Revenue
    total_revenue = safe_extract(df, 'total_revenue')
    total_operating_costs = safe_extract(df, 'total_opt_cost')
    gross_profit = safe_extract(df, 'gross_profit')
    gp_percentage = safe_extract(df, 'gross_profit', 'actual_percent') # But 
    
    print(f"Total Revenue = {total_revenue}")
    print(f"Total Operating Costs = {total_operating_costs}")
    print(f"Gross Profit Percentage  = {gp_percentage}")
    
    calc_gp = total_revenue - total_operating_costs
    calc_gp_percent = calc_gp / total_revenue
    
    # Validating calculated percentage matches raw data
    if validate_math(calc_gp, gross_profit):
        print(f"Gross profit from raw data is {calc_gp}, this matches the calculated GP percentage {gross_profit}")
        print(f"Raw Data Gross profit percentage = {gp_percentage}, Calculate GP percentage = {calc_gp_percent} ")
    else:
        print(f"There is a miscalculation on your table")
    
    # == return ==
    # Do I return a Tuple {amount , percentage} or just the amoutn or percentage

# 2.b. Operating Profit Margin
def operating_profit_margin():
    
    # Formula: (Revenue - ( Operating Costs + Operatring Expense )) / Revenue
    revenue = safe_extract(df, 'total_revenue')
    opt_cost = safe_extract(df,'total_opt_cost')
    opt_expense = safe_extract(df,'total_opt_exp')
    print(f"Operating Cost = {opt_cost}, Operating Expense = {opt_expense}")
    
    opt_income = safe_extract(df,'opt_income')
    opt_income_percent = safe_extract(df, 'opt_income', 'actual_percent')
    
    calc_opt_income = revenue - ( opt_cost + opt_expense )
    calc_opt_profit_margin = calc_opt_income / revenue
    print(f"Calculated operating profit margin = {calc_opt_profit_margin}")
    
    if validate_math('opt_income' ,calc_opt_income, opt_income) and validate_math('opt_income_percent', calc_opt_profit_margin, opt_income_percent):
        print(f"Operating Income = {opt_income}, Operating Income % = {opt_income_percent}")
    
# 2.c. Net Profit Margin

# 2.d. EBITDA

# grossprofit_margin()
operating_profit_margin()