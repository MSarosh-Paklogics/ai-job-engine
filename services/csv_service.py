"""
CSV service for exporting job search results to CSV files.
"""
import csv
import os
from datetime import datetime
from typing import List
from models.job import Job
from config import Config


def generate_csv_filename(keywords: List[str]) -> str:
    """
    Generate a CSV filename based on current date and keywords.
    
    Format: jobs_remote_usa_YYYY-MM-DD_keyword1-keyword2.csv
    
    Args:
        keywords: List of search keywords
        
    Returns:
        Generated filename
    """
    date_str = datetime.now().strftime("%Y-%m-%d")
    keyword_slug = "-".join(keywords[:3])  # Use first 3 keywords max
    keyword_slug = keyword_slug.replace(" ", "-").lower()
    
    return f"jobs_remote_usa_{date_str}_{keyword_slug}.csv"


def save_jobs_to_csv(jobs: List[Job], keywords: List[str]) -> str:
    """
    Save jobs to a CSV file with the standardized schema.
    
    Args:
        jobs: List of Job objects to save
        keywords: Keywords used for the search (for filename)
        
    Returns:
        Path to the created CSV file
    """
    filename = generate_csv_filename(keywords)
    filepath = os.path.join(Config.OUTPUT_DIR, filename)
    
    # CSV header matching the required schema
    headers = [
        "id",
        "title",
        "company",
        "location",
        "candidate_location_requirement",
        "employment_type",
        "salary_min",
        "salary_max",
        "salary_currency",
        "source",
        "posted_at",
        "url",
        "tags",
        "description"
    ]
    
    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=headers)
        writer.writeheader()
        
        for job in jobs:
            # Join tags with semicolon
            tags_str = ";".join(job.tags) if job.tags else ""
            
            # Truncate description to 400 characters
            description = job.description[:400] if job.description else ""
            
            writer.writerow({
                "id": job.id,
                "title": job.title,
                "company": job.company,
                "location": job.location,
                "candidate_location_requirement": job.candidate_location_requirement,
                "employment_type": job.employment_type,
                "salary_min": job.salary_min or "",
                "salary_max": job.salary_max or "",
                "salary_currency": job.salary_currency,
                "source": job.source,
                "posted_at": job.posted_at,
                "url": job.url,
                "tags": tags_str,
                "description": description
            })
    
    return filepath


def read_jobs_from_csv(filepath: str) -> List[Job]:
    """
    Read jobs from a CSV file.
    
    Args:
        filepath: Path to the CSV file
        
    Returns:
        List of Job objects
    """
    jobs = []
    
    with open(filepath, 'r', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        
        for row in reader:
            # Parse tags from semicolon-separated string
            tags = row['tags'].split(';') if row['tags'] else []
            
            job = Job(
                id=row['id'],
                title=row['title'],
                company=row['company'],
                location=row['location'],
                candidate_location_requirement=row['candidate_location_requirement'],
                employment_type=row['employment_type'],
                salary_min=float(row['salary_min']) if row['salary_min'] else None,
                salary_max=float(row['salary_max']) if row['salary_max'] else None,
                salary_currency=row['salary_currency'],
                source=row['source'],
                posted_at=row['posted_at'],
                url=row['url'],
                tags=tags,
                description=row['description']
            )
            jobs.append(job)
    
    return jobs


def save_final_output_to_csv(final_output: dict, keywords: List[str]) -> str:
    """
    Saves a dictionary of final output data to a CSV file.

    This function is designed to handle a specific dictionary structure and
    save it to a CSV file with a generated filename based on the provided
    keywords.

    Args:
        final_output (dict): A dictionary containing the final output data.
        keywords (List[str]): A list of keywords used to generate the filename.

    Returns:
        str: The path to the created CSV file.
    """
    filename = generate_csv_filename(keywords)
    filepath = os.path.join(Config.OUTPUT_DIR, filename)

    headers = [
        "jobType",
        "jobTitle",
        "jobCategory",
        "postedBy",
        "companyName",
        "jobPricing",
        "email",
        "linkedin",
        "companyPhone",
        "jobDate",
        "tags",
        "jobHeading",
        "jobDetail",
    ]

    with open(filepath, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=headers)
        writer.writeheader()

        # Ensure tags are handled correctly
        tags_str = ";".join(final_output.get("tags", []))

        # Create a new dictionary for writing to CSV
        csv_data = {
            "jobType": final_output.get("jobType", ""),
            "jobTitle": final_output.get("jobTitle", ""),
            "jobCategory": final_output.get("jobCategory", ""),
            "postedBy": final_output.get("postedBy", ""),
            "companyName": final_output.get("companyName", ""),
            "jobPricing": final_output.get("jobPricing", ""),
            "email": final_output.get("email", ""),
            "linkedin": final_output.get("linkedin", ""),
            "companyPhone": final_output.get("companyPhone", ""),
            "jobDate": final_output.get("jobDate", ""),
            "tags": tags_str,
            "jobHeading": final_output.get("jobHeading", ""),
            "jobDetail": final_output.get("jobDetail", ""),
        }
        writer.writerow(csv_data)

    return filepath

