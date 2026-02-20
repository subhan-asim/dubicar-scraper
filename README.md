# 🚗 DubiCars New Car Scraper

![Coverage](https://codecov.io/gh/subhan-asim/dubicars-scraper/branch/main/graph/badge.svg)
![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Playwright](https://img.shields.io/badge/Automation-Playwright-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

Automated data extraction tool for collecting structured new car listings from DubiCars.

Built with Python and Playwright to demonstrate practical browser automation and structured data export workflows for data engineering portfolios.

---

# 📌 Overview

This scraper extracts new vehicle listings from:

https://www.dubicars.com/new-cars

It allows brand-based filtering and exports clean, structured results into an Excel file for analysis.

---

# ⚙️ Features

- Headless browser automation  
- Brand filtering (Toyota, Nissan, Honda, etc.)  
- Structured data extraction  
- Excel (.xlsx) export  
- Simple CLI interaction  
- Lightweight and easy to run  

---

# 🏗 Tech Stack

- Python 3.10+  
- Playwright (Chromium automation)  
- OpenPyXL (Excel writer)  

---

# 🚀 Installation

### 1️⃣ Clone Repository

    git clone https://github.com/your-username/dubicars-scraper.git
    cd dubicars-scraper

### 2️⃣ Install Dependencies

    pip install -r requirements.txt
    playwright install

---

# ▶ Usage

Run the scraper:

    python dubicars_scraper.py

You will be prompted:

    Enter brand name (Press Enter for default):

Enter a brand name (e.g., Toyota, Porsche, Honda)  
or press Enter to use default behavior.

---

# 🔄 How It Works

## 1️⃣ Browser Initialization

- Launches headless Chromium via Playwright  
- Navigates to new car listings page  
- Waits for dynamic content to load  

## 2️⃣ Data Extraction

Extracted fields:

- Date  
- Car Number  
- Brand / Model  
- Price  
- Listing URL  
- Image URL  

Data is structured and normalized before export.

## 3️⃣ Excel Export

Output file:

    dubicars_new_cars.xlsx

Data schema:

| Date | Car No | Brand/Model | Price | Listing URL | Image URL |
|------|--------|------------|-------|-------------|-----------|

---

# 🖥 Console Preview

![Console Preview](images/console_preview.png)

---

# 📊 Output Preview

![Excel Preview](images/excel_preview.jpg)

---

# 📂 Project Structure

    dubicars-scraper/
    │
    ├── dubicars_scraper.py
    ├── requirements.txt
    ├── images/
    │   ├── console_preview.png
    │   └── excel_preview.png
    ├── README.md
    └── Sample Output/
    	└──dubicars_new_cars.xlsx
 

---

# 📜 License

MIT License
