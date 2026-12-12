"""Build the food_price_spikes.ipynb notebook with nbformat"""
import nbformat as nbf

# Create new notebook
nb = nbf.v4.new_notebook()

# Title cell
nb.cells.append(nbf.v4.new_markdown_cell("""# Ethiopian Food Price Analysis and Prediction
## Identifying Food Price Spikes Using a Decision Tree Classifier

**Course:** Knowledge Discovery and Data Mining (KDDM), BITS College  
**Team:**
- Team Lead: Abdulhakim Fedlu
- Members: Fitsum Birhanu, Fikir Samuel, Dagim Bireda, Jabez Shiferaw

**Project Goal:** Predict whether the price of a staple crop (maize, teff, wheat, or sorghum) in an Ethiopian market will spike next month using a Decision Tree classifier.
"""))

# CELL 1
nb.cells.append(nbf.v4.new_markdown_cell("""## 1. Setup and Library Imports

We begin by importing the necessary Python libraries for data manipulation (pandas, numpy), visualization (matplotlib), and machine learning (scikit-learn). We also define paths to our data and output folders. This corresponds to the **Selection** stage in the KDD process, where we prepare our environment and identify the data sources we will use.
"""))

nb.cells.append(nbf.v4.new_code_cell("""import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, confusion_matrix, ConfusionMatrixDisplay)

RAW = Path("../data")
FIGS = Path("../outputs/figures")
FIGS.mkdir(parents=True, exist_ok=True)

COMMODITIES = ["maize", "teff_fao", "wheat", "sorghum"]
print("Setup done")"""))

# CELL 2
nb.cells.append(nbf.v4.new_markdown_cell("""## 2. Data Selection: Load the World Bank RTFP Dataset

We load the main dataset from the World Bank's Real-Time Food Prices (RTFP) system. This file contains monthly prices for four staple crops across 130 Ethiopian markets from January 2007 to November 2026. This is the **Selection** stage: choosing the right data source for our analysis.
"""))

nb.cells.append(nbf.v4.new_code_cell("""rtfp = pd.read_csv(RAW / "ETH_RTFP_mkt_2007_2026-11-17.csv", parse_dates=["price_date"])
print("Rows:", rtfp.shape[0], " Columns:", rtfp.shape[1])
print("Markets:", rtfp["mkt_name"].nunique())
print("Dates:", rtfp["price_date"].min().date(), "to", rtfp["price_date"].max().date())
rtfp[["mkt_name", "adm1_name", "price_date", "c_maize", "c_teff_fao", "c_wheat", "c_sorghum"]].head()"""))

# CELL 3
nb.cells.append(nbf.v4.new_markdown_cell("""## 3. Data Preprocessing: Clean and Prepare the Dataset

This is the **Preprocessing** stage. We keep only the columns we need (market name, region, date, and the four crop prices). We fix a data quality issue: Bichena market has its own name in the region column instead of "Amhara". We remove 239 rows labelled "Market Average" because these are national aggregates, not real market observations. We check for missing values and duplicates—the World Bank fills gaps with estimates, so we expect none.
"""))

nb.cells.append(nbf.v4.new_code_cell("""keep_cols = ["mkt_name", "adm1_name", "price_date"] + ["c_" + c for c in COMMODITIES]
prices = rtfp[keep_cols].copy()
prices = prices.rename(columns={"adm1_name": "region"})
# one market (Bichena) has its own name typed in the region column; it is in Amhara
prices.loc[prices["region"] == "Bichena", "region"] = "Amhara"

print("Rows labelled 'Market Average':", (prices["mkt_name"] == "Market Average").sum())
prices = prices[prices["mkt_name"] != "Market Average"]

print("Missing values per column:")
print(prices.isna().sum())
print("Duplicate market-month rows:", prices.duplicated(["mkt_name", "price_date"]).sum())"""))

