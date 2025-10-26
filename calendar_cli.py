#!/usr/bin/env python3
"""
Multi-Account Calendar Manager CLI
Command-line interface for managing calendars from multiple email accounts
"""

import click
import pytz
from datetime import datetime, timedelta
from tabulate import tabulate
from colorama import init, Fore, Style

from calendar_manager.manager import MultiAccountCalendarManager

# Initialize colorama for cross-platform colored output
init(autoreset=True)


@click.group()
@click.pass_context
def cli(ctx):
    """Multi-Account Calendar Manager - Manage calendars from Gmail, iCloud, and more"""
    try:
        ctx.obj = MultiAccountCalendarManager()
    except FileNotFoundError as e:
        click.echo(f"{Fore.RED}Error: {str(e)}{Style.RESET_ALL}")
        ctx.exit(1)
    except Exception as e:
        click.echo(f"{Fore.RED}Error initializing calendar manager: {str(e)}{Style.RESET_ALL}")
        ctx.exit(1)


@cli.command()
@click.pass_context
def accounts(ctx):
    """List all authenticated accounts"""
    manager = ctx.obj
    account_names = manager.get_account_names()

    if not account_names:
        click.echo(f"{Fore.YELLOW}No accounts authenticated.{Style.RESET_ALL}")
        click.echo("Check your config.yaml and ensure accounts are enabled.")
        return

    click.echo(f"\n{Fore.GREEN}Authenticated Accounts:{Style.RESET_ALL}")
    for i, name in enumerate(account_names, 1):
        click.echo(f"  {i}. {name}")

    click.echo()


@cli.command()
@click.pass_context
def calendars(ctx):
    """List all calendars from all accounts"""
    manager = ctx.obj
    all_calendars = manager.get_all_calendars()

    if not all_calendars:
        click.echo(f"{Fore.YELLOW}No calendars found.{Style.RESET_ALL}")
        return

    click.echo(f"\n{Fore.GREEN}Available Calendars:{Style.RESET_ALL}\n")

    for account_name, calendars in all_calendars.items():
        click.echo(f"{Fore.CYAN}{account_name}:{Style.RESET_ALL}")
        if calendars:
            for calendar in calendars:
                click.echo(f"  • {calendar['name']}")
        else:
            click.echo(f"  {Fore.YELLOW}No calendars found{Style.RESET_ALL}")
        click.echo()


@cli.command()
@click.option('--days', '-d', default=7, help='Number of days to show (past and future)')
@click.option('--past', '-p', type=int, help='Days in the past')
@click.option('--future', '-f', type=int, help='Days in the future')
@click.option('--account', '-a', help='Filter by account name')
@click.pass_context
def list(ctx, days, past, future, account):
    """List all events from all accounts"""
    manager = ctx.obj

    # Determine date range
    if past is not None or future is not None:
        days_past = past or 0
        days_future = future or 0
    else:
        days_past = days
        days_future = days

    # Fetch events
    try:
        if account:
            now = datetime.now(pytz.UTC)
            start_date = now - timedelta(days=days_past)
            end_date = now + timedelta(days=days_future)
            events = manager.get_events_by_account(account, start_date, end_date)
        else:
            events = manager.get_all_events(days_past=days_past, days_future=days_future)

        if not events:
            click.echo(f"\n{Fore.YELLOW}No events found.{Style.RESET_ALL}\n")
            return

        # Format events for display
        click.echo(f"\n{Fore.GREEN}Found {len(events)} event(s):{Style.RESET_ALL}\n")

        table_data = []
        for event in events:
            # Format dates
            start_str = event.start.strftime('%Y-%m-%d %H:%M')
            end_str = event.end.strftime('%H:%M')

            # Truncate long summaries
            summary = event.summary[:50] + '...' if len(event.summary) > 50 else event.summary

            table_data.append([
                start_str,
                end_str,
                summary,
                event.account_name,
                event.calendar_name or '-',
            ])

        headers = ['Start', 'End', 'Event', 'Account', 'Calendar']
        click.echo(tabulate(table_data, headers=headers, tablefmt='grid'))
        click.echo()

    except Exception as e:
        click.echo(f"{Fore.RED}Error fetching events: {str(e)}{Style.RESET_ALL}")


