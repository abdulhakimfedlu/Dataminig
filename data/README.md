# Data Files

This folder contains the raw datasets used in the food price spike analysis project. The files are **not committed to the repository** due to their size. Download them from the sources below before running the analysis.

## Required Files

Place these three CSV files directly in this `data/` folder:

### 1. ETH_RTFP_mkt_2007_2026-11-17.csv
**Source:** World Bank Microdata Library - Ethiopia Real-Time Food Prices (RTFP)  
**URL:** https://microdata.worldbank.org/index.php/catalog/study/ETH_2021_RTFP_v02_M  
**Description:** Monthly retail prices for maize, teff, wheat, and sorghum across 130 Ethiopian markets from January 2007 to November 2026. This is the primary dataset for training and testing the prediction model.  
**How to download:** Visit the URL, go to the "Get Microdata" tab, create a free account if needed, and download the CSV file.

### 2. wfp_food_prices_eth.csv
**Source:** Humanitarian Data Exchange (HDX) - WFP Food Prices for Ethiopia  
**URL:** https://data.humdata.org/dataset/wfp-food-prices-for-ethiopia  
**Description:** World Food Programme food price data for Ethiopia. Used for data validation and quality checks. Contains retail and wholesale prices for various commodities from multiple markets.  
**How to download:** Visit the URL and download the CSV file directly.

### 3. wfp_markets_eth.csv
**Source:** Humanitarian Data Exchange (HDX) - WFP Food Prices for Ethiopia  
**URL:** https://data.humdata.org/dataset/wfp-food-prices-for-ethiopia  
**Description:** Market metadata from WFP, including market names, coordinates, and administrative regions. Used to merge region information into the WFP price data.  
**How to download:** Visit the URL and download the CSV file directly (same dataset as above, different file).

## Important Notes

- **Do not modify** these files. The analysis reads them as-is.
- **Do not rename** them. The notebook expects these exact filenames.
- After downloading, verify that all three files are in this folder before running the notebook.
- If a file is missing, the notebook will fail immediately when trying to load data.

## Data Integrity

Expected file characteristics:
- **ETH_RTFP_mkt_2007_2026-11-17.csv**: ~31,000 rows, 130 unique markets
- **wfp_food_prices_eth.csv**: ~200,000 rows (includes many commodities and price types)
- **wfp_markets_eth.csv**: ~100 market records

If your downloaded files differ significantly, check that you have the correct versions from the sources listed above.