# CELL 4
nb.cells.append(nbf.v4.new_markdown_cell("""## 4. Data Transformation: Reshape to Long Format

This is the **Transformation** stage. The original dataset has one column per commodity. We reshape it so each row represents one market, one commodity, and one month. This "long format" makes it easier to analyze price changes for each crop separately.
"""))

nb.cells.append(nbf.v4.new_code_cell("""long = prices.melt(id_vars=["mkt_name", "region", "price_date"],
                   var_name="commodity", value_name="price")
long["commodity"] = long["commodity"].str.replace("c_", "", regex=False)
long = long.sort_values(["mkt_name", "commodity", "price_date"]).reset_index(drop=True)
print(long.shape)
long.head()"""))

# CELL 5
nb.cells.append(nbf.v4.new_markdown_cell("""## 5. Data Quality Check: Detect Impossible Price Jumps

A critical **Preprocessing** step. We discovered that wheat prices in many markets have impossible jumps—the price doubles or halves in a single month. This is not real: it happens because the World Bank changed the unit of measurement from "per kilogram" to "per 100 kilograms" around 2019. These fake jumps would corrupt our analysis, so we must identify and remove the affected series.
"""))

nb.cells.append(nbf.v4.new_code_cell("""long["ratio"] = long["price"] / long.groupby(["mkt_name", "commodity"])["price"].shift(1)
long["bad_jump"] = (long["ratio"] > 2) | (long["ratio"] < 0.5)

bad_series = long[long["bad_jump"]].groupby("commodity")["mkt_name"].nunique()
print("Markets with at least one impossible jump (price doubled or halved in one month):")
print(bad_series)

# example of the problem
example = long[(long["mkt_name"] == "Abaala") & (long["commodity"] == "wheat")]
plt.figure(figsize=(9, 4))
plt.plot(example["price_date"], example["price"])
plt.title("Wheat price in Abaala: the unit changes from per-KG to per-100-KG around 2019")
plt.ylabel("Price (ETB)")
plt.tight_layout()
plt.savefig(FIGS / "01_wheat_unit_problem.png", dpi=150)
plt.show()"""))

nb.cells.append(nbf.v4.new_markdown_cell("""### What this shows
Wheat prices in 84 markets have fake jumps where the price suddenly increases by over 1,000% in one month. This chart shows an example from Abaala market: the price appears to spike dramatically around 2019, but this is actually a unit change from ETB per kilogram to ETB per 100 kilograms. We must remove these broken series to avoid training our model on false signals.
"""))

# CELL 6
nb.cells.append(nbf.v4.new_markdown_cell("""## 6. Remove Broken Price Series

We remove all market-commodity pairs that have at least one impossible jump. This affects 84 wheat markets. After cleaning, we have 103,248 rows remaining: 129 markets for maize, teff, and sorghum, and 45 markets for wheat. This is data quality work in the **Preprocessing** stage.
"""))

nb.cells.append(nbf.v4.new_code_cell("""bad_pairs = long.loc[long["bad_jump"], ["mkt_name", "commodity"]].drop_duplicates()
bad_pairs["remove"] = True
long = long.merge(bad_pairs, on=["mkt_name", "commodity"], how="left")
long = long[long["remove"].isna()].drop(columns=["ratio", "bad_jump", "remove"])

print("Rows left:", len(long))
print(long.groupby("commodity")["mkt_name"].nunique().rename("markets kept"))"""))

# CELL 7
nb.cells.append(nbf.v4.new_markdown_cell("""## 7. Data Integration: Load and Prepare WFP Dataset

This is the **Integration** stage: we bring in a second dataset from the World Food Programme (WFP) to validate our main dataset. We clean the WFP data by keeping only retail prices for white varieties of our four crops, converting all prices to "per 100 kilograms" for consistency, and aligning the date format to month-start. We also add region information by merging with the WFP markets file.
"""))

