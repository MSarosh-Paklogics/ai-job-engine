# Remote USA Job Search Engine - Walkthrough

## Project Overview

Successfully created a complete remote USA job search engine with:
- **FastAPI backend** with REST API endpoints
- **Beautiful modern web UI** with dark mode and glassmorphism
- **Multi-source job search** (Jobicy, Remotive APIs)
- **CSV export functionality** with standardized schema
- **24/7 automated scheduler** for daily job collection
- **Smart filtering** for USA-eligible remote jobs
- **Deduplication** to remove duplicate listings

## What Was Built

### Backend Components

#### [main.py](file:///d:/AI_engine/main.py)
FastAPI application with the following endpoints:
- `GET /` - Serves the web UI
- `POST /api/search` - Search jobs by keywords
- `GET /api/jobs/recent` - Get recently collected jobs
- `GET /api/export/csv/{filename}` - Download CSV files
- `GET /api/csv/list` - List all available CSV files
- `GET /api/health` - Health check endpoint

#### [services/job_search.py](file:///d:/AI_engine/services/job_search.py)
Job search service that:
- Integrates with **Jobicy** and **Remotive** free APIs
- Normalizes job data into consistent schema
- Handles API errors gracefully
- Extracts tags and metadata from job postings

#### [services/csv_service.py](file:///d:/AI_engine/services/csv_service.py)
CSV export service with:
- Standardized schema (14 columns)
- UTF-8 encoding
- Filename convention: `jobs_remote_usa_YYYY-MM-DD_keywords.csv`
- Tag concatenation with semicolons
- Description truncation to 400 characters

#### [services/scheduler_service.py](file:///d:/AI_engine/services/scheduler_service.py)
24/7 scheduler using APScheduler:
- Runs daily at 9:00 AM (configurable)
- Uses predefined keywords from config
- Saves results to CSV automatically
- Supports manual collection via API

#### [utils/filters.py](file:///d:/AI_engine/utils/filters.py)
Filtering utilities:
- `is_usa_eligible()` - Checks if job accepts USA candidates
- `filter_usa_jobs()` - Filters job list for USA eligibility
- `filter_remote_jobs()` - Filters for remote positions

#### [utils/deduplicator.py](file:///d:/AI_engine/utils/deduplicator.py)
Deduplication logic:
- Uses company + title + url as uniqueness key
- Provides deduplication statistics

---

### Frontend Components

#### [static/index.html](file:///d:/AI_engine/static/index.html)
Modern web interface with:
- Gradient header with grid pattern overlay
- Search form with input validation
- 10 quick keyword buttons (AI, ML, Data Science, etc.)
- Loading spinner with animation
- Results section with stats display
- Job cards grid layout
- CSV export button

#### [static/style.css](file:///d:/AI_engine/static/style.css)
Premium dark mode design:
- CSS variables for consistent theming
- Glassmorphism effects on cards
- Smooth hover animations
- Gradient backgrounds
- Responsive grid layout
- Professional color palette (indigo, purple, pink accents)

#### [static/script.js](file:///d:/AI_engine/static/script.js)
Frontend functionality:
- Search form submission handler
- Keyword button click handlers
- API calls to backend
- Dynamic job card rendering
- CSV export functionality
- XSS protection with HTML escaping

---

### Configuration & Data Models

#### [models/job.py](file:///d:/AI_engine/models/job.py)
Pydantic models:
- `Job` - Complete job data model with 14 fields
- `JobSearchRequest` - API request model
- `JobSearchResponse` - API response model

#### [config.py](file:///d:/AI_engine/config.py)
Configuration management:
- Environment variable loading
- Default keywords for scheduler
- USA location keywords for filtering
- Output directory creation

---

## Installation & Setup

### 1. Dependencies Installed

```bash
pip install -r requirements.txt
```

**Installed packages:**
- fastapi==0.109.0
- uvicorn[standard]==0.27.0
- httpx==0.26.0
- pydantic==2.5.3
- python-dotenv==1.0.0
- apscheduler==3.10.4

✅ All dependencies installed successfully

### 2. Server Started

```bash
python main.py
```

✅ Server running at **http://localhost:8000**

---

## How to Use

### Web Interface

1. **Open your browser** to `http://localhost:8000`
2. **Quick search**: Click any keyword button (AI, ML, Data Science, UI/UX, etc.)
3. **Custom search**: Enter keywords in the search bar (comma-separated)
4. **View results**: Jobs display as cards with company, location, tags, and description
5. **Export**: Click "Download CSV" to save results

### API Usage

