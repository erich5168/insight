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
    'total_opt_costs': ['Total Operating Costs', 'Operating Cost'],
    'gross_profit':   ['Gross Profit', 'Total Gross Profit'],
    'total_opt_expense' :  ['Total Operating Expenses', 'Operating Expense'],
    'net_income' : ['Net Income', 'Pre-tax Profit (Loss)'],
    'opt_income' : ['Operating Income (Loss)', 'Operating net income (Loss)']
}

COL_MAP = {
    'actual_amount': ['Actual Amount'],
    'budget_amount': ['Budgeted Amount'],
    'actual_percent': ['% (Actual)'],
    'budget_percent': ['% (Budget)']
}

def normalize_label(s) -> str:
    return 'something here'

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

# 3. From the clean DF find value
# (Fast) Find value through Pandas' Set Logic (Vectorized Index Intersection)
# - [ ] If col_aliases returns nothing use "row_metric_key" to find column value
def safe_extract(df: pd.DataFrame, row_metric_key: str, col_key = "actual_amount") -> float:
    print(f"The key: {row_metric_key}")
    
    df_copy = df.copy()
    
    # Get all Column Names
    col_aliases = COL_MAP.get(col_key, [col_key])
    col = df_copy.columns.intersection(col_aliases)
    
    # Get all possible Row Names
    row_aliases = ROW_MAP.get(row_metric_key, [row_metric_key])
    # print(f"LOG: Print what aliases contain{row_aliases}") 
    # : ['Total Operating Revenue', 'Revenue', 'Net Sales']
    row = df_copy.index.intersection(row_aliases)
    # This is significantly faster than loops
    print(f"LOG: Print what is common: {row}") 
    # : Index(['Total Operating Revenue'], dtype='str', name='English Description')
        
    val = df_copy.loc[row[0], col[0]]
    val = pd.to_numeric(val, errors='coerce')
    
    if pd.isna(val):
        raise ValueError(f"Missing value for metric '{row_metric_key}' (col={col_key})")
    
    return val

    
# --- Utility ---    
# def safe_extract(df: pd.DataFrame, metric_name, col_key="actual_amount"):
#     val = find_value_index(df, metric_name, col_key)
#     if pd.isna(val) or val == 0:
#         raise ValueError(f"Missing or Zero value for critical metric: {metric_name}")
    
#     return val


def validate_math(key, calc, table_number) -> bool:
    is_valid = np.isclose(calc, table_number, atol=1e-3)
    if is_valid:
        print(f"{key} calculation validated")
        return True
    else:
        print(f"{key} calculation does not match. Calculated {calc} and raw data {table_number} does not match.")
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
    metrics['total_opt_costs'] = safe_extract(df, 'total_opt_costs')
    metrics['gross_porofit'] = safe_extract(df, 'gross_profit')
    metrics['total_opt_expense'] = safe_extract(df, 'total_opt_expense')
    metrics['opt_income'] = metrics['gross_porofit'] - metrics['total_opt_expense']
    metrics['net_income'] = safe_extract(df, 'net_income')
    metrics['net_profit_margin'] = metrics['net_income'] / metrics['total_revenue']
    
    # metrics = {k: float(v) for k, v in metrics.items()}
    print(f"Extract_metric: {metrics}")

# Extract all necessary values into a KV pair
# extract_financial_metic(df)


# --- Metrics ---

# 1.A. Revenue Growth Rate: YoY: comparen same quater in previous year

# 1.B. Operating Leverage


# 2. Profitability & Margin

# 2.a. Grossprofit Margin
# - [ ] Problem: Gross Profit Margin = Revenu - COGS (cost of goods)
# COGS does not != Operation Expense


# Why estimated. Some Income Statement combine COGS into operating costs.
# Which makes inaccurate or uncompariable.
# Created "estimated" to make subsequent method call able.
# Expected:
# gross profit = 17695795
# gross margin = 23.9%
def estimated_gross_profit():
    required = ['total_revenue', 'total_opt_costs', 'Interest Expense (Bank)']
    data = { metric: safe_extract(df, metric) for metric in required }
    
    print(f"data = {data}")
    
    # estimated_cogs = data['total_opt_costs'] - data['Interest Expense (Bank)']
    # print(f"Estimated COGS = {estimated_cogs}")
    


