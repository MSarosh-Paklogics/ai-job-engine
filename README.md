# Remote USA Job Search Engine 🚀

A powerful job search engine that finds remote USA jobs from multiple sources with a beautiful web interface and 24/7 automated collection.

## Features

✨ **Beautiful Web Interface** - Modern dark mode UI with keyword buttons and search
🔍 **Multi-Source Search** - Aggregates jobs from Jobicy, Remotive, and more
🇺🇸 **USA-Focused** - Filters for remote jobs that accept USA candidates
📊 **CSV Export** - Download results in standardized CSV format
⏰ **24/7 Scheduler** - Automated daily job collection
🎯 **Smart Filtering** - Deduplication and location-based filtering

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure (Optional)

Copy `.env.example` to `.env` and customize settings:

```bash
copy .env.example .env
```

### 3. Run the Application

```bash
python main.py
```

The application will start at **http://localhost:8000**

## Usage

### Web Interface

1. Open your browser to `http://localhost:8000`
2. Click on quick keyword buttons (AI, ML, Data Science, etc.)
3. Or enter custom keywords in the search bar
4. View results and download as CSV

### API Endpoints

#### Search Jobs
```bash
POST /api/search
Content-Type: application/json

{
  "keywords": ["ai", "machine learning"],
  "limit": 50
}
```

#### Get Recent Jobs
```bash
GET /api/jobs/recent
```

#### Download CSV
```bash
GET /api/export/csv/{filename}
```

#### List CSV Files
```bash
GET /api/csv/list
```

## 24/7 Automated Collection

The system runs automated job collection daily at 9:00 AM (configurable in `.env`).

**Default Keywords:**
- AI
- Machine Learning
- Computer Vision
- Data Science
- UI/UX
- Python
- JavaScript
- React
- DevOps
- Backend Engineer

Modify `DEFAULT_KEYWORDS` in `config.py` to customize.

## Project Structure

```
AI_engine/
├── main.py                 # FastAPI application
├── config.py              # Configuration management
├── requirements.txt       # Dependencies
├── .env.example          # Environment variables template
├── models/
│   └── job.py            # Pydantic models
├── services/
│   ├── job_search.py     # Job search service
│   ├── csv_service.py    # CSV export service
│   └── scheduler_service.py  # 24/7 scheduler
├── utils/
│   ├── filters.py        # Job filtering utilities
│   └── deduplicator.py   # Deduplication logic
├── static/
│   ├── index.html        # Web UI
│   ├── style.css         # Styles
│   └── script.js         # Frontend JavaScript
└── output/               # Generated CSV files
```

## CSV Schema

Each CSV file contains the following columns:

- `id` - Unique job identifier
- `title` - Job title
- `company` - Company name
- `location` - Job location
- `candidate_location_requirement` - Where candidates must be located
- `employment_type` - Full-time, part-time, contract, etc.
- `salary_min` - Minimum salary
- `salary_max` - Maximum salary
- `salary_currency` - Salary currency (USD)
- `source` - Job board source
- `posted_at` - Posting date
- `url` - Original job URL
- `tags` - Skills/technologies (semicolon-separated)
- `description` - Short job description

## Configuration

### Environment Variables

- `SCHEDULER_ENABLED` - Enable/disable 24/7 scheduler (default: true)
- `SCHEDULER_HOUR` - Hour to run daily collection (default: 9)
- `SCHEDULER_MINUTE` - Minute to run daily collection (default: 0)
- `JOBS_PER_KEYWORD` - Max jobs per keyword (default: 50)
- `OUTPUT_DIR` - Directory for CSV files (default: output)

### API Keys (Optional)

The system works with free APIs (Jobicy, Remotive) without any keys. For additional sources:

- **Adzuna**: Register at https://developer.adzuna.com/
- **USAJobs**: Register at https://developer.usajobs.gov/

## Troubleshooting

### Port Already in Use

If port 8000 is in use, modify the port in `main.py`:

```python
uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)
```

### No Jobs Found

- Check your internet connection
- Try different keywords
- Verify the job board APIs are accessible

### Scheduler Not Running

- Ensure `SCHEDULER_ENABLED=true` in `.env`
- Check the logs for scheduler startup messages

## License

MIT License - Feel free to use and modify!

## Support

For issues or questions, please check the documentation or create an issue.

---

**Happy Job Hunting! 🎯**
