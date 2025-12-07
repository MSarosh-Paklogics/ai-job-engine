"""
Configuration management for the job search engine.
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """
    Application configuration loaded from environment variables.
    """
    # API Keys (optional - system works without them but with limited sources)
    ADZUNA_APP_ID = os.getenv("ADZUNA_APP_ID", "YOUR_ADZUNA_APP_ID")
    ADZUNA_APP_KEY = os.getenv("ADZUNA_APP_KEY", "YOUR_ADZUNA_APP_KEY")
    USAJOBS_API_KEY = os.getenv("USAJOBS_API_KEY", "YOUR_USAJOBS_API_KEY")
    SCRAPINGDOG_API_KEY = os.getenv("SCRAPINGDOG_API_KEY", "5eaa61a6e562fc52fe763tr516e4653")
    
    # Application settings
    OUTPUT_DIR = os.getenv("OUTPUT_DIR", "output")
    
    # Scheduler settings
    SCHEDULER_ENABLED = os.getenv("SCHEDULER_ENABLED", "true").lower() == "true"
    SCHEDULER_HOUR = int(os.getenv("SCHEDULER_HOUR", "9"))  # 9 AM by default
    SCHEDULER_MINUTE = int(os.getenv("SCHEDULER_MINUTE", "0"))
    
    # Default keywords for automated daily runs
    DEFAULT_KEYWORDS = [
        "web designer", "bubble developer", "wordpress", "shopify", "web flow",
        "game designer", "game development", "unity", "unreal", "python developer",
        "artificial intelligence", "machine learning", "data engineer", "data scientist",
        "digital marketing", "email marketing", "social media handler", "ruby", "node",
        "react", "angular", "php", "full stack developer", "software engineer",
        ".net", "frontend developer", "backend developer", "web developer", "next js",
        "django developer", "2d 3d animation", "graphic designer", "ui or ux designer",
        "ui designer", "ux designer", "content writer", "writer", "react native",
        "flutter", "native app developer", "mobile app developer", "ios", "android",
        "crypto", "blockchain", "database", "devops", "seo", "google ads",
        "project manager", "product manager", "project coordinator", "chat support",
        "customer support", "call support", "virtual assistance", "billing specialist",
        "admin", "business development executive manager", "business development manager",
        "sales representative", "business growth manager"
    ]
    
    # Job search settings
    JOBS_PER_KEYWORD = int(os.getenv("JOBS_PER_KEYWORD", "250"))
    
    # USA location keywords for filtering
    USA_LOCATION_KEYWORDS = [
        "usa", "us", "united states", "america", "north america", 
        "americas", "worldwide", "anywhere", "remote", "global", "international"
    ]


# Create output directory if it doesn't exist
os.makedirs(Config.OUTPUT_DIR, exist_ok=True)
