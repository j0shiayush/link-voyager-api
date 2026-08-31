from typing import Dict, Any, List, Optional
from app.schemas.profile import (
    ProfileData,
    ExperienceItem,
    EducationItem,
    CertificationItem,
    LanguageItem,
    DateRange,
    DateDetail,
)

class VoyagerParser:
    @staticmethod
    def _parse_date(date_dict: Optional[Dict[str, Any]]) -> Optional[DateDetail]:
        if not date_dict or not isinstance(date_dict, dict):
            return None
        return DateDetail(
            year=date_dict.get("year"),
            month=date_dict.get("month"),
            day=date_dict.get("day"),
        )

    @staticmethod
    def _parse_date_range(range_dict: Optional[Dict[str, Any]]) -> Optional[DateRange]:
        if not range_dict or not isinstance(range_dict, dict):
            return None
        start = VoyagerParser._parse_date(range_dict.get("start"))
        end = VoyagerParser._parse_date(range_dict.get("end"))
        is_current = end is None and start is not None
        return DateRange(start=start, end=end, is_current=is_current)

    @staticmethod
    def _extract_image_url(vector_image_dict: Optional[Dict[str, Any]]) -> Optional[str]:
        if not vector_image_dict or not isinstance(vector_image_dict, dict):
            return None
        
        root_url = vector_image_dict.get("rootUrl") or ""
        artifacts = vector_image_dict.get("artifacts") or []
        
        if root_url and artifacts and isinstance(artifacts, list):
            largest_segment = artifacts[-1].get("fileIdentifyingUrlPathSegment", "")
            return f"{root_url}{largest_segment}"
        
        return None

    @classmethod
    def parse_profile(cls, raw_json: Dict[str, Any], vanity_name: str) -> ProfileData:
        included = raw_json.get("included") or []
        
        profile_entity = None
        experiences: List[ExperienceItem] = []
        educations: List[EducationItem] = []
        skills: List[str] = []
        certifications: List[CertificationItem] = []
        languages: List[LanguageItem] = []

        for entity in included:
            if not isinstance(entity, dict):
                continue
                
            entity_type = entity.get("$type") or ""

            # 1. Main Profile Information
            if "identity.profile.Profile" in entity_type:
                if not profile_entity or "headline" in entity:
                    profile_entity = entity

            # 2. Experience / Positions
            elif "identity.profile.Position" in entity_type:
                title = entity.get("title")
                company_name = entity.get("companyName")
                location_name = entity.get("locationName")
                description = entity.get("description")
                date_range = cls._parse_date_range(entity.get("dateRange"))
                
                company_urn = entity.get("companyUrn")
                company_url = f"https://www.linkedin.com/company/{company_urn.split(':')[-1]}" if company_urn else None

                if title or company_name:
                    experiences.append(
                        ExperienceItem(
                            title=title,
                            company_name=company_name,
                            company_linkedin_url=company_url,
                            location=location_name,
                            date_range=date_range,
                            description=description,
                        )
                    )

            # 3. Education
            elif "identity.profile.Education" in entity_type:
                school_name = entity.get("schoolName")
                degree_name = entity.get("degreeName")
                field_of_study = entity.get("fieldOfStudy")
                description = entity.get("description")
                date_range = cls._parse_date_range(entity.get("dateRange"))

                if school_name or degree_name:
                    educations.append(
                        EducationItem(
                            school_name=school_name,
                            degree_name=degree_name,
                            field_of_study=field_of_study,
                            date_range=date_range,
                            description=description,
                        )
                    )

            # 4. Skills
            elif "identity.profile.Skill" in entity_type:
                name = entity.get("name")
                if name and name not in skills:
                    skills.append(name)

            # 5. Certifications
            elif "identity.profile.Certification" in entity_type:
                name = entity.get("name")
                authority = entity.get("authority") or entity.get("issuingAuthority")
                url = entity.get("url") or entity.get("displaySourceUrl")
                license_number = entity.get("licenseNumber")
                date_range = cls._parse_date_range(entity.get("dateRange"))

                if name:
                    certifications.append(
                        CertificationItem(
                            name=name,
                            authority=authority,
                            url=url,
                            license_number=license_number,
                            date_range=date_range,
                        )
                    )

            # 6. Languages
            elif "identity.profile.Language" in entity_type:
                name = entity.get("name")
                proficiency = entity.get("proficiency")
                if name:
                    languages.append(
                        LanguageItem(name=name, proficiency=proficiency)
                    )

        first_name = profile_entity.get("firstName") if profile_entity else None
        last_name = profile_entity.get("lastName") if profile_entity else None
        full_name = f"{first_name or ''} {last_name or ''}".strip() or None
        headline = profile_entity.get("headline") if profile_entity else None
        about = (profile_entity.get("summary") or profile_entity.get("about")) if profile_entity else None
        
        location = profile_entity.get("locationName") or profile_entity.get("geoLocationName") if profile_entity else None

        # Safely parse Profile & Cover Pictures by handling nulls
        pfp_url = None
        bg_url = None
        if profile_entity:
            # Safely navigate the nested dictionaries
            profile_pic_dict = profile_entity.get("profilePicture") or {}
            display_ref_dict = profile_pic_dict.get("displayImageReference") or {}
            photo_vector = display_ref_dict.get("vectorImage")
            
            pfp_url = cls._extract_image_url(photo_vector) or profile_entity.get("pictureUrl")

            bg_pic_dict = profile_entity.get("backgroundPicture") or {}
            bg_display_ref_dict = bg_pic_dict.get("displayImageReference") or {}
            bg_vector = bg_display_ref_dict.get("vectorImage")
            
            bg_url = cls._extract_image_url(bg_vector)

        return ProfileData(
            vanity_name=vanity_name,
            profile_url=f"https://www.linkedin.com/in/{vanity_name}",
            first_name=first_name,
            last_name=last_name,
            full_name=full_name,
            headline=headline,
            location=location,
            about=about,
            profile_picture_url=pfp_url,
            background_picture_url=bg_url,
            experience=experiences,
            education=educations,
            skills=skills,
            certifications=certifications,
            languages=languages,
        )