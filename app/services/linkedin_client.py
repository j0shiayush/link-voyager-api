import urllib.parse
from typing import Dict, Any
from curl_cffi.requests import Session
from app.config import settings

class LinkedInClient:
    def __init__(self):
        settings.validate_credentials()
        self.base_url = "https://www.linkedin.com/voyager/api"
        self.session = Session(impersonate="chrome124")

    def _get_headers(self) -> Dict[str, str]:
        return {
            "accept": "application/vnd.linkedin.normalized+json+2.1",
            "accept-language": "en-US,en;q=0.9",
            "csrf-token": settings.LINKEDIN_CSRF,
            "cookie": settings.LINKEDIN_COOKIE,
            "user-agent": settings.LINKEDIN_USER_AGENT,
            "x-li-lang": "en_US",
            "x-restli-protocol-version": "2.0.0",
            "sec-fetch-mode": "cors",
            "sec-fetch-site": "same-origin",
        }

    def fetch_raw_profile(self, vanity_name: str) -> Dict[str, Any]:
        safe_vanity = urllib.parse.quote(vanity_name)
        
        endpoint = f"{self.base_url}/identity/dash/profiles"
        params = {
            "q": "memberIdentity",
            "memberIdentity": safe_vanity,
            "decorationId": "com.linkedin.voyager.dash.deco.identity.profile.FullProfileWithEntities-106",
        }

        response = self.session.get(
            endpoint,
            params=params,
            headers=self._get_headers(),
            allow_redirects=False,
            timeout=15.0,
        )

        if response.status_code in (301, 302, 303, 307, 308) or response.status_code >= 400:
            legacy_endpoint = f"{self.base_url}/identity/profiles/{safe_vanity}/profileView"
            response = self.session.get(
                legacy_endpoint,
                headers=self._get_headers(),
                allow_redirects=False,
                timeout=15.0
            )

        if response.status_code in (301, 302, 303, 307, 308):
            raise PermissionError("Session invalidated by LinkedIn.")
        if response.status_code in (401, 403):
            raise PermissionError("Authentication failed (401/403).")
        elif response.status_code == 404:
            raise FileNotFoundError(f"Profile '{vanity_name}' not found on LinkedIn.")
        elif response.status_code != 200:
            raise RuntimeError(f"LinkedIn API error (Status {response.status_code})")

        return response.json()