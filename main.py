"""
FastAPI backend for Remote USA Job Search Engine.

This application provides:
- Web UI for searching remote USA jobs
- REST API endpoints for job search
- CSV export functionality
- 24/7 automated job collection
"""
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from contextlib import asynccontextmanager
import os

from models.job import JobSearchRequest, JobSearchResponse
from services.scheduler_service import SchedulerService
from services.csv_service import save_jobs_to_csv, save_final_output_to_csv
from utils.deduplicator import deduplicate_jobs
from config import Config


# Global scheduler instance
scheduler_service = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events.
    """
    global scheduler_service
    
    # Startup
    print("\n" + "="*60)
    print("Starting Remote USA Job Search Engine")
    print("="*60 + "\n")
    
    # Initialize and start scheduler
    scheduler_service = SchedulerService()
    scheduler_service.start()
    
    yield
    
    # Shutdown
    print("\n" + "="*60)
    print("Shutting down Remote USA Job Search Engine")
    print("="*60 + "\n")
    
    if scheduler_service:
        scheduler_service.stop()
        await scheduler_service.job_search_service.close()


# Create FastAPI app
app = FastAPI(
    title="Remote USA Job Search Engine",
    description="Search and collect remote USA jobs from multiple sources",
    version="1.0.0",
    lifespan=lifespan
)


# Mount static files (CSS, JS, images)
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
async def serve_home():
    """
    Serve the main web UI.
    """
    return FileResponse("static/index.html")


@app.post("/api/search", response_model=JobSearchResponse)
async def search_jobs(request: JobSearchRequest):
    """
    Search for remote USA jobs by keywords.
    
    Args:
        request: JobSearchRequest with keywords and optional limit
        
    Returns:
        JobSearchResponse with jobs and statistics
    """
    try:
        # Run manual collection with user-provided keywords
        result = await scheduler_service.run_manual_collection(
            request.keywords,
            request.limit,
            request.max_hours_old
        )
        
        # Print job titles and companies
        print("\n--- Job Search Results ---")
        if result["jobs"]:
            for job in result["jobs"]:
                print(f"- {job.title} at {job.company}")
        else:
            print("No jobs found.")
        print("------------------------\n")

        return JobSearchResponse(
            total_jobs=result["total_jobs"],
            unique_jobs=result["unique_jobs"],
            jobs=result["jobs"],
            breakdown=result["breakdown"]
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error searching jobs: {str(e)}")


@app.get("/api/jobs/recent")
async def get_recent_jobs():
    """
    Get recently collected jobs from the latest CSV file.
    
    Returns:
        List of jobs from the most recent CSV file
    """
    try:
        # Find the most recent CSV file in output directory
        csv_files = [f for f in os.listdir(Config.OUTPUT_DIR) if f.endswith('.csv')]
        
        if not csv_files:
            return JSONResponse(
                content={"message": "No jobs collected yet", "jobs": []},
                status_code=200
            )
        
        # Sort by filename (which includes date) to get most recent
        csv_files.sort(reverse=True)
        latest_csv = os.path.join(Config.OUTPUT_DIR, csv_files[0])
        
        # Read jobs from CSV
        from services.csv_service import read_jobs_from_csv
        jobs = read_jobs_from_csv(latest_csv)
        
        return {
            "csv_file": csv_files[0],
            "job_count": len(jobs),
            "jobs": [job.dict() for job in jobs]
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading recent jobs: {str(e)}")


@app.get("/api/export/csv/{filename}")
async def download_csv(filename: str):
    """
    Download a specific CSV file.
    
    Args:
        filename: Name of the CSV file to download
        
    Returns:
        CSV file as download
    """
    filepath = os.path.join(Config.OUTPUT_DIR, filename)
    
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="CSV file not found")
    
    return FileResponse(
        filepath,
        media_type="text/csv",
        filename=filename
    )


@app.get("/api/csv/list")
async def list_csv_files():
    """
    List all available CSV files.
    
    Returns:
        List of CSV filenames with metadata
    """
    try:
        csv_files = [f for f in os.listdir(Config.OUTPUT_DIR) if f.endswith('.csv')]
        csv_files.sort(reverse=True)  # Most recent first
        
        files_info = []
        for filename in csv_files:
            filepath = os.path.join(Config.OUTPUT_DIR, filename)
            file_size = os.path.getsize(filepath)
            
            files_info.append({
                "filename": filename,
                "size_bytes": file_size,
                "size_kb": round(file_size / 1024, 2)
            })
        
        return {"csv_files": files_info}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing CSV files: {str(e)}")


@app.get("/api/health")
async def health_check():
    """
    Health check endpoint.
    """
    return {
        "status": "healthy",
        "scheduler_enabled": Config.SCHEDULER_ENABLED,
        "scheduler_time": f"{Config.SCHEDULER_HOUR:02d}:{Config.SCHEDULER_MINUTE:02d}"
    }

@app.post("/api/download-csv")
async def download_csv_from_data(data: dict):
    """
    Accepts a dictionary of data and saves it to a CSV file.

    This endpoint is designed to be called from the frontend to trigger a
    CSV download. It takes a dictionary of data, saves it to a CSV file,
    and returns the path to the file.

    Args:
        data (dict): A dictionary of data to be saved to a CSV file.

    Returns:
        JSONResponse: A JSON response containing the path to the created CSV file.
    """

    try:
        # Extract keywords or use a default
        keywords = data.get("jobTitle", "job").split()
        
        # Call the new CSV service function
        filepath = save_final_output_to_csv(data, keywords)
        
        # Return the path to the file
        return JSONResponse(
            content={"filepath": filepath},
            status_code=200
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating CSV file: {str(e)}")



if __name__ == "__main__":
    import uvicorn
    
    print("\n" + "="*60)
    print("Remote USA Job Search Engine")
    print("="*60)
    print("\nStarting server at http://localhost:8000")
    print("Press Ctrl+C to stop\n")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8001,
        reload=True
    )
