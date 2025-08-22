#!/usr/bin/env python3
"""
Calendar Dashboard - Unified view for Google, Apple, and Outlook calendars
"""

import os
import json
from datetime import datetime, timedelta, timezone
from flask import Flask, render_template, jsonify, request, redirect, session, url_for
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from google.oauth2 import service_account
from googleapiclient.discovery import build
import requests
from dateutil import parser
from icalendar import Calendar
import msal

# Allow insecure transport for local development
os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-in-production'  # Change this in production!

# Configuration
SCOPES = ['https://www.googleapis.com/auth/calendar.readonly']
CREDENTIALS_FILE = 'credentials/google_credentials.json'
TOKEN_FILE = 'credentials/google_token.json'
SERVICE_ACCOUNT_FILE = 'credentials/service-account-key.json'
APPLE_CONFIG_FILE = 'credentials/apple_calendar_config.json'
GOOGLE_CONFIG_FILE = 'credentials/google_calendar_config.json'
OUTLOOK_CONFIG_FILE = 'credentials/outlook_calendar_config.json'
OUTLOOK_CREDENTIALS_FILE = 'credentials/outlook_credentials.json'
OUTLOOK_TOKEN_FILE = 'credentials/outlook_token.json'

class CalendarAggregator:
    def __init__(self):
        self.google_service = None
        self.outlook_authenticated = False
        self.events = []
        self.authenticated = False

    def authenticate_google(self):
        """Authenticate with Google Calendar API using saved credentials"""
        if self.authenticated:
            return True
            
        creds = None
        
        # Check if we have saved token
        if os.path.exists(TOKEN_FILE):
            creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
        
        # If there are no valid credentials available
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                    print("Refreshed existing credentials")
                    # Save refreshed credentials
                    os.makedirs(os.path.dirname(TOKEN_FILE), exist_ok=True)
                    with open(TOKEN_FILE, 'w') as token:
                        token.write(creds.to_json())
                except Exception as e:
                    print(f"Failed to refresh token: {e}")
                    return False
            else:
                print("No valid Google credentials found.")
                print("Please visit /auth/google to authenticate")
                return False
        
        self.google_service = build('calendar', 'v3', credentials=creds)
        self.authenticated = True
        print("Google Calendar authentication successful")
        return True

    def get_google_events(self, days_ahead=30):
        """Fetch events from Google Calendar using public URL or OAuth"""
        # Try public URL method first (default)
        if os.path.exists(GOOGLE_CONFIG_FILE):
            try:
                with open(GOOGLE_CONFIG_FILE, 'r') as f:
                    config = json.load(f)
                
                if config.get('access_method') == 'public_url' and config.get('ics_url'):
                    return self.get_google_events_from_url(config, days_ahead)
            except Exception as e:
                print(f"Error reading Google Calendar config: {e}")
        
        # Fallback to OAuth method
        if not self.google_service or not self.authenticated:
            print("Google Calendar not configured (no public URL or OAuth) - returning empty events")
            return []
        
        try:
            now = datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')
            end_date = (datetime.now(timezone.utc) + timedelta(days=days_ahead)).isoformat().replace('+00:00', 'Z')
            
            events_result = self.google_service.events().list(
                calendarId='primary',
                timeMin=now,
                timeMax=end_date,
                maxResults=50,
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            
            formatted_events = []
            for event in events:
                start = event['start'].get('dateTime', event['start'].get('date'))
                end = event['end'].get('dateTime', event['end'].get('date'))
                
                formatted_events.append({
                    'title': event.get('summary', 'No Title'),
                    'start': start,
                    'end': end,
                    'description': event.get('description', ''),
                    'location': event.get('location', ''),
                    'source': 'Google Calendar (OAuth)',
                    'color': '#4285F4'
                })
            
            return formatted_events
            
        except Exception as e:
            print(f"Error fetching Google Calendar events via OAuth: {e}")
            return []

    def get_google_events_from_url(self, config, days_ahead=30):
        """Fetch events from Google Calendar using public/secret ICS URL"""
        try:
            ics_url = config['ics_url']
            response = requests.get(ics_url, timeout=10, allow_redirects=True)
            response.raise_for_status()
            ical_data = response.text
            
            # Check if this looks like ICS data
            if not ical_data.strip().startswith('BEGIN:VCALENDAR'):
                print(f"Google Calendar URL doesn't return ICS data. Content type: {response.headers.get('content-type')}")
                print(f"Content preview: {ical_data[:200]}...")
                return []
            
            # Parse the ICS data (reuse Apple Calendar logic)
            try:
                cal = Calendar.from_ical(ical_data)
            except Exception as e:
                print(f"Error parsing Google Calendar ICS data: {e}")
                print(f"ICS data preview: {ical_data[:200]}...")
                return []
            
            events = []
            
            now = datetime.now(timezone.utc)
            end_date = now + timedelta(days=days_ahead)
            past_limit = now - timedelta(days=7)  # Include events from the past 7 days
            
            for component in cal.walk():
                if component.name == "VEVENT":
                    try:
                        # Extract event details
                        title = str(component.get('summary', 'No Title'))
                        start_dt = component.get('dtstart').dt
                        end_dt = component.get('dtend').dt
                        description = str(component.get('description', ''))
                        location = str(component.get('location', ''))
                        
                        # Convert dates to timezone-aware datetime objects
                        if isinstance(start_dt, datetime):
                            if start_dt.tzinfo is None:
                                start_dt = start_dt.replace(tzinfo=timezone.utc)
                        else:
                            # Handle date-only events
                            start_dt = datetime.combine(start_dt, datetime.min.time()).replace(tzinfo=timezone.utc)
                            
                        if isinstance(end_dt, datetime):
                            if end_dt.tzinfo is None:
                                end_dt = end_dt.replace(tzinfo=timezone.utc)
                        else:
                            # Handle date-only events
                            end_dt = datetime.combine(end_dt, datetime.min.time()).replace(tzinfo=timezone.utc)
                        
                        # Filter events within the date range
                        if start_dt >= past_limit and start_dt <= end_date:
                            events.append({
                                'title': title,
                                'start': start_dt.isoformat(),
                                'end': end_dt.isoformat(),
                                'description': description,
                                'location': location,
                                'source': 'Google Calendar',
                                'color': '#4285F4'
                            })
                    
                    except Exception as e:
                        print(f"Error parsing Google Calendar event: {e}")
                        continue
            
            # Sort events by start time
            events.sort(key=lambda x: x['start'])
            
            return events
            
        except requests.exceptions.RequestException as e:
            print(f"Error fetching Google Calendar from URL: {e}")
            return []
        except Exception as e:
            print(f"Error processing Google Calendar URL: {e}")
            return []

    def get_apple_events(self, days_ahead=30):
        """Fetch events from Apple Calendar using webcal URL or ICS file"""
        if not os.path.exists(APPLE_CONFIG_FILE):
            print("Apple Calendar config not found - returning empty events")
            return []
        
        try:
            with open(APPLE_CONFIG_FILE, 'r') as f:
                config = json.load(f)
            
            ical_data = None
            
            # Try webcal URL first
            if 'webcal_url' in config:
                webcal_url = config['webcal_url']
                # Convert webcal:// to https:// for requests
                https_url = webcal_url.replace('webcal://', 'https://')
                
                response = requests.get(https_url, timeout=10, allow_redirects=True)
                response.raise_for_status()
                ical_data = response.text
                
            # Fallback to local ICS file
            elif 'ics_file' in config:
                ics_file = config['ics_file']
                if os.path.exists(ics_file):
                    with open(ics_file, 'r') as f:
                        ical_data = f.read()
                else:
                    print(f"ICS file not found: {ics_file}")
                    return []
            
            if not ical_data:
                print("No Apple Calendar data source configured")
                return []
            
            # Parse the ICS data
            cal = Calendar.from_ical(ical_data)
            events = []
            
            now = datetime.now(timezone.utc)
            end_date = now + timedelta(days=days_ahead)
            past_limit = now - timedelta(days=7)  # Include events from the past 7 days
            
            for component in cal.walk():
                if component.name == "VEVENT":
                    try:
                        # Extract event details
                        title = str(component.get('summary', 'No Title'))
                        start_dt = component.get('dtstart').dt
                        end_dt = component.get('dtend').dt
                        description = str(component.get('description', ''))
                        location = str(component.get('location', ''))
                        
                        # Convert dates to timezone-aware datetime objects
                        if isinstance(start_dt, datetime):
                            if start_dt.tzinfo is None:
                                start_dt = start_dt.replace(tzinfo=timezone.utc)
                        else:
                            # Handle date-only events
                            start_dt = datetime.combine(start_dt, datetime.min.time()).replace(tzinfo=timezone.utc)
                            
                        if isinstance(end_dt, datetime):
                            if end_dt.tzinfo is None:
                                end_dt = end_dt.replace(tzinfo=timezone.utc)
                        else:
                            # Handle date-only events
                            end_dt = datetime.combine(end_dt, datetime.min.time()).replace(tzinfo=timezone.utc)
                        
                        # Filter events within the date range (include events from the past 7 days to future)
                        if start_dt >= past_limit and start_dt <= end_date:
                            events.append({
                                'title': title,
                                'start': start_dt.isoformat(),
                                'end': end_dt.isoformat(),
                                'description': description,
                                'location': location,
                                'source': 'Apple Calendar',
                                'color': '#007AFF'
                            })
                    
                    except Exception as e:
                        print(f"Error parsing Apple Calendar event: {e}")
                        continue
            
            # Sort events by start time
            events.sort(key=lambda x: x['start'])
            
            return events
            
        except requests.exceptions.RequestException as e:
            print(f"Error fetching Apple Calendar from webcal URL: {e}")
            return []
        except Exception as e:
            print(f"Error processing Apple Calendar: {e}")
            return []

    def authenticate_outlook(self):
        """Check if Outlook is authenticated via OAuth 2.0 Authorization Code flow"""
        if self.outlook_authenticated:
            return True
            
        if not os.path.exists(OUTLOOK_CREDENTIALS_FILE):
            return False
        
        try:
            # Check if we have a valid token
            access_token = self._get_outlook_access_token_delegated()
            if access_token:
                self.outlook_authenticated = True
                return True
            
            # If no valid token, user needs to authenticate via /auth/outlook
            return False
            
        except Exception as e:
            print(f"Error checking Outlook authentication: {e}")
            return False

    def get_outlook_events(self, days_ahead=30):
        """Outlook Calendar integration - supports both public ICS URL and OAuth"""
        # Check for public ICS URL method first (default and easier setup)
        if os.path.exists(OUTLOOK_CONFIG_FILE):
            try:
                with open(OUTLOOK_CONFIG_FILE, 'r') as f:
                    config = json.load(f)
                
                if config.get('access_method') == 'public_url' and config.get('ics_url'):
                    return self.get_outlook_events_from_url(config, days_ahead)
            except Exception as e:
                print(f"Error reading Outlook Calendar config: {e}")
        
        # Fallback to OAuth method if available
        if os.path.exists(OUTLOOK_CREDENTIALS_FILE):
            return self.get_outlook_events_oauth(days_ahead)
        
        # Show setup message if neither method is configured
        print("Outlook Calendar: No configuration found")
        return [
            {
                'title': 'Outlook Setup Required',
                'start': (datetime.now() + timedelta(days=1)).isoformat(),
                'end': (datetime.now() + timedelta(days=1, hours=1)).isoformat(),
                'description': 'Configure Outlook Calendar using either: 1) Public ICS URL (easiest - see docs), or 2) Microsoft Graph API with Azure AD. See docs/outlook-calendar-setup.md for details.',
                'location': 'Configuration Required',
                'source': 'Outlook Calendar (Setup Required)',
                'color': '#0078D4'
            }
        ]

    def get_outlook_events_from_url(self, config, days_ahead=30):
        """Fetch events from Outlook Calendar using public ICS URL"""
        try:
            ics_url = config['ics_url']
            response = requests.get(ics_url, timeout=10, allow_redirects=True)
            response.raise_for_status()
            ical_data = response.text
            
            # Check if this looks like ICS data
            if not ical_data.strip().startswith('BEGIN:VCALENDAR'):
                print(f"Outlook Calendar URL doesn't return ICS data. Content type: {response.headers.get('content-type')}")
                print(f"Content preview: {ical_data[:200]}...")
                return []
            
            # Parse the ICS data (reuse Apple Calendar logic)
            try:
                cal = Calendar.from_ical(ical_data)
            except Exception as e:
                print(f"Error parsing Outlook Calendar ICS data: {e}")
                print(f"ICS data preview: {ical_data[:200]}...")
                return []
            
            events = []
            
            now = datetime.now(timezone.utc)
            end_date = now + timedelta(days=days_ahead)
            past_limit = now - timedelta(days=7)  # Include events from the past 7 days
            
            for component in cal.walk():
                if component.name == "VEVENT":
                    try:
                        # Extract event details
                        title = str(component.get('summary', 'No Title'))
                        start_dt = component.get('dtstart').dt
                        end_dt = component.get('dtend').dt
                        description = str(component.get('description', ''))
                        location = str(component.get('location', ''))
                        
                        # Convert dates to timezone-aware datetime objects
                        if isinstance(start_dt, datetime):
                            if start_dt.tzinfo is None:
                                start_dt = start_dt.replace(tzinfo=timezone.utc)
                        else:
                            # Handle date-only events
                            start_dt = datetime.combine(start_dt, datetime.min.time()).replace(tzinfo=timezone.utc)
                            
                        if isinstance(end_dt, datetime):
                            if end_dt.tzinfo is None:
                                end_dt = end_dt.replace(tzinfo=timezone.utc)
                        else:
                            # Handle date-only events
                            end_dt = datetime.combine(end_dt, datetime.min.time()).replace(tzinfo=timezone.utc)
                        
                        # Filter events within the date range
                        if start_dt >= past_limit and start_dt <= end_date:
                            events.append({
                                'title': title,
                                'start': start_dt.isoformat(),
                                'end': end_dt.isoformat(),
                                'description': description,
                                'location': location,
                                'source': 'Outlook Calendar',
                                'color': '#0078D4'
                            })
                    
                    except Exception as e:
                        print(f"Error parsing Outlook Calendar event: {e}")
                        continue
            
            # Sort events by start time
            events.sort(key=lambda x: x['start'])
            
            return events
            
        except requests.exceptions.RequestException as e:
            print(f"Error fetching Outlook Calendar from URL: {e}")
            return []
        except Exception as e:
            print(f"Error processing Outlook Calendar URL: {e}")
            return []

    def get_outlook_events_oauth(self, days_ahead=30):
        """Fetch Outlook events using OAuth 2.0 and Microsoft Graph API"""
        try:
            # Get access token using delegated permissions
            access_token = self._get_outlook_access_token_delegated()
            if not access_token:
                print("Outlook Calendar authentication required")
                return [
                    {
                        'title': 'Outlook Sign-In Required',
                        'start': (datetime.now() + timedelta(days=1)).isoformat(),
                        'end': (datetime.now() + timedelta(days=1, hours=1)).isoformat(),
                        'description': 'Please sign in to your Microsoft account to access Outlook Calendar. Visit /auth/outlook to authenticate.',
                        'location': 'Microsoft Graph API',
                        'source': 'Outlook Calendar (Sign-In Required)',
                        'color': '#0078D4'
                    }
                ]
            
            # Calculate date range
            now = datetime.now(timezone.utc)
            end_date = now + timedelta(days=days_ahead)
            
            # Microsoft Graph API endpoint for calendar events
            url = 'https://graph.microsoft.com/v1.0/me/calendar/events'
            headers = {
                'Authorization': f'Bearer {access_token}',
                'Content-Type': 'application/json'
            }
            
            params = {
                '$filter': f"start/dateTime ge '{now.isoformat()}' and start/dateTime le '{end_date.isoformat()}'",
                '$orderby': 'start/dateTime',
                '$top': 50
            }
            
            response = requests.get(url, headers=headers, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            events = data.get('value', [])
            
            formatted_events = []
            for event in events:
                start_dt = event['start']['dateTime']
                end_dt = event['end']['dateTime']
                
                # Handle timezone information
                if event['start'].get('timeZone'):
                    start_dt = f"{start_dt}+00:00" if 'UTC' in event['start']['timeZone'] else start_dt
                if event['end'].get('timeZone'):
                    end_dt = f"{end_dt}+00:00" if 'UTC' in event['end']['timeZone'] else end_dt
                
                formatted_events.append({
                    'title': event.get('subject', 'No Title'),
                    'start': start_dt,
                    'end': end_dt,
                    'description': event.get('bodyPreview', ''),
                    'location': event.get('location', {}).get('displayName', ''),
                    'source': 'Outlook Calendar (OAuth)',
                    'color': '#0078D4'
                })
            
            return formatted_events
            
        except requests.exceptions.RequestException as e:
            print(f"Error fetching Outlook Calendar events: {e}")
            error_msg = str(e)
            
            # Check for specific authentication flow error
            if "only valid with delegated authentication flow" in error_msg or "400" in error_msg:
                description = "Microsoft Graph API requires delegated permissions (interactive user login) for /me endpoints. Please visit /auth/outlook to sign in."
                title = 'Outlook Authentication Required'
            else:
                description = f'Microsoft Graph API error: {error_msg}'
                title = 'Outlook API Error'
                
            return [
                {
                    'title': title,
                    'start': (datetime.now() + timedelta(days=1)).isoformat(),
                    'end': (datetime.now() + timedelta(days=1, hours=1)).isoformat(),
                    'description': description,
                    'location': 'Microsoft Graph API',
                    'source': 'Outlook Calendar (Error)',
                    'color': '#FF4B4B'
                }
            ]
        except Exception as e:
            print(f"Error processing Outlook Calendar OAuth: {e}")
            return []
    
    def _get_outlook_access_token_delegated(self):
        """Get access token for Microsoft Graph API using delegated permissions"""
        try:
            if not os.path.exists(OUTLOOK_CREDENTIALS_FILE):
                return None
                
            with open(OUTLOOK_CREDENTIALS_FILE, 'r') as f:
                config = json.load(f)
            
            # Create MSAL app for delegated permissions
            msal_app = msal.ConfidentialClientApplication(
                config['client_id'],
                authority=f"https://login.microsoftonline.com/{config['tenant_id']}",
                client_credential=config['client_secret'],
            )
            
            # Try to get token from cache first
            if os.path.exists(OUTLOOK_TOKEN_FILE):
                try:
                    with open(OUTLOOK_TOKEN_FILE, 'r') as f:
                        token_data = json.load(f)
                    
                    # Check if token is still valid
                    if token_data.get('access_token') and token_data.get('expires_at'):
                        if datetime.now().timestamp() < token_data['expires_at'] - 300:  # 5 min buffer
                            return token_data['access_token']
                    
                    # Try to refresh token if we have a refresh token
                    if token_data.get('refresh_token'):
                        result = msal_app.acquire_token_by_refresh_token(
                            token_data['refresh_token'],
                            scopes=['https://graph.microsoft.com/Calendars.Read', 'https://graph.microsoft.com/User.Read']
                        )
                        
                        if result and 'access_token' in result:
                            # Save refreshed token
                            new_token_data = {
                                'access_token': result['access_token'],
                                'refresh_token': result.get('refresh_token', token_data['refresh_token']),
                                'expires_at': datetime.now().timestamp() + result.get('expires_in', 3600)
                            }
                            with open(OUTLOOK_TOKEN_FILE, 'w') as f:
                                json.dump(new_token_data, f)
                            
                            return result['access_token']
                except Exception as refresh_error:
                    print(f"Error refreshing Outlook token: {refresh_error}")
            
            # No valid token available - user needs to authenticate
            return None
                
        except Exception as e:
            print(f"Error getting Outlook access token: {e}")
            return None

    def get_all_events(self, days_ahead=30):
        """Aggregate events from all calendar sources"""
        all_events = []
        
        # Fetch from all sources
        google_events = self.get_google_events(days_ahead)
        apple_events = self.get_apple_events(days_ahead)
        outlook_events = self.get_outlook_events(days_ahead)
        
        print("google_events", google_events)
        print("apple_events", apple_events)
        print("outlook_events", outlook_events)
        
        all_events.extend(google_events)
        all_events.extend(apple_events)
        all_events.extend(outlook_events)
        
        # Sort by start time (handle timezone-aware and naive datetimes)
        def parse_datetime(dt_string):
            try:
                dt = parser.parse(dt_string)
                # If it's timezone-naive, assume UTC
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                return dt
            except:
                # Fallback for any parsing issues
                return datetime.now(timezone.utc)
        
        all_events.sort(key=lambda x: parse_datetime(x['start']))
        
        return all_events

# Initialize the calendar aggregator
calendar_aggregator = CalendarAggregator()

@app.route('/')
def index():
    """Main dashboard page"""
    if not calendar_aggregator.authenticated:
        # Try to authenticate on startup
        calendar_aggregator.authenticate_google()
    return render_template('dashboard.html')

@app.route('/auth/google')
def auth_google():
    """Start Google OAuth flow"""
    if not os.path.exists(CREDENTIALS_FILE):
        return "Google credentials file not found. Please check documentation.", 400
    
    flow = Flow.from_client_secrets_file(
        CREDENTIALS_FILE, 
        scopes=SCOPES,
        redirect_uri=url_for('auth_callback', _external=True)
    )
    
    authorization_url, state = flow.authorization_url(
        access_type='offline',
        include_granted_scopes='true'
    )
    
    session['state'] = state
    return redirect(authorization_url)

@app.route('/auth/callback')
def auth_callback():
    """Handle Google OAuth callback"""
    state = session.get('state')
    
    flow = Flow.from_client_secrets_file(
        CREDENTIALS_FILE,
        scopes=SCOPES,
        state=state,
        redirect_uri=url_for('auth_callback', _external=True)
    )
    
    # Get authorization response
    flow.fetch_token(authorization_response=request.url)
    
    # Save the credentials
    creds = flow.credentials
    os.makedirs(os.path.dirname(TOKEN_FILE), exist_ok=True)
    with open(TOKEN_FILE, 'w') as token:
        token.write(creds.to_json())
    
    # Update the calendar aggregator
    calendar_aggregator.google_service = build('calendar', 'v3', credentials=creds)
    calendar_aggregator.authenticated = True
    
    return redirect('/')

@app.route('/auth/outlook')
def auth_outlook():
    """Start Outlook OAuth flow"""
    if not os.path.exists(OUTLOOK_CREDENTIALS_FILE):
        return "Outlook credentials file not found. Please check documentation.", 400
    
    try:
        with open(OUTLOOK_CREDENTIALS_FILE, 'r') as f:
            config = json.load(f)
        
        # Create MSAL app for delegated permissions
        msal_app = msal.ConfidentialClientApplication(
            config['client_id'],
            authority=f"https://login.microsoftonline.com/{config['tenant_id']}",
            client_credential=config['client_secret'],
        )
        
        # Get authorization URL
        auth_url = msal_app.get_authorization_request_url(
            scopes=['https://graph.microsoft.com/Calendars.Read', 'https://graph.microsoft.com/User.Read'],
            redirect_uri=url_for('auth_outlook_callback', _external=True)
        )
        
        return redirect(auth_url)
        
    except Exception as e:
        return f"Error starting Outlook authentication: {e}", 500

@app.route('/auth/outlook/callback')
def auth_outlook_callback():
    """Handle Outlook OAuth callback"""
    if 'code' not in request.args:
        error = request.args.get('error', 'Unknown error')
        error_description = request.args.get('error_description', 'No error description')
        return f"Authorization failed: {error} - {error_description}", 400
    
    try:
        with open(OUTLOOK_CREDENTIALS_FILE, 'r') as f:
            config = json.load(f)
        
        # Create MSAL app
        msal_app = msal.ConfidentialClientApplication(
            config['client_id'],
            authority=f"https://login.microsoftonline.com/{config['tenant_id']}",
            client_credential=config['client_secret'],
        )
        
        # Exchange authorization code for tokens
        result = msal_app.acquire_token_by_authorization_code(
            request.args['code'],
            scopes=['https://graph.microsoft.com/Calendars.Read', 'https://graph.microsoft.com/User.Read'],
            redirect_uri=url_for('auth_outlook_callback', _external=True)
        )
        
        if 'access_token' in result:
            # Save the tokens
            token_data = {
                'access_token': result['access_token'],
                'refresh_token': result.get('refresh_token'),
                'expires_at': datetime.now().timestamp() + result.get('expires_in', 3600),
                'scope': result.get('scope', [])
            }
            
            os.makedirs(os.path.dirname(OUTLOOK_TOKEN_FILE), exist_ok=True)
            with open(OUTLOOK_TOKEN_FILE, 'w') as f:
                json.dump(token_data, f)
            
            # Update authentication status
            calendar_aggregator.outlook_authenticated = True
            
            return redirect('/')
        else:
            error = result.get('error', 'Unknown error')
            error_description = result.get('error_description', 'No error description')
            return f"Token exchange failed: {error} - {error_description}", 500
            
    except Exception as e:
        return f"Error handling Outlook callback: {e}", 500

@app.route('/api/events')
def get_events():
    """API endpoint to fetch all calendar events"""
    days_ahead = request.args.get('days', 30, type=int)
    events = calendar_aggregator.get_all_events(days_ahead)
    return jsonify(events)

@app.route('/api/calendars')
def get_calendars():
    """API endpoint to get available calendar sources"""
    # Check Google Calendar availability (public URL or OAuth)
    google_enabled = False
    google_method = None
    
    # Check for public URL configuration first (default)
    if os.path.exists(GOOGLE_CONFIG_FILE):
        try:
            with open(GOOGLE_CONFIG_FILE, 'r') as f:
                config = json.load(f)
            if config.get('access_method') == 'public_url' and config.get('ics_url'):
                google_enabled = True
                google_method = 'Public URL'
        except:
            pass
    
    # Fallback to OAuth if no public URL or if OAuth is specified
    if not google_enabled:
        if calendar_aggregator.authenticated:
            google_enabled = True
            google_method = 'OAuth'
    
    apple_enabled = os.path.exists(APPLE_CONFIG_FILE)
    
    # Check Outlook Calendar configuration (prioritize public URL over OAuth)
    outlook_enabled = False
    outlook_name = 'Outlook Calendar (Setup Required)'
    outlook_method = None
    
    # Check for public URL configuration first (default)
    if os.path.exists(OUTLOOK_CONFIG_FILE):
        try:
            with open(OUTLOOK_CONFIG_FILE, 'r') as f:
                config = json.load(f)
            if config.get('access_method') == 'public_url' and config.get('ics_url'):
                outlook_enabled = True
                outlook_method = 'Public URL'
                outlook_name = f'Outlook Calendar ({outlook_method})'
        except:
            pass
    
    # Fallback to OAuth if no public URL
    if not outlook_enabled and os.path.exists(OUTLOOK_CREDENTIALS_FILE):
        outlook_authenticated = calendar_aggregator.authenticate_outlook()
        if outlook_authenticated:
            outlook_enabled = True
            outlook_method = 'OAuth'
            outlook_name = f'Outlook Calendar ({outlook_method})'
        else:
            outlook_name = 'Outlook Calendar (Sign-In Required)'
    
    google_name = f'Google Calendar ({google_method})' if google_method else 'Google Calendar'
    
    return jsonify([
        {'name': google_name, 'color': '#4285F4', 'enabled': google_enabled},
        {'name': 'Apple Calendar', 'color': '#007AFF', 'enabled': apple_enabled},
        {'name': outlook_name, 'color': '#0078D4', 'enabled': outlook_enabled}
    ])

if __name__ == '__main__':
    # Create necessary directories
    os.makedirs('credentials', exist_ok=True)
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    
    print("Calendar Dashboard starting...")
    print("Visit http://localhost:8080 to view the dashboard")
    print("If Google Calendar needs authentication, click the 'Authenticate Google Calendar' button")
    
    app.run(debug=True, host='0.0.0.0', port=8080)