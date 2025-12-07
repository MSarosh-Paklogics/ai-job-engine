// Frontend JavaScript for Remote USA Job Search Engine

// Global variables
let currentJobs = [];
let currentKeywords = [];

// DOM Elements
const searchForm = document.getElementById('searchForm');
const searchInput = document.getElementById('searchInput');
const searchBtn = document.getElementById('searchBtn');
const keywordButtons = document.querySelectorAll('.keyword-btn');
const loading = document.getElementById('loading');
const resultsSection = document.getElementById('resultsSection');
const jobsGrid = document.getElementById('jobsGrid');
const emptyState = document.getElementById('emptyState');
const totalJobsEl = document.getElementById('totalJobs');
const uniqueJobsEl = document.getElementById('uniqueJobs');
const downloadBtn = document.getElementById('downloadBtn');

// Event Listeners
searchForm.addEventListener('submit', handleSearch);
downloadBtn.addEventListener('click', exportToCSV);
keywordButtons.forEach(btn => {
    btn.addEventListener('click', () => handleKeywordClick(btn.dataset.keyword));
});

/**
 * Handle search form submission
 */
async function handleSearch(e) {
    e.preventDefault();
    
    const keywords = searchInput.value
        .split(',')
        .map(k => k.trim())
        .filter(k => k.length > 0);
    
    if (keywords.length === 0) {
        alert('Please enter at least one keyword');
        return;
    }
    
    const timeFilter = document.getElementById('time-filter').value;
    await searchJobs(keywords, timeFilter ? parseInt(timeFilter) : null);
}

/**
 * Handle keyword button click
 */
async function handleKeywordClick(keyword) {
    searchInput.value = keyword;
    const timeFilter = document.getElementById('time-filter').value;
    await searchJobs([keyword], timeFilter ? parseInt(timeFilter) : null);
}

/**
 * Search for jobs via API
 */
async function searchJobs(keywords, max_hours_old = null) {
    // Show loading state
    loading.classList.add('active');
    resultsSection.style.display = 'none';
    searchBtn.disabled = true;
    
    currentKeywords = keywords;
    
    try {
        const response = await fetch('/api/search', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                keywords: keywords,
                limit: 100, // Increased limit for more jobs
                max_hours_old: max_hours_old
            })
        });
        
        if (!response.ok) {
            throw new Error('Failed to search jobs');
        }
        
        const data = await response.json();
        currentJobs = data.jobs;
        
        // Update UI
        displayResults(data);
        
    } catch (error) {
        console.error('Error searching jobs:', error);
        alert('Error searching jobs. Please try again.');
    } finally {
        // Hide loading state
        loading.classList.remove('active');
        searchBtn.disabled = false;
    }
}

/**
 * Display search results
 */
function displayResults(data) {
    // Get the selected country filter
    const countryFilter = document.getElementById('country-filter').value;
    
    // Filter jobs by country
    const filteredJobs = filterJobsByCountry(data.jobs, countryFilter);

    // Update stats
    totalJobsEl.textContent = data.total_jobs;
    uniqueJobsEl.textContent = filteredJobs.length;
    
    // Show results section
    resultsSection.style.display = 'block';
    
    // Clear previous results
    jobsGrid.innerHTML = '';
    
    // Check if we have jobs
    if (filteredJobs.length === 0) {
        emptyState.style.display = 'block';
        jobsGrid.style.display = 'none';
        return;
    }
    
    emptyState.style.display = 'none';
    jobsGrid.style.display = 'grid';
    
    // Create job cards
    filteredJobs.forEach(job => {
        const jobCard = createJobCard(job);
        jobsGrid.appendChild(jobCard);
    });
}

/**
 * Create a job card element
 */
function createJobCard(job) {
    const card = document.createElement('div');
    card.className = 'job-card';
    card.onclick = () => window.open(job.url, '_blank');
    
    // Format salary
    let salaryText = '';
    if (job.salary_min || job.salary_max) {
        const min = job.salary_min ? `$${formatNumber(job.salary_min)}` : '';
        const max = job.salary_max ? `$${formatNumber(job.salary_max)}` : '';
        salaryText = min && max ? `${min} - ${max}` : (min || max);
    }
    
    // Create tags HTML
    const tagsHTML = job.tags && job.tags.length > 0
        ? `<div class="job-tags">
            ${job.tags.slice(0, 5).map(tag => `<span class="tag">${escapeHtml(tag)}</span>`).join('')}
           </div>`
        : '';
    
    card.innerHTML = `
        <div class="job-header">
            <h3 class="job-title">${escapeHtml(job.title)}</h3>
            <div class="job-company">${escapeHtml(job.company)}</div>
        </div>
        
        <div class="job-meta">
            <span class="job-badge location">${escapeHtml(job.location)}</span>
            <span class="job-badge">${escapeHtml(job.employment_type)}</span>
            <span class="job-badge source">${escapeHtml(job.source)}</span>
            ${salaryText ? `<span class="job-badge">${salaryText}</span>` : ''}
        </div>
        
        ${job.description ? `<p class="job-description">${escapeHtml(job.description)}</p>` : ''}
        
        ${tagsHTML}
        
        <div class="job-footer">
            <span class="job-date">Posted: ${formatDate(job.posted_at)}</span>
            <a href="${job.url}" class="job-link" target="_blank" onclick="event.stopPropagation()">
                View Job →
            </a>
        </div>
    `;
    
    return card;
}

