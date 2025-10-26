"""Setup script for Multi-Account Calendar Manager"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="multi-account-calendar-manager",
    version="1.0.0",
    author="Calendar Manager",
    description="Manage calendars from multiple email accounts (Gmail, iCloud, Nextcloud, etc.)",
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires='>=3.7',
    install_requires=[
        "google-api-python-client>=2.108.0",
        "google-auth-httplib2>=0.2.0",
        "google-auth-oauthlib>=1.2.0",
        "caldav>=1.3.9",
        "python-dotenv>=1.0.0",
        "pyyaml>=6.0.1",
        "pytz>=2023.3",
        "python-dateutil>=2.8.2",
        "click>=8.1.7",
        "colorama>=0.4.6",
        "tabulate>=0.9.0",
    ],
    entry_points={
        'console_scripts': [
            'calendar-manager=calendar_cli:cli',
        ],
    },
)
