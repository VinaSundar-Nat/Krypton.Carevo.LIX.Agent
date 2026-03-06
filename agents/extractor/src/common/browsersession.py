"""Browser session abstraction for web automation."""

from abc import ABC, abstractmethod
from typing import Optional

from browserbase import Browserbase
from playwright.sync_api import sync_playwright, Page, Browser


class BrowserSession(ABC):
    """Abstract browser session interface."""
    
    @abstractmethod
    def navigate(self, url: str) -> None:
        """Navigate to URL."""
        pass
    
    @abstractmethod
    def fill_input(self, selector: str, value: str) -> None:
        """Fill input field."""
        pass
    
    @abstractmethod
    def click(self, selector: str) -> None:
        """Click element."""
        pass
    
    @abstractmethod
    def get_page(self) -> Page:
        """Get underlying page object."""
        pass
    
    @abstractmethod
    def close(self) -> None:
        """Close browser session."""
        pass


class BrowserBaseSession(BrowserSession):
    """BrowserBase implementation of browser session."""
    
    def __init__(self, api_key: str, project_id: str):
        self.api_key = api_key
        self.project_id = project_id
        self._browser: Optional[Browser] = None
        self._page: Optional[Page] = None
        self._playwright = None
    
    def __enter__(self):
        """Context manager entry."""
        self._playwright = sync_playwright().start()
        bb = Browserbase(api_key=self.api_key)
        session = bb.sessions.create(project_id=self.project_id)
        
        self._browser = self._playwright.chromium.connect_over_cdp(session.connect_url)
        self._page = self._browser.contexts[0].pages[0]
        
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
    
    def navigate(self, url: str) -> None:
        """Navigate to URL."""
        self._page.goto(url)
        self._page.wait_for_load_state("networkidle")
    
    def fill_input(self, selector: str, value: str) -> None:
        """Fill input field."""
        self._page.fill(selector, value)
    
    def click(self, selector: str) -> None:
        """Click element."""
        self._page.click(selector)
    
    def get_page(self) -> Page:
        """Get underlying page object."""
        return self._page
    
    def close(self) -> None:
        """Close browser session."""
        if self._browser:
            self._browser.close()
        if self._playwright:
            self._playwright.stop()
