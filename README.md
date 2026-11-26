# AIRINDEX INDIA

**Development of a Real-time Airfare Price Index for India through Automated Web Scraping of Airline and Online Travel Aggregator Portals**

📚 **Course:** INT253 — Web Development in Python Using Django (2026–27)
🎯 **Theme:** Smart Automation

---

## About

AIRINDEX INDIA is a Django web application that:
- Collects airfare observations for Indian domestic routes from permitted sources
- Validates and normalizes fare data
- Calculates route-wise and overall airfare price indices
- Presents historical trends through an interactive dashboard

> **Note:** This index is an independent, supplementary academic measure. It does not calculate or replace the official CPI published by the Government of India.

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python + Django |
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Rendering | Django Templates |
| Database | PostgreSQL (via `psycopg`) |
| Charts | Chart.js |
| Scraping | Requests + BeautifulSoup4 |
| Scheduling | Linux Cron + Django Management Commands |

## Django Apps

| App | Responsibility |
|---|---|
| `accounts` | Registration, login/logout, sessions, groups, permissions |
| `airports` | Airport and Route models, forms, management |
| `fares` | Data sources, scraping, fare observations, CSV import |
| `analytics` | Index calculations, trends, historical analysis |
| `dashboard` | Main pages, filters, chart data, JSON endpoints |

## Setup

```bash
# 1. Clone and enter project
cd airindex-india

# 2. Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env with your SECRET_KEY and PostgreSQL credentials

# 5. Create PostgreSQL database and user (one-time setup)
sudo -u postgres psql -c "CREATE USER airindex_user WITH PASSWORD 'airindex_dev_password';"
sudo -u postgres psql -c "CREATE DATABASE airindex_india OWNER airindex_user;"

# 6. Run migrations
python manage.py migrate

# 7. Create admin user
python manage.py createsuperuser

# 8. Run development server
python manage.py runserver
```

Visit http://127.0.0.1:8000/ to see the dashboard.
Visit http://127.0.0.1:8000/admin/ for Django Admin.

## Project Structure

```
airindex-india/
├── manage.py
├── config/          # Django project settings and URL config
├── accounts/        # User authentication and sessions
├── airports/        # Airport and route management
├── fares/           # Fare collection, scraping, CSV import
│   ├── scraping/    # Source adapters, collector, parser
│   ├── services/    # Validation, normalization, deduplication
│   └── management/  # Django management commands
├── analytics/       # Index calculation and trend analysis
│   └── services/    # Calculator, price analyzer, trend analyzer
├── dashboard/       # Dashboard views and templates
├── templates/       # Django templates (base + app-specific)
├── static/          # CSS, JavaScript, images
├── media/           # Uploaded files (CSV imports)
├── logs/            # Application logs
└── tests/           # Integration tests
```

## Development Phases

See [AIRINDEX_Phase_Plan.md](../AIRINDEX_Phase_Plan.md) for the full 12-phase development plan.

## License

Academic project — INT253 coursework.
