import urllib.parse
from playwright.sync_api import sync_playwright

def search_jobs(location, radius, keywords):
    """
    Scrapes job listings based on location, radius, and keywords.
    Uses LinkedIn Jobs for this example because Indeed blocks headless browsers with Cloudflare.
    """
    jobs = []
    
    with sync_playwright() as p:
        # Launch browser in headless mode
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36'
        )
        page = context.new_page()
        
        url = f"https://www.linkedin.com/jobs/search/?keywords={urllib.parse.quote(keywords)}&location={urllib.parse.quote(location)}&distance={radius}"
        
        try:
            page.goto(url, timeout=60000)
            
            # Wait for job cards to load
            page.wait_for_selector('.base-card', timeout=15000)
            
            # Extract job details
            job_cards = page.locator('.base-card')
            count = job_cards.count()
            
            for i in range(count):
                card = job_cards.nth(i)
                
                try:
                    title_elem = card.locator('.base-search-card__title')
                    title = title_elem.inner_text().strip() if title_elem.count() > 0 else "Unknown Title"
                    
                    company_elem = card.locator('.base-search-card__subtitle')
                    company = company_elem.inner_text().strip() if company_elem.count() > 0 else "Unknown Company"
                    
                    location_elem = card.locator('.job-search-card__location')
                    job_location = location_elem.inner_text().strip() if location_elem.count() > 0 else "Unknown Location"
                    
                    link_elem = card.locator('a.base-card__full-link')
                    link = link_elem.get_attribute('href') if link_elem.count() > 0 else url
                    
                    jobs.append({
                        'title': title,
                        'company': company,
                        'location': job_location,
                        'link': link.split('?')[0] if link else url
                    })
                except Exception as e:
                    print(f"Error parsing a job card: {e}")
                    continue
                
                if len(jobs) >= 10:  # Limit to top 10 matches
                    break
        except Exception as e:
            print(f"Error during scraping: {e}")
            
        browser.close()
        
    return jobs

if __name__ == "__main__":
    # Test the scraper
    results = search_jobs("Hanford, California", "25", "IT Technician")
    for r in results:
        print(r)