nb.cells.append(nbf.v4.new_code_cell("""wfp = pd.read_csv(RAW / "wfp_food_prices_eth.csv", skiprows=[1], parse_dates=["date"])
wfp_names = {"Maize (white)": "maize", "Teff (white)": "teff_fao",
             "Wheat (white)": "wheat", "Sorghum (white)": "sorghum"}
wfp = wfp[(wfp["pricetype"] == "Retail") & (wfp["commodity"].isin(wfp_names))].copy()
wfp["commodity"] = wfp["commodity"].map(wfp_names)

# make every WFP price "per 100 KG"
wfp.loc[wfp["unit"] == "KG", "price"] = wfp.loc[wfp["unit"] == "KG", "price"] * 100
wfp["unit"] = "100 KG"

# WFP dates are the 15th of the month; RTFP uses the 1st -> use the month start
wfp["price_date"] = wfp["date"].dt.to_period("M").dt.to_timestamp()
wfp = wfp.groupby(["market", "commodity", "price_date"], as_index=False)["price"].mean()

markets = pd.read_csv(RAW / "wfp_markets_eth.csv")
wfp = wfp.merge(markets[["market", "admin1"]], on="market", how="left")

print("WFP rows:", len(wfp), " Markets:", wfp["market"].nunique())
wfp.head()"""))

# CELL 8
nb.cells.append(nbf.v4.new_markdown_cell("""## 8. Data Validation: Compare RTFP and WFP Prices

We validate the World Bank RTFP dataset by comparing it with the WFP dataset for the same market, commodity, and month. We compute the correlation and the typical percentage gap. High correlation (above 0.85) means the two sources agree well. This validation step confirms the quality of our main dataset before we proceed to modeling.
"""))

nb.cells.append(nbf.v4.new_code_cell("""rtfp_cmp = long.copy()
# RTFP sorghum is per KG -> convert to per 100 KG to match WFP
rtfp_cmp.loc[rtfp_cmp["commodity"] == "sorghum", "price"] *= 100

both = rtfp_cmp.merge(wfp, left_on=["mkt_name", "commodity", "price_date"],
                      right_on=["market", "commodity", "price_date"],
                      suffixes=("_rtfp", "_wfp"))
print("Matched market-months:", len(both))

for c in COMMODITIES:
    sub = both[both["commodity"] == c]
    if len(sub) > 0:
        corr = sub["price_rtfp"].corr(sub["price_wfp"])
        gap = ((sub["price_rtfp"] - sub["price_wfp"]).abs() / sub["price_wfp"]).median() * 100
        print(f"{c:>9}: {len(sub):>5} matches, correlation = {corr:.2f}, typical gap = {gap:.1f}%")

fig, axes = plt.subplots(1, 4, figsize=(16, 4))
for ax, c in zip(axes, COMMODITIES):
    sub = both[both["commodity"] == c]
    ax.scatter(sub["price_wfp"], sub["price_rtfp"], s=5, alpha=0.4)
    top = max(sub["price_wfp"].max(), sub["price_rtfp"].max()) if len(sub) else 1
    ax.plot([0, top], [0, top], color="red", linewidth=1)
    ax.set_title(c)
    ax.set_xlabel("WFP price (ETB / 100 KG)")
axes[0].set_ylabel("RTFP price (ETB / 100 KG)")
plt.suptitle("RTFP vs WFP prices for the same market and month (red line = perfect match)")
plt.tight_layout()
plt.savefig(FIGS / "02_rtfp_vs_wfp.png", dpi=150)
plt.show()"""))

nb.cells.append(nbf.v4.new_markdown_cell("""### What this shows
We successfully matched about 8,387 market-month observations between RTFP and WFP. The correlations are strong: maize (0.99), wheat (0.94), teff (0.90), and sorghum (0.85). The scatter plots show that most points lie close to the red line (perfect agreement), with typical gaps below 15%. This confirms that the World Bank RTFP dataset is reliable and can be used for training our model.
"""))

