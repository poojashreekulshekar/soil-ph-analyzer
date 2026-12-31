# 🌱 Soil pH Analyser

**MCA Mini Project** — A full-stack soil analysis web application built with Streamlit, providing soil classification, nutrient assessment, health scoring, fertilizer recommendations, and crop suggestions based on real agricultural datasets.

---

## 📋 Table of Contents

- [About the Project](#about-the-project)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Usage](#usage)
- [Workflow](#workflow)
- [Datasets](#datasets)
- [Backend Modules](#backend-modules)
- [Screenshots](#screenshots)
- [License](#license)

---

## About the Project

Soil pH Analyser is an MCA mini project designed to help farmers and agricultural professionals analyze soil health by inputting key soil parameters. The application uses real agricultural datasets to provide data-driven fertilizer recommendations (primary feature) and crop suggestions (secondary feature), along with soil classification, nutrient assessment, health scoring, and professional PDF report generation.

---

## Features

### 🔬 Soil Analysis Engine
- Accepts **Soil pH**, **Nitrogen (N)**, **Phosphorus (P)**, and **Potassium (K)** values
- Classifies soil as **Acidic**, **Neutral**, or **Alkaline** across 6 pH sub-ranges
- Provides pH-specific treatment recommendations

### 🧬 Nutrient Assessment Engine
- Analyzes NPK values against optimal agricultural ranges
- Detects **nutrient deficiencies** and **excesses**
- Generates per-nutrient recommendations and overall summary

### 💊 Soil Health Score Engine
- Calculates a weighted **0–100 health score**
  - pH: 30% | Nitrogen: 25% | Phosphorus: 25% | Potassium: 20%
- Categorizes soil health as **Poor**, **Moderate**, **Good**, or **Excellent**
- Provides component-level score breakdown

### 🌾 Fertilizer Recommendation Engine *(Primary Feature)*
- Uses **similarity-based matching** (Euclidean distance) against the Fertilizer dataset
- Recommends **Top 3** fertilizers ranked by match score
- Provides composition, use case, application rate, and explanation for each
- Bonus scoring for matching soil type and crop type

### 🌱 Crop Suggestion Engine *(Secondary Feature)*
- Uses **normalized Euclidean distance** against the Crop dataset
- Recommends **Top 3–5** crops ranked by suitability percentage
- Provides suitability score and explanation for each suggestion

### 📊 Dashboard Analytics
- Real-time statistics from the database
- Interactive **Plotly** charts: pH distribution, health category pie chart, health/pH trends
- Recent activity table with analysis records

### 📋 History Management
- Browse all past analysis records from **SQLite** database
- **Search** by location or classification
- **Filter** by status (Healthy / Attention / Critical), pH range, soil type, health score
- Detailed record view with delete option
- Export to CSV

### 📄 PDF Report Generation
- Professional PDF reports via **ReportLab**
- Includes: date/time, soil parameters, classification, nutrient assessment, health score, fertilizer recommendations, crop suggestions, and advisory summary
- Styled tables with green theme and alternating row colors
- Download generated reports

---

## Tech Stack

| Technology | Purpose |
|------------|---------|
| **Python 3** | Core programming language |
| **Streamlit** | Web application framework |
| **Pandas** | Dataset loading and preprocessing |
| **NumPy** | Numerical calculations and distance metrics |
| **SQLite3** | Persistent data storage (CRUD operations) |
| **Plotly** | Interactive data visualizations |
| **ReportLab** | PDF report generation |

---

## Project Structure

```
soil_ph_analyser/
├── app.py                          # Streamlit home page
├── nav.py                          # Shared top navigation bar
├── styles.css                      # Custom CSS styling (green theme)
├── requirements.txt                # Python dependencies
├── soil_ph_analyser.db             # SQLite database (auto-created)
│
├── dataset/                        # Agricultural datasets
│   ├── Fertilizer_Prediction.csv   # 99 rows, 9 columns (7 fertilizer types)
│   └── crop_data.csv               # 2200 rows, 8 columns (22 crop types)
│
├── backend/                        # Backend engine modules
│   ├── __init__.py
│   ├── dataset_loader.py           # CSV loading, validation, preprocessing
│   ├── soil_analysis.py            # pH classification engine
│   ├── nutrient_assessment.py      # NPK deficiency/excess detection
│   ├── health_score.py             # Weighted health score (0–100)
│   ├── fertilizer_engine.py        # Top 3 fertilizer recommendations
│   ├── crop_engine.py              # Top 3–5 crop suggestions
│   ├── database.py                 # SQLite CRUD + dashboard stats
│   ├── report_generator.py         # PDF report generation
│   └── orchestrator.py             # Full pipeline coordinator
│
├── pages/                          # Streamlit multi-page app
│   ├── 1_Dashboard.py              # Analytics dashboard
│   ├── 2_Soil_Analysis.py          # Input form for soil parameters
│   ├── 3_Results.py                # Analysis results display
│   ├── 4_History.py                # Past records search & filter
│   └── 5_Reports.py                # PDF report generation & download
│
└── reports/                        # Generated PDF reports (auto-created)
```

---

## Getting Started

### Prerequisites

- Python 3.10 or higher
- pip (Python package installer)

### Installation

1. **Clone or download** this project to your local machine

2. **Navigate** to the project directory:
   ```bash
   cd soil_ph_analyser
   ```

3. **Install** the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run** the Streamlit application:
   ```bash
   streamlit run app.py
   ```

5. Open your browser and go to **http://localhost:8501**

---

## Usage

1. **Dashboard** — View overall statistics and recent analysis activity
2. **Soil Analysis** — Enter soil pH, Nitrogen, Phosphorus, Potassium values (plus optional location, soil type, previous crop) and click **Analyze Soil Data**
3. **Results** — View the complete analysis: soil classification, nutrient assessment, health score, fertilizer recommendations (Top 3), and crop suggestions (Top 3–5)
4. **History** — Browse, search, and filter past analysis records stored in the database
5. **Reports** — Select any past analysis and generate a downloadable PDF report

---

## Workflow

```
User Enters: Soil pH, Nitrogen, Phosphorus, Potassium
        ↓
   Soil Analysis Engine → Soil Classification (Acidic / Neutral / Alkaline)
        ↓
   Nutrient Assessment Engine → NPK Deficiency/Excess Detection
        ↓
   Soil Health Score Engine → Score (0–100) & Category (Poor → Excellent)
        ↓
   Fertilizer Recommendation Engine → Top 3 Fertilizers (Primary Feature)
        ↓
   Crop Suggestion Engine → Top 3–5 Crops (Secondary Feature)
        ↓
   Store Results in SQLite Database
        ↓
   PDF Report Generation (Optional)
        ↓
   Display Results on Dashboard
```

---

## Datasets

The application uses **only real agricultural datasets** — no synthetic or dummy data is generated.

### Fertilizer_Prediction.csv
| Column | Description |
|--------|-------------|
| Temparature | Temperature (°C) |
| Humidity | Humidity (%) |
| Moisture | Soil moisture (%) |
| Soil Type | Soil texture (Sandy, Loamy, Black, Red, Clayey) |
| Crop Type | Crop category (Sugarcane, Cotton, etc.) |
| Nitrogen | Nitrogen level (kg/ha) |
| Potassium | Potassium level (kg/ha) |
| Phosphorous | Phosphorus level (kg/ha) |
| Fertilizer Name | Recommended fertilizer (7 types: Urea, DAP, 14-35-14, 28-28, 17-17-17, 20-20, 10-26-26) |

### crop_data.csv
| Column | Description |
|--------|-------------|
| N | Nitrogen level |
| P | Phosphorus level |
| K | Potassium level |
| temperature | Temperature (°C) |
| humidity | Humidity (%) |
| ph | Soil pH |
| rainfall | Rainfall (mm) |
| label | Crop name (22 types: rice, wheat, maize, coffee, etc.) |

---

## Backend Modules

### Orchestrator (`orchestrator.py`)
The central coordinator that runs the full analysis pipeline in sequence:
1. Soil Classification → 2. Nutrient Assessment → 3. Health Score → 4. Fertilizer Recommendations → 5. Crop Suggestions → 6. Advisory Summary → 7. Store in SQLite → 8. Return Results

### Similarity Matching Algorithm
Both the **Fertilizer Engine** and **Crop Engine** use Euclidean distance-based similarity matching:

- **Fertilizer Engine**: Computes distance between input (N, P, K) and each dataset row, adds bonus points for matching soil type (+10) and crop type (+10), aggregates by fertilizer name, and returns the top 3 ranked by final score
- **Crop Engine**: Normalizes all dimensions (N, P, K, pH) to 0–1 for fair comparison, computes normalized Euclidean distance, aggregates by crop label, and converts distance to a suitability percentage

---

## License

This project is developed as an **MCA Mini Project** for academic purposes.

---

<p align="center">
  🌱 Soil pH Analyser | MCA Mini Project | Built with Streamlit
</p>
