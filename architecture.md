# Architecture: Selling Price Calculator

A lightweight Python tool designed to automate price calculations using Excel data.

## Tech Stack
- **Language**: Python 3.x
- **Libraries**:
    - `pandas`: Data manipulation and vectorized calculations.
    - `openpyxl`: Engine for reading and writing Excel files.

## Project Structure
- `calculator.py`: Logic implementation.
- `input/`: Folder for source Excel files.
- `output/`: Folder for processed Excel files.
- `requirements.txt`: Dependency list.
- `logic.md`: Detailed business logic.

## Process Flow
1. **Ingestion**: Automatically scans the `input/` folder for `.xlsx` files.
2. **Processing**:
    - Select effective base price (Promotion vs Buy).
    - Sum base and overheads (Shipping, Fixdropship, Other Charges).
    - Enforce MAP floor.
    - Add Commission for Break Even.
    - Add Profit for final Selling Price.
    - **Rounding**: All final prices are rounded to 2 decimal places.
3. **Egress**: Saves the modified files with a `_processed` suffix (e.g., `inventory_processed.xlsx`) into the `output/` folder.
