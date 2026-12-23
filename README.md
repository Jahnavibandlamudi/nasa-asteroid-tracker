# 🪐 Orbit Atlas — Near-Earth Asteroid Observatory

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![NASA](https://img.shields.io/badge/NASA-NeoWs%20API-0B3D91?style=for-the-badge&logo=nasa&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-Interactive%20Charts-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)
![License](https://img.shields.io/badge/Portfolio-Project-7C3AED?style=for-the-badge)

> An interactive space-themed dashboard for exploring near-Earth objects using NASA's NeoWs API, featuring 3D asteroid illustrations, real astronomical data, and interactive visual analytics.

---

## 🌌 Project Overview

**Orbit Atlas** is a Python-powered Near-Earth Asteroid Observatory that turns NASA's near-Earth object data into an interactive dashboard.

The project allows users to explore asteroid close approaches, inspect estimated dimensions, compare distances with the Moon, and filter objects by their potentially hazardous classification.

The dashboard combines astronomical data processing, API integration, interactive visualization, local caching, and automated testing in a single portfolio project.

---

## 📸 Dashboard Preview

<img width="941" height="488" alt="image" src="https://github.com/user-attachments/assets/51df0f6d-6df7-4b49-b777-4899101bfb56" />

<img width="1844" height="974" alt="Recording 2026-12-23 112442" src="https://github.com/user-attachments/assets/987af116-2263-4788-9efb-37aa10540d74" />




---

## ✨ Key Features

### 🪨 Interactive 3D Asteroid Explorer

- Select individual asteroids from the NASA data catalog.
- Rotate the 3D surface using your mouse.
- Zoom in and out to explore surface details.
- View estimated diameter ranges, approach dates, speeds, and miss distances.
- Explore procedurally generated rocky surfaces unique to each object ID.

**Important:** The 3D asteroid surfaces are artistic illustrations generated from object IDs. NASA's NeoWs feed does not provide measured 3D shapes or actual surface images.

### 🌍 Earth–Moon Distance Comparison

- Visualize an asteroid's miss distance relative to Earth and the Moon.
- Convert kilometers into lunar distances.
- Compare approaches using a clear interactive distance diagram.

One lunar distance (LD) is defined in this project as **384,400 km**.

### 📊 Interactive Data Visualization

- **Distance vs. Diameter:** Scatter plot with diameter uncertainty error bars.
- **Lunar Distance Distribution:** Histogram showing the distribution of close approaches.
- **Interactive Catalog:** Browse and sort asteroid records.
- **Hover Details:** Inspect measurements directly on Plotly charts.

### 🔍 Search and Filtering

- Search by asteroid name or NASA object ID.
- Filter potentially hazardous objects.
- Sort by diameter, miss distance, speed, date, or name.
- Select custom observation date ranges.
- Download filtered data as a CSV file.

### 🚀 Space-Themed Interface

- Custom observatory-inspired dashboard design.
- Dark space background with a starfield effect.
- Interactive 3D visualization.
- Responsive dashboard layout.
- Organized object inspector, analytics, and approach catalog.

### ⚡ Efficient NASA API Integration

- Connects to the NASA NeoWs feed.
- Automatically splits longer date ranges into windows of up to seven days.
- Caches downloaded windows as local CSV files.
- Supports manual data refresh.
- Handles API failures, invalid keys, and rate limits.
- Converts NASA's numeric strings into usable floating-point values.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| **Python** | Core application logic |
| **Streamlit** | Interactive web dashboard |
| **NASA NeoWs API** | Near-Earth object data source |
| **Pandas** | Data processing and CSV management |
| **NumPy** | Numerical calculations and 3D surface generation |
| **Plotly** | Interactive charts and 3D visualization |
| **Requests** | HTTP requests to NASA |
| **python-dotenv** | Local environment variable loading |
| **Pytest** | Automated unit testing |
| **Git & GitHub** | Version control and portfolio hosting |

---

## 🛰️ NASA Data Source

The application uses NASA's **Near Earth Object Web Service (NeoWs)**.

**API endpoint**

```text
https://api.nasa.gov/neo/rest/v1/feed
```

**Example request**

```text
https://api.nasa.gov/neo/rest/v1/feed?start_date=2025-01-01&end_date=2025-01-07&api_key=YOUR_API_KEY
```

### Useful Links

- [NASA Open APIs](https://api.nasa.gov/)
- [NASA NeoWs Documentation](https://api.nasa.gov/#browseAPI)
- [NASA Center for Near Earth Object Studies](https://cneos.jpl.nasa.gov/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [Plotly Python Documentation](https://plotly.com/python/)

A free NASA API key is required to fetch new data.

---

## 📐 Understanding the Data

The application extracts and processes the following fields.

| Field | Description | Unit |
|---|---|---|
| `name` | NASA asteroid name | Text |
| `neo_id` | NASA object identifier | ID |
| `date` | Close approach date | YYYY-MM-DD |
| `diameter_min_m` | Minimum estimated diameter | m |
| `diameter_max_m` | Maximum estimated diameter | m |
| `diameter_mid_m` | Midpoint of estimated diameter range | m |
| `miss_km` | Miss distance from Earth | km |
| `lunar_distances` | Miss distance in lunar distances | LD |
| `speed_kmh` | Relative speed | km/h |
| `hazardous` | Potentially hazardous classification | Boolean |

### Calculation Examples

**Estimated diameter midpoint**

```python
diameter_mid_m = (diameter_min_m + diameter_max_m) / 2
```

**Lunar distance**

```python
lunar_distances = miss_km / 384400
```

For example, an asteroid passing at 768,800 km from Earth has a miss distance of approximately **2.00 LD**.

### Scientific Interpretation

- **Diameter estimates:** NASA's minimum and maximum diameters are uncertainty estimates derived from brightness. They do not represent exact measurements.
- **Potentially hazardous classification:** The `is_potentially_hazardous_asteroid` field reflects an orbit and size classification. It does not predict an impact.
- **3D illustrations:** The generated asteroid surfaces are visual representations. They do not show measured shapes, actual surface features, or observed rotation.
- **Distance diagrams:** The Earth–Moon comparison shows radial distances. It does not represent an asteroid's actual orbital direction.

---

## 🗂️ Project Structure

```text
nasa-asteroid-tracker/
│
├── app.py                     # Streamlit dashboard
├── main.py                    # Command-line interface
├── requirements.txt           # Python dependencies
├── README.md                  # Project documentation
├── .env.example               # API key template
├── .env                       # Local API key, excluded from Git
├── .gitignore                 # Files excluded from Git
│
├── .streamlit/
│   └── config.toml            # Dashboard theme configuration
│
├── src/
│   ├── __init__.py            # Python package initialization
│   ├── neows.py               # NASA API client and data processing
│   ├── charts.py              # Plotly chart builders
│   └── asteroid_view.py       # 3D asteroid and distance visualizations
│
├── tests/
│   ├── test_neows.py          # API processing and cache tests
│   └── test_asteroid_view.py  # Visualization tests
│
└── data/
    └── cache/                 # Generated NASA CSV cache
```

The application creates the cache directory automatically when needed.

---

## 💻 Run Locally in VS Code

### Prerequisites

Install the following before starting.

- [Python 3.10 or newer](https://www.python.org/downloads/)
- [Visual Studio Code](https://code.visualstudio.com/)
- [Git](https://git-scm.com/downloads)
- A free [NASA API key](https://api.nasa.gov/)

Python 3.11 or 3.12 is recommended for a straightforward dependency installation.

### 1. Clone the Repository

Replace `YOUR_USERNAME` with your GitHub username.

```powershell
git clone https://github.com/YOUR_USERNAME/nasa-asteroid-tracker.git
cd nasa-asteroid-tracker
```

If the project is already on your computer, open its folder directly in VS Code.

### 2. Create a Virtual Environment

Open the VS Code terminal using **Ctrl + `**.

```powershell
python -m venv .venv
```

Activate it in PowerShell.

```powershell
.\.venv\Scripts\Activate.ps1
```

You should see `(.venv)` at the beginning of your terminal prompt.

### 3. Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Configure Your NASA API Key

Visit [NASA Open APIs](https://api.nasa.gov/) and register for an API key.

Copy the example environment file.

```powershell
Copy-Item .env.example .env
```

Open it in VS Code.

```powershell
code .env
```

Add your actual key.

```env
NASA_API_KEY=your_actual_nasa_api_key
```

Save the file with **Ctrl + S**.

The `.env` file should be in the same folder as `app.py`.

**Never upload your real `.env` file to GitHub.** The repository's `.gitignore` excludes it from normal Git staging.

### 5. Launch the Dashboard

```powershell
python -m streamlit run app.py
```

Open the address shown in the terminal, usually

**[http://localhost:8501](http://localhost:8501)**

To stop the dashboard, press **Ctrl + C** in the terminal.

---

## 🚀 Quick Start

Once dependencies and your API key are configured, launch the application with

```powershell
python -m streamlit run app.py
```

---

## 🧭 How to Use the Dashboard

1. Open the dashboard in your browser.
2. Use **Observation controls** to select an approach date range.
3. Click **Load approaches**.
4. Choose an asteroid from the object inspector.
5. Drag the 3D surface to rotate it.
6. Scroll or pinch to zoom.
7. Inspect the asteroid's estimated diameter, miss distance, speed, and classification.
8. Explore the analytics tabs.
9. Search or filter the catalog.
10. Download the filtered results as a CSV file.

### Refresh NASA Data

Enable **Refresh cached NASA data** and click **Load approaches**.

The application will fetch fresh data for the selected windows and replace the corresponding cached CSV files.

---

## ⌨️ Command-Line Interface

The project also supports terminal-based data exploration.

### Fetch a Date Range

```powershell
python main.py --start 2025-01-01 --end 2025-01-15
```

### Show the 15 Closest Approaches

```powershell
python main.py --start 2025-01-01 --end 2025-01-15 --top 15
```

### Force a Fresh Download

```powershell
python main.py --start 2025-01-01 --end 2025-01-15 --refresh
```

### Available Arguments

| Argument | Description | Required |
|---|---|---|
| `--start` | Start date in YYYY-MM-DD format | Yes |
| `--end` | End date in YYYY-MM-DD format | Yes |
| `--top` | Number of closest approaches to display | No |
| `--refresh` | Replace cached windows with fresh NASA data | No |

Display CLI help using

```powershell
python main.py --help
```

---

## 🔄 Data Processing Pipeline

```text
NASA NeoWs API
      │
      ▼
Date Range Chunking
      │
      ▼
HTTP Requests + Retries
      │
      ▼
JSON Response
      │
      ▼
Flatten and Validate
      │
      ▼
Numeric Conversion
      │
      ▼
Calculate Lunar Distances
      │
      ▼
Local CSV Cache
      │
      ├───────────────┐
      ▼               ▼
Streamlit UI      CLI Summary
      │
      ▼
3D Explorer + Plotly Charts
```

### Seven-Day Window Handling

NASA's feed limits the allowed date range per request.

The application divides longer ranges into nonoverlapping windows containing at most seven calendar days.

For example, a request from January 1 through January 16 becomes

```text
January 01 – January 07
January 08 – January 14
January 15 – January 16
```

The results are combined into a single Pandas DataFrame.

### CSV Caching

Each requested window is stored under

```text
data/cache/
```

Example files

```text
neows_2025-01-01_2025-01-07.csv
neows_2025-01-08_2025-01-14.csv
neows_2025-01-15_2025-01-16.csv
```

Cached windows reduce repeated API requests.

Changing the date boundaries can create different cache files.

The dashboard and CLI display the UTC dates associated with the cached files so users can understand when the data was fetched.

---

## 🧪 Testing

The project includes automated tests using Pytest.

Run all tests with

```powershell
python -m pytest
```

For detailed output

```powershell
python -m pytest -v
```

### Test Coverage

The tests verify

- Seven-day date chunking.
- Inclusive and nonoverlapping date ranges.
- NASA response flattening.
- Numeric conversion of miss distance and speed.
- Lunar distance calculations.
- Invalid and empty responses.
- CSV cache read/write operations.
- Cache reuse and refresh behavior.
- API error handling.
- Missing API key handling.
- Repeatable illustrative 3D asteroid models.
- Lunar distance diagram values.

Most tests use mocked data and do not require a NASA API key or internet connection.

---

## ☁️ Deploy on Streamlit Community Cloud

### 1. Upload the Project to GitHub

Make sure your repository contains the application files and `requirements.txt`.

Exclude your `.env` file and virtual environment.

```powershell
git add README.md .env.example .gitignore requirements.txt app.py main.py src tests .streamlit
git commit -m "Publish Orbit Atlas dashboard"
git push
```

These commands assume the GitHub remote has already been configured.

### 2. Open Streamlit Community Cloud

Visit

**[https://share.streamlit.io/](https://share.streamlit.io/)**

Sign in with GitHub.

### 3. Create the App

Choose your repository and configure

| Setting | Value |
|---|---|
| Repository | `nasa-asteroid-tracker` |
| Branch | `main` |
| Main file path | `app.py` |
| Python version | 3.11 or 3.12 |

### 4. Add Your NASA API Key

Open the app's **Secrets** settings and enter

```toml
NASA_API_KEY = "your_actual_nasa_api_key"
```

### 5. Deploy

Click **Deploy**.

Streamlit will install the dependencies and start the application.

Hosted cache files may be lost when the app restarts. NASA data can be fetched again when needed.

---

## 🛡️ API Key Configuration

Your NASA API key belongs in your local `.env` file or Streamlit Cloud Secrets.

The repository includes a template

```env
NASA_API_KEY=your-key-here
```

The real `.env` file is excluded through `.gitignore`.

Do not paste your real key into source code, screenshots, public issues, or GitHub commits.

---

## 🔧 Troubleshooting

### Streamlit Is Missing

If you see

```text
No module named streamlit
```

Activate your virtual environment and install the dependencies.

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### NASA API Key Is Missing

If the dashboard asks for `NASA_API_KEY`, check that your `.env` file exists beside `app.py`.

```env
NASA_API_KEY=your_actual_nasa_api_key
```

Save the file and restart the dashboard.

### NASA Returns HTTP 403

Check that your NASA API key is correct and active.

### NASA Returns HTTP 429

The API has reached its rate limit.

Wait before trying again or use previously cached date ranges.

### Package Installation Fails

Check your internet connection and confirm that your virtual environment is active.

```powershell
python --version
python -m pip --version
```

Then retry

```powershell
python -m pip install -r requirements.txt
```

### Dashboard Does Not Open Automatically

Copy the local URL displayed in the terminal into your browser.

Usually

```text
http://localhost:8501
```

---

## 🎯 Skills Demonstrated

This project demonstrates practical experience with

- Python application development
- REST API integration
- JSON data processing
- Data cleaning and validation
- Pandas and NumPy
- Interactive data visualization
- Procedural 3D geometry
- Plotly and Streamlit
- CSV caching
- Date-range processing
- Automated testing
- Git and GitHub
- Cloud deployment
- Technical documentation

---

## 🔮 Future Improvements

Potential extensions include

- Integrating measured asteroid shape models where suitable public data exists.
- Adding actual orbital visualizations using appropriate orbital elements.
- Comparing multiple selected asteroids side by side.
- Adding a persistent shared database for hosted caching.
- Expanding automated browser-level testing.
- Adding historical trend analysis across longer observation periods.

---

## 💡 What I Would Do Differently

I would add a persistent shared cache to improve performance across hosted sessions. I would integrate independently measured asteroid shapes where available to complement the illustrative 3D explorer. I would also expand automated interface tests to cover date selection, filtering, and dashboard interactions.

---

## 📄 Resume Highlights

**Near-Earth Asteroid Tracker — Python, Streamlit, NASA API, Plotly**

- Developed an interactive asteroid observatory using NASA's NeoWs API, Python, Streamlit, and Plotly.
- Implemented multiweek API pagination, CSV caching, error handling, and numerical data validation.
- Built a selectable 3D asteroid illustration viewer with interactive distance comparisons and filtering.
- Created automated tests for data normalization, caching, date processing, and visualization functions.

---

## 🙏 Acknowledgments

- NASA for providing public Near-Earth Object data through NeoWs.
- NASA JPL for its near-Earth object research and resources.
- Streamlit for the interactive dashboard framework.
- Plotly for interactive visualizations.
- The Python open-source community for the libraries that power this project.

---

## ⭐ Support the Project

If you found this project interesting, consider giving the repository a star.

Feedback, suggestions, and contributions are welcome.

---

<p align="center">
  <b>🪐 Orbit Atlas</b><br>
  <i>Explore near-Earth objects through data, visualization, and code.</i>
</p>
