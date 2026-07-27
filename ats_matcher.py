"""
ATS Matcher: Scores job descriptions against resume using keyword matching
"""

import re
from difflib import SequenceMatcher

class ATSMatcher:
    def __init__(self, resume_text, resume_skills):
        self.resume_text = resume_text.lower()
        self.resume_skills = [s.lower() for s in resume_skills]
        
        # Define important keywords by category (what companies look for)
        self.keyword_categories = {
            'languages': ['kotlin', 'java', 'python', 'c++', 'swift', 'go', 'rust', 'javascript', 'typescript'],
            'ui_frameworks': ['jetpack compose', 'xml', 'flutter', 'react native', 'swiftui', 'jetpack', 'navigation'],
            'architecture': ['mvvm', 'clean architecture', 'solid', 'repository pattern', 'mvc', 'viper', 'mvi'],
            'networking': ['retrofit', 'okhttp', 'rest api', 'graphql', 'firebase', 'websocket', 'coroutines'],
            'database': ['room', 'sqlite', 'realm', 'firebase firestore', 'mongodb', 'datastore'],
            'testing': ['junit', 'espresso', 'mockito', 'robolectric', 'ui automator', 'turbine', 'testng'],
            'di': ['hilt', 'dagger', 'koin', 'spring', 'guice'],
            'ml_ai': ['ml kit', 'tensorflow lite', 'google ai sdk', 'gemini', 'openai', 'langchain'],
            'ci_cd': ['git', 'gitlab', 'github', 'bitbucket', 'jenkins', 'ci/cd', 'gitlab ci'],
            'payments': ['razorpay', 'stripe', 'paypal', 'square', 'upi', 'in-app billing'],
            'tools': ['android studio', 'figma', 'xcode', 'vscode', 'intellij'],
            'advanced': ['workmanager', 'datastore', 'biometric api', 'app shortcuts', 'windowmanager', 
                        'compose state', 'flow', 'livedata', 'viewmodel', 'google play console'],
            'experience': ['years', 'years of', 'yoe', '1 year', '2 years', '3 years', '4 years', '5 years', '6 years', '7 years', '8 years']
        }
    
    def extract_keywords_from_job(self, job_description):
        """Extract important keywords from job description"""
        job_text = job_description.lower()
        found_keywords = []
        
        for category, keywords in self.keyword_categories.items():
            for keyword in keywords:
                if keyword in job_text:
                    found_keywords.append(keyword)
        
        # Remove duplicates while preserving order
        return list(dict.fromkeys(found_keywords))
    
    def check_keyword_in_resume(self, keyword):
        """Check if keyword exists in resume (with fuzzy matching)"""
        keyword_lower = keyword.lower()
        
        # Exact match
        if keyword_lower in self.resume_text:
            return True
        
        # Check in skills list with fuzzy matching
        for skill in self.resume_skills:
            # Exact match in skills
            if keyword_lower == skill:
                return True
            
            # Partial match (for multi-word keywords)
            if len(keyword_lower) > 3 and keyword_lower in skill:
                return True
            
            # Fuzzy match
            similarity = SequenceMatcher(None, keyword_lower, skill).ratio()
            if similarity > 0.8:
                return True
        
        return False
    
    def calculate_ats_score(self, job_description):
        """
        Calculate ATS score (0-100)
        Returns: {
            'score': float,
            'matched_keywords': list,
            'missing_keywords': list,
            'total_keywords': int,
            'matched_count': int
        }
        """
        try:
            # Extract keywords from job description
            job_keywords = self.extract_keywords_from_job(job_description)
            
            if not job_keywords:
                # If no keywords found, it's suspicious - return low score
                return {
                    'score': 0,
                    'matched_keywords': [],
                    'missing_keywords': ['Unable to parse job description'],
                    'total_keywords': 0,
                    'matched_count': 0
                }
            
            # Check which keywords are in resume
            matched = []
            missing = []
            
            for keyword in job_keywords:
                if self.check_keyword_in_resume(keyword):
                    matched.append(keyword)
                else:
                    missing.append(keyword)
            
            # Calculate score
            total = len(job_keywords)
            matched_count = len(matched)
            score = (matched_count / total * 100) if total > 0 else 0
            
            return {
                'score': round(score, 2),
                'matched_keywords': matched,
                'missing_keywords': missing,
                'total_keywords': total,
                'matched_count': matched_count
            }
        except Exception as e:
            print(f"❌ Error calculating ATS: {e}")
            return {
                'score': 0,
                'matched_keywords': [],
                'missing_keywords': ['Error in calculation'],
                'total_keywords': 0,
                'matched_count': 0
            }
    
    def get_ats_recommendation(self, score):
        """Get recommendation based on ATS score"""
        if score >= 85:
            return "🟢 READY TO APPLY", "✅"
        elif score >= 70:
            return "🟡 UPDATE RESUME & APPLY", "⚠️"
        else:
            return "🔴 LOW MATCH - SKIP", "❌"
