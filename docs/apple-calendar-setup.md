# Apple Calendar Setup Guide

This guide explains how to configure Apple Calendar integration for the Calendar Dashboard using iCloud Calendar sharing.

## Prerequisites

- iCloud account with Calendar access
- Calendar app (macOS/iOS) or iCloud.com access
- Python virtual environment activated

## Overview

Apple Calendar integration uses publicly shared iCloud calendar URLs (webcal://) to access calendar data. This is a read-only integration that works across platforms without requiring personal credentials.

## Method 1: iCloud Calendar Public Sharing (Recommended)

### Step 1: Share Your iCloud Calendar

#### Using macOS Calendar App:
1. Open Calendar app on macOS
2. Right-click on the calendar you want to share in the sidebar
3. Select "Share Calendar..."
4. Choose "Public Calendar"
5. Click "Turn On Sharing"
6. Copy the provided webcal:// URL

#### Using iOS Calendar App:
1. Open Calendar app on iOS
2. Tap "Calendars" at the bottom
3. Tap the (i) icon next to your calendar
4. Tap "Add Person"
5. Toggle "Public Calendar" on
6. Copy the webcal:// URL

#### Using iCloud.com:
1. Go to [iCloud.com](https://icloud.com) and sign in
2. Click on Calendar
3. Click the sharing icon next to your calendar name
4. Enable "Public Calendar"
5. Copy the provided webcal:// URL

### Step 2: Configure Calendar URL

Create a file `credentials/apple_calendar_config.json`:

```json
{
    "webcal_url": "webcal://p01-calendarws.icloud.com/ca/subscribe/1/your-calendar-id",
    "calendar_name": "Your Calendar Name"
}
```

Replace the `webcal_url` with the URL you copied from Step 1.

### Step 3: Verify Access

Test that your calendar is publicly accessible:
1. Open the webcal:// URL in a web browser (replace `webcal://` with `http://`)
2. You should see an ICS file download or display
3. If you get an error, ensure the calendar is set to "Public"

## Method 2: Manual ICS File Import

### For One-time Setup or Private Calendars

1. In Calendar app, select **File** > **Export** > **Export**
2. Choose calendars to export
3. Save as `.ics` file in the `credentials/` folder
4. Update the configuration to use the local file

Create `credentials/apple_calendar_config.json`:

```json
{
    "ics_file": "credentials/my_calendar.ics",
    "calendar_name": "My Apple Calendar"
}
```

## Current Implementation Status

The current implementation includes:
- ✅ Webcal URL integration with ICS parsing
- ✅ Local ICS file support
- ✅ Automatic event parsing and formatting
- ❌ Real-time calendar updates (manual refresh required)

## Troubleshooting

### Calendar Not Loading
- Verify the webcal:// URL is correct and publicly accessible
- Test the URL in a browser (replace `webcal://` with `http://`)
- Ensure the calendar is set to "Public" in iCloud settings

### ICS File Issues
- Check that the ICS file exists in the specified path
- Verify the file is a valid ICS format (exported from Calendar app)
- Ensure file permissions allow reading

### Connection Errors
- Check internet connection for webcal:// URLs
- Verify iCloud services are operational
- Try accessing the calendar URL directly in a browser

## Security Considerations

- Public calendar sharing exposes your events to anyone with the URL
- Consider creating a separate calendar for public events
- Never include sensitive information in publicly shared calendars
- Regularly review who has access to shared calendars

## Limitations

- Read-only access (cannot create or modify events)
- Public sharing required for webcal:// method
- Manual refresh needed for updates (not real-time)
- Some calendar properties may not be available through ICS format

## Next Steps

Choose the integration method that best fits your needs:
- **Webcal URL**: Best for real-time public calendar sharing
- **ICS File**: Best for private calendars or one-time import

After setup, Apple Calendar events will appear with a blue color indicator in the dashboard.