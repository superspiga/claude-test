"""Google Calendar provider for Gmail accounts"""

import os
import pickle
from datetime import datetime
from typing import List, Dict, Any
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from .base_provider import BaseCalendarProvider, CalendarEvent


# Google Calendar API scope
SCOPES = ['https://www.googleapis.com/auth/calendar']


class GoogleCalendarProvider(BaseCalendarProvider):
    """Google Calendar provider implementation"""

    def __init__(self, account_config: Dict[str, Any]):
        """Initialize Google Calendar provider"""
        super().__init__(account_config)
        self.service = None
        self.credentials = None

    def authenticate(self) -> bool:
        """Authenticate with Google Calendar API"""
        try:
            credentials_file = self.account_config.get('credentials_file')
            token_file = self.account_config.get('token_file')

            if not credentials_file:
                raise ValueError(f"Account '{self.account_name}': credentials_file not specified")

            credentials_path = Path(credentials_file)
            if not credentials_path.exists():
                raise FileNotFoundError(
                    f"Credentials file not found: {credentials_file}\n"
                    f"Download it from Google Cloud Console:\n"
                    f"1. Go to https://console.cloud.google.com/\n"
                    f"2. Enable Google Calendar API\n"
                    f"3. Create OAuth 2.0 credentials\n"
                    f"4. Download and save as {credentials_file}"
                )

            creds = None
            token_path = Path(token_file) if token_file else None

            # Load saved credentials
            if token_path and token_path.exists():
                with open(token_path, 'rb') as token:
                    creds = pickle.load(token)

            # Refresh or create new credentials
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    flow = InstalledAppFlow.from_client_secrets_file(
                        str(credentials_path), SCOPES
                    )
                    creds = flow.run_local_server(port=0)

                # Save credentials for next time
                if token_path:
                    token_path.parent.mkdir(parents=True, exist_ok=True)
                    with open(token_path, 'wb') as token:
                        pickle.dump(creds, token)

            self.credentials = creds
            self.service = build('calendar', 'v3', credentials=creds)
            return True

        except Exception as e:
            print(f"Authentication failed for {self.account_name}: {str(e)}")
            return False

    def get_events(self, start_date: datetime, end_date: datetime) -> List[CalendarEvent]:
        """Get events from Google Calendar"""
        if not self.service:
            raise RuntimeError("Not authenticated. Call authenticate() first.")

        events_list = []

        try:
            # Get all calendars
            calendars = self.get_calendars()

            for calendar in calendars:
                calendar_id = calendar['id']
                calendar_name = calendar['name']

                # Fetch events from this calendar
                events_result = self.service.events().list(
                    calendarId=calendar_id,
                    timeMin=start_date.isoformat() + 'Z',
                    timeMax=end_date.isoformat() + 'Z',
                    singleEvents=True,
                    orderBy='startTime'
                ).execute()

                events = events_result.get('items', [])

                for event in events:
                    # Parse start and end times
                    start = event['start'].get('dateTime', event['start'].get('date'))
                    end = event['end'].get('dateTime', event['end'].get('date'))

                    # Convert to datetime objects
                    if 'T' in start:
                        start_dt = datetime.fromisoformat(start.replace('Z', '+00:00'))
                        end_dt = datetime.fromisoformat(end.replace('Z', '+00:00'))
                    else:
                        # All-day event
                        start_dt = datetime.fromisoformat(start + 'T00:00:00')
                        end_dt = datetime.fromisoformat(end + 'T00:00:00')

                    cal_event = CalendarEvent(
                        event_id=event['id'],
                        summary=event.get('summary', 'No Title'),
                        start=start_dt,
                        end=end_dt,
                        description=event.get('description', ''),
                        location=event.get('location', ''),
                        account_name=self.account_name,
                        calendar_name=calendar_name,
                    )
                    events_list.append(cal_event)

        except HttpError as error:
            print(f"Error fetching events from {self.account_name}: {error}")

        return events_list

    def create_event(
        self,
        summary: str,
        start: datetime,
        end: datetime,
        description: str = "",
        location: str = "",
        calendar_id: str = "primary",
    ) -> CalendarEvent:
        """Create event in Google Calendar"""
        if not self.service:
            raise RuntimeError("Not authenticated. Call authenticate() first.")

        event_body = {
            'summary': summary,
            'description': description,
            'location': location,
            'start': {
                'dateTime': start.isoformat(),
                'timeZone': 'UTC',
            },
            'end': {
                'dateTime': end.isoformat(),
                'timeZone': 'UTC',
            },
        }

        try:
            event = self.service.events().insert(
                calendarId=calendar_id,
                body=event_body
            ).execute()

            return CalendarEvent(
                event_id=event['id'],
                summary=summary,
                start=start,
                end=end,
                description=description,
                location=location,
                account_name=self.account_name,
                calendar_name=calendar_id,
            )

        except HttpError as error:
            raise RuntimeError(f"Failed to create event: {error}")

    def update_event(
        self,
        event_id: str,
        summary: str = None,
        start: datetime = None,
        end: datetime = None,
        description: str = None,
        location: str = None,
    ) -> CalendarEvent:
        """Update event in Google Calendar"""
        if not self.service:
            raise RuntimeError("Not authenticated. Call authenticate() first.")

        try:
            # Get current event
            event = self.service.events().get(
                calendarId='primary',
                eventId=event_id
            ).execute()

            # Update fields
            if summary is not None:
                event['summary'] = summary
            if description is not None:
                event['description'] = description
            if location is not None:
                event['location'] = location
            if start is not None:
                event['start'] = {'dateTime': start.isoformat(), 'timeZone': 'UTC'}
            if end is not None:
                event['end'] = {'dateTime': end.isoformat(), 'timeZone': 'UTC'}

            # Update event
            updated_event = self.service.events().update(
                calendarId='primary',
                eventId=event_id,
                body=event
            ).execute()

            # Parse response
            start_str = updated_event['start'].get('dateTime', updated_event['start'].get('date'))
            end_str = updated_event['end'].get('dateTime', updated_event['end'].get('date'))

            return CalendarEvent(
                event_id=updated_event['id'],
                summary=updated_event.get('summary', ''),
                start=datetime.fromisoformat(start_str.replace('Z', '+00:00')),
                end=datetime.fromisoformat(end_str.replace('Z', '+00:00')),
                description=updated_event.get('description', ''),
                location=updated_event.get('location', ''),
                account_name=self.account_name,
            )

        except HttpError as error:
            raise RuntimeError(f"Failed to update event: {error}")

    def delete_event(self, event_id: str) -> bool:
        """Delete event from Google Calendar"""
        if not self.service:
            raise RuntimeError("Not authenticated. Call authenticate() first.")

        try:
            self.service.events().delete(
                calendarId='primary',
                eventId=event_id
            ).execute()
            return True

        except HttpError as error:
            print(f"Failed to delete event: {error}")
            return False

    def get_calendars(self) -> List[Dict[str, str]]:
        """Get list of calendars"""
        if not self.service:
            raise RuntimeError("Not authenticated. Call authenticate() first.")

        try:
            calendar_list = self.service.calendarList().list().execute()
            calendars = []

            for calendar_entry in calendar_list.get('items', []):
                calendars.append({
                    'id': calendar_entry['id'],
                    'name': calendar_entry.get('summary', 'Unnamed Calendar'),
                })

            return calendars

        except HttpError as error:
            print(f"Failed to get calendars: {error}")
            return []