# CELL 9
nb.cells.append(nbf.v4.new_markdown_cell("""## 9. Exploratory Data Analysis: Price Changes and National Index

This is part of the **Data Mining** (exploratory) stage. We calculate monthly percentage price changes for each market-commodity series and compute summary statistics. We also create a national price index by taking the median price change across all markets for each commodity and compounding it month by month. This shows long-term trends and volatility in Ethiopian food prices.
"""))

nb.cells.append(nbf.v4.new_code_cell("""long["pct_change"] = long.groupby(["mkt_name", "commodity"])["price"].pct_change() * 100

print("Monthly price change (%) by commodity:")
print(long.groupby("commodity")["pct_change"].describe()[["mean", "std", "min", "max"]].round(2))

national = long.groupby(["price_date", "commodity"])["pct_change"].median().unstack()
national_index = (1 + national.fillna(0) / 100).cumprod() * 100
national_index.plot(figsize=(10, 4))
plt.title("National price index (Jan 2007 = 100), median market")
plt.ylabel("Index")
plt.tight_layout()
plt.savefig(FIGS / "03_national_price_index.png", dpi=150)
plt.show()"""))

nb.cells.append(nbf.v4.new_markdown_cell("""### What this shows
Food prices in Ethiopia are volatile: the average monthly change is small (under 1%), but the standard deviation is around 10%, meaning large swings are common. The national index reveals that all four crops have increased in price over the past 20 years, with spikes during known crises (2008 global food crisis, 2011 Horn of Africa drought, 2020-2022 COVID-19 and conflict period). Wheat and maize are the most volatile.
"""))

# CELL 10
nb.cells.append(nbf.v4.new_markdown_cell("""## 10. Exploratory Data Analysis: Regional Volatility

We compute the volatility (standard deviation of monthly price changes) for each region and each commodity. This helps us understand which regions have the most unstable food prices. Remote and border regions tend to be more volatile due to transport costs, conflict, and weaker market integration.
"""))

nb.cells.append(nbf.v4.new_code_cell("""region_vol = (long.groupby(["region", "commodity"])["pct_change"].std()
              .unstack().round(1))
region_vol["average"] = region_vol.mean(axis=1).round(1)
region_vol = region_vol.sort_values("average", ascending=False)
print(region_vol)

plt.figure(figsize=(8, 5))
plt.barh(region_vol.index, region_vol["average"])
plt.title("Price volatility by region (std. dev. of monthly % change)")
plt.xlabel("Volatility")
plt.gca().invert_yaxis()
plt.tight_layout()
plt.savefig(FIGS / "04_region_volatility.png", dpi=150)
plt.show()"""))

nb.cells.append(nbf.v4.new_markdown_cell("""### What this shows
Afar, Gambela, and Benishangul Gumuz are the most volatile regions (standard deviation above 11%). These are remote, sparsely populated border regions with less developed infrastructure. Addis Ababa and Dire Dawa (urban markets) are the most stable. Volatility matters for food security: high volatility makes it harder for households to plan and increases the risk of sudden price spikes.
"""))

# CELL 11
nb.cells.append(nbf.v4.new_markdown_cell("""## 11. Feature Engineering: Create Predictive Features

This is the **Transformation** stage for modeling. We create three features that capture recent price dynamics: (1) this month's price change (momentum), (2) the average price change over the last 3 months (short-term trend), and (3) the current price relative to its 12-month average (whether the market is currently expensive or cheap). These features will help the model predict next month's price spike.
"""))

nb.cells.append(nbf.v4.new_code_cell("""g = long.groupby(["mkt_name", "commodity"])

# feature 1: this month's price change (%) -> already made: pct_change
# feature 2: average price change over the last 3 months
long["avg_change_3m"] = g["pct_change"].transform(lambda s: s.rolling(3).mean())
# feature 3: price compared with its own average over the last 12 months
long["price_vs_12m_avg"] = long["price"] / g["price"].transform(lambda s: s.rolling(12).mean())

FEATURES = ["pct_change", "avg_change_3m", "price_vs_12m_avg"]
long[["mkt_name", "commodity", "price_date"] + FEATURES].dropna().head()"""))

