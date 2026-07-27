"""
Telegram Notifier: Sends formatted job alerts to Telegram
"""

import requests
import os

class TelegramNotifier:
    def __init__(self, bot_token, chat_id):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.api_url = f"https://api.telegram.org/bot{bot_token}"
    
    def send_message(self, message):
        """Send message to Telegram"""
        try:
            url = f"{self.api_url}/sendMessage"
            payload = {
                'chat_id': self.chat_id,
                'text': message,
                'parse_mode': 'HTML',
                'disable_web_page_preview': False
            }
            response = requests.post(url, json=payload, timeout=10)
            
            if response.status_code == 200:
                print("✅ Message sent to Telegram")
                return True
            else:
                print(f"❌ Failed to send message: {response.text}")
                return False
        except Exception as e:
            print(f"❌ Error sending message: {e}")
            return False
    
    def format_job_alert(self, job, ats_result):
        """Format job details with ATS score for Telegram"""
        score = ats_result['score']
        matched = ats_result['matched_keywords']
        missing = ats_result['missing_keywords']
        total = ats_result['total_keywords']
        matched_count = ats_result['matched_count']
        
        # Determine status
        if score >= 85:
            status = "🟢 <b>READY TO APPLY!</b>"
            emoji = "✅"
        elif score >= 70:
            status = "🟡 <b>UPDATE RESUME & APPLY</b>"
            emoji = "⚠️"
        else:
            status = "🔴 <b>LOW MATCH</b>"
            emoji = "❌"
        
        # Build message
        message = f"""
{emoji} <b>JOB ALERT</b>
━━━━━━━━━━━━━━━━━━━━━━━━━━

<b>{job['title']}</b>
🏢 <b>Company:</b> {job['company']}
📍 <b>Location:</b> {job['location']}
💰 <b>Salary:</b> {job['salary']}
🔗 <b>Source:</b> {job['source']}

<b>ATS SCORE: {score}%</b> {status}
━━━━━━━━━━━━━━━━━━━━━━━━━━

📊 <b>Keyword Match:</b> {matched_count}/{total}

<b>✅ Matched Keywords:</b>
"""
        
        # Add matched keywords
        if matched:
            matched_text = ", ".join(matched[:15])  # Limit to 15 to avoid message size issues
            if len(matched) > 15:
                matched_text += f", +{len(matched) - 15} more"
            message += f"<code>{matched_text}</code>\n"
        else:
            message += "<code>None</code>\n"
        
        # Add missing keywords
        if missing and score < 85:
            message += f"\n<b>❌ Missing Keywords ({len(missing)}):</b>\n"
            missing_text = ", ".join(missing[:10])  # Limit to 10
            if len(missing) > 10:
                missing_text += f", +{len(missing) - 10} more"
            message += f"<code>{missing_text}</code>\n"
            
            if score < 85:
                message += f"\n💡 <b>Recommendation:</b> Add these keywords to your resume, then apply!\n"
        
        # Add action button
        if job['url']:
            message += f"\n<a href='{job['url']}'>🔗 VIEW & APPLY ON {job['source'].upper()}</a>"
        
        message += "\n━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        
        return message
    
    def send_job_alert(self, job, ats_result):
        """Send formatted job alert"""
        message = self.format_job_alert(job, ats_result)
        return self.send_message(message)
    
    def send_summary(self, total_jobs, high_match, low_match):
        """Send summary message"""
        message = f"""
📊 <b>JOB SEARCH SUMMARY</b>
━━━━━━━━━━━━━━━━━━━━━━━

📌 <b>Total Jobs Found:</b> {total_jobs}
🟢 <b>Ready to Apply (≥85%):</b> {high_match}
🟡 <b>Update Resume (70-84%):</b> {low_match}

⏰ Search completed at {self.get_time()}

💪 Keep checking for new opportunities!
━━━━━━━━━━━━━━━━━━━━━━━━
"""
        return self.send_message(message)
    
    def send_error_alert(self, error_message):
        """Send error notification"""
        message = f"""
❌ <b>ERROR IN JOB SEARCH</b>
━━━━━━━━━━━━━━━━━━━━━━━━

{error_message}

Please check the GitHub Actions logs for details.
━━━━━━━━━━━━━━━━━━━━━━━━
"""
        return self.send_message(message)
    
    @staticmethod
    def get_time():
        """Get current time"""
        from datetime import datetime
        return datetime.now().strftime('%Y-%m-%d %H:%M:%S')
