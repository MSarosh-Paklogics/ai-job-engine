"""
Job search service that aggregates jobs from multiple sources.
"""
import httpx
import hashlib
from typing import List, Dict, Any
from datetime import datetime
from models.job import Job
from config import Config


class JobSearchService:
    """
    Service for searching jobs across multiple job boards.
    """
    
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def close(self):
        """Close the HTTP client."""
        await self.client.aclose()
    
    async def search_all_sources(self, keyword: str, limit: int = 50) -> List[Job]:
        """
        Search all available job sources for a keyword.
        
        Args:
            keyword: Search keyword
            limit: Maximum number of jobs to return
            
        Returns:
            List of Job objects from all sources
        """
        jobs = []
        print(f"Searching for keyword: {keyword}")
        
        # Search each source and combine results
        try:
            jobicy_jobs = await self._search_jobicy(keyword, limit)
            print(f"Found {len(jobicy_jobs)} jobs from Jobicy")
            jobs.extend(jobicy_jobs)
        except Exception as e:
            print(f"Error searching Jobicy: {e}")
        
        try:
            remotive_jobs = await self._search_remotive(keyword, limit)
            print(f"Found {len(remotive_jobs)} jobs from Remotive")
            jobs.extend(remotive_jobs)
        except Exception as e:
            print(f"Error searching Remotive: {e}")
            
        try:
            arbeitnow_jobs = await self._search_arbeitnow(keyword, limit)
            print(f"Found {len(arbeitnow_jobs)} jobs from Arbeitnow")
            jobs.extend(arbeitnow_jobs)
        except Exception as e:
            print(f"Error searching Arbeitnow: {e}")

        try:
            themuse_jobs = await self._search_themuse(keyword, limit)
            print(f"Found {len(themuse_jobs)} jobs from The Muse")
            jobs.extend(themuse_jobs)
        except Exception as e:
            print(f"Error searching The Muse: {e}")
        
        # Adzuna API (now enabled with your API key)
        if Config.ADZUNA_APP_ID and Config.ADZUNA_APP_KEY:
            try:
                adzuna_jobs = await self._search_adzuna(keyword, limit)
                print(f"Found {len(adzuna_jobs)} jobs from Adzuna")
                jobs.extend(adzuna_jobs)
            except Exception as e:
                print(f"Error searching Adzuna: {e}")
        else:
            print("Adzuna API keys not configured, skipping search.")
        
        # USAJobs API (now enabled with your API key)
        if Config.USAJOBS_API_KEY:
            try:
                usajobs_jobs = await self._search_usajobs(keyword, limit)
                print(f"Found {len(usajobs_jobs)} jobs from USAJobs")
                jobs.extend(usajobs_jobs)
            except Exception as e:
                print(f"Error searching USAJobs: {e}")
        else:
            print("USAJobs API key not configured, skipping search.")
        
        # Google Jobs (via ScrapingDog)
        if Config.SCRAPINGDOG_API_KEY:
            try:
                google_jobs = await self._search_google_jobs(keyword, limit)
                print(f"Found {len(google_jobs)} jobs from Google Jobs (ScrapingDog)")
                jobs.extend(google_jobs)
            except Exception as e:
                print(f"Error searching Google Jobs: {e}")
        else:
            print("ScrapingDog API key for Google Jobs not configured, skipping search.")
            
        print(f"Total jobs found from all sources: {len(jobs)}")
        
        return jobs
    
    async def _search_themuse(self, keyword: str, limit: int) -> List[Job]:
        """
        Search The Muse API for jobs.
        
        The Muse provides a free API for jobs from reputable companies.
        """
        jobs = []
        
        try:
            # The Muse API endpoint
            url = "https://www.themuse.com/api/public/jobs"
            page = 1
            jobs_fetched = 0
            
            while jobs_fetched < limit:
                params = {
                    "page": page,
                    "descending": "true",
                    "keyword": keyword,
                }
                
                response = await self.client.get(url, params=params)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    if "results" in data and data["results"]:
                        for job_data in data["results"]:
                            if jobs_fetched < limit:
                                job = self._normalize_themuse_job(job_data)
                                jobs.append(job)
                                jobs_fetched += 1
                        page += 1
                    else:
                        break  # No more results
                else:
                    break # Error in response
        
        except Exception as e:
            print(f"The Muse API error: {e}")
        
        return jobs
    
    async def _search_arbeitnow(self, keyword: str, limit: int) -> List[Job]:
        """
        Search Arbeitnow API for jobs.
                Arbeitnow provides a free API for jobs, with a focus on European companies.
        """
        jobs = []
        
        try:
            # Arbeitnow API endpoint
            url = "https://www.arbeitnow.com/api/job-board-api"
            params = {
                "search": keyword,
                # Arbeitnow API does not support a limit parameter, so we fetch default and limit in code
            }
            
            response = await self.client.get(url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                
                if "data" in data:
                    for job_data in data["data"][:limit]:
                        job = self._normalize_arbeitnow_job(job_data)
                        jobs.append(job)
        
        except Exception as e:
            print(f"Arbeitnow API error: {e}")
        
        return jobs
    
    async def _search_jobicy(self, keyword: str, limit: int) -> List[Job]:
        """
        Search Jobicy API for remote jobs.
        
        Jobicy provides a free API for remote jobs.
        """
        jobs = []
        
        try:
            # Jobicy API endpoint
            url = "https://jobicy.com/api/v2/remote-jobs"
            params = {
                "count": min(limit, 50),
                "tag": keyword.lower().replace(" ", "-")
            }
            
            print(f"[DEBUG] Jobicy - Searching for: {keyword} (tag: {params['tag']})")
            response = await self.client.get(url, params=params)
            print(f"[DEBUG] Jobicy - Status code: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"[DEBUG] Jobicy - Response keys: {data.keys() if isinstance(data, dict) else 'Not a dict'}")
                
                if "jobs" in data:
                    print(f"[DEBUG] Jobicy - Found {len(data['jobs'])} jobs in response")
                    for job_data in data["jobs"][:limit]:
                        job = self._normalize_jobicy_job(job_data)
                        jobs.append(job)
                else:
                    print(f"[DEBUG] Jobicy - No 'jobs' key in response")
            else:
                print(f"[DEBUG] Jobicy - Non-200 status: {response.text[:200]}")
        
        except Exception as e:
            print(f"Jobicy API error: {e}")
            import traceback
            traceback.print_exc()
        
        print(f"[DEBUG] Jobicy - Returning {len(jobs)} jobs")
        return jobs
    
    async def _search_google_jobs(self, keyword: str, limit: int) -> List[Job]:
        """Search Google Jobs via ScrapingDog API."""
        jobs = []
        try:
            url = "https://api.scrapingdog.com/google_jobs"
            params = {
                "api_key": Config.SCRAPINGDOG_API_KEY,
                "query": f"{keyword} remote in USA",
                "geoid": "102322474" # USA
            }
            response = await self.client.get(url, params=params)
            if response.status_code == 200:
                data = response.json()
                if "jobs_results" in data:
                    for job_data in data["jobs_results"][:limit]:
                        job = self._normalize_google_job(job_data)
                        jobs.append(job)
        except Exception as e:
            print(f"Google Jobs (ScrapingDog) API error: {e}")
        return jobs
    
    async def _search_remotive(self, keyword: str, limit: int) -> List[Job]:
        """Search Google Jobs via ScrapingDog API."""
        jobs = []
        try:
            url = "https://api.scrapingdog.com/google_jobs"
            params = {
                "api_key": Config.SCRAPINGDOG_API_KEY,
                "query": f"{keyword} remote in USA",
                "geoid": "102322474" # USA
            }
            response = await self.client.get(url, params=params)
            if response.status_code == 200:
                data = response.json()
                if "jobs_results" in data:
                    for job_data in data["jobs_results"][:limit]:
                        job = self._normalize_google_job(job_data)
                        jobs.append(job)
        except Exception as e:
            print(f"Google Jobs (ScrapingDog) API error: {e}")
        return jobs
    
    async def _search_remotive(self, keyword: str, limit: int) -> List[Job]:
        """
        Search Remotive API for remote jobs.
        
        Remotive provides a free API for remote jobs.
        """
        jobs = []
        
        try:
            # Remotive API endpoint
            url = "https://remotive.com/api/remote-jobs"
            params = {
                "search": keyword,
                "limit": min(limit, 50)
            }
            
            response = await self.client.get(url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                
                if "jobs" in data:
                    for job_data in data["jobs"][:limit]:
                        job = self._normalize_remotive_job(job_data)
                        jobs.append(job)
        
        except Exception as e:
            print(f"Remotive API error: {e}")
        
        return jobs
    
    def _normalize_jobicy_job(self, data: Dict[str, Any]) -> Job:
        """Normalize Jobicy job data to our Job model."""
        job_id = f"jobicy_{hashlib.md5(data.get('url', '').encode()).hexdigest()[:8]}"
        
        # Extract tags from job type and category
        tags = []
        job_type = data.get("jobType")
        if isinstance(job_type, list):
            tags.extend([jt.lower() for jt in job_type])
            employment_type = ", ".join(job_type)
        elif isinstance(job_type, str):
            tags.append(job_type.lower())
            employment_type = job_type
        else:
            employment_type = "Full-time"

        if data.get("jobCategory"):
            tags.append(data["jobCategory"].lower())
        
        return Job(
            id=job_id,
            title=data.get("jobTitle", ""),
            company=data.get("companyName", ""),
            location=data.get("jobGeo", "Remote"),
            candidate_location_requirement=self._extract_location_requirement(data),
            employment_type=employment_type,
            salary_min=None,
            salary_max=None,
            salary_currency="USD",
            source="jobicy",
            posted_at=data.get("pubDate", datetime.now().strftime("%Y-%m-%d")),
            url=data.get("url", ""),
            tags=tags,
            description=self._clean_description(data.get("jobExcerpt", ""))
        )
    
    def _normalize_remotive_job(self, data: Dict[str, Any]) -> Job:
        """Normalize Remotive job data to our Job model."""
        job_id = f"remotive_{data.get('id', hashlib.md5(data.get('url', '').encode()).hexdigest()[:8])}"
        
        # Extract tags from category and job type
        tags = []
        if data.get("category"):
            tags.append(data["category"].lower())
        if data.get("job_type"):
            tags.append(data["job_type"].lower())
        if data.get("tags"):
            tags.extend([tag.lower() for tag in data["tags"]])
        
        return Job(
            id=job_id,
            title=data.get("title", ""),
            company=data.get("company_name", ""),
            location=data.get("candidate_required_location", "Remote"),
            candidate_location_requirement=data.get("candidate_required_location", "Worldwide"),
            employment_type=data.get("job_type", "Full-time"),
            salary_min=data.get("salary_min"),
            salary_max=data.get("salary_max"),
            salary_currency="USD",
            source="remotive",
            posted_at=data.get("publication_date", datetime.now().strftime("%Y-%m-%d")),
            url=data.get("url", ""),
            tags=tags,
            description=self._clean_description(data.get("description", ""))
        )
    
    def _extract_location_requirement(self, data: Dict[str, Any]) -> str:
        """Extract candidate location requirement from job data."""
        geo = data.get("jobGeo", "").lower()
        
        if "usa" in geo or "united states" in geo or "us only" in geo:
            return "USA Only"
        elif "north america" in geo:
            return "North America"
        elif "worldwide" in geo or "anywhere" in geo:
            return "Worldwide"
        else:
            return "Remote"
    
    def _clean_description(self, description: str) -> str:
        """Clean and truncate job description."""
        # Remove HTML tags (basic cleaning)
        import re
        clean = re.sub('<[^<]+?>', '', description)
        
        # Truncate to 400 characters
        if len(clean) > 400:
            clean = clean[:397] + "..."
        
        return clean.strip()

    def _normalize_google_job(self, data: Dict[str, Any]) -> Job:
        """Normalize Google Jobs (ScrapingDog) data to our Job model."""
        job_id = f"google_{hashlib.md5(data.get('url', '').encode()).hexdigest()[:8]}"
        
        # Extract tags from extensions
        tags = data.get("extensions", [])
        
        return Job(
            id=job_id,
            title=data.get("title", ""),
            company=data.get("company_name", ""),
            location=data.get("location", "Remote, USA"),
            candidate_location_requirement="USA",
            employment_type=", ".join(tags),
            salary_min=None,
            salary_max=None,
            salary_currency="USD",
            source="google_jobs",
            posted_at=datetime.now().strftime("%Y-%-d"), # Not provided by API
            url=data.get("url", ""),
            tags=tags,
            description=self._clean_description(data.get("description", ""))
        )
        
    def _normalize_adzuna_job(self, data: Dict[str, Any]) -> Job:
        """Normalize Google Jobs (ScrapingDog) data to our Job model."""
        job_id = f"google_{hashlib.md5(data.get('url', '').encode()).hexdigest()[:8]}"
        
        # Extract tags from extensions
        tags = data.get("extensions", [])
        
        return Job(
            id=job_id,
            title=data.get("title", ""),
            company=data.get("company_name", ""),
            location=data.get("location", "Remote, USA"),
            candidate_location_requirement="USA",
            employment_type=", ".join(tags),
            salary_min=None,
            salary_max=None,
            salary_currency="USD",
            source="google_jobs",
            posted_at=datetime.now().strftime("%Y-%m-%d"), # Not provided by API
            url=data.get("url", ""),
            tags=tags,
            description=self._clean_description(data.get("description", ""))
        )
        
    def _normalize_adzuna_job(self, data: Dict[str, Any]) -> Job:
        """Normalize Adzuna job data to our Job model."""
        job_id = f"adzuna_{data.get('id')}"
        
        # Safely extract tags
        tags = []
        category = data.get("category", {})
        if isinstance(category, dict) and "label" in category:
            tags.append(category["label"])

        return Job(
            id=job_id,
            title=data.get("title", ""),
            company=data.get("company", {}).get("display_name", ""),
            location=data.get("location", {}).get("display_name", "Remote"),
            candidate_location_requirement=data.get("location", {}).get("display_name", "USA"),
            employment_type=data.get("contract_time", "Full-time"),
            salary_min=data.get("salary_min"),
            salary_max=data.get("salary_max"),
            salary_currency="USD",
            source="adzuna",
            posted_at=data.get("created", datetime.now().strftime("%Y-%m-%d")),
            url=data.get("redirect_url", ""),
            tags=tags,
            description=self._clean_description(data.get("description", ""))
        )

    def _normalize_usajobs_job(self, data: Dict[str, Any]) -> Job:
        """Normalize USAJobs job data to our Job model."""
        job_id = f"usajobs_{data.get('PositionID')}"
        return Job(
            id=job_id,
            title=data.get("PositionTitle", ""),
            company=data.get("OrganizationName", ""),
            location=", ".join(data.get("PositionLocationDisplay", ["Remote"])),
            candidate_location_requirement=", ".join(loc["LocationName"] for loc in data.get("PositionLocation", [])),
            employment_type=data.get("PositionSchedule", [{}])[0].get("Name", "Full-time"),
            salary_min=data.get("PositionRemuneration", [{}])[0].get("MinimumRange"),
            salary_max=data.get("PositionRemuneration", [{}])[0].get("MaximumRange"),
            salary_currency="USD",
            source="usajobs",
            posted_at=data.get("PublicationStartDate", datetime.now().strftime("%Y-%m-%d")),
            url=data.get("PositionURI", ""),
            tags=[data.get("JobCategory", [{}])[0].get("Name")],
            description=self._clean_description(data.get("UserArea", {}).get("Details", {}).get("JobSummary", ""))
        )

    def _normalize_themuse_job(self, data: Dict[str, Any]) -> Job:
        """Normalize The Muse job data to our Job model."""
        job_id = f"themuse_{data.get('id', hashlib.md5(data.get('contents', '').encode()).hexdigest()[:8])}"
        
        locations = data.get("locations", [])
        location_str = locations[0]['name'] if locations else "Remote"

        return Job(
            id=job_id,
            title=data.get("name", ""),
            company=data.get("company", {}).get("name", ""),
            location=location_str,
            candidate_location_requirement=location_str,
            employment_type=data.get("type", "Full-time"),
            salary_min=None,
            salary_max=None,
            salary_currency="USD",
            source="themuse",
            posted_at=data.get("publication_date", datetime.now().strftime("%Y-%m-%d")),
            url=data.get("refs", {}).get("landing_page", ""),
            tags=[level.get("name") for level in data.get("levels", []) if level.get("name")],
            description=self._clean_description(data.get("contents", ""))
        )


    async def _search_adzuna(self, keyword: str, limit: int) -> List[Job]:
        """Search Adzuna API for jobs."""
        jobs = []
        try:
            url = "https://api.adzuna.com/v1/api/jobs/us/search/1"
            params = {
                "app_id": Config.ADZUNA_APP_ID,
                "app_key": Config.ADZUNA_APP_KEY,
                "results_per_page": limit,
                "what": keyword,
                "where": "USA",
                "content-type": "application/json"
            }
            response = await self.client.get(url, params=params)
            if response.status_code == 200:
                data = response.json()
                if "results" in data:
                    for job_data in data["results"]:
                        job = self._normalize_adzuna_job(job_data)
                        jobs.append(job)
        except Exception as e:
            print(f"Adzuna API error: {e}")
        return jobs

    async def _search_usajobs(self, keyword: str, limit: int) -> List[Job]:
        """Search USAJobs API for jobs."""
        jobs = []
        try:
            url = "https://data.usajobs.gov/api/search"
            headers = {
                "Authorization-Key": Config.USAJOBS_API_KEY,
                "User-Agent": "your-app-name"
            }
            params = {
                "Keyword": keyword,
                "ResultsPerPage": limit
            }
            response = await self.client.get(url, headers=headers, params=params)
            if response.status_code == 200:
                data = response.json()
                if "SearchResult" in data and "SearchResultItems" in data["SearchResult"]:
                    for job_data in data["SearchResult"]["SearchResultItems"]:
                        job = self._normalize_usajobs_job(job_data["MatchedObjectDescriptor"])
                        jobs.append(job)
        except Exception as e:
            print(f"USAJobs API error: {e}")
        return jobs

    def _normalize_arbeitnow_job(self, data: Dict[str, Any]) -> Job:
        """Normalize Arbeitnow job data to our Job model."""
        job_id = f"arbeitnow_{data.get('slug', hashlib.md5(data.get('url', '').encode()).hexdigest()[:8])}"
        
        tags = data.get("tags", [])
        if data.get("job_types"):
            tags.extend(data.get("job_types"))

        return Job(
            id=job_id,
            title=data.get("title", ""),
            company=data.get("company_name", ""),
            location=data.get("location", "Remote"),
            candidate_location_requirement=data.get("location", "Worldwide"),
            employment_type=", ".join(data.get("job_types", ["Full-time"])),
            salary_min=None,
            salary_max=None,
            salary_currency="USD",
            source="arbeitnow",
            posted_at=datetime.fromtimestamp(data.get("created_at", 0)).strftime("%Y-%m-%d"),
            url=data.get("url", ""),
            tags=tags,
            description=self._clean_description(data.get("description", ""))
        )