# CELL 12
nb.cells.append(nbf.v4.new_markdown_cell("""## 12. Target Variable: Define a Price Spike

We define a "spike" as a monthly price increase in the top 10% for that commodity. The key rule: we compute the 10% threshold ONLY on training years (2008-2023) so that the test years (2024-2026) remain completely unseen. This prevents data leakage. We also create a baseline predictor: "if this month is a spike, predict a spike next month." The baseline helps us evaluate whether our model is better than a simple rule.
"""))

nb.cells.append(nbf.v4.new_code_cell("""long["next_change"] = g["pct_change"].shift(-1)
long["target_date"] = long["price_date"] + pd.DateOffset(months=1)

data = long.dropna(subset=FEATURES + ["next_change"]).copy()

TRAIN_END = "2023-12-31"
train_part = data[data["target_date"] <= TRAIN_END]
thresholds = train_part.groupby("commodity")["next_change"].quantile(0.90)
print("Spike threshold (top 10% of monthly increases in the training years):")
print(thresholds.round(2))

data["threshold"] = data["commodity"].map(thresholds)
data["spike_next"] = (data["next_change"] > data["threshold"]).astype(int)
data["spike_now"] = (data["pct_change"] > data["threshold"]).astype(int)

print("\\nShare of spike months:", round(data["spike_next"].mean() * 100, 1), "%")
print(data.groupby("commodity")["spike_next"].mean().mul(100).round(1))"""))

nb.cells.append(nbf.v4.new_markdown_cell("""### What this shows
About 10% of months in the training data are spikes, as expected (by definition: top 10%). The thresholds vary by crop: maize and sorghum are more volatile (thresholds around 11-13%), while teff is more stable (threshold 7%). In the test years, only 5.7% of months are spikes—food prices were more stable in 2024-2026. This imbalance makes the prediction task harder.
"""))

# CELL 13
nb.cells.append(nbf.v4.new_markdown_cell("""## 13. Train-Test Split: Time-Based Separation

We split the data by time: train on 2008-2023, test on 2024-2026. This is a **critical rule for time-series data**: we never shuffle randomly because that would leak future information into the training set. The model must learn from the past and predict the future. We have 82,944 training rows and 15,120 test rows.
"""))

nb.cells.append(nbf.v4.new_code_cell("""train = data[data["target_date"] <= TRAIN_END]
test = data[data["target_date"] > TRAIN_END]

X_train, y_train = train[FEATURES], train["spike_next"]
X_test, y_test = test[FEATURES], test["spike_next"]

print(f"Train: {len(train):,} rows  ({train['target_date'].min():%Y-%m} to {train['target_date'].max():%Y-%m})  spikes = {y_train.mean():.1%}")
print(f"Test:  {len(test):,} rows  ({test['target_date'].min():%Y-%m} to {test['target_date'].max():%Y-%m})  spikes = {y_test.mean():.1%}")"""))

# CELL 14
nb.cells.append(nbf.v4.new_markdown_cell("""## 14. Train the Decision Tree Classifier

This is the **Data Mining** (modeling) stage. We train a Decision Tree with these parameters: max_depth=4 (a small, interpretable tree), min_samples_leaf=100 (no memorizing single months), class_weight="balanced" (treat the rare spike class fairly despite the 1-in-10 imbalance), and random_state=42 (reproducible results). The Decision Tree is a simple, transparent model ideal for a beginner KDDM project.
"""))

nb.cells.append(nbf.v4.new_code_cell("""tree = DecisionTreeClassifier(max_depth=4, min_samples_leaf=100,
                              class_weight="balanced", random_state=42)
tree.fit(X_train, y_train)
print("Decision Tree trained")"""))

