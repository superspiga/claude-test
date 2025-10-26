"""Unified calendar manager for multiple accounts"""

from datetime import datetime, timedelta
from typing import List, Dict, Any
import pytz

from .utils.config_manager import ConfigManager
from .providers.base_provider import BaseCalendarProvider, CalendarEvent
from .providers.google_provider import GoogleCalendarProvider
from .providers.caldav_provider import CalDAVProvider


class MultiAccountCalendarManager:
    """Manages calendars from multiple accounts"""

    def __init__(self, config_path: str = "config.yaml"):
        """
        Initialize multi-account calendar manager

        Args:
            config_path: Path to configuration file
        """
        self.config_manager = ConfigManager(config_path)
        self.providers: List[BaseCalendarProvider] = []
        self._initialize_providers()

    def _initialize_providers(self):
        """Initialize calendar providers for all enabled accounts"""
        accounts = self.config_manager.get_enabled_accounts()

        for account in accounts:
            account_type = account.get('type', '').lower()
            account_name = account.get('name', 'Unknown')

            try:
                if account_type == 'google':
                    provider = GoogleCalendarProvider(account)
                elif account_type == 'caldav':
                    provider = CalDAVProvider(account, self.config_manager)
                else:
                    print(f"Warning: Unknown account type '{account_type}' for account '{account_name}'")
                    continue

                # Authenticate
                if provider.authenticate():
                    self.providers.append(provider)
                    print(f"✓ Authenticated: {account_name}")
                else:
                    print(f"✗ Failed to authenticate: {account_name}")

            except Exception as e:
                print(f"✗ Error initializing {account_name}: {str(e)}")

    def get_all_events(
        self,
        days_past: int = None,
        days_future: int = None,
        start_date: datetime = None,
        end_date: datetime = None,
    ) -> List[CalendarEvent]:
        """
        Get events from all accounts

        Args:
            days_past: Number of days in the past to fetch (default from config)
            days_future: Number of days in the future to fetch (default from config)
            start_date: Custom start date (overrides days_past)
            end_date: Custom end date (overrides days_future)

        Returns:
            List of CalendarEvent objects from all accounts
        """
        # Determine date range
        if start_date is None or end_date is None:
            if days_past is None and days_future is None:
                days_range = self.config_manager.get_days_range()
                days_past = days_range
                days_future = days_range

            now = datetime.now(pytz.UTC)

            if start_date is None:
                start_date = now - timedelta(days=days_past or 0)
            if end_date is None:
                end_date = now + timedelta(days=days_future or 0)

        # Fetch events from all providers
        all_events = []

        for provider in self.providers:
            try:
                events = provider.get_events(start_date, end_date)
                all_events.extend(events)
            except Exception as e:
                print(f"Error fetching events from {provider.account_name}: {str(e)}")

        # Sort by start time
        all_events.sort(key=lambda e: e.start)

        return all_events

    def get_events_by_account(self, account_name: str, start_date: datetime, end_date: datetime) -> List[CalendarEvent]:
        """Get events from specific account"""
        provider = self._get_provider_by_name(account_name)
        if not provider:
            raise ValueError(f"Account '{account_name}' not found or not authenticated")

        return provider.get_events(start_date, end_date)

    def create_event(
        self,
        account_name: str,
        summary: str,
        start: datetime,
        end: datetime,
        description: str = "",
        location: str = "",
        calendar_id: str = None,
    ) -> CalendarEvent:
        """
        Create event in specific account

        Args:
            account_name: Name of account to create event in
            summary: Event title
            start: Event start time
            end: Event end time
            description: Event description
            location: Event location
            calendar_id: Target calendar ID (optional)

        Returns:
            Created CalendarEvent object
        """
        provider = self._get_provider_by_name(account_name)
        if not provider:
            raise ValueError(f"Account '{account_name}' not found or not authenticated")

        return provider.create_event(
            summary=summary,
            start=start,
            end=end,
            description=description,
            location=location,
            calendar_id=calendar_id,
        )

    def update_event(
        self,
        account_name: str,
        event_id: str,
        summary: str = None,
        start: datetime = None,
        end: datetime = None,
        description: str = None,
        location: str = None,
    ) -> CalendarEvent:
        """Update event in specific account"""
        provider = self._get_provider_by_name(account_name)
        if not provider:
            raise ValueError(f"Account '{account_name}' not found or not authenticated")

        return provider.update_event(
            event_id=event_id,
            summary=summary,
            start=start,
            end=end,
            description=description,
            location=location,
        )

    def delete_event(self, account_name: str, event_id: str) -> bool:
        """Delete event from specific account"""
        provider = self._get_provider_by_name(account_name)
        if not provider:
            raise ValueError(f"Account '{account_name}' not found or not authenticated")

        return provider.delete_event(event_id)

    def get_all_calendars(self) -> Dict[str, List[Dict[str, str]]]:
        """Get calendars from all accounts"""
        all_calendars = {}

        for provider in self.providers:
            try:
                calendars = provider.get_calendars()
                all_calendars[provider.account_name] = calendars
            except Exception as e:
                print(f"Error getting calendars from {provider.account_name}: {str(e)}")
                all_calendars[provider.account_name] = []

        return all_calendars

    def get_provider_by_name(self, account_name: str) -> BaseCalendarProvider:
        """Get provider instance by account name (public method)"""
        return self._get_provider_by_name(account_name)

    def _get_provider_by_name(self, account_name: str) -> BaseCalendarProvider:
        """Get provider instance by account name"""
        for provider in self.providers:
            if provider.account_name == account_name:
                return provider
        return None

    def get_account_names(self) -> List[str]:
        """Get list of authenticated account names"""
        return [provider.account_name for provider in self.providers]

    def search_events(self, query: str, start_date: datetime = None, end_date: datetime = None) -> List[CalendarEvent]:
        """
        Search events across all accounts

        Args:
            query: Search query (searches in summary, description, location)
            start_date: Optional start date filter
            end_date: Optional end date filter

        Returns:
            List of matching CalendarEvent objects
        """
        # Get all events
        all_events = self.get_all_events(start_date=start_date, end_date=end_date)

        # Filter by query
        query_lower = query.lower()
        matching_events = []

        for event in all_events:
            if (query_lower in event.summary.lower() or
                query_lower in event.description.lower() or
                query_lower in event.location.lower()):
                matching_events.append(event)

        return matching_events
