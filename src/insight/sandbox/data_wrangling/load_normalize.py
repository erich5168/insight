import pandas as pd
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
METRIC_MAP = {
        'total_revenue': ['Total Operating Revenue', 'Revenue', 'Net Sales'],
        'total_opt_cost': ['Total Operating Costs', 'Operating Cost'],
        'gross_profit':   ['Gross Profit', 'Total Gross Profit'],
        'total_opt_exp':  ['Total Operating Expenses', 'Operating Expense'],
        'net_income' : ['Net Income', 'Pre-tax Profit (Loss)']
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
    print(target_path)
    
    # 1. Check: Does the file actually exist?
    if not target_path.exists(): 
        raise FileNotFoundError(f"Critical Error: Could not find {file_name} at {target_path}")
    print(f"Found file :{target_path}")
    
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





# --- Execution ----
try:
    df = load_income_statement("2024q1_income.xlsx")
        # Basic validation before accessing numbers
    print(df.head(10))      # Check: Does the top look like a clean table
        # print(df.tail(10))
        #print(df.dtypes)        # Check: Actual Ammount now a number/float instead of an object
        #print(df.isna().sum())  # Are there any Nans    
except Exception as e:
    print(e)
    


