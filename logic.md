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

### 1. Base Price Selection
The system first determines the starting price.
*   **Rule**: If `Promotion Price` is greater than 0, it is used. Otherwise, the standard `Buy Price` is used.

### 2. Initial Total Buy Price
We calculate the raw cost including all overheads.
*   **Formula**: `Base Price` + `Shipping` + `Fixdropship` + `Other Charges`.

### 3. MAP (Minimum Advertised Price) Adjustment
We ensure the price does not fall below the manufacturer's floor.
*   **Logic**: If the calculated `Initial Total Buy Price` is lower than the `MAP`, we set the `Total Buy Price` to equal the `MAP`.

### 4. Break Even Calculation (Commission)
Commission is calculated as a **percentage** of the `Total Buy Price`.
*   **Formula**: `Break Even` = `Total Buy Price` + (`Total Buy Price` * (`Commission` / 100))

### 5. Final Selling Price (Profit)
Profit is calculated as a **percentage** of the `Break Even` price.
*   **Formula**: `Selling Price` = `Break Even` + (`Break Even` * (`Profit` / 100))

### 6. Final Cleanup & Formatting
*   **Rounding**: The final `Selling Price` is rounded to **2 decimal places**.
*   **Column Management**: The temporary "Base Price" column is removed.
*   **Comparison**: The original "Selling Price" from your input is preserved and renamed to `Previous Selling Price` for easy comparison.
