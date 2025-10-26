"""CalDAV provider for generic email accounts (iCloud, Nextcloud, etc.)"""

import caldav
from datetime import datetime
from typing import List, Dict, Any
import pytz

from .base_provider import BaseCalendarProvider, CalendarEvent


class CalDAVProvider(BaseCalendarProvider):
    """CalDAV calendar provider implementation"""

    def __init__(self, account_config: Dict[str, Any], config_manager=None):
        """Initialize CalDAV provider"""
        super().__init__(account_config)
        self.client = None
        self.principal = None
        self.config_manager = config_manager

    def authenticate(self) -> bool:
        """Authenticate with CalDAV server"""
        try:
            url = self.account_config.get('url')
            username = self.account_config.get('username')
            password_env = self.account_config.get('password_env')

            if not url or not username or not password_env:
                raise ValueError(
                    f"Account '{self.account_name}': url, username, and password_env are required"
                )

            # Get password from environment
            if self.config_manager:
                password = self.config_manager.get_password(password_env)
            else:
                import os
                password = os.environ.get(password_env)
                if not password:
                    raise ValueError(f"Environment variable '{password_env}' is not set")

            # Connect to CalDAV server
            self.client = caldav.DAVClient(
                url=url,
                username=username,
                password=password
            )

            # Get principal (user)
            self.principal = self.client.principal()

            return True

        except Exception as e:
            print(f"Authentication failed for {self.account_name}: {str(e)}")
            return False

    def get_events(self, start_date: datetime, end_date: datetime) -> List[CalendarEvent]:
        """Get events from CalDAV calendar"""
        if not self.client or not self.principal:
            raise RuntimeError("Not authenticated. Call authenticate() first.")

        events_list = []

        try:
            # Get all calendars
            calendars = self.principal.calendars()

            for calendar in calendars:
                try:
                    # Search for events in date range
                    events = calendar.date_search(
                        start=start_date,
                        end=end_date,
                        expand=True
                    )

                    for event in events:
                        try:
                            # Parse iCalendar data
                            ical = event.icalendar_component

                            # Handle both VEVENT and VTODO
                            if ical.name == 'VCALENDAR':
                                for component in ical.walk():
                                    if component.name == 'VEVENT':
                                        cal_event = self._parse_vevent(
                                            component,
                                            calendar.name,
                                            event.id
                                        )
                                        if cal_event:
                                            events_list.append(cal_event)

                        except Exception as e:
                            print(f"Error parsing event: {e}")
                            continue

                except Exception as e:
                    print(f"Error accessing calendar {calendar.name}: {e}")
                    continue

        except Exception as e:
            print(f"Error fetching events from {self.account_name}: {e}")

        return events_list

    def _parse_vevent(self, vevent, calendar_name: str, event_id: str) -> CalendarEvent:
        """Parse a VEVENT component into CalendarEvent"""
        try:
            summary = str(vevent.get('SUMMARY', 'No Title'))

            # Get start and end times
            dtstart = vevent.get('DTSTART').dt
            dtend = vevent.get('DTEND')

            if dtend:
                dtend = dtend.dt
            else:
                # If no end time, use start time
                dtend = dtstart

            # Convert to datetime if date only
            if not isinstance(dtstart, datetime):
                dtstart = datetime.combine(dtstart, datetime.min.time())
                dtstart = pytz.UTC.localize(dtstart)
            elif dtstart.tzinfo is None:
                dtstart = pytz.UTC.localize(dtstart)

            if not isinstance(dtend, datetime):
                dtend = datetime.combine(dtend, datetime.min.time())
                dtend = pytz.UTC.localize(dtend)
            elif dtend.tzinfo is None:
                dtend = pytz.UTC.localize(dtend)

            description = str(vevent.get('DESCRIPTION', ''))
            location = str(vevent.get('LOCATION', ''))

            return CalendarEvent(
                event_id=event_id,
                summary=summary,
                start=dtstart,
                end=dtend,
                description=description,
                location=location,
                account_name=self.account_name,
                calendar_name=calendar_name,
            )

        except Exception as e:
            print(f"Error parsing VEVENT: {e}")
            return None

    def create_event(
        self,
        summary: str,
        start: datetime,
        end: datetime,
        description: str = "",
        location: str = "",
        calendar_id: str = None,
    ) -> CalendarEvent:
        """Create event in CalDAV calendar"""
        if not self.client or not self.principal:
            raise RuntimeError("Not authenticated. Call authenticate() first.")

        try:
            # Get calendar
            calendars = self.principal.calendars()
            if not calendars:
                raise RuntimeError("No calendars found")

            calendar = calendars[0]  # Use first calendar by default

            # Create iCalendar event
            ical_text = f"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//Calendar Manager//EN
