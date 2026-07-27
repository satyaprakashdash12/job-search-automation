"""
Resume Parser: Extracts text from DOCX and identifies key sections
"""

from docx import Document
import re

class ResumeParser:
    def __init__(self, docx_path):
        self.docx_path = docx_path
        self.resume_text = ""
        self.skills = []
        self.experience = ""
        self.projects = ""
        self.parse_resume()
    
    def parse_resume(self):
        """Parse DOCX file and extract sections"""
        try:
            doc = Document(self.docx_path)
            
            # Extract all text
            full_text = []
            for para in doc.paragraphs:
                if para.text.strip():
                    full_text.append(para.text.strip())
            
            self.resume_text = "\n".join(full_text)
            
            # Extract skills section
            self.extract_skills()
            
            # Extract experience section
            self.extract_experience()
            
            # Extract projects section
            self.extract_projects()
            
            print("✅ Resume parsed successfully")
        except Exception as e:
            print(f"❌ Error parsing resume: {e}")
    
    def extract_skills(self):
        """Extract skills from CORE SKILLS section"""
        try:
            # Look for CORE SKILLS section
            if "CORE SKILLS" in self.resume_text:
                skills_start = self.resume_text.find("CORE SKILLS")
                skills_end = self.resume_text.find("PROFESSIONAL EXPERIENCE")
                
                if skills_start != -1 and skills_end != -1:
                    skills_section = self.resume_text[skills_start:skills_end]
                    
                    # Extract all words/phrases that look like skills
                    # Remove headers and extra formatting
                    lines = skills_section.split("\n")
                    for line in lines:
                        # Clean and split by common delimiters
                        skills_text = re.sub(r'[**•:,]', ' ', line)
                        skills_text = re.sub(r'CORE SKILLS|Languages|SDK|Architecture|Jetpack|Networking|AI|ML|Testing|Tools|CI/CD|Payments|Media', '', skills_text)
                        
                        # Extract individual skills
                        words = [w.strip() for w in skills_text.split() if len(w.strip()) > 2]
                        self.skills.extend(words)
                    
                    # Remove duplicates while preserving order
                    seen = set()
                    self.skills = [x for x in self.skills if not (x in seen or seen.add(x))]
            
            print(f"✅ Extracted {len(self.skills)} core skills")
        except Exception as e:
            print(f"⚠️ Error extracting skills: {e}")
    
    def extract_experience(self):
        """Extract experience text"""
        try:
            if "PROFESSIONAL EXPERIENCE" in self.resume_text:
                exp_start = self.resume_text.find("PROFESSIONAL EXPERIENCE")
                exp_end = self.resume_text.find("KEY PROJECTS")
                
                if exp_start != -1 and exp_end != -1:
                    self.experience = self.resume_text[exp_start:exp_end]
        except Exception as e:
            print(f"⚠️ Error extracting experience: {e}")
    
    def extract_projects(self):
        """Extract projects text"""
        try:
            if "KEY PROJECTS" in self.resume_text:
                proj_start = self.resume_text.find("KEY PROJECTS")
                proj_end = self.resume_text.find("EDUCATION")
                
                if proj_start != -1 and proj_end != -1:
                    self.projects = self.resume_text[proj_start:proj_end]
        except Exception as e:
            print(f"⚠️ Error extracting projects: {e}")
    
    def get_skills_text(self):
        """Return skills as searchable text"""
        return " ".join(self.skills).lower()
    
    def get_full_text(self):
        """Return full resume text in lowercase for comparison"""
        return self.resume_text.lower()
