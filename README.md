# Global Health Security Indicators Dashboard

## Project Overview

This project is a four-page Python Quarto Dashboard that compares selected global health security indicators at the country level. It focuses on tuberculosis burden, health-system financing capacity, the country-level relationship between the two indicators, and direct exploration of the analytical data.

## Dashboard Pages

- Tuberculosis Burden
- Health-System Capacity
- Relationship Between Indicators
- Data Explorer

## Indicators

- Tuberculosis incidence per 100,000 population
- Current health expenditure as a percentage of GDP

## Confirmed Data Sources

The dashboard uses the local CSV files included in this project:

- `data/tb_incidence.csv`
- `data/health_expenditure.csv`

The files contain country identifiers (`geo`), country names (`name`), and year columns from 2000 through 2024. No additional external data source is assumed in this README.

## Technologies Used

- Python
- pandas
- NumPy
- Plotly
- Quarto Dashboard
- IPython HTML display

## Project Structure

```text
dashboard.qmd
dashboard_data.py
dashboard_components.py
dashboard_explorer.py
styles.css
render_dashboard.ps1
README.md
requirements.txt
data/
  tb_incidence.csv
  health_expenditure.csv
```

## Local Installation

Install the Python dependencies:

```bash
pip install -r requirements.txt
```

Quarto must also be installed locally to preview or render the dashboard.

## Preview the Dashboard

```bash
quarto preview dashboard.qmd
```

## Jupyter HTML View

Open `Interactive-1.ipynb` and run its cells. The final cell can rebuild the
dashboard when requested, opens `dashboard.html` in the browser, and displays
an HTML link inside Jupyter.

## Render the Dashboard

```bash
quarto render dashboard.qmd
```

On Windows, the project render script also configures the bundled Python environment and validates the generated dashboard:

```powershell
powershell -ExecutionPolicy Bypass -File .\render_dashboard.ps1
```

The render command creates `dashboard.html`, which can be opened in a browser.

## GitHub Pages Deployment

This project is suitable for GitHub Pages as a static HTML dashboard after rendering. A typical workflow is:

1. Render the dashboard with `quarto render dashboard.qmd`.
2. Commit `dashboard.qmd`, `styles.css`, `requirements.txt`, `README.md`, the `data/` files, and the rendered HTML output required by your deployment setup.
3. Configure GitHub Pages to serve the branch or folder that contains the rendered dashboard HTML.

If GitHub Pages is configured to serve the repository root, the rendered `dashboard.html` can be linked directly from the site.