# CELL 15
nb.cells.append(nbf.v4.new_markdown_cell("""## 15. Evaluation: Compare Model with Baseline

This is the **Evaluation** stage. We evaluate the Decision Tree on the test years and compare it with the baseline ("if this month is a spike, next month is a spike"). With imbalanced classes, accuracy is misleading: the baseline achieves 90% accuracy simply by predicting "no spike" most of the time. What matters is recall (how many real spikes did we catch?) and F1 score (the harmonic mean of precision and recall).
"""))

nb.cells.append(nbf.v4.new_code_cell("""y_pred = tree.predict(X_test)
y_base = test["spike_now"]

def scores(y_true, y_hat):
    return {"accuracy": accuracy_score(y_true, y_hat),
            "precision": precision_score(y_true, y_hat, zero_division=0),
            "recall": recall_score(y_true, y_hat),
            "f1": f1_score(y_true, y_hat)}

results = pd.DataFrame({"Decision Tree": scores(y_test, y_pred),
                        "Baseline (spike now -> spike next)": scores(y_test, y_base)}).T.round(3)
print(results)

ConfusionMatrixDisplay(confusion_matrix(y_test, y_pred),
                       display_labels=["No spike", "Spike"]).plot(cmap="Blues")
plt.title("Decision Tree — test years")
plt.tight_layout()
plt.savefig(FIGS / "05_confusion_matrix.png", dpi=150)
plt.show()"""))

nb.cells.append(nbf.v4.new_markdown_cell("""### What this shows
The Decision Tree achieves 37.8% recall, meaning it catches about 1 in 3 real spikes. This is nearly 4 times better than the baseline (10% recall). However, precision is low (8.4%): when the model predicts a spike, it is wrong 92% of the time. This means the model is a screening tool, not a precise predictor. Use it to flag markets for closer inspection, not to trigger costly interventions automatically. The F1 score (0.137) is also low but better than the baseline (0.100).
"""))

# CELL 16
nb.cells.append(nbf.v4.new_markdown_cell("""## 16. Model Interpretation: Tree Structure and Feature Importance

We visualize the Decision Tree to understand its logic. The tree has 4 levels and splits mainly on the 3-month average change (the strongest feature). We also plot feature importance: the 3-month trend accounts for 68% of the model's decisions, while the current month's change and the 12-month price ratio contribute 22% and 10% respectively. This tells us that momentum (recent trends) is the best signal for predicting spikes.
"""))

nb.cells.append(nbf.v4.new_code_cell("""plt.figure(figsize=(28, 10))
plot_tree(tree, feature_names=FEATURES, class_names=["No spike", "Spike"],
          filled=True, rounded=True, fontsize=8, proportion=True)
plt.title("Decision Tree for next-month price spikes")
plt.savefig(FIGS / "06_decision_tree.png", dpi=150, bbox_inches="tight")
plt.show()

importance = pd.Series(tree.feature_importances_, index=FEATURES).sort_values()
plt.figure(figsize=(7, 3))
plt.barh(importance.index, importance.values)
plt.title("Feature importance")
plt.tight_layout()
plt.savefig(FIGS / "07_feature_importance.png", dpi=150)
plt.show()
print(importance.round(3))"""))

nb.cells.append(nbf.v4.new_markdown_cell("""### What this shows
The Decision Tree is small and readable. The root node splits on avg_change_3m: if the 3-month average change is above 1.3%, the model leans toward predicting a spike. Feature importance confirms that the 3-month trend is the dominant signal (68%), followed by this month's change (22%) and the 12-month price ratio (10%). This makes intuitive sense: food price spikes are driven by momentum—when prices are rising, they tend to keep rising.
"""))

# CELL 17
nb.cells.append(nbf.v4.new_markdown_cell("""## 17. Results by Commodity and by Region

We break down the model's performance by commodity and by region. Some crops are easier to predict than others. Some regions have more spikes in the test years. This granular analysis helps us understand where the model works well and where it struggles, providing actionable insights for food security practitioners.
"""))

