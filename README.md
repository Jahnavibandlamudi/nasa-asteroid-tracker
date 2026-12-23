# Project 1 · Near-Earth Asteroid Tracker

Explore NASA NeoWs Earth close approaches with a Streamlit dashboard and a command-line tool.
The Observatory dashboard includes a selectable asteroid inspector, a rotatable and
zoomable 3D surface illustration, a radial Earth–Moon distance comparison, and
interactive analytics. The surface is generated from the object ID for visual
exploration. NeoWs does not supply measured shapes or images, and the model
does not represent the object's actual shape, surface, or rotation.

<!-- Add a dashboard GIF or screenshot here. -->
**Dashboard preview:** _Add GIF or screenshot._

## Run in VS Code

Install Python 3.10 or newer, open this folder in VS Code, and use the integrated PowerShell terminal. Create a NASA API key at [NASA Open APIs](https://api.nasa.gov/).

~~~powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
code .env
~~~

Replace `your-key-here` in `.env` with your key. Keep the file local. If activation is restricted, use ` .\.venv\Scripts\python.exe ` in place of `python` in the commands below.

One-command dashboard launch after setup

~~~powershell
python -m streamlit run app.py
~~~

Run the CLI and tests

~~~powershell
python main.py --start 2025-01-01 --end 2025-01-15 --top 15
python main.py --start 2025-01-01 --end 2025-01-15 --refresh
python -m pytest
~~~

The CLI lists the closest approaches first. Dates are inclusive. Windows contain at most seven days and are cached in `data/cache/`. Use the dashboard refresh checkbox and Load approaches to replace cached windows. Different date boundaries can produce different cache files.

## Streamlit Community Cloud

Push this repository to GitHub without `.env` or cached CSV files. In Streamlit Community Cloud, create an app pointing to the repository and `app.py`, and select a compatible Python version such as 3.11 or 3.12. In the app's Secrets settings, add the following and deploy.

~~~toml
NASA_API_KEY = "your-real-key"
~~~

The app reads environment variables on Cloud. Local cache files may disappear when the hosted environment restarts. Refresh fetches fresh data from NASA.

## Data source and pull date

Source: [NASA NeoWs feed](https://api.nasa.gov/neo/rest/v1/feed), documented at [NASA Open APIs](https://api.nasa.gov/). The dashboard and CLI display the UTC dates of the cached window files. Dates describe when each window was fetched, and may differ across windows. No live dataset is bundled.

## Interpretation and units

- **Diameter is an uncertainty range derived from brightness.** The minimum and maximum are estimates, and their midpoint is not an exact measurement.
- **Potentially hazardous is an orbit/size classification, not an impact prediction.** The NASA field is `is_potentially_hazardous_asteroid`.
- **Units matter.** Diameter is in m, miss distance in km or LD, and relative speed in km/h. One LD is defined here as 384,400 km.
- Each row represents an object on an approach date. An object may appear on multiple dates.

## Repository map

~~~text
app.py                 Streamlit dashboard
main.py                Command-line entrypoint
src/neows.py           Feed client, normalization and CSV cache
src/charts.py          Plotly chart builders
src/asteroid_view.py   Illustrative 3D surface and radial distance diagram
tests/test_neows.py    Offline unit tests
~~~

## What I would do differently

I would add a persistent shared cache for hosted deployments. I would compare diameter estimates with independently measured objects where available. I would add browser-level tests for date selection and filtering.

## Resume bullet template

Built a Python and Streamlit dashboard that processes NASA NeoWs data across multiweek date ranges, with cached API requests, interactive Plotly visualizations, and automated tests.
