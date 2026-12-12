# Ethiopian Food Price Spike Prediction: Project Report Outline

**Course:** Knowledge Discovery and Data Mining (KDDM)  
**Institution:** BITS College  
**Team:** Abdulhakim Fedlu (Lead), Fitsum Birhanu, Fikir Samuel, Dagim Bireda, Jabez Shiferaw

---

## Abstract

This project applies data mining techniques to predict food price spikes in Ethiopian markets. Using the World Bank Real-Time Food Prices dataset (2007-2026) covering 130 markets and four staple crops (maize, teff, wheat, sorghum), we developed a Decision Tree classifier to predict whether prices will spike in the following month. A key data quality finding was the identification and removal of 84 wheat market series affected by unit-of-measurement changes that created false 1,000%+ price jumps. We validated our primary dataset against World Food Programme data, finding strong correlations (0.85-0.99). The final model achieves 37.8% recall on the test period (2024-2026), nearly four times better than a simple baseline, though precision remains low (8.4%). Feature importance analysis reveals that the 3-month average price change is the strongest predictor, accounting for 68% of the model's decision-making. While the model is not suitable for direct intervention decisions due to high false-alarm rates, it serves effectively as a screening tool to flag markets requiring closer food security monitoring.

---

## 1. Introduction and Literature Review

### Introduction

Food price volatility threatens food security for millions of households in Ethiopia, where agriculture employs over 70% of the population and staple grains constitute the majority of caloric intake. Sudden price spikes can push vulnerable families into poverty and malnutrition within weeks. Early warning systems that predict price spikes enable humanitarian organizations, governments, and traders to take preventive action: pre-positioning food stocks, activating safety nets, or adjusting import policies.

This project addresses the question: **can we predict next month's food price spikes using only recent price history?** We focus on four staple crops (maize, teff, wheat, and sorghum) across Ethiopian markets from 2007 to 2026. Our approach follows the KDD (Knowledge Discovery in Databases) process: data selection, preprocessing (including removal of systematically broken price series), transformation, modeling with a Decision Tree classifier, and evaluation. We prioritize simplicity and interpretability over complexity, aiming for a model that domain experts can understand and trust.

The specific contributions of this work are: (1) identification and documentation of a systematic data quality issue in the World Bank RTFP wheat price series, (2) cross-validation of RTFP data with WFP market data, (3) a time-based train-test methodology appropriate for forecasting, and (4) transparent reporting of a model with modest recall and low precision, positioned as a screening tool rather than a decision-making oracle.

### Literature Review

**Search Keywords:** food price early warning systems; famine early warning system FEWS NET; World Food Programme market monitoring; decision tree classification; imbalanced classification methods; food price volatility Ethiopia