def operating_profit_before_opex():
    
    # Required Metrics
    required = ['total_revenue', 'total_opt_costs', 'gross_profit', 'gross_profit_percent']
    data = {}
    
    # Get value from df
    # Formula Gross Profit / Revenue
    for metric in required:
        if metric == 'gross_profit_percent':
            data[metric] = safe_extract(df, 'gross_profit', 'actual_percent')
        else:
            data[metric] = safe_extract(df, metric)
    
    calc_gp = data['total_revenue'] - data['total_opt_costs']
    calc_gp_percent = calc_gp / data['total_revenue']
    
    is_valid = validate_math('gross_profit', calc_gp, data['gross_profit'])
    
    # Validating calculated percentage matches raw data
    if is_valid:
        print(f"MATCH: Gross profit from raw data is {calc_gp}, this matches the calculated GP percentage {data['gross_profit']}")
        print(f"MATCH: Raw Data Gross profit percentage = {data['gross_profit_percent']}, Calculate GP percentage = {calc_gp_percent} ")
        return {
            'gross_profit' : data['gross_profit'],
            'gross_profit_margin' : data['gross_profit_percent'],
            'is_valid': is_valid
        }
    else:
        return {
            'gross_profit' : None,
            'gross_profit_margin' : None,
            'is_valid': is_valid
        }
        print(f"There is a miscalculation on your table")
    
    # == return ==
    # Do I return a Tuple {amount , percentage} or just the amoutn or percentage

# 2.b. Operating Profit Margin
# Formula : (Gross Profit - Operating Expense) / Revenue
# Problem: Gross Profit = Revenue - COGS, 
# but this income statement COGS is combine within Operating costs.
# - [ ] Estimated COGS: add back "Interest Expense (Bank)"
def operating_profit_margin() -> dict:
    
    # 1. Required Metrics
    required = ['total_revenue', 'total_opt_costs', 'total_opt_expense', 'opt_income_percent']
    data = {}
    
    # 2. Loop through required and extract value from DataFrame
    for metric in required:
        if metric == 'opt_income_percent':
            data[metric] = safe_extract(df, 'opt_income', 'actual_percent')
            data['opt_income'] = safe_extract(df, 'opt_income')
        else:
            data[metric] = safe_extract(df, metric)
        # print(f"{metric} = {data[metric]}")
    

    # print(f"Operating Cost = {data['total_opt_costs']}, Operating Expense = {data['total_opt_expense']}")
    
    # 3. Perform calculation
    # Formula: (Revenue - ( Operating Costs + Operatring Expense )) / Revenue
    calc_opt_income = data['total_revenue'] - ( data['total_opt_costs'] + data['total_opt_expense'] )
    calc_opt_profit_margin = calc_opt_income / data['total_revenue']
    # print(f"Calculated operating profit margin = {calc_opt_profit_margin}")
    
    # 4. Validate agains table data
    is_valid_opt_income = validate_math('opt_income' ,calc_opt_income, data['opt_income'])
    is_valid_opt_income_percent = validate_math('opt_income_percent', calc_opt_profit_margin, data['opt_income_percent'])
    
    if is_valid_opt_income and is_valid_opt_income_percent:
        # print(f"Operating Income = {data['opt_income']}, Operating Income % = {data['opt_income_percent']}")
        return {
            'operating_income': data['opt_income'],
            'operating_margin': data['opt_income_percent'],
            'is_valid': is_valid_opt_income and is_valid_opt_income_percent
        }
    else:
        return {
            'operating_income': None,
            'operating_margin': None,
            'is_valid': is_valid_opt_income and is_valid_opt_income_percent
        }
    
# 2.c. Net Profit Margin



# 2.d. EBITDA

# opt_margin = operating_profit_before_opex()
# print(f"Operating Margin = {opt_margin}")

# opt_profit_margin = operating_profit_margin()
# print(f"Opertaing Profit Margin = {opt_profit_margin}")

estimated_gross_profit()