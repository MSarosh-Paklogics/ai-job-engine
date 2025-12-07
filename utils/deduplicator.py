"""
Deduplication utilities for job search results.
"""
from typing import List
from models.job import Job


def deduplicate_jobs(jobs: List[Job]) -> List[Job]:
    """
    Deduplicates a list of jobs based on a composite key of the job's title,
    company name, and URL. This approach helps identify unique job postings
    even if they appear across different platforms with slight variations.

    Args:
        jobs: A list of Job objects to be deduplicated.

    Returns:
        A new list of Job objects with duplicates removed.
    """
    unique_jobs = []
    seen_keys = set()

    for job in jobs:
        # Normalize title and company to handle case variations
        title = job.title.lower().strip() if job.title else ""
        company = job.company.lower().strip() if job.company else ""
        
        # The URL is the most reliable part of the key
        url = job.url.strip() if job.url else ""

        # Create a composite key for deduplication
        deduplication_key = (title, company, url)

        if deduplication_key not in seen_keys:
            unique_jobs.append(job)
            seen_keys.add(deduplication_key)

    return unique_jobs


def get_deduplication_stats(original_count: int, deduplicated_count: int) -> dict:
    """
    Get statistics about deduplication.
    
    Args:
        original_count: Number of jobs before deduplication
        deduplicated_count: Number of jobs after deduplication
        
    Returns:
        Dictionary with deduplication statistics
    """
    duplicates_removed = original_count - deduplicated_count
    duplicate_percentage = (duplicates_removed / original_count * 100) if original_count > 0 else 0
    
    return {
        "original_count": original_count,
        "deduplicated_count": deduplicated_count,
        "duplicates_removed": duplicates_removed,
        "duplicate_percentage": round(duplicate_percentage, 2)
    }