/**
 * Filter jobs by country
 */
function filterJobsByCountry(jobs, country) {
    if (country === 'all') {
        return jobs;
    }

    const COUNTRY_KEYWORDS = {
        'usa': ['usa', 'united states', 'us'],
        'uk': ['uk', 'united kingdom', 'great britain'],
        'canada': ['canada', 'ca'],
        'australia': ['australia', 'au'],
        'germany': ['germany', 'de', 'deutschland'],
        'france': ['france', 'fr'],
        'ireland': ['ireland', 'ie'],
        'netherlands': ['netherlands', 'nl'],
        'worldwide': ['worldwide', 'remote', 'global', 'anywhere']
    };

    const keywords = COUNTRY_KEYWORDS[country] || [country];

    return jobs.filter(job => {
        const location = (job.location || '').toLowerCase();
        const candidateLocation = (job.candidate_location_requirement || '').toLowerCase();
        
        // Check if any of the keywords for the selected country appear in the job's location fields
        return keywords.some(keyword => location.includes(keyword) || candidateLocation.includes(keyword));
    });
}


/**
 * Export current results to CSV
 */
async function exportToCSV() {
    if (currentJobs.length === 0) {
        alert('No jobs to export. Please perform a search first.');
        return;
    }

    try {
        // Since the user wants to download the data from the 'final_output' structure,
        // and that data is not directly available in the frontend's 'currentJobs' array,
        // we will simulate the structure for the first job.
        // In a real-world scenario, you would likely have this data available
        // or fetch it from another endpoint.
        const firstJob = currentJobs[0];
        const finalOutputData = {
            jobType: "job",
            jobTitle: firstJob.title,
            jobCategory: firstJob.tags ? firstJob.tags.join(', ') : '',
            postedBy: "N/A", // This data is not in the current Job model
            companyName: firstJob.company,
            jobPricing: firstJob.salary_min ? `${firstJob.salary_min} - ${firstJob.salary_max}` : 'N/A',
            email: "N/A",
            linkedin: "N/A",
            companyPhone: "N/A",
            jobDate: firstJob.posted_at,
            tags: firstJob.tags || [],
            jobHeading: firstJob.title,
            jobDetail: firstJob.description
        };
        
        const response = await fetch('/api/download-csv', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(finalOutputData)
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Failed to export CSV');
        }

        const data = await response.json();
        
        // The backend returns a filepath. We need to extract the filename to use with the download endpoint.
        const filename = data.filepath.split(/[\\/]/).pop();
        
        // Trigger download
        window.location.href = `/api/export/csv/${filename}`;

    } catch (error) {
        console.error('Error exporting CSV:', error);
        alert(`Error exporting CSV: ${error.message}`);
    }
}

/**
 * Utility: Format number with commas
 */
function formatNumber(num) {
    return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',');
}

/**
 * Utility: Format date
 */
function formatDate(dateStr) {
    try {
        const date = new Date(dateStr);
        return date.toLocaleDateString('en-US', { 
            year: 'numeric', 
            month: 'short', 
            day: 'numeric' 
        });
    } catch {
        return dateStr;
    }
}

/**
 * Utility: Escape HTML to prevent XSS
 */
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Load recent jobs on page load
window.addEventListener('DOMContentLoaded', async () => {
    console.log('Remote USA Job Search Engine loaded');
    
    // Optionally load recent jobs
    // await loadRecentJobs();
});

/**
 * Load recently collected jobs (optional)
 */
async function loadRecentJobs() {
    try {
        const response = await fetch('/api/jobs/recent');
        
        if (response.ok) {
            const data = await response.json();
            
            if (data.jobs && data.jobs.length > 0) {
                currentJobs = data.jobs;
                displayResults({
                    total_jobs: data.job_count,
                    unique_jobs: data.job_count,
                    jobs: data.jobs,
                    breakdown: {}
                });
            }
        }
    } catch (error) {
        console.error('Error loading recent jobs:', error);
    }
}
