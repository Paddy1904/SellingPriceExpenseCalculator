import pandas as pd
import os
import glob
import logging

# Configuration
INPUT_DIR = 'input'
OUTPUT_DIR = 'output'
LOG_FILE = 'processing.log'

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)

def process_files():
    """
    Robustly processes Excel files from input to output with defensive error handling.
    """
    
    # Ensure directories exist defensively
    try:
        os.makedirs(INPUT_DIR, exist_ok=True)
        os.makedirs(OUTPUT_DIR, exist_ok=True)
    except Exception as e:
        logging.error(f"Critical Error: Could not create directories: {e}")
        return

    # Find all excel files
    files = glob.glob(os.path.join(INPUT_DIR, "*.xlsx"))
    
    if not files:
        logging.warning(f"No Excel files found in '{INPUT_DIR}' folder.")
        return

    for file_path in files:
        filename = os.path.basename(file_path)

        # Skip temporary Excel lock files
        if filename.startswith('~$'):
            continue

        logging.info(f"Processing: {filename}")
        
        try:
            # Load data
            df = pd.read_excel(file_path)
            
            if df.empty:
                logging.warning(f"  Skipping {filename}: File is empty.")
                continue

            # Defensive Column Cleaning: Strip whitespace from column names
            df.columns = df.columns.str.strip()
            
            # --- Flexible Column Mapping ---
            # Map user's potential names to internal standardized names
            column_mapping = {
                'Base Price': ['Base Price', 'Buy Price', 'buy price', 'Base price', 'Buy price'],
                'Promotion Price': ['Promotion Price', 'promotion price', 'Promo Price', 'Promotion price'],
                'Shipping': ['Shipping', 'shipping', 'Shipping Cost', 'shipping cost', 'Shipping cost'],
                'Fixdropship': ['Fixdropship', 'fixdropship', 'dropship', 'Dropship', 'FixDropship', 'Fix Dropship'],
                'Other Charges': ['Other Charges', 'other charges', 'Other charges', 'Other Charges'],
                'Commission': ['Commission', 'commission', 'Commission %', 'Commission(% on total buy price)'],
                'Profit': ['Profit', 'profit', 'Profit %', 'Profit%'],
                'MAP': ['MAP', 'map', 'Minimum Price', 'Minimum Advertised Price']
            }

            # Attempt to rename columns based on mapping
            for internal_name, candidates in column_mapping.items():
                for candidate in candidates:
                    if candidate in df.columns and internal_name not in df.columns:
                        df.rename(columns={candidate: internal_name}, inplace=True)
                        break

            # Required columns (Standardized names per logic.md)
            required_columns = [
                'Base Price', 'Promotion Price', 'Shipping', 
                'Fixdropship', 'Other Charges', 'Commission', 
                'Profit', 'MAP'
            ]

            # Validate presence of columns
            missing_cols = [col for col in required_columns if col not in df.columns]
            if missing_cols:
                logging.error(f"  Skipping {filename}: Missing columns {missing_cols}")
                continue

            # --- Data Hardening ---
            
            # 1. Force conversion to numeric
            for col in required_columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')

            # 2. Fill NaNs with 0
            df[required_columns] = df[required_columns].fillna(0)

            # 3. Handle Selling Price naming (Input "Selling Price" -> "Current Selling Price")
            if 'Current Selling Price' not in df.columns:
                if 'Selling Price' in df.columns:
                    df.rename(columns={'Selling Price': 'Current Selling Price'}, inplace=True)
                elif 'Previous Selling Price' in df.columns:
                    df.rename(columns={'Previous Selling Price': 'Current Selling Price'}, inplace=True)
            
            # 4. Convert Current Selling Price to numeric for discrepancy check
            if 'Current Selling Price' in df.columns:
                df['Current Selling Price'] = pd.to_numeric(df['Current Selling Price'], errors='coerce').fillna(0)
            
            # --- Core Business Logic (Per logic.md) ---
            
            # 1. Base Price Final
            # Rule: If Promotion Price > 0, use it. Else use Base Price.
            df['Base Price Final'] = df['Base Price'].copy()
            promo_mask = df['Promotion Price'] > 0
            df.loc[promo_mask, 'Base Price Final'] = df.loc[promo_mask, 'Promotion Price']

            # 2. Total Buy Price
            # Formula: Base Price Final + Fixdropship + Shipping + Other Charges
            df['Total Buy Price'] = (
                df['Base Price Final'] + 
                df['Fixdropship'] + 
                df['Shipping'] + 
                df['Other Charges']
            )

            # 3. Break Even Calculation
            # Formula: round(Total Buy Price / (1 - Commission%), 2)
            df['Break Even'] = (df['Total Buy Price'] / (1 - df['Commission'] / 100)).round(2)

            # 4. Calculated Selling Price Logic
            # Condition: If Break Even > MAP then round(Total Buy Price / (1 - Commission% - Profit%), 2) Else MAP
            def calculate_selling_price(row):
                if row['Break Even'] > row['MAP']:
                    denominator = 1 - (row['Commission'] / 100) - (row['Profit'] / 100)
                    # Safety check for denominator
                    if denominator <= 0:
                        return round(row['Total Buy Price'] * 2, 2) 
                    return round(row['Total Buy Price'] / denominator, 2)
                else:
                    return row['MAP']

            df['Calculated Selling Price'] = df.apply(calculate_selling_price, axis=1)

            # 5. Price Discrepancy Calculation
            if 'Current Selling Price' in df.columns:
                df['Price Difference'] = (df['Calculated Selling Price'] - df['Current Selling Price']).round(2)

            # --- Column Reordering ---
            cols = list(df.columns)
            
            # 1. Place Base Price Final right next to Base Price
            if 'Base Price' in cols and 'Base Price Final' in cols:
                cols.insert(cols.index('Base Price') + 1, cols.pop(cols.index('Base Price Final')))

            # 2. Place Calculated Selling Price and Difference right next to Current Selling Price
            if 'Current Selling Price' in cols:
                if 'Calculated Selling Price' in cols:
                    cols.insert(cols.index('Current Selling Price') + 1, cols.pop(cols.index('Calculated Selling Price')))
                if 'Price Difference' in cols:
                    cols.insert(cols.index('Calculated Selling Price') + 1, cols.pop(cols.index('Price Difference')))
            
            df = df[cols]

            # Cleanup (Optional: keep columns as per logic.md "temporary calculation columns are maintained")
            # We will keep them for transparency as stated in logic.md point 4.

            # --- Safe Saving ---
            output_filename = filename.replace(".xlsx", "_processed.xlsx")
            output_path = os.path.join(OUTPUT_DIR, output_filename)
            
            try:
                df.to_excel(output_path, index=False)
                logging.info(f"  Success! Saved to '{output_path}'")
            except PermissionError:
                logging.error(f"  Failed to save {filename}: The file '{output_path}' is open in another program (like Excel). Please close it and try again.")
            except Exception as e:
                logging.error(f"  Failed to save {filename}: {e}")

        except Exception as e:
            logging.error(f"  Unexpected error processing {filename}: {e}")

if __name__ == "__main__":
    process_files()
