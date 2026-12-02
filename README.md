# AeroMDG — Aviation Master Data Governance & Analytics

Independent portfolio project inspired by aviation aftermarket master data challenges. Not affiliated with Airbus or Satair. All records are synthetic; no operational or confidential data is used.

## Run locally (Windows PowerShell)
Open the extracted AeroMDG folder in VS Code or PowerShell (the folder containing requirements.txt).

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```
Open http://localhost:8501 if the browser does not open automatically.

## Features
- 2,980 deterministic synthetic records across materials, suppliers and customers, including injected defects.
- Completeness, uniqueness, validity and consistency validation with weighted record-rule pass rate.
- Domain KPIs, severity breakdown, master data browser, CSV exports and issue review.
- Simulated role-based permissions, session audit, data lineage and data dictionary.
- No real-world accuracy claim: accuracy requires independently verified source records.

## Architecture
Synthetic data → Pandas → validation engine → KPI aggregation → Streamlit/Plotly dashboard → issue review and exports.

## Tests
```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

## Docker (optional)
```sh
docker build -t aeromdg .
docker run --rm -p 8501:8501 aeromdg
```

## GitHub
Create an empty repository named AeroMDG, then run in this folder:
```sh
git init
git add .
git commit -m "Build aviation master data governance analytics platform"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/AeroMDG.git
git push -u origin main
```
Replace YOUR-USERNAME with your own GitHub username.

## Limitations and roadmap
This MVP uses in-memory Pandas and Streamlit session state, not a persistent PostgreSQL backend. Roles are simulated, not secure authentication. No real Palantir Skywise or Google Workspace integration is claimed. Future extensions: persistent issue workflow, authenticated RBAC, historical quality snapshots, PostgreSQL and verified reference datasets.
