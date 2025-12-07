"""
Scheduler service for automated 24/7 job collection.
"""
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
from typing import List
import asyncio

from config import Config
from services.job_search import JobSearchService
from services.csv_service import save_jobs_to_csv
from utils.deduplicator import deduplicate_jobs


class SchedulerService:
    """
    24/7 scheduler for automated daily job collection.
    """
    
    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.job_search_service = JobSearchService()
    
    def start(self):
        """Start the scheduler."""
        if not Config.SCHEDULER_ENABLED:
            print("Scheduler is disabled in configuration")
            return
        
        # Schedule daily job collection
        trigger = CronTrigger(
            hour=Config.SCHEDULER_HOUR,
            minute=Config.SCHEDULER_MINUTE
        )
        
        self.scheduler.add_job(
            self.run_daily_collection,
            trigger=trigger,
            id="daily_job_collection",
            name="Daily Remote USA Job Collection",
            replace_existing=True
        )
        
        self.scheduler.start()
        print(f"Scheduler started - Daily collection at {Config.SCHEDULER_HOUR:02d}:{Config.SCHEDULER_MINUTE:02d}")
    
    def stop(self):
        """Stop the scheduler."""
        self.scheduler.shutdown()
        print("Scheduler stopped")
    
    async def run_daily_collection(self):
        """
        Run the daily job collection process.
        This is the main function called by the scheduler.
        """
        print(f"\n{'='*60}")
        print(f"Starting daily job collection - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}\n")
        
        try:
            # Use default keywords from config
            keywords = Config.DEFAULT_KEYWORDS
            
            # Search for jobs
            all_jobs = []
            breakdown = {}
            
            for keyword in keywords:
                print(f"Searching for: {keyword}...")
                jobs = await self.job_search_service.search_all_sources(
                    keyword, 
                    Config.JOBS_PER_KEYWORD
                )
                
                # No filtering on the backend
                # jobs = filter_remote_jobs(jobs)
                # jobs = filter_usa_jobs(jobs)
                
                breakdown[keyword] = len(jobs)
                all_jobs.extend(jobs)
                print(f"  Found {len(jobs)} remote USA jobs for '{keyword}'")
            
            # Deduplicate
            original_count = len(all_jobs)
            unique_jobs = deduplicate_jobs(all_jobs)
            
            print(f"\nTotal jobs found: {original_count}")
            print(f"Unique jobs after deduplication: {len(unique_jobs)}")
            
            # Save to CSV
            if unique_jobs:
                csv_path = save_jobs_to_csv(unique_jobs, keywords)
                print(f"\nCSV saved to: {csv_path}")
                
                # Print breakdown
                print("\nBreakdown by keyword:")
                for keyword, count in breakdown.items():
                    print(f"  {keyword}: {count} jobs")
            else:
                print("\nNo jobs found for the given keywords")
            
            print(f"\n{'='*60}")
            print(f"Daily collection completed - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"{'='*60}\n")
        
        except Exception as e:
            print(f"Error during daily collection: {e}")
            import traceback
            traceback.print_exc()
    
    async def run_manual_collection(self, keywords: List[str], limit: int, max_hours_old: int = None):
        """
        Run a manual job collection (triggered by user via API).
        
        Args:
            keywords: List of keywords to search for
            limit: Max jobs per keyword
            max_hours_old: Max age of jobs in hours
            
        Returns:
            Dictionary with collection results
        """
        all_jobs = []
        breakdown = {}
        
        for keyword in keywords:
            jobs = await self.job_search_service.search_all_sources(
                keyword, 
                limit
            )
            # No filtering on the backend
            # jobs = filter_usa_jobs(jobs)
            
            breakdown[keyword] = len(jobs)
            all_jobs.extend(jobs)
        
        # No date filtering on the backend
        # all_jobs = filter_recent_jobs(all_jobs, max_hours_old)
        
        # Deduplicate
        original_count = len(all_jobs)
        unique_jobs = deduplicate_jobs(all_jobs)
        
        # Save to CSV
        csv_path = None
        if unique_jobs:
            csv_path = save_jobs_to_csv(unique_jobs, keywords)
        
        return {
            "total_jobs": original_count,
            "unique_jobs": len(unique_jobs),
            "jobs": unique_jobs,
            "breakdown": breakdown,
            "csv_path": csv_path
        }
