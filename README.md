# Discover Maharashtra | Tourism Destination Explorer

Find places in Maharashtra that fit your interests, available time and entry-fee budget. Explore **547 destination records** across **6 regions** and **12 categories**, then export a shortlist as a CSV.

**Python · Streamlit · pandas · Precomputed tourism clusters**

## Try a two-hour heritage visit in Pune

1. Choose **Pune City**, **Heritage / Historical** and **Winter / Pleasant Season**.
2. Set the entry-fee limit to **₹50** and visit duration to **2 hours**.
3. Select **Suggest Destinations** and look for **Shaniwar Wada**. Open **More details** to check the full fee description, opening times, transport and cluster.
4. Select **Download matching destinations** to save all matches as `destinations.csv`.

This example shows why the full fee description matters. The dataset lists ₹25 for Indian visitors and ₹300 for foreign visitors at Shaniwar Wada. The filter uses the lower amount.

## Run locally

Use Python 3.12. Open PowerShell in the folder containing `app.py` and run these commands.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local URL printed by Streamlit. The dataset is included and no API key is required.

## How the search works

| Filter | Matching rule |
| --- | --- |
| Region, category and season | Each selection must match its dataset field. **Any** skips that filter. |
| Entry fee | Minimum listed fee per person is within budget. |
| Visit duration | Average visit duration is within the selected hours. |

The app sorts results alphabetically and shows up to ten places per page. If the list is empty, try **Any** for season or increase the time available.

## Destination clusters

The supplied CSV contains three precomputed groups. Expand a destination to see its group alongside practical travel details.

| Cluster name | Records |
| --- | ---: |
| Low-Fee & Short-Visit Destinations | 410 |
| Higher-Fee Destinations | 108 |
| Extended-Visit Destinations | 29 |
| **Total** | **547** |

The app uses the five filters to select places. Cluster labels provide extra context and do not affect ranking. The original clustering notebook and training pipeline are outside this repository.

## Repository contents

| File | Purpose |
| --- | --- |
| `app.py` | Search form, filtering, result cards, pagination and CSV export |
| `clustered_destinations.csv` | Travel details, numeric fee and duration fields, and cluster labels |
| `requirements.txt` | Python dependencies |
| `.streamlit/config.toml` | Dashboard theme |

## Travel data limitations

Fees, timings and travel details are dataset estimates. The budget covers admission only. Check current prices and opening hours before travelling, and allow extra time for transport.