BEGIN:VEVENT
UID:{self._generate_uid()}
DTSTAMP:{datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')}
DTSTART:{start.strftime('%Y%m%dT%H%M%SZ')}
DTEND:{end.strftime('%Y%m%dT%H%M%SZ')}
SUMMARY:{summary}
DESCRIPTION:{description}
LOCATION:{location}
END:VEVENT
END:VCALENDAR"""

            # Save event
            event = calendar.save_event(ical_text)

            return CalendarEvent(
                event_id=event.id,
                summary=summary,
                start=start,
                end=end,
                description=description,
                location=location,
                account_name=self.account_name,
                calendar_name=calendar.name,
            )

        except Exception as e:
            raise RuntimeError(f"Failed to create event: {e}")

    def update_event(
        self,
        event_id: str,
        summary: str = None,
        start: datetime = None,
        end: datetime = None,
        description: str = None,
        location: str = None,
    ) -> CalendarEvent:
        """Update event in CalDAV calendar"""
        if not self.client or not self.principal:
            raise RuntimeError("Not authenticated. Call authenticate() first.")

        try:
            # Find event
            calendars = self.principal.calendars()
            event_obj = None

            for calendar in calendars:
                try:
                    event_obj = calendar.event_by_uid(event_id)
                    if event_obj:
                        break
                except:
                    continue

            if not event_obj:
                raise RuntimeError(f"Event {event_id} not found")

            # Get current event data
            ical = event_obj.icalendar_component

            for component in ical.walk():
                if component.name == 'VEVENT':
                    if summary is not None:
                        component['SUMMARY'] = summary
                    if description is not None:
                        component['DESCRIPTION'] = description
                    if location is not None:
                        component['LOCATION'] = location
                    if start is not None:
                        component['DTSTART'].dt = start
                    if end is not None:
                        component['DTEND'].dt = end

            # Save updated event
            event_obj.icalendar_component = ical
            event_obj.save()

            # Return updated event
            return self._parse_vevent(
                component,
                calendar.name,
                event_id
            )

        except Exception as e:
            raise RuntimeError(f"Failed to update event: {e}")

    def delete_event(self, event_id: str) -> bool:
        """Delete event from CalDAV calendar"""
        if not self.client or not self.principal:
            raise RuntimeError("Not authenticated. Call authenticate() first.")

        try:
            # Find and delete event
            calendars = self.principal.calendars()

            for calendar in calendars:
                try:
                    event = calendar.event_by_uid(event_id)
                    if event:
                        event.delete()
                        return True
                except:
                    continue

            return False

        except Exception as e:
            print(f"Failed to delete event: {e}")
            return False

    def get_calendars(self) -> List[Dict[str, str]]:
        """Get list of calendars"""
        if not self.client or not self.principal:
            raise RuntimeError("Not authenticated. Call authenticate() first.")

        try:
            calendars = self.principal.calendars()
            calendar_list = []

            for calendar in calendars:
                calendar_list.append({
                    'id': calendar.id,
                    'name': calendar.name or 'Unnamed Calendar',
                })

            return calendar_list

        except Exception as e:
            print(f"Failed to get calendars: {e}")
            return []

    def _generate_uid(self) -> str:
        """Generate unique ID for event"""
        import uuid
        return str(uuid.uuid4())
