# Web Page Metadata Extractor
Python 3.10+. Install: `python -m pip install -r requirements.txt`. Run: `python -m streamlit run app.py`.
Open http://localhost:8501. Use Demo for offline sample HTML. Batch mode accepts up to 10 URLs; history is session-only. JSON exports full results; CSV and Excel export page summaries.
This local-only tool extracts server-rendered HTML, not JavaScript-rendered content. SEO checks are presence checks, not ranking predictions. Respect site terms and access restrictions. Do not expose this application as a public service: URL fetching is not hardened against SSRF, including redirects and DNS rebinding. No login, persistent history or screenshot rendering is included.