@cli.command()
@click.option('--account', '-a', required=True, help='Account name to create event in')
@click.option('--summary', '-s', required=True, help='Event title/summary')
@click.option('--start', required=True, help='Start time (YYYY-MM-DD HH:MM)')
@click.option('--end', required=True, help='End time (YYYY-MM-DD HH:MM)')
@click.option('--description', '-d', default='', help='Event description')
@click.option('--location', '-l', default='', help='Event location')
@click.option('--calendar', '-c', help='Calendar ID (optional)')
@click.pass_context
def create(ctx, account, summary, start, end, description, location, calendar):
    """Create a new event"""
    manager = ctx.obj

    try:
        # Parse dates
        start_dt = datetime.strptime(start, '%Y-%m-%d %H:%M')
        end_dt = datetime.strptime(end, '%Y-%m-%d %H:%M')

        # Add timezone
        tz = pytz.timezone(manager.config_manager.get_timezone())
        start_dt = tz.localize(start_dt)
        end_dt = tz.localize(end_dt)

        # Create event
        event = manager.create_event(
            account_name=account,
            summary=summary,
            start=start_dt,
            end=end_dt,
            description=description,
            location=location,
            calendar_id=calendar,
        )

        click.echo(f"\n{Fore.GREEN}✓ Event created successfully!{Style.RESET_ALL}")
        click.echo(f"  Title: {event.summary}")
        click.echo(f"  Start: {event.start.strftime('%Y-%m-%d %H:%M')}")
        click.echo(f"  End: {event.end.strftime('%Y-%m-%d %H:%M')}")
        click.echo(f"  Account: {event.account_name}\n")

    except ValueError as e:
        click.echo(f"{Fore.RED}Error: {str(e)}{Style.RESET_ALL}")
        click.echo("Use format: YYYY-MM-DD HH:MM (e.g., 2024-12-25 14:30)")
    except Exception as e:
        click.echo(f"{Fore.RED}Error creating event: {str(e)}{Style.RESET_ALL}")


@cli.command()
@click.argument('query')
@click.option('--days', '-d', default=30, help='Number of days to search')
@click.pass_context
def search(ctx, query, days):
    """Search events across all accounts"""
    manager = ctx.obj

    try:
        now = datetime.now(pytz.UTC)
        start_date = now - timedelta(days=days)
        end_date = now + timedelta(days=days)

        events = manager.search_events(query, start_date=start_date, end_date=end_date)

        if not events:
            click.echo(f"\n{Fore.YELLOW}No events found matching '{query}'.{Style.RESET_ALL}\n")
            return

        click.echo(f"\n{Fore.GREEN}Found {len(events)} event(s) matching '{query}':{Style.RESET_ALL}\n")

        table_data = []
        for event in events:
            start_str = event.start.strftime('%Y-%m-%d %H:%M')
            summary = event.summary[:40] + '...' if len(event.summary) > 40 else event.summary

            table_data.append([
                start_str,
                summary,
                event.account_name,
                event.location[:30] if event.location else '-',
            ])

        headers = ['Start', 'Event', 'Account', 'Location']
        click.echo(tabulate(table_data, headers=headers, tablefmt='grid'))
        click.echo()

    except Exception as e:
        click.echo(f"{Fore.RED}Error searching events: {str(e)}{Style.RESET_ALL}")


@cli.command()
@click.pass_context
def today(ctx):
    """Show today's events"""
    manager = ctx.obj

    try:
        now = datetime.now(pytz.UTC)
        start_of_day = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_day = now.replace(hour=23, minute=59, second=59, microsecond=999999)

        events = manager.get_all_events(start_date=start_of_day, end_date=end_of_day)

        if not events:
            click.echo(f"\n{Fore.YELLOW}No events today.{Style.RESET_ALL}\n")
            return

        click.echo(f"\n{Fore.GREEN}Today's Events ({len(events)}):{Style.RESET_ALL}\n")

        for event in events:
            start_str = event.start.strftime('%H:%M')
            end_str = event.end.strftime('%H:%M')

            click.echo(f"{Fore.CYAN}{start_str} - {end_str}{Style.RESET_ALL}  {event.summary}")
            click.echo(f"  Account: {event.account_name}")
            if event.location:
                click.echo(f"  Location: {event.location}")
            click.echo()

    except Exception as e:
        click.echo(f"{Fore.RED}Error fetching today's events: {str(e)}{Style.RESET_ALL}")


@cli.command()
@click.pass_context
def week(ctx):
    """Show this week's events"""
    manager = ctx.obj

    try:
        now = datetime.now(pytz.UTC)
        start_of_week = now - timedelta(days=now.weekday())
        start_of_week = start_of_week.replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_week = start_of_week + timedelta(days=6, hours=23, minutes=59, seconds=59)

        events = manager.get_all_events(start_date=start_of_week, end_date=end_of_week)

        if not events:
            click.echo(f"\n{Fore.YELLOW}No events this week.{Style.RESET_ALL}\n")
            return

        click.echo(f"\n{Fore.GREEN}This Week's Events ({len(events)}):{Style.RESET_ALL}\n")

        # Group by day
        events_by_day = {}
        for event in events:
            day_key = event.start.strftime('%Y-%m-%d %A')
            if day_key not in events_by_day:
                events_by_day[day_key] = []
            events_by_day[day_key].append(event)

        # Display grouped events
        for day_key in sorted(events_by_day.keys()):
            click.echo(f"{Fore.CYAN}{day_key}:{Style.RESET_ALL}")
            for event in events_by_day[day_key]:
                start_str = event.start.strftime('%H:%M')
                end_str = event.end.strftime('%H:%M')
                click.echo(f"  {start_str} - {end_str}  {event.summary} ({event.account_name})")
            click.echo()

    except Exception as e:
        click.echo(f"{Fore.RED}Error fetching week's events: {str(e)}{Style.RESET_ALL}")


if __name__ == '__main__':
    cli()
