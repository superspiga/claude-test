"""Base calendar provider interface"""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Dict, Any


class CalendarEvent:
    """Represents a calendar event"""

    def __init__(
        self,
        event_id: str,
        summary: str,
        start: datetime,
        end: datetime,
        description: str = "",
        location: str = "",
        account_name: str = "",
        calendar_name: str = "",
    ):
        self.event_id = event_id
        self.summary = summary
        self.start = start
        self.end = end
        self.description = description
        self.location = location
        self.account_name = account_name
        self.calendar_name = calendar_name

    def __repr__(self):
        return (
            f"CalendarEvent(summary='{self.summary}', "
            f"start={self.start}, end={self.end}, "
            f"account='{self.account_name}')"
        )

    def to_dict(self) -> Dict[str, Any]:
        """Convert event to dictionary"""
        return {
            'id': self.event_id,
            'summary': self.summary,
            'start': self.start.isoformat(),
            'end': self.end.isoformat(),
            'description': self.description,
            'location': self.location,
            'account': self.account_name,
            'calendar': self.calendar_name,
        }


class BaseCalendarProvider(ABC):
    """Abstract base class for calendar providers"""

    def __init__(self, account_config: Dict[str, Any]):
        """
        Initialize calendar provider

        Args:
            account_config: Account configuration dictionary
        """
        self.account_config = account_config
        self.account_name = account_config.get('name', 'Unknown')

    @abstractmethod
    def authenticate(self) -> bool:
        """
        Authenticate with the calendar service

        Returns:
            True if authentication successful, False otherwise
        """
        pass

    @abstractmethod
    def get_events(self, start_date: datetime, end_date: datetime) -> List[CalendarEvent]:
        """
        Get events within date range

        Args:
            start_date: Start of date range
            end_date: End of date range

        Returns:
            List of CalendarEvent objects
        """
        pass

    @abstractmethod
    def create_event(
        self,
        summary: str,
        start: datetime,
        end: datetime,
        description: str = "",
        location: str = "",
        calendar_id: str = None,
    ) -> CalendarEvent:
        """
        Create a new event

        Args:
            summary: Event title
            start: Event start time
            end: Event end time
            description: Event description
            location: Event location
            calendar_id: Target calendar ID (optional)

        Returns:
            Created CalendarEvent object
        """
        pass

    @abstractmethod
    def update_event(
        self,
        event_id: str,
        summary: str = None,
        start: datetime = None,
        end: datetime = None,
        description: str = None,
        location: str = None,
    ) -> CalendarEvent:
        """
        Update an existing event

        Args:
            event_id: ID of event to update
            summary: New event title (optional)
            start: New event start time (optional)
            end: New event end time (optional)
            description: New event description (optional)
            location: New event location (optional)

        Returns:
            Updated CalendarEvent object
        """
        pass

    @abstractmethod
    def delete_event(self, event_id: str) -> bool:
        """
        Delete an event

        Args:
            event_id: ID of event to delete

        Returns:
            True if deletion successful, False otherwise
        """
        pass

    @abstractmethod
    def get_calendars(self) -> List[Dict[str, str]]:
        """
        Get list of available calendars

        Returns:
            List of calendar dictionaries with 'id' and 'name' keys
        """
        pass
