# Project Report Outline

**Course:** Knowledge Discovery and Data Mining (KDDM), BITS College  
**Team:** Abdulhakim Fedlu (Lead), Fitsum Birhanu, Fikir Samuel, Dagim Bireda, Jabez Shiferaw

---

## Abstract (150-200 words)

Briefly state:
- What we built: Decision Tree classifier to predict food price spikes in Ethiopian markets
- Key finding: Discovered data quality issue in 84 wheat markets (unit changes causing fake 1,000%+ spikes)
- Results: 37.8% recall (4× better than baseline), but low precision (8.4%)
- Conclusion: Model works as a screening tool, not for direct decisions

## 1. Introduction (300 words)

**Problem:** Food price spikes threaten food security in Ethiopia. Need early warning system.

**Our Approach:** Predict next month's price spikes using 20 years of World Bank data (2007-2026) for 4 crops across 130 markets.

**Key Questions:**
- Can we predict spikes using only price history?
- Which features matter most?
- How does the model perform across different crops and regions?

**What We Did:**
- Followed KDD process (selection, preprocessing, transformation, mining, evaluation)
- Found and fixed data quality issues
- Validated data with WFP dataset
- Trained Decision Tree with time-based split
- Compared against simple baseline

## 2. Data and Methodology (500 words)

### Data Sources
- **Primary:** World Bank RTFP (31,070 rows, 130 markets, 2007-2026)
- **Validation:** WFP food prices (97 markets)
- **Supporting:** WFP market metadata

### Data Quality Issues
Major discovery: 84 wheat markets had impossible price jumps (1,000%+) because World Bank changed units from "per kg" to "per 100 kg" around 2019. Had to remove these markets entirely.

After cleaning: 103,248 rows; 129 markets for maize/teff/sorghum, 45 for wheat.

### Validation
Compared RTFP vs WFP for 8,387 matching market-months. Correlations: maize (0.99), wheat (0.94), teff (0.90), sorghum (0.85). Data is reliable.

### Features
Created 3 features from price history:
1. This month's change (%)
2. 3-month average change (momentum)
3. Current price vs 12-month average

### Model
- Decision Tree (depth=4, balanced weights)
- Train: 2008-2023 (82,944 rows, 10% spikes)
- Test: 2024-2026 (15,120 rows, 5.7% spikes)
- Time-based split (no random shuffling)
- Baseline: "if spike now, spike next month"

## 3. Results (400 words)

### Overall Performance
- Decision Tree recall: **37.8%** (catches 1 in 3 spikes)
- Baseline recall: 10% 
- **4× improvement** over baseline
- But precision is low (8.4%) - many false alarms

### Feature Importance
3-month trend is dominant (68%). Confirms that spikes build gradually through momentum.

### By Commodity
- Sorghum: 51% recall (best)
- Maize: 45% recall
- Wheat: 34% recall
- Teff: 12% recall (low volatility, few spikes)

### By Region
Remote border regions (Afar, Gambela, Benishangul Gumuz) most volatile. Urban markets (Addis Ababa, Dire Dawa) most stable.

### Key Insight
The model is a **screening tool**: use it to flag markets for investigation, not to trigger automatic interventions.

## 4. Discussion and Limitations (300 words)

### What Works
- Momentum-based features capture spike patterns
- Simple, interpretable model
- Much better than naive baseline
- Useful for early warning systems

### Limitations
- Low precision (92% false alarms)
- Lost 65% of wheat markets to data quality issue
- Only uses price history (no weather, conflict, policy data)
- Short lead time (1 month)
- Test period had fewer spikes than training period

### Real-World Use
- Best suited for NGOs/governments doing market monitoring
- Should be combined with expert judgment
- Good for prioritizing which markets to investigate
- Not suitable for automated decision-making

## 5. Conclusion and Future Work (200 words)

### What We Learned
- Price momentum (3-month trend) is the strongest predictor of spikes
- Data quality matters - found major issue in wheat series
- Simple models can be effective for screening tasks
- Time-based splits essential for forecasting

### Next Steps
If we continued:
- Add rainfall, conflict, exchange rate data
- Try longer prediction windows (2-3 months)
- Build separate models per commodity or region
- Fix wheat unit issue with World Bank
- Test with real users (WFP, FEWS NET)

---

## Presentation Q&A Prep

### Expected Questions:

**1. Why Decision Tree and not Random Forest?**  
We chose a simple, interpretable model that domain experts can understand and trust. The course required one algorithm done thoroughly, not a comparison. Feature importance from a single tree directly shows what drives predictions.

**2. Why time-based split, not random?**  
This is forecasting - we train on past, predict future. Random splits would leak future information and give unrealistic performance. In real use, we'd never have access to future data.

**3. Why is accuracy misleading?**  
Only 5.7% of months are spikes. A model that always predicts "no spike" gets 94% accuracy but misses everything. For rare events, recall (catching spikes) matters more than accuracy.

**4. What's the baseline?**  
Simple rule: "if this month is a spike, next month will be too." Gets 10% recall. Our model's 37.8% recall proves we learned useful patterns.

**5. Why remove wheat markets instead of fixing them?**  
We don't know exactly when each market switched units. Guessing wrong (multiply instead of divide) would create new errors. Safer to remove and work with clean data.

**6. What would improve the model?**  
External data: rainfall (crop production), conflict events, exchange rates, international prices. Also longer lead times and commodity-specific models.