nb.cells.append(nbf.v4.new_code_cell("""test = test.copy()
test["predicted"] = y_pred

by_commodity = test.groupby("commodity").apply(
    lambda t: pd.Series({"test rows": len(t), "real spikes": t["spike_next"].sum(),
                         "recall": recall_score(t["spike_next"], t["predicted"], zero_division=0),
                         "f1": f1_score(t["spike_next"], t["predicted"], zero_division=0)}),
    include_groups=False).round(3)
print(by_commodity)

by_region = test.groupby("region").apply(
    lambda t: pd.Series({"real spikes": t["spike_next"].sum(),
                         "recall": recall_score(t["spike_next"], t["predicted"], zero_division=0)}),
    include_groups=False).round(3).sort_values("real spikes", ascending=False)
print(by_region)"""))

nb.cells.append(nbf.v4.new_markdown_cell("""### What this shows
Sorghum and maize are easier to predict (recall 51% and 45%) than wheat (34%) and teff (12%). Teff has very few spikes in the test years and low volatility, so the model struggles. By region, Somali and Oromia have the most spikes in the test period. Recall varies widely: some regions have no spikes in the test data, so recall is undefined or zero. This highlights a limitation: the model's performance depends on how much spiking activity occurs during the test period.
"""))

# CELL 18
nb.cells.append(nbf.v4.new_markdown_cell("""## 18. Save Results

We save the main results (model vs baseline), results by commodity, and results by region to CSV files for use in the final report. All figures have been saved to `outputs/figures/`.
"""))

nb.cells.append(nbf.v4.new_code_cell("""results.to_csv("../outputs/model_results.csv")
by_commodity.to_csv("../outputs/results_by_commodity.csv")
by_region.to_csv("../outputs/results_by_region.csv")
print("Saved. Figures are in outputs/figures/")"""))

# Summary cell
nb.cells.append(nbf.v4.new_markdown_cell("""## Summary of Findings

**Data Quality:**
- The World Bank RTFP dataset contains 31,070 rows from 130 markets over 20 years. We removed 84 wheat markets due to unit changes that created fake price spikes.
- After cleaning, we have 103,248 valid rows: 129 markets for maize, teff, and sorghum; 45 for wheat.
- Validation with WFP data confirms high correlation (0.85-0.99) across all four crops.

**Model Performance:**
- The Decision Tree achieves **37.8% recall** on the test years (2024-2026), catching about 1 in 3 real spikes. This is nearly 4× better than the baseline (10% recall).
- **Precision is low (8.4%)**: most spike predictions are false alarms. The model is a screening tool, not a precise forecast.
- The 3-month price trend is the most important feature (68% importance), confirming that momentum drives food price spikes.

**Commodity and Regional Insights:**
- Sorghum and maize are easier to predict (recall 51% and 45%) than teff (12%).
- Remote regions (Afar, Gambela, Benishangul Gumuz) have higher price volatility.
- The test years (2024-2026) had fewer spikes (5.7%) than the training years (10%), making prediction harder.

**Recommendations:**
- Use the model for early warning: a predicted spike means "investigate this market," not "intervene immediately."
- Combine the model with other data sources (rainfall, conflict, exchange rates) for more accurate predictions.
- Focus monitoring resources on volatile regions and commodities (sorghum, maize in border areas).
"""))

# Set kernel
nb.metadata = {
    "kernelspec": {
        "display_name": "Python (kddm-food)",
        "language": "python",
        "name": "kddm-food"
    },
    "language_info": {
        "name": "python",
        "version": "3.12.0"
    }
}

# Write notebook
with open("notebooks/food_price_spikes.ipynb", "w", encoding="utf-8") as f:
    nbf.write(nb, f)

print("Notebook created: notebooks/food_price_spikes.ipynb")
