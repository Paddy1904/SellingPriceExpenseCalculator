# Selling Price Calculator - Documentation

This document provides a comprehensive guide on the business logic and technical instructions for the Selling Price Calculator.

---

## 🚀 Quick Start (How to Run)

### Option 1: The One-Click Way (Windows)
1. Place your Excel file in the `input/` folder.
2. Double-click **`run_calculator.bat`**.
3. Find your results in the `output/` folder.

### Option 2: Using the Terminal
If you prefer running commands manually, follow these steps:

1. **Open Terminal** in the project folder.
2. **Activate the Virtual Environment**:
   ```powershell
   .\venv\Scripts\activate
   ```
3. **Run the Script**:
   ```powershell
   python calculator.py
   ```
4. **Deactivate** (optional):
   ```powershell
   deactivate
   ```

---

## 📝 Short Summary of Logic
The tool calculates a final selling price by starting with the most favorable base cost (Buy or Promotion), adding shipping and overheads, and ensuring the result meets the Minimum Advertised Price (MAP). It then applies percentage-based markups for Commission and Profit, rounding the final result to two decimal places.

---

## 🔍 Elaborate Calculation Breakdown

The script processes each row using the following sequential steps:

### 1. Total Buy Price Calculation
The system determines the total cost including all overheads, using the most favorable base price.
*   **Base Price Final**: If `Promotion Price` is greater than 0, it is used instead of `Base Price`. Else take `Base Price`.
*   **Formula**: `Total Buy Price` = `Base Price Final` + `Fixdropship` + `Shipping` + `Other Charges`.

### 2. Break Even Calculation
Break even is calculated to cover the commission costs.
*   **Formula**: `Break Even` = `round(Total Buy Price / (1 - Commission%), 2)`

### 3. Calculated Selling Price
The final selling price is determined based on the Break Even value compared to the MAP (Minimum Advertised Price).
*   **Condition**:
    *   If `Break Even` > `MAP`:
        *   `Calculated Selling Price` = `round(Total Buy Price / (1 - Commission% - Profit%), 2)`
    *   Else:
        *   `Calculated Selling Price` = `MAP`

### 4. Final Cleanup & Formatting
*   **Comparison**: The original "Selling Price" from your input is preserved and renamed to `Current Selling Price` for easy comparison.
*   **Column Management**: The temporary calculation columns (Total Buy Price, Break Even) are maintained for transparency in the output Excel.
*   **Positioning**: The `Calculated Selling Price` is placed immediately next to the `Current Selling Price`.
