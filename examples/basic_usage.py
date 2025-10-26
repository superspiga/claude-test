#!/usr/bin/env python3
"""
Example: Basic usage of Multi-Account Calendar Manager
"""

from datetime import datetime, timedelta
import pytz
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from calendar_manager.manager import MultiAccountCalendarManager


def main():
    print("=== Multi-Account Calendar Manager - Basic Usage ===\n")

    # Initialize manager
    try:
        manager = MultiAccountCalendarManager('config.yaml')
    except FileNotFoundError:
        print("Error: config.yaml not found. Copy config.yaml.example to config.yaml and configure your accounts.")
        return

    # 1. Show authenticated accounts
    print("1. Authenticated Accounts:")
    accounts = manager.get_account_names()
    for account in accounts:
        print(f"   - {account}")
    print()

    # 2. Get all calendars
    print("2. Available Calendars:")
    all_calendars = manager.get_all_calendars()
    for account_name, calendars in all_calendars.items():
        print(f"   {account_name}:")
        for calendar in calendars:
            print(f"     - {calendar['name']}")
    print()

    # 3. Get events for next 7 days
    print("3. Events for next 7 days:")
    events = manager.get_all_events(days_future=7, days_past=0)

    if events:
        for event in events[:5]:  # Show first 5 events
            print(f"   {event.start.strftime('%Y-%m-%d %H:%M')} - {event.summary}")
            print(f"      Account: {event.account_name}")
            if event.location:
                print(f"      Location: {event.location}")

        if len(events) > 5:
            print(f"   ... and {len(events) - 5} more events")
    else:
        print("   No events found")
    print()

    # 4. Search example
    print("4. Search for 'meeting' events:")
    search_results = manager.search_events("meeting")

    if search_results:
        for event in search_results[:3]:
            print(f"   {event.start.strftime('%Y-%m-%d %H:%M')} - {event.summary}")
            print(f"      Account: {event.account_name}")
    else:
        print("   No matching events found")
    print()

    # 5. Create event example (commented out - uncomment to test)
    print("5. Create Event Example (uncommented):")
    print("   To create an event, uncomment the following code:\n")
    print("   tz = pytz.timezone('Europe/Rome')")
    print("   start = tz.localize(datetime.now() + timedelta(days=1, hours=10))")
    print("   end = start + timedelta(hours=1)")
    print("   event = manager.create_event(")
    print("       account_name='Gmail Personal',")
    print("       summary='Test Event',")
    print("       start=start,")
    print("       end=end,")
    print("       description='This is a test event'")
    print("   )")

    # Uncomment to actually create an event:
    # if accounts:
    #     tz = pytz.timezone('Europe/Rome')
    #     start = tz.localize(datetime.now() + timedelta(days=1, hours=10))
    #     end = start + timedelta(hours=1)
    #
    #     event = manager.create_event(
    #         account_name=accounts[0],
    #         summary='Test Event from Python',
    #         start=start,
    #         end=end,
    #         description='This is a test event created from Python script'
    #     )
    #     print(f"   ✓ Event created: {event.summary}")

    print("\n=== Done ===")


if __name__ == '__main__':
    main()
