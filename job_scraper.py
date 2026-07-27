"""
Job Scraper: Fetches jobs from multiple platforms
"""

import requests
from bs4 import BeautifulSoup
from datetime import datetime
import time
import json

class JobScraper:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        self.timeout = 10
        self.jobs = []
    
    def scrape_naukri(self):
        """Scrape jobs from Naukri.com"""
        try:
            print("🔍 Scraping Naukri.com...")
            
            # Naukri search URL for Application Developer, 4-7 years
            url = "https://www.naukri.com/search?keyword=android%20developer&experience=4,7&location=India"
            
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find job listings
            job_cards = soup.find_all('article', class_='jobTuple')[:10]  # Top 10 jobs
            
            for card in job_cards:
                try:
                    job_link = card.find('a', class_='title')
                    if not job_link:
                        continue
                    
                    title = job_link.text.strip()
                    job_url = job_link.get('href', '')
                    
                    company = card.find('a', class_='companyName')
                    company_name = company.text.strip() if company else "N/A"
                    
                    location = card.find('span', class_='location')
                    location_text = location.text.strip() if location else "N/A"
                    
                    salary = card.find('span', class_='salary')
                    salary_text = salary.text.strip() if salary else "Not mentioned"
                    
                    # Get full job description
                    job_desc = self.get_naukri_description(job_url)
                    
                    self.jobs.append({
                        'title': title,
                        'company': company_name,
                        'location': location_text,
                        'salary': salary_text,
                        'url': job_url,
                        'description': job_desc,
                        'source': 'Naukri.com',
                        'posted_date': datetime.now().strftime('%Y-%m-%d')
                    })
                    
                    time.sleep(0.5)  # Be respectful to server
                except Exception as e:
                    print(f"⚠️ Error parsing Naukri job: {e}")
                    continue
            
            print(f"✅ Found {len([j for j in self.jobs if j['source'] == 'Naukri.com'])} jobs on Naukri")
        except Exception as e:
            print(f"❌ Error scraping Naukri: {e}")
    
    def get_naukri_description(self, job_url):
        """Fetch full job description from Naukri"""
        try:
            if not job_url:
                return ""
            
            response = requests.get(job_url, headers=self.headers, timeout=self.timeout)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            job_desc = soup.find('div', class_='dummyDiv')
            if job_desc:
                return job_desc.get_text(separator=' ')[:2000]  # Limit to 2000 chars
            
            return ""
        except:
            return ""
    
    def scrape_indeed(self):
        """Scrape jobs from Indeed.com"""
        try:
            print("🔍 Scraping Indeed.com...")
            
            url = "https://in.indeed.com/jobs?q=android+developer&l=India&exploreCountry=true"
            
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            job_cards = soup.find_all('div', class_='job_seen_beacon')[:10]
            
            for card in job_cards:
                try:
                    title_elem = card.find('h2', class_='jobTitle')
                    if not title_elem:
                        continue
                    
                    title = title_elem.get_text(strip=True)
                    
                    job_link = title_elem.find('a')
                    job_url = "https://in.indeed.com" + job_link.get('href', '') if job_link else ""
                    
                    company = card.find('span', class_='companyName')
                    company_name = company.get_text(strip=True) if company else "N/A"
                    
                    location = card.find('div', class_='companyLocation')
                    location_text = location.get_text(strip=True) if location else "N/A"
                    
                    snippet = card.find('div', class_='job-snippet')
                    description = snippet.get_text(separator=' ')[:1000] if snippet else ""
                    
                    self.jobs.append({
                        'title': title,
                        'company': company_name,
                        'location': location_text,
                        'salary': 'N/A',
                        'url': job_url,
                        'description': description,
                        'source': 'Indeed',
                        'posted_date': datetime.now().strftime('%Y-%m-%d')
                    })
                    
                    time.sleep(0.5)
                except Exception as e:
                    print(f"⚠️ Error parsing Indeed job: {e}")
                    continue
            
            print(f"✅ Found {len([j for j in self.jobs if j['source'] == 'Indeed'])} jobs on Indeed")
        except Exception as e:
            print(f"❌ Error scraping Indeed: {e}")
    
    def scrape_monster(self):
        """Scrape jobs from Monster.com"""
        try:
            print("🔍 Scraping Monster.com...")
            
            url = "https://www.monsterindia.com/jobs/search?query=android%20developer&where=India&jobType=all"
            
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            job_cards = soup.find_all('div', class_='job-result')[:10]
            
            for card in job_cards:
                try:
                    title_elem = card.find('a', class_='job-title')
                    if not title_elem:
                        continue
                    
                    title = title_elem.get_text(strip=True)
                    job_url = title_elem.get('href', '')
                    
                    company = card.find('a', class_='job-company')
                    company_name = company.get_text(strip=True) if company else "N/A"
                    
                    location = card.find('span', class_='job-location')
                    location_text = location.get_text(strip=True) if location else "N/A"
                    
                    description = card.find('p', class_='job-desc')
                    desc_text = description.get_text(separator=' ')[:1000] if description else ""
                    
                    self.jobs.append({
                        'title': title,
                        'company': company_name,
                        'location': location_text,
                        'salary': 'N/A',
                        'url': job_url,
                        'description': desc_text,
                        'source': 'Monster',
                        'posted_date': datetime.now().strftime('%Y-%m-%d')
                    })
                    
                    time.sleep(0.5)
                except Exception as e:
                    print(f"⚠️ Error parsing Monster job: {e}")
                    continue
            
            print(f"✅ Found {len([j for j in self.jobs if j['source'] == 'Monster'])} jobs on Monster")
        except Exception as e:
            print(f"❌ Error scraping Monster: {e}")
    
    def scrape_instahyre(self):
        """Scrape jobs from Instahyre.com"""
        try:
            print("🔍 Scraping Instahyre.com...")
            
            url = "https://www.instahyre.com/search/?q=android%20developer&exp=4,7&location=india"
            
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Instahyre uses different structure - look for job containers
            job_cards = soup.find_all('div', class_='job-card')[:10]
            
            if not job_cards:
                print("⚠️ Could not find jobs on Instahyre (page structure may have changed)")
                return
            
            for card in job_cards:
                try:
                    title_elem = card.find('h2')
                    if not title_elem:
                        continue
                    
                    title = title_elem.get_text(strip=True)
                    
                    company = card.find('span', class_='company-name')
                    company_name = company.get_text(strip=True) if company else "N/A"
                    
                    location = card.find('span', class_='location')
                    location_text = location.get_text(strip=True) if location else "N/A"
                    
                    job_link = card.find('a')
                    job_url = job_link.get('href', '') if job_link else ""
                    
                    description = card.find('p')
                    desc_text = description.get_text(separator=' ')[:1000] if description else ""
                    
                    self.jobs.append({
                        'title': title,
                        'company': company_name,
                        'location': location_text,
                        'salary': 'N/A',
                        'url': job_url,
                        'description': desc_text,
                        'source': 'Instahyre',
                        'posted_date': datetime.now().strftime('%Y-%m-%d')
                    })
                    
                    time.sleep(0.5)
                except Exception as e:
                    print(f"⚠️ Error parsing Instahyre job: {e}")
                    continue
            
            print(f"✅ Found {len([j for j in self.jobs if j['source'] == 'Instahyre'])} jobs on Instahyre")
        except Exception as e:
            print(f"❌ Error scraping Instahyre: {e}")
    
    def scrape_linkedin_search(self):
        """
        Note: LinkedIn requires authentication and has anti-scraping measures.
        This provides a search URL instead. User must click manually or use authenticated API.
        """
        try:
            print("📌 LinkedIn (search links only)...")
            
            # Create LinkedIn search URL
            url = "https://www.linkedin.com/jobs/search/?keywords=android%20developer&location=India&distance=25&geoId=102713980"
            
            self.jobs.append({
                'title': '[LinkedIn] Android Developer (4-7 yrs)',
                'company': 'Multiple Companies',
                'location': 'India',
                'salary': 'Varies',
                'url': url,
                'description': 'Open LinkedIn search in browser to see all matching jobs',
                'source': 'LinkedIn',
                'posted_date': datetime.now().strftime('%Y-%m-%d')
            })
            
            print("✅ LinkedIn search URL added")
        except Exception as e:
            print(f"❌ Error with LinkedIn: {e}")
    
    def scrape_ziprecruiter(self):
        """Scrape jobs from ZipRecruiter"""
        try:
            print("🔍 Scraping ZipRecruiter.com...")
            
            url = "https://www.ziprecruiter.com/Jobs/Android-Developer?location=India"
            
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # ZipRecruiter structure
            job_cards = soup.find_all('div', class_='job_result')[:10]
            
            for card in job_cards:
                try:
                    title_elem = card.find('a', class_='job_title')
                    if not title_elem:
                        continue
                    
                    title = title_elem.get_text(strip=True)
                    job_url = title_elem.get('href', '')
                    
                    company = card.find('a', class_='company')
                    company_name = company.get_text(strip=True) if company else "N/A"
                    
                    location = card.find('span', class_='job_location')
                    location_text = location.get_text(strip=True) if location else "N/A"
                    
                    description = card.find('p', class_='job_snippet')
                    desc_text = description.get_text(separator=' ')[:1000] if description else ""
                    
                    self.jobs.append({
                        'title': title,
                        'company': company_name,
                        'location': location_text,
                        'salary': 'N/A',
                        'url': job_url,
                        'description': desc_text,
                        'source': 'ZipRecruiter',
                        'posted_date': datetime.now().strftime('%Y-%m-%d')
                    })
                    
                    time.sleep(0.5)
                except Exception as e:
                    print(f"⚠️ Error parsing ZipRecruiter job: {e}")
                    continue
            
            print(f"✅ Found {len([j for j in self.jobs if j['source'] == 'ZipRecruiter'])} jobs on ZipRecruiter")
        except Exception as e:
            print(f"❌ Error scraping ZipRecruiter: {e}")
    
    def scrape_all(self):
        """Scrape from all enabled platforms"""
        self.jobs = []  # Reset jobs list
        
        print("\n" + "="*50)
        print("🚀 STARTING JOB SEARCH ACROSS ALL PLATFORMS")
        print("="*50 + "\n")
        
        self.scrape_naukri()
        self.scrape_indeed()
        self.scrape_monster()
        self.scrape_instahyre()
        self.scrape_ziprecruiter()
        self.scrape_linkedin_search()
        
        print("\n" + "="*50)
        print(f"✅ TOTAL JOBS FOUND: {len(self.jobs)}")
        print("="*50 + "\n")
        
        return self.jobs
    
    def get_jobs(self):
        """Return scraped jobs"""
        return self.jobs
