import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", 8000))
    
    LINKEDIN_COOKIE: str = os.getenv("LINKEDIN_COOKIE", "")
    LINKEDIN_CSRF: str = os.getenv("LINKEDIN_CSRF", "")
    LINKEDIN_USER_AGENT: str = os.getenv("LINKEDIN_USER_AGENT", "")

    def validate_credentials(self) -> None:
        if not self.LINKEDIN_COOKIE or not self.LINKEDIN_CSRF:
            raise ValueError(
                "Missing credentials. Please set LINKEDIN_COOKIE and LINKEDIN_CSRF in .env"
            )

settings = Settings()