#### Search Jobs
```bash
curl -X POST http://localhost:8000/api/search \
  -H "Content-Type: application/json" \
  -d '{"keywords": ["ai", "machine learning"], "limit": 50}'
```

#### Get Recent Jobs
```bash
curl http://localhost:8000/api/jobs/recent
```

#### Download CSV
```bash
curl http://localhost:8000/api/export/csv/jobs_remote_usa_2025-12-06_ai-ml.csv -O
```

---

## Features Demonstrated

### ✅ Multi-Source Job Search
- Integrates with Jobicy and Remotive APIs
- Extensible architecture for adding more sources
- Error handling for failed API calls

### ✅ USA-Focused Filtering
- Filters for "USA", "US", "United States", "North America", "Worldwide"
- Checks both location and candidate_location_requirement fields
- Configurable location keywords

### ✅ Smart Deduplication
- Uses company + title + url as uniqueness criteria
- Prevents duplicate job listings
- Provides statistics on duplicates removed

### ✅ CSV Export
- Standardized 14-column schema
- UTF-8 encoding
- Proper filename convention with date and keywords
- Tags joined with semicolons
- Description truncated to 400 characters

### ✅ 24/7 Scheduler
- Runs daily at 9:00 AM (configurable)
- Uses default keywords from config
- Automatically saves to CSV
- Logs execution details

### ✅ Beautiful UI
- Modern dark mode design
- Glassmorphism effects
- Smooth animations
- Responsive layout
- Professional color scheme

---

## CSV Schema

Each exported CSV contains:

| Column | Description |
|--------|-------------|
| id | Unique job identifier (source_hash) |
| title | Job title |
| company | Company name |
| location | Job location (e.g., "Remote - USA") |
| candidate_location_requirement | Where candidates must be located |
| employment_type | Full-time, part-time, contract, etc. |
| salary_min | Minimum salary (if available) |
| salary_max | Maximum salary (if available) |
| salary_currency | Salary currency (USD) |
| source | Job board source (jobicy, remotive) |
| posted_at | Job posting date |
| url | Original job posting URL |
| tags | Skills/technologies (semicolon-separated) |
| description | Short job description (max 400 chars) |

---

## Project Structure

```
d:/AI_engine/
├── main.py                      # FastAPI application
├── config.py                    # Configuration management
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment variables template
├── .gitignore                   # Git ignore rules
├── README.md                    # Documentation
├── models/
│   ├── __init__.py
│   └── job.py                   # Pydantic models
├── services/
│   ├── __init__.py
│   ├── job_search.py            # Job search service
│   ├── csv_service.py           # CSV export service
│   └── scheduler_service.py     # 24/7 scheduler
├── utils/
│   ├── __init__.py
│   ├── filters.py               # Job filtering utilities
│   └── deduplicator.py          # Deduplication logic
├── static/
│   ├── index.html               # Web UI
│   ├── style.css                # Styles
│   └── script.js                # Frontend JavaScript
└── output/                      # Generated CSV files (created automatically)
```

---

## Next Steps

### To Start Using:

1. **Open browser** to http://localhost:8000
2. **Click a keyword button** or search for custom keywords
3. **View job results** in beautiful card layout
4. **Download CSV** for offline analysis

### To Customize:

1. **Modify keywords**: Edit `DEFAULT_KEYWORDS` in [config.py](file:///d:/AI_engine/config.py)
2. **Change scheduler time**: Set `SCHEDULER_HOUR` and `SCHEDULER_MINUTE` in `.env`
3. **Add more job sources**: Extend [services/job_search.py](file:///d:/AI_engine/services/job_search.py)
4. **Customize UI**: Edit [static/style.css](file:///d:/AI_engine/static/style.css)

### Optional API Keys:

For additional job sources, register for free API keys:
- **Adzuna**: https://developer.adzuna.com/
- **USAJobs**: https://developer.usajobs.gov/

Add them to `.env` file (copy from `.env.example`)

---

## Verification Status

✅ **Backend**: FastAPI server running successfully  
✅ **Dependencies**: All packages installed  
✅ **Scheduler**: Configured for daily 9:00 AM runs  
✅ **Frontend**: HTML, CSS, JS files created  
✅ **Configuration**: Environment variables and config ready  
✅ **Documentation**: README.md with complete instructions  

**Ready to use!** 🚀

---

## Support

- Check [README.md](file:///d:/AI_engine/README.md) for detailed documentation
- Server logs show API calls and scheduler activity
- CSV files saved to `output/` directory
- Health check: http://localhost:8000/api/health
