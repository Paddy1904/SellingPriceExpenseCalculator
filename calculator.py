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
            
            # Required columns (Exact match)
            required_columns = [
                'Buy Price', 'Promotion Price', 'Shipping', 
                'Fixdropship', 'Other Charges', 'Commission', 
                'Profit', 'MAP'
            ]

            # Validate presence of columns (case-sensitive check)
            missing_cols = [col for col in required_columns if col not in df.columns]
            if missing_cols:
                logging.error(f"  Skipping {filename}: Missing columns {missing_cols}")
                continue

            # --- Data Hardening ---
            
            # 1. Force conversion to numeric, handle strings/currency/symbols
            for col in required_columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')

            # 2. Fill NaNs with 0 (Prevents math errors)
            df[required_columns] = df[required_columns].fillna(0)

            # 3. Preserve previous Selling Price for audit trail
            if 'Selling Price' in df.columns:
                df['Previous Selling Price'] = df['Selling Price']

            # --- Core Business Logic ---
            
            # Selection of effective base price
            effective_base = df['Buy Price'].copy()
            # If Promotion > 0, override. Using .values for speed/safety
            mask = df['Promotion Price'] > 0
            effective_base[mask] = df['Promotion Price'][mask]

            # Initial Total Buy (Summing)
            initial_total_buy = (
                effective_base + 
                df['Shipping'] + 
                df['Fixdropship'] + 
                df['Other Charges']
            )

            # MAP Floor Logic
            df['Total Buy Price'] = initial_total_buy
            map_mask = df['MAP'] > initial_total_buy
            df.loc[map_mask, 'Total Buy Price'] = df.loc[map_mask, 'MAP']

            # Break Even (Commission %)
            df['Break Even'] = df['Total Buy Price'] * (1 + df['Commission'] / 100)

            # Final Selling Price (Profit %)
            df['Selling Price'] = (df['Break Even'] * (1 + df['Profit'] / 100)).round(2)

            # Cleanup
            if 'Base Price' in df.columns:
                df.drop(columns=['Base Price'], inplace=True)

            # --- Safe Saving ---
            output_filename = filename.replace(".xlsx", "_processed.xlsx")
            output_path = os.path.join(OUTPUT_DIR, output_filename)
            
            # Ensure output directory exists (again, defensively)
            os.makedirs(OUTPUT_DIR, exist_ok=True)
            
            df.to_excel(output_path, index=False)
            logging.info(f"  Success! Saved to '{output_path}'")

        except Exception as e:
            logging.error(f"  Unexpected error processing {filename}: {e}")

if __name__ == "__main__":
    process_files()
