import urllib.parse
from playwright.sync_api import sync_playwright

def search_jobs(location, radius, keywords):
    """
    Scrapes job listings based on location, radius, and keywords.
    We will use Indeed for this example.
    """
    jobs = []
    
    with sync_playwright() as p:
        # Launch browser in headless mode
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        )
        page = context.new_page()
        
        # Format search query for Indeed
        query = urllib.parse.quote(keywords)
        loc = urllib.parse.quote(location)
        
        url = f"https://www.indeed.com/jobs?q={query}&l={loc}&radius={radius}"
        
        try:
            page.goto(url, timeout=60000)
            
            # Wait for job cards to load
            page.wait_for_selector('.job_seen_beacon', timeout=15000)
            
            # Extract job details
            job_cards = page.locator('.job_seen_beacon')
            count = job_cards.count()
            
            for i in range(count):
                card = job_cards.nth(i)
                
                try:
                    title_elem = card.locator('h2.jobTitle span[title]')
                    title = title_elem.inner_text() if title_elem.count() > 0 else card.locator('h2.jobTitle').inner_text()
                    
                    company_elem = card.locator('[data-testid="company-name"]')
                    company = company_elem.inner_text() if company_elem.count() > 0 else "Unknown Company"
                    
                    location_elem = card.locator('[data-testid="text-location"]')
                    job_location = location_elem.inner_text() if location_elem.count() > 0 else "Unknown Location"
                    
                    link_elem = card.locator('h2.jobTitle a')
                    href = link_elem.get_attribute('href')
                    link = f"https://www.indeed.com{href}" if href else url
                    
                    jobs.append({
                        'title': title,
                        'company': company,
                        'location': job_location,
                        'link': link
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