**Types of Sources to Cite:**
- FAO and WFP reports on food price monitoring and early warning systems (e.g., FEWS NET methodology, WFP's Price Monitoring and Analysis)
- Academic papers on price volatility in African markets and time-series forecasting for commodities
- Research on decision trees and interpretable machine learning models for time-series classification
- Literature on imbalanced classification: techniques for handling rare events, evaluation metrics beyond accuracy
- Country-specific studies: food security in Ethiopia, the role of cereal prices in household welfare

[ADD SOURCE: FEWS NET methodology papers on price spike definitions and monitoring]  
[ADD SOURCE: WFP market monitoring guidelines and price analysis tools]  
[ADD SOURCE: Academic papers on decision tree applications in economic forecasting]  
[ADD SOURCE: Studies on imbalanced classification and appropriate evaluation metrics (precision, recall, F1)]  
[ADD SOURCE: Ethiopia-specific food security research, price transmission studies]  
[ADD SOURCE: World Bank or FAO reports on cereal price volatility in East Africa]

**Note:** Do not invent citations. The final report should include real sources identified through library databases, Google Scholar, or institutional repositories.

---

## 2. EDA and Data Preparation

### Data Sources

We used three datasets:

1. **World Bank Real-Time Food Prices (RTFP) - Ethiopia (2007-2026):** Our primary dataset. Contains 31,070 monthly price observations from 130 markets for maize, teff, wheat, and sorghum. Prices are in Ethiopian Birr (ETB) per kilogram (or per 100 kg for some crops). The World Bank fills missing months with interpolated estimates, so there are no gaps in the time series.

2. **WFP Food Prices for Ethiopia:** A secondary dataset used for validation. Contains retail and wholesale prices from 97 Ethiopian markets. We filtered for retail prices of white varieties of our four crops and standardized units to ETB per 100 kg.

3. **WFP Markets Metadata:** Provides administrative region (admin1) for each WFP market, used to enrich the WFP price data.

### Data Quality Issues

A critical finding during exploration: **84 wheat markets in the RTFP dataset have impossible price jumps**—prices doubling or halving in a single month. Investigation revealed that the World Bank changed the unit of measurement for wheat from "per kilogram" to "per 100 kilograms" around 2019 in many markets, creating fake spikes of over 1,000%. These series had to be removed entirely because we cannot reliably determine where the unit change occurred. No other commodity showed this problem. After cleaning, we retained 103,248 observations: 129 markets for maize, teff, and sorghum; 45 markets for wheat.

We also removed 239 rows labelled "Market Average" (national aggregates, not real market observations) and corrected the region name for Bichena market (typed as "Bichena" instead of "Amhara").

### Data Validation

We matched 8,387 market-month observations between RTFP and WFP for the same market, commodity, and month. Correlations were high: maize (0.99), wheat (0.94), teff (0.90), and sorghum (0.85). Typical price gaps ranged from 8% to 15%. This confirms that the RTFP dataset, despite being partially estimated, is reliable.

### Exploratory Analysis

**Price Volatility:** Monthly price changes average less than 1% but have standard deviations around 10%, indicating frequent large swings. The national price index shows major spikes during the 2008 global food crisis, the 2011 Horn of Africa drought, and the 2020-2022 period (COVID-19 and internal conflict).

**Regional Volatility:** Afar, Gambela, and Benishangul Gumuz are the most volatile regions (standard deviation > 11%), while Addis Ababa and Dire Dawa (urban markets) are the most stable. Remote regions likely face higher volatility due to poor infrastructure, conflict exposure, and weaker market integration.

**Commodity Volatility:** Wheat and maize are more volatile than teff and sorghum. Teff, Ethiopia's staple grain, is primarily produced and consumed domestically, which may dampen international price shocks.

---

## 3. Implementation and Results

### Problem Formulation

We define a **price spike** as a monthly price increase in the top 10% for that commodity. The threshold is computed separately for each crop using only the training data (2008-2023), ensuring no data leakage into the test period (2024-2026).

**Target:** Binary classification—will next month be a spike (1) or not (0)?

**Features:** Three features based on recent price history:
1. **pct_change:** This month's price change (%)
2. **avg_change_3m:** Average price change over the last 3 months (short-term trend)
3. **price_vs_12m_avg:** Current price relative to its 12-month rolling average (whether the market is currently "expensive")

**Train-Test Split:** Time-based. Train on 2008-2023 (82,944 rows, 10.0% spikes). Test on 2024-2026 (15,120 rows, 5.7% spikes). No random shuffling—this is a forecasting problem.

### Model Choice: Decision Tree Classifier

We chose a Decision Tree for transparency and interpretability. Parameters:
- **max_depth=4:** A shallow tree, easy to visualize and explain.
- **min_samples_leaf=100:** Prevents overfitting to individual months.
- **class_weight="balanced":** Compensates for class imbalance (1 spike in 10 months).
- **random_state=42:** Reproducible results.

### Baseline

A simple rule: "if this month is a spike, predict a spike next month." This baseline achieves 10% recall (it catches 10% of real spikes) and 10% precision. It serves as the minimum bar: any model must beat this to be useful.

### Results

**Decision Tree Performance (Test Years 2024-2026):**
- **Accuracy:** 72.8% (misleading due to class imbalance)
- **Precision:** 8.4% (most spike predictions are false alarms)
- **Recall:** 37.8% (catches about 1 in 3 real spikes)
- **F1 Score:** 0.137

**Baseline Performance:**
- **Accuracy:** 89.7%
- **Precision:** 10.0%
- **Recall:** 10.0%
- **F1 Score:** 0.100

The Decision Tree achieves nearly 4× higher recall than the baseline, at the cost of lower precision. This trade-off is acceptable for an early warning system: missing a spike is more costly than a false alarm.

**Confusion Matrix:**
- True Negatives: 10,685
- False Positives: 3,569
- False Negatives: 539
- True Positives: 327

**Feature Importance:**
- avg_change_3m: 68% (the dominant signal)
- pct_change: 22%
- price_vs_12m_avg: 10%

The 3-month trend is the best predictor. Food price spikes are driven by momentum: when prices are rising, they tend to keep rising.

**Results by Commodity:**
- Sorghum: 51% recall, 0.088 F1 (best performance)
- Maize: 45% recall, 0.172 F1
- Wheat: 34% recall, 0.133 F1
- Teff: 12% recall, 0.030 F1 (worst performance, very few spikes in test period)

**Results by Region:**
Somali and Oromia had the most spikes in the test years. Recall varies widely across regions; some regions had no spikes in 2024-2026, making model evaluation impossible for those areas.

---

## 4. Insights and Recommendations

### Industry Context: Food Security Early Warning

This model is designed for use by food security practitioners (WFP, FEWS NET, government early warning units). Key insights:

1. **Use as a Screening Tool:** With 8.4% precision, most spike predictions are false alarms. The model should trigger further investigation (check local reports, weather data, conflict indicators), not automatic intervention. Think of it as a "yellow flag" system.

2. **Momentum is the Strongest Signal:** The 3-month average price change accounts for 68% of the model's decisions. This confirms that food price spikes build gradually. Practitioners should monitor markets with sustained upward trends over several months.

3. **Focus on Vulnerable Regions:** Remote regions (Afar, Gambela, Benishangul Gumuz) have higher volatility and are more prone to spikes. These areas should receive priority in monitoring and early response planning.

4. **Commodity-Specific Strategies:** Sorghum and maize are more predictable than teff. For teff, which has low volatility and few spikes, traditional monitoring (trader surveys, harvest forecasts) may be more effective than price-based prediction models.

5. **Combine with Other Data:** Price history alone is not enough. Future versions should integrate rainfall data (crop production proxy), conflict events, exchange rates, and international commodity prices. The model's modest performance reflects the limits of using only endogenous price signals.

6. **Timeliness Matters:** A one-month lead time allows for rapid response actions (emergency procurement, cash transfers, market monitoring intensification) but not long-term interventions (agricultural planning, infrastructure investment). This model fits a tactical, short-term warning role.

### Limitations

- **Low Precision:** 92% of spike predictions are false alarms. The model cannot replace expert judgment.
- **Test Period Bias:** The test years (2024-2026) had fewer spikes (5.7%) than the training years (10%), making the task harder. Model performance may improve in more volatile periods.
- **Wheat Data Loss:** We lost 84 of 129 wheat markets due to unit changes. This reduces the model's coverage for wheat.
- **No External Variables:** The model uses only price history. It cannot anticipate exogenous shocks (droughts, conflicts, policy changes).
- **Market Name Mismatches:** Only 97 of 130 RTFP markets could be matched with WFP data for validation. Some markets have different spellings or are missing from one dataset.

---

## 5. Limitations and Next Steps

### Limitations

1. **Model Performance:** Recall of 37.8% means the model misses 2 out of 3 spikes. Precision of 8.4% means most alerts are false. This limits operational usefulness without complementary data sources.

2. **Data Quality:** The World Bank RTFP dataset is partially estimated (gaps are filled with interpolations). The wheat unit-change issue cost us 65% of wheat markets. These issues constrain the model's accuracy.

3. **Temporal Generalization:** The model was trained on a period (2008-2023) with higher spike frequency than the test period (2024-2026). Performance may degrade further if future years are even more stable, or improve if volatility returns to historical norms.

4. **Geographic Coverage:** Only 45 of 129 markets retained for wheat. Some regions (e.g., small border markets) are underrepresented.

5. **Single Model, Single Algorithm:** We used only a Decision Tree. We did not compare with other algorithms (logistic regression, random forests, gradient boosting) or perform hyperparameter tuning. This was intentional (project scope), but it means we may not have found the best possible model.

6. **No Probabilistic Forecasts:** The model outputs binary predictions (spike / no spike), not probabilities or confidence intervals. Practitioners cannot assess prediction uncertainty.

### Next Steps

1. **Add Exogenous Features:** Integrate rainfall data (CHIRPS satellite data), conflict event counts (ACLED database), exchange rates, international commodity prices (FAO Food Price Index), and seasonal indicators. These should improve recall significantly.

2. **Longer Lead Times:** Extend the prediction horizon to 2 or 3 months. This would allow for more strategic planning but may reduce recall.

3. **Probabilistic Models:** Use logistic regression or gradient boosting to generate probability estimates, enabling risk-based decision-making.

4. **Regional Sub-Models:** Train separate models for high-volatility and low-volatility regions, or for each commodity individually, rather than one global model.

5. **Operational Deployment:** Partner with a food security organization (WFP, FEWS NET, Ethiopian government) to test the model in a real monitoring workflow and gather feedback from practitioners.

6. **Fix Wheat Data:** Contact the World Bank to clarify unit changes in the RTFP dataset and develop a correction algorithm to recover the 84 lost markets.

7. **Expand to Other Countries:** The methodology is generalizable. Apply it to Kenya, South Sudan, or other countries with WFP/World Bank price data.

---

## Presentation Tips: Likely Instructor Questions

### Question 1: Why did you choose a Decision Tree instead of a more complex model like Random Forest or XGBoost?

**Answer:** We chose a Decision Tree for three reasons: (1) **Transparency**—food security practitioners need to understand and trust the model's logic, and a shallow tree (depth=4) can be visualized and explained in plain language. (2) **Project Scope**—the course requires one algorithm, done thoroughly, not a comparison of many models. (3) **Interpretability**—feature importance from a single tree directly reveals which price signals drive spikes (the 3-month trend is the dominant factor). Random Forests and boosting would improve performance but sacrifice interpretability. For a beginner KDDM project demonstrating the KDD process, simplicity and transparency are more important than squeezing out extra percentage points of recall.

### Question 2: Why did you split the data by time instead of using random train-test split or cross-validation?

**Answer:** This is a **forecasting problem**, not a static classification problem. Random splits would leak future information into the training set, producing artificially high performance that doesn't reflect real-world deployment. In practice, we train on past data and predict future months. Time-based splitting respects the temporal order: the model never sees test-period data during training. Cross-validation is inappropriate here for the same reason—it would train on 2025 data and test on 2015 data, which is unrealistic. The correct methodology for time-series prediction is always a chronological split.

### Question 3: Your accuracy is 72.8%, but you say the model is not very good. Why is accuracy misleading here?

**Answer:** Accuracy is misleading because of **class imbalance**: only 5.7% of test months are spikes. A naive model that always predicts "no spike" would achieve 94.3% accuracy without learning anything useful. Our baseline (which simply copies this month's spike status to next month) gets 89.7% accuracy but only catches 10% of real spikes—it's nearly useless. What matters for early warning is **recall** (how many spikes do we catch?) and **precision** (how many alerts are real?). Our model achieves 37.8% recall (4× better than baseline), which is meaningful progress, even though precision remains low. For rare, costly events (like food crises), recall is more important than accuracy.

### Question 4: What is the baseline model, and why do you compare with it?

**Answer:** The baseline is a simple rule: "if this month is a spike, predict a spike next month." It represents the idea that price spikes have momentum—once prices jump, they might jump again. This baseline achieves 10% recall and 10% precision. We compare with it to prove that our Decision Tree is actually learning useful patterns from the data, not just memorizing noise. The fact that our model achieves 37.8% recall (nearly 4× better) shows that the three engineered features (especially the 3-month trend) contain real predictive signal. Without a baseline, we wouldn't know whether 37.8% recall is good or bad. The baseline anchors our evaluation.

### Question 5: Why did you remove the wheat price series with impossible jumps? Couldn't you correct them instead of deleting them?

**Answer:** We removed them because we **cannot reliably determine where the unit change occurred** in each series. Some markets switched from "per kilogram" to "per 100 kilograms" in 2019, others in 2020, some gradually, some abruptly. Without metadata from the World Bank specifying the exact switch date for each market, any correction would be guesswork. A wrong correction (e.g., dividing by 100 when we should multiply) would introduce errors worse than the original problem. The safe choice is to remove the broken series entirely, accept the loss of 84 wheat markets, and work with the clean data we can trust. Future work should contact the World Bank for clarification and develop a principled correction method.

---

**End of Report Outline**

This outline provides the structure and key content for each section of the final report. Expand each section to 300-500 words, add real citations from the literature, and include tables and figures from the notebook outputs.
