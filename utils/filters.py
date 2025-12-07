"""
Filtering utilities for job search results.
"""
from typing import List
from models.job import Job
from config import Config


def is_remote_eligible(job: Job) -> bool:
    """
    Check if a job is remote-first.
    
    Args:
        job: Job object to check
        
    Returns:
        True if the job is remote-first, False otherwise
    """
    remote_keywords = ["remote", "work from home", "wfh", "telecommute", "anywhere", "global", "international"]
    
    # Check job title, location, and description
    title_lower = job.title.lower()
    location_lower = job.location.lower()
    description_lower = job.description.lower()
    
    if any(keyword in title_lower for keyword in remote_keywords):
        return True
    
    if any(keyword in location_lower for keyword in remote_keywords):
        return True
        
    if any(keyword in description_lower for keyword in remote_keywords):
        return True
        
    return False


def is_usa_eligible(job: Job) -> bool:
    """
    Check if a job is eligible for USA candidates.
    
    Args:
        job: Job object to check
        
    Returns:
        True if the job accepts USA candidates, False otherwise
    """
    location_req = job.candidate_location_requirement.lower()
    job_location = job.location.lower()

    # Check if any USA keyword is in the location requirement or location
    for keyword in Config.USA_LOCATION_KEYWORDS:
        if keyword in location_req or keyword in job_location:
            return True
    
    return False


def filter_usa_jobs(jobs: List[Job]) -> List[Job]:
    """
    Filter jobs to only include those eligible for USA candidates.
    
    Args:
        jobs: List of Job objects
        
    Returns:
        Filtered list of jobs eligible for USA candidates
    """
    return [job for job in jobs if is_usa_eligible(job)]


def filter_remote_jobs(jobs: List[Job]) -> List[Job]:
    """
    Filter jobs to only include remote positions.
    
    Args:
        jobs: List of Job objects
        
    Returns:
        Filtered list of remote jobs
    """
    # This function is now less critical as is_remote_eligible is more comprehensive
    # but we can keep it for explicit remote-only searches if needed.
    return [job for job in jobs if is_remote_eligible(job)]


def filter_recent_jobs(jobs: List[Job], hours: int) -> List[Job]:
    """
    Filter jobs to only include those posted within a certain number of hours.
    
    Args:
        jobs: List of Job objects
        hours: Maximum age of jobs in hours
        
    Returns:
        Filtered list of recent jobs
    """
    from datetime import datetime, timedelta

    if not hours:
        return jobs
        
    filtered_jobs = []
    now = datetime.now()
    time_threshold = now - timedelta(hours=hours)
    
    for job in jobs:
        try:
            # Handle various date formats
            posted_at_str = job.posted_at.split("T")[0] # handle ISO format
            posted_at_dt = datetime.strptime(posted_at_str, "%Y-%m-%d")
            
            if posted_at_dt >= time_threshold:
                filtered_jobs.append(job)
        except (ValueError, TypeError):
            # If parsing fails, include the job by default
            filtered_jobs.append(job)
            
    return filtered_jobs