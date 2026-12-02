# Tourism Destination Explorer

A Streamlit frontend for the supplied Maharashtra tourism clustering project.

## Run locally (Python 3.10–3.12 recommended)
Extract the ZIP, open a terminal in the extracted tourism_destination_app folder and run:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
On macOS/Linux use `python3` if needed. Open http://localhost:8501 if the browser does not open automatically.

The model trains automatically on first load and is cached during the app session. No separate notebook execution or model download is needed. The original notebook is included for reference; it retains its original local path and interactive input loop and is not required to run the app.

Explore destinations by cluster, category, season or search. The Model analysis tab displays model comparison, cluster profiles, counts, PCA and feature distributions. Results describe existing dataset destinations, not predictions for new destinations or live travel information.
