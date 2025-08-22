# Google Calendar Setup Guide

This guide explains how to configure Google Calendar integration for the Calendar Dashboard. Google Calendar supports two access methods:

1. **Public/Secret URL Method** (Recommended - Default)
2. **OAuth Method** (Advanced)

## Prerequisites

- A Google account with Google Calendar enabled
- Python virtual environment activated
- Calendar Dashboard project set up

## Method 1: Public/Secret URL (Recommended)

This method uses Google Calendar's public or secret ICS URLs to access calendar data without requiring OAuth setup.

### Step 1: Get Your Calendar's ICS URL

#### Option A: Public Calendar (makes calendar visible to everyone)

1. Open [Google Calendar](https://calendar.google.com) in your web browser
2. On the left side, find the calendar you want to share
3. Click the three dots (⋮) next to your calendar name
4. Select **"Settings and sharing"**
5. Scroll down to **"Access permissions for events"**
6. Check **"Make available to public"**
7. Scroll down to **"Integrate calendar"**
8. Copy the **"Public address in iCal format"** URL

#### Option B: Secret Calendar (private but shareable via URL)

1. Follow steps 1-4 from Option A
2. Skip the "Make available to public" step (keep calendar private)
3. Scroll down to **"Integrate calendar"**
4. Copy the **"Secret address in iCal format"** URL

### Step 2: Configure Calendar URL

Create a file `credentials/google_calendar_config.json`:

```json
{
    "access_method": "public_url",
    "ics_url": "https://calendar.google.com/calendar/ical/your-calendar-id/public/basic.ics",
    "calendar_name": "My Google Calendar"
}
```

Replace the `ics_url` with the URL you copied from Step 1.

### Step 3: Test Configuration

1. Start your application:
   ```bash
   source venv/bin/activate
   python app.py
   ```

2. Visit `http://localhost:8080/api/calendars` to verify Google Calendar is enabled

3. Visit `http://localhost:8080/api/events` to see your calendar events

## Method 2: OAuth Authentication (Advanced)

Use this method if you need programmatic access to private calendars or want to avoid public sharing.

### Step 1: Create Google Cloud Project

1. Go to the [Google Cloud Console](https://console.cloud.google.com/)
2. Click "Select a project" and then "New Project"
3. Enter a project name (e.g., "Calendar Dashboard")
4. Click "Create"

## Step 2: Enable Google Calendar API

1. In the Google Cloud Console, go to **APIs & Services** > **Library**
2. Search for "Google Calendar API"
3. Click on "Google Calendar API" and click "Enable"

## Step 3: Create OAuth Credentials

1. Go to **APIs & Services** > **Credentials**
2. Click "Create Credentials" > "OAuth client ID"
3. If prompted, configure the OAuth consent screen:
   - Choose "External" user type
   - Fill in the required fields (App name, User support email, Developer contact email)
   - **Important**: Add your email to test users
4. For Application type, select **"Web application"**
5. Enter a name for your OAuth client (e.g., "Calendar Dashboard Web Client")
6. In **Authorized redirect URIs**, add:
   ```
   http://localhost:8080/auth/callback
   ```
7. Click "Create"

## Step 4: Download Credentials

1. After creating the OAuth client, click the download button (⬇️) next to your client ID
2. Save the downloaded JSON file as `credentials/google_credentials.json` in your project directory

## Step 5: Set up Directory Structure

Make sure your project has the following structure:

```
web-calendar/
├── credentials/
│   └── google_credentials.json  # Downloaded from Google Cloud Console
├── app.py
├── templates/
│   └── dashboard.html
└── venv/
```

## Step 6: Test the Integration

1. **Start the application:**
   ```bash
   source venv/bin/activate
   python app.py
   ```

2. **Open the dashboard:**
   Visit `http://localhost:8080` in your browser

3. **Authenticate with Google:**
   - If Google Calendar is not authenticated, you'll see "Google Calendar (Setup Required)"
   - Click the **"Authenticate Google Calendar"** button
   - You'll be redirected to Google's authorization page
   - Grant permission to access your calendar
   - You'll be redirected back to the dashboard

4. **View your calendar events:**
   - After authentication, click **"Refresh Events"**
   - Your Google Calendar events will appear in the dashboard

## Troubleshooting

### Error: "Credentials file not found"
- Ensure the `google_credentials.json` file is in the `credentials/` directory
- Check that the file is a valid JSON file downloaded from Google Cloud Console

### Error: "Access blocked: This app's request is invalid"
- Make sure you selected **"Web application"** as the OAuth client type
- Verify the redirect URI is exactly: `http://localhost:8080/auth/callback`
- Ensure you've added your email as a test user in the OAuth consent screen

### Error: "redirect_uri_mismatch"
- Check that your OAuth client has the correct redirect URI: `http://localhost:8080/auth/callback`
- Remove any other redirect URIs to avoid conflicts
- Save the OAuth client configuration in Google Cloud Console

### Error: "Access blocked: Calendar Dashboard has not completed Google verification"
- This is normal for apps in testing mode
- Add your email address as a test user in the OAuth consent screen
- Go to **APIs & Services** > **OAuth consent screen** > **Test users** > **Add Users**

## Security Notes

- Never commit the `credentials/` directory to version control
- Add `credentials/` to your `.gitignore` file
- Keep your credentials file secure and don't share it publicly
- Regularly review and rotate your OAuth credentials

## API Limits

- Google Calendar API has daily usage limits
- For production use, consider implementing proper error handling and rate limiting
- Monitor your API usage in the Google Cloud Console

## Important Notes

### Public Dashboard Concept
This setup allows you (the calendar owner) to authenticate once, and then **anyone** who visits your dashboard URL can see your calendar events without needing to authenticate themselves. This is perfect for:
- Family calendar displays
- Office dashboards showing team schedules  
- Public event calendars
- Shared calendars for organizations

### Authentication is One-Time
- Only you (the owner) need to authenticate with Google
- The authentication token is saved and reused
- Visitors to your dashboard see your events immediately
- No login required for dashboard visitors

### Step 6: Configure OAuth Method (Optional)

If you want to use OAuth instead of public URL, create `credentials/google_calendar_config.json`:

```json
{
    "access_method": "oauth",
    "calendar_name": "My Google Calendar"
}
```

## Configuration Options

You can choose between access methods by configuring `credentials/google_calendar_config.json`:

### Public URL Method (Default)
```json
{
    "access_method": "public_url",
    "ics_url": "https://calendar.google.com/calendar/ical/your-calendar-id/public/basic.ics",
    "calendar_name": "My Google Calendar"
}
```

### OAuth Method
```json
{
    "access_method": "oauth",
    "calendar_name": "My Google Calendar"
}
```

### Automatic Detection
If no configuration file exists, the system will:
1. Try OAuth if `google_credentials.json` exists
2. Show "not configured" status if no credentials are found

## Troubleshooting Both Methods

### Public URL Method Issues

**Problem**: "No events showing from Google Calendar"
- Verify the ICS URL is correct by opening it in a browser
- Check that the calendar is set to public or has the secret link
- Ensure the URL starts with `https://calendar.google.com/calendar/ical/`

**Problem**: "Error fetching Google Calendar from URL"
- Check your internet connection
- Verify the calendar permissions haven't changed
- Try regenerating the secret URL in Google Calendar settings

### OAuth Method Issues

**Problem**: "Credentials file not found"
- Ensure the `google_credentials.json` file is in the `credentials/` directory
- Check that the file is a valid JSON file downloaded from Google Cloud Console

**Problem**: "Access blocked: This app's request is invalid"
- Make sure you selected **"Web application"** as the OAuth client type
- Verify the redirect URI is exactly: `http://localhost:8080/auth/callback`
- Ensure you've added your email as a test user in the OAuth consent screen

## Method Comparison

| Feature | Public URL Method | OAuth Method |
|---------|------------------|--------------|
| Setup Complexity | Simple | Complex |
| Privacy | Requires public/secret sharing | Full privacy control |
| Refresh Rate | Google controlled (12-24+ hours) | Real-time |
| API Limits | None | Google API quotas apply |
| Authentication | None required | One-time OAuth |
| Multiple Calendars | One calendar per config | All accessible calendars |

## Security Considerations

### Public URL Method
- Secret URLs should be treated as passwords
- Anyone with the URL can access your calendar
- Consider creating a separate calendar for public events

### OAuth Method
- Never commit the `credentials/` directory to version control
- Add `credentials/` to your `.gitignore` file
- Keep your credentials file secure and don't share it publicly
- Regularly review and rotate your OAuth credentials

## Next Steps

After successful setup, your Google Calendar events will appear in the dashboard with a blue color indicator. The dashboard is now ready to be shared with others who want to view your calendar.

## Advanced Configuration

### Multiple Google Calendars
Currently, each configuration supports one calendar. For multiple calendars:
1. Create separate configuration files
2. Modify the application to support multiple configs
3. Or use the OAuth method which can access multiple calendars