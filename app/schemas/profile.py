from typing import List, Optional
from pydantic import BaseModel, HttpUrl, Field

class DateDetail(BaseModel):
    year: Optional[int] = None
    month: Optional[int] = None
    day: Optional[int] = None

class DateRange(BaseModel):
    start: Optional[DateDetail] = None
    end: Optional[DateDetail] = None
    is_current: bool = False

class ExperienceItem(BaseModel):
    title: Optional[str] = None
    company_name: Optional[str] = None
    company_linkedin_url: Optional[str] = None
    location: Optional[str] = None
    date_range: Optional[DateRange] = None
    description: Optional[str] = None

class EducationItem(BaseModel):
    school_name: Optional[str] = None
    degree_name: Optional[str] = None
    field_of_study: Optional[str] = None
    date_range: Optional[DateRange] = None
    description: Optional[str] = None

class CertificationItem(BaseModel):
    name: Optional[str] = None
    authority: Optional[str] = None
    url: Optional[str] = None
    license_number: Optional[str] = None
    date_range: Optional[DateRange] = None

class LanguageItem(BaseModel):
    name: str
    proficiency: Optional[str] = None

class ProfileData(BaseModel):
    vanity_name: str = Field(..., description="LinkedIn custom handle / identifier")
    profile_url: str = Field(..., description="Public LinkedIn profile URL")
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    full_name: Optional[str] = None
    headline: Optional[str] = None
    location: Optional[str] = None
    about: Optional[str] = Field(None, description="Profile summary / bio")
    profile_picture_url: Optional[str] = None
    background_picture_url: Optional[str] = None
    experience: List[ExperienceItem] = Field(default_factory=list)
    education: List[EducationItem] = Field(default_factory=list)
    skills: List[str] = Field(default_factory=list)
    certifications: List[CertificationItem] = Field(default_factory=list)
    languages: List[LanguageItem] = Field(default_factory=list)

class ProfileResponse(BaseModel):
    success: bool = True
    data: ProfileData