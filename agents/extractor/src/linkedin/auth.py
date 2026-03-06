"""LinkedIn authentication operations."""

from common.browsersession import BrowserSession
from ..model.linkedin import LinkedInCredentials


class LinkedInAuthenticator:
    """Handles LinkedIn authentication."""
    
    LOGIN_URL = "https://www.linkedin.com/login?fromSignIn=true&trk=guest_homepage-basic_nav-header-signin"
    
    def __init__(self, credentials: LinkedInCredentials):
        self.credentials = credentials
    
    def login(self, session: BrowserSession) -> None:
        """Perform LinkedIn login."""
        session.navigate(self.LOGIN_URL)
        session.fill_input('input[name="session_key"]', self.credentials.email)
        session.fill_input('input[name="session_password"]', self.credentials.password)
        session.click('button[type="submit"]')
        session.get_page().wait_for_load_state("networkidle")
