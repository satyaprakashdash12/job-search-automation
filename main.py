"""
Main Script: Orchestrates job scraping, ATS matching, and Telegram notifications
"""

import os
import sys
from resume_parser import ResumeParser
from ats_matcher import ATSMatcher
from job_scraper import JobScraper
from telegram_notifier import TelegramNotifier

def main():
    """Main execution function"""
    
    try:
        # Get environment variables
        telegram_bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        telegram_chat_id = os.getenv('TELEGRAM_CHAT_ID')
        resume_path = 'resumes/My_Resume.docx'  # Default path
        
        # Validate credentials
        if not telegram_bot_token or not telegram_chat_id:
            print("❌ Missing Telegram credentials in environment variables")
            sys.exit(1)
        
        print("\n" + "="*50)
        print("🚀 JOB SEARCH AUTOMATION STARTED")
        print("="*50 + "\n")
        
        # Initialize Telegram notifier
        notifier = TelegramNotifier(telegram_bot_token, telegram_chat_id)
        
        # Step 1: Parse resume
        print("📄 Step 1: Parsing your resume...")
        if not os.path.exists(resume_path):
            error_msg = f"Resume file not found at {resume_path}"
            print(f"❌ {error_msg}")
            notifier.send_error_alert(error_msg)
            sys.exit(1)
        
        resume_parser = ResumeParser(resume_path)
        resume_text = resume_parser.get_full_text()
        resume_skills = resume_parser.skills
        
        print(f"✅ Resume parsed. Found {len(resume_skills)} core skills\n")
        
        # Step 2: Initialize ATS matcher
        print("🔍 Step 2: Initializing ATS matcher...")
        ats_matcher = ATSMatcher(resume_text, resume_skills)
        print("✅ ATS matcher ready\n")
        
        # Step 3: Scrape jobs
        print("🌐 Step 3: Scraping jobs from multiple platforms...")
        scraper = JobScraper()
        jobs = scraper.scrape_all()
        
        if not jobs:
            print("⚠️ No jobs found")
            notifier.send_message("⚠️ No jobs found in this search. Try again later!")
            return
        
        # Step 4: Calculate ATS scores and send alerts
        print("\n🎯 Step 4: Calculating ATS scores and sending alerts...\n")
        
        high_match_count = 0
        low_match_count = 0
        processed_count = 0
        
        for job in jobs:
            try:
                # Skip empty descriptions
                if not job['description']:
                    print(f"⏭️ Skipping {job['title']} - No description found")
                    continue
                
                # Calculate ATS score
                ats_result = ats_matcher.calculate_ats_score(job['description'])
                score = ats_result['score']
                
                # Track counts
                if score >= 85:
                    high_match_count += 1
                elif score >= 70:
                    low_match_count += 1
                
                # Only send alerts for jobs with score >= 70%
                if score >= 70:
                    print(f"📤 Sending alert: {job['title']} ({job['source']}) - ATS: {score}%")
                    notifier.send_job_alert(job, ats_result)
                else:
                    print(f"⏭️ Skipping (low match): {job['title']} - ATS: {score}%")
                
                processed_count += 1
                
                # Add small delay to avoid Telegram rate limiting
                import time
                time.sleep(0.5)
                
            except Exception as e:
                print(f"❌ Error processing job: {e}")
                continue
        
        # Step 5: Send summary
        print("\n" + "="*50)
        print("📊 SENDING SUMMARY")
        print("="*50 + "\n")
        
        notifier.send_summary(len(jobs), high_match_count, low_match_count)
        
        print("\n" + "="*50)
        print("✅ JOB SEARCH AUTOMATION COMPLETED")
        print(f"   Total jobs found: {len(jobs)}")
        print(f"   Alerts sent: {processed_count}")
        print(f"   Ready to apply (≥85%): {high_match_count}")
        print(f"   Update resume (70-84%): {low_match_count}")
        print("="*50 + "\n")
        
    except Exception as e:
        print(f"❌ FATAL ERROR: {e}")
        try:
            notifier.send_error_alert(str(e))
        except:
            pass
        sys.exit(1)

if __name__ == "__main__":
    main()
