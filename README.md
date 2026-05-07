# Selling Price Calculator

An automated Python tool to calculate selling prices from Excel inventory data using custom business logic.

## 🌟 Features
- **Batch Processing**: Process multiple Excel files at once.
- **Robust Logic**: Handles Promotion prices, MAP (Minimum Advertised Price) floors, and percentage-based commission/profit.
- **Data Hardening**: Automatically handles currency symbols, text-formatted numbers, and missing data.
- **Audit Trail**: Preserves original selling prices as `Previous Selling Price`.

## 📁 Folder Structure
- `input/`: Place your source `.xlsx` files here.
- `output/`: Processed files with the `_processed` suffix will appear here.
- `logic.md`: Detailed breakdown of calculation rules.

## 🚀 Installation & Usage
1. Clone the repository.
2. Ensure Python 3.x is installed.
3. Run `run_calculator.bat` (Windows) or:
   ```bash
   python -m venv venv
   source venv/bin/activate  # or .\venv\Scripts\activate on Windows
   pip install -r requirements.txt
   python calculator.py
   ```

## ⚖️ License
MIT
