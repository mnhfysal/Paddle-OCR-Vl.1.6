from abc import ABC, abstractmethod
from typing import List, Dict, Any
import re
import datetime

from app.schemas.resume import StandardResumeSchema, WorkExperience, Education, PersonalInformation

class BaseResumeParser(ABC):
    @abstractmethod
    def parse(self, ocr_results: List[Dict[str, Any]]) -> StandardResumeSchema:
        pass

class HeuristicResumeParser(BaseResumeParser):
    """
    A robust heuristic-based parser that maps OCR bounding boxes and text
    into the StandardResumeSchema.
    """
    
    SECTION_HEADERS = {
        "experience": ["experience", "employment", "career history", "work experience", "professional experience"],
        "education": ["education", "academic background", "academic qualifications"],
        "skills": ["skills", "technical skills", "core competencies", "expertise"],
        "projects": ["projects", "personal projects", "academic projects", "selected projects"],
        "certifications": ["certifications", "licenses", "courses"],
        "languages": ["languages"],
        "summary": ["profile", "summary", "professional summary", "about me"]
    }
    
    def parse(self, ocr_results: List[Dict[str, Any]]) -> StandardResumeSchema:
        # Sort results top-to-bottom, left-to-right
        ocr_results.sort(key=lambda x: (x["bbox"]["y_min"], x["bbox"]["x_min"]))
        
        resume = StandardResumeSchema()
        
        current_section = "personal_information"
        lines = []
        
        # Group into lines by similar Y (within 10 pixels)
        for item in ocr_results:
            text = item["text"].strip()
            if not text:
                continue
            
            # Check if this text is a section header
            lower_text = text.lower().strip()
            found_header = False
            for section, aliases in self.SECTION_HEADERS.items():
                if lower_text in aliases or lower_text.rstrip(':') in aliases:
                    current_section = section
                    found_header = True
                    break
            
            if found_header:
                continue
                
            # Naive text appending based on current_section
            if current_section == "personal_information":
                self._extract_personal_info(text, resume.personal_information)
            elif current_section == "summary":
                if resume.professional_summary:
                    resume.professional_summary += " " + text
                else:
                    resume.professional_summary = text
            elif current_section == "skills":
                # Splitting skills by comma or bullet
                skills = re.split(r'[,|•·]', text)
                for s in skills:
                    s = s.strip()
                    if s and s not in resume.skills:
                        resume.skills.append(s)
            elif current_section == "experience":
                self._extract_experience(text, resume.work_experience)
            elif current_section == "education":
                self._extract_education(text, resume.education)
            elif current_section == "projects":
                self._extract_project(text, resume.projects)
                
        return resume

    def _extract_personal_info(self, text: str, info: PersonalInformation):
        text_lower = text.lower()
        if "@" in text and "." in text:
            info.email = text
        elif re.search(r'[\+\(]?[1-9][0-9 \-\(\)\.]{7,}[0-9]', text):
            info.phone = text
        elif "linkedin.com" in text_lower:
            info.linkedin = text
        elif "github.com" in text_lower:
            info.github = text
        elif not info.full_name and len(text.split()) >= 2 and len(text) < 30:
            info.full_name = text
        elif not info.location:
            info.location = text # Fallback

    def _extract_experience(self, text: str, exp_list: List[WorkExperience]):
        # Very basic heuristic for experience
        # If it looks like a date range, it's a new job or belongs to the current one
        is_date = re.search(r'(20\d{2}|19\d{2}|present|current)', text.lower())
        
        if not exp_list:
            exp_list.append(WorkExperience(company=text))
            return
            
        current_exp = exp_list[-1]
        
        if text.startswith("•") or text.startswith("-"):
            current_exp.description.append(text.lstrip("•- ").strip())
        elif is_date:
            if current_exp.start_date:
                # We already have a date for this exp, must be a new job
                new_exp = WorkExperience(company=text)
                exp_list.append(new_exp)
            else:
                current_exp.start_date = text
                if "present" in text.lower() or "current" in text.lower():
                    current_exp.is_current = True
        elif not current_exp.job_title and len(text) < 40:
            current_exp.job_title = text
        elif not current_exp.company and len(text) < 40:
            current_exp.company = text
        else:
            current_exp.description.append(text)

    def _extract_education(self, text: str, edu_list: List[Education]):
        is_date = re.search(r'(20\d{2}|19\d{2}|present|current)', text.lower())
        
        if not edu_list:
            edu_list.append(Education(institution=text))
            return
            
        current_edu = edu_list[-1]
        
        if is_date:
            if current_edu.start_date:
                edu_list.append(Education(institution=text))
            else:
                current_edu.start_date = text
        elif not current_edu.degree and ("bs" in text.lower() or "ms" in text.lower() or "bachelor" in text.lower() or "master" in text.lower()):
            current_edu.degree = text
        else:
            if not current_edu.field_of_study:
                current_edu.field_of_study = text
                
    def _extract_project(self, text: str, proj_list: List[Any]):
        if not proj_list:
            from app.schemas.resume import Project
            proj_list.append(Project(name=text))
            return
            
        current_proj = proj_list[-1]
        if text.startswith("•") or text.startswith("-"):
            if not current_proj.description:
                current_proj.description = text.lstrip("•- ").strip()
            else:
                current_proj.description += " " + text.lstrip("•- ").strip()
        else:
            if len(text) < 40:
                from app.schemas.resume import Project
                proj_list.append(Project(name=text))

def get_parser() -> BaseResumeParser:
    # Factory function allowing easy switch to LLM parser in the future
    return HeuristicResumeParser()
