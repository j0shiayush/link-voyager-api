import logging
from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel, HttpUrl

from app.schemas.profile import ProfileResponse
from app.services.linkedin_client import LinkedInClient
from app.services.parser import VoyagerParser
from app.utils.validator import extract_vanity_name

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["LinkedIn Profile"])

class ProfileRequest(BaseModel):
    url: str

    model_config = {
        "json_schema_extra": {
            "example": {
                "url": "https://www.linkedin.com/in/ayush-joshi-86b06a21b/"
            }
        }
    }


def _process_profile_request(profile_url_or_identifier: str) -> ProfileResponse:
    """Helper method to validate, fetch, and parse a LinkedIn profile."""
    vanity_name = extract_vanity_name(profile_url_or_identifier)
    
    if not vanity_name:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid LinkedIn profile URL or identifier provided."
        )

    try:
        client = LinkedInClient()
        raw_data = client.fetch_raw_profile(vanity_name)
        parsed_data = VoyagerParser.parse_profile(raw_data, vanity_name=vanity_name)
        
        return ProfileResponse(success=True, data=parsed_data)

    except PermissionError as pe:
        logger.error(f"Auth error: {pe}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Upstream authentication failure. Please check backend LinkedIn session credentials."
        )
    except FileNotFoundError as fnf:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(fnf)
        )
    except Exception as exc:
        logger.error(f"Unexpected scraping failure: {exc}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch profile: {str(exc)}"
        )


@router.get(
    "/profile",
    response_model=ProfileResponse,
    summary="Fetch profile by URL query parameter",
    description="Accepts a LinkedIn profile URL or vanity username via query string and returns structured JSON.",
)
async def get_profile(
    url: str = Query(
        ...,
        description="Public LinkedIn profile URL or vanity name",
        example="https://www.linkedin.com/in/ayush-joshi-86b06a21b/"
    )
):
    return _process_profile_request(url)


@router.post(
    "/profile",
    response_model=ProfileResponse,
    summary="Fetch profile by JSON body payload",
    description="Accepts a JSON payload containing the LinkedIn profile URL and returns structured JSON.",
)
async def post_profile(payload: ProfileRequest):
    return _process_profile_request(payload.url)