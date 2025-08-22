# Outlook Calendar Setup Guide

This guide explains how to configure Microsoft Outlook Calendar integration for the Calendar Dashboard. There are **two methods** available:

1. **Public ICS URL (Recommended)** - Simple setup, no API registration required
2. **Microsoft Graph API (OAuth)** - Full API access, requires Azure AD registration

## Method 1: Public ICS URL (Easiest Setup)

If you want to share your Outlook calendar publicly or with specific people, you can use the ICS URL method:

### Step 1: Get Your Outlook Calendar ICS URL

1. **In Outlook.com (web)**:
   - Go to [Outlook.com Calendar](https://outlook.live.com/calendar)
   - Click on the calendar you want to share
   - Click the "Share" button or settings gear icon
   - Select "Publish calendar" or "Share this calendar"
   - Choose "Can view all details" or appropriate permission level
   - Copy the ICS URL (ends with `.ics`)

2. **In Outlook desktop app**:
   - Right-click on the calendar you want to share
   - Select "Properties" or "Sharing"
   - Choose "Publish this calendar" or "Share"
   - Select permission level and copy the ICS URL

### Step 2: Configure the Application

Create a file `credentials/outlook_calendar_config.json`:

```json
{
    "access_method": "public_url",
    "ics_url": "https://outlook.live.com/owa/calendar/00000000-0000-0000-0000-000000000000/your-calendar-id/cid-YOUR-ID/calendar.ics"
}
```

Replace the URL with your actual Outlook calendar ICS URL.

### Step 3: Test the Configuration

1. Start the application: `python app.py`
2. Visit `http://localhost:8080`
3. Your Outlook Calendar should appear with a checkmark and events should be visible

**That's it!** No API registration or authentication required.

---

## Method 2: Microsoft Graph API (OAuth)

Use this method if you need private calendar access or the public ICS method doesn't work for your setup.

## Prerequisites

- Microsoft account with Outlook/Office 365 access
- Python virtual environment activated
- Azure Active Directory app registration (for API access)

## Overview

Outlook Calendar integration uses Microsoft Graph API, which provides access to Office 365 and Outlook.com calendar data. This implementation uses OAuth 2.0 Authorization Code flow with delegated permissions.

## Step 1: Register Application in Azure Portal

1. Go to the [Azure Portal](https://portal.azure.com/)
2. Navigate to **Azure Active Directory** > **App registrations**
3. Click **New registration**
4. Fill out the registration form:
   - **Name**: "Calendar Dashboard"
   - **Supported account types**: "Accounts in any organizational directory and personal Microsoft accounts"
   - **Redirect URI**: Select "Web" and enter `http://localhost:8080/auth/outlook/callback`
5. Click **Register**

## Step 2: Configure API Permissions

1. In your app registration, go to **API permissions**
2. Click **Add a permission**
3. Select **Microsoft Graph**
4. Choose **Delegated permissions**
5. Add the following permissions:
   - `Calendars.Read`
   - `Calendars.Read.Shared`
   - `User.Read`
6. Click **Add permissions**
7. Click **Grant admin consent** (if you have admin rights) or request admin approval

**Important**: Make sure to select "Delegated permissions" NOT "Application permissions" for the OAuth 2.0 Authorization Code flow to work properly.

## Step 3: Create Client Secret

1. Go to **Certificates & secrets**
2. Click **New client secret**
3. Add a description and choose expiration period
4. Click **Add**
5. **Important**: Copy the secret value immediately (it won't be shown again)

## Step 4: Note Application Details

From your app registration, record:
- **Application (client) ID** (from Overview page)
- **Directory (tenant) ID** (from Overview page)  
- **Client secret** (from previous step)

## Step 5: Install Dependencies

```bash
source venv/bin/activate
pip install msal requests
```

## Step 6: Configure Application

Create a file `credentials/outlook_credentials.json`:

```json
{
    "client_id": "your-application-client-id",
    "client_secret": "your-client-secret", 
    "tenant_id": "your-tenant-id-or-common"
}
```

**Notes:**
- Use `"common"` for tenant_id if supporting both personal and work accounts
- Use your specific tenant_id for organization-only access
- Keep client_secret secure and never commit to version control

## Step 7: Test OAuth Configuration

1. **Start the application:**
   ```bash
   source venv/bin/activate
   python app.py
   ```

2. **Sign in to your Microsoft account:**
   - Visit `http://localhost:8080` in your browser
   - Click the "Sign in to Outlook" button when it appears
   - Complete the Microsoft authentication flow
   - You'll be redirected back to the dashboard

3. **Verify integration:**
   - Check that "Outlook Calendar (OAuth) ✓" appears in the dashboard
   - Your Outlook Calendar events should now appear in the unified view

## Authentication Flow

The application uses **OAuth 2.0 Authorization Code Flow** with delegated permissions:

1. User clicks "Sign in to Outlook" button in the dashboard
2. User is redirected to Microsoft's authorization server
3. User signs in with their Microsoft account credentials
4. Microsoft redirects back to the application with an authorization code
5. Application exchanges the code for access and refresh tokens
6. Access token is used to call Microsoft Graph API on behalf of the user
7. Calendar events are fetched and displayed in the dashboard

**Benefits of this approach:**
- Works with both personal and organizational Microsoft accounts
- User maintains control over their data
- Tokens are automatically refreshed when expired
- Secure, industry-standard OAuth 2.0 flow

## Alternative Setup: Personal Account Access

For personal Microsoft accounts (outlook.com, hotmail.com), you may need delegated permissions:

1. In Azure Portal, ensure permissions are set to "Delegated" not "Application"
2. Add `User.Read` and `Calendars.Read` as delegated permissions
3. Use authorization code flow instead of client credentials

This would require implementing interactive authentication in the web interface.

## Alternative Setup Methods

### Method 1: Personal Microsoft Account (Outlook.com)

For personal accounts, you can use a simpler setup:
- Use `https://login.microsoftonline.com/common` as authority
- Focus on personal account permissions

### Method 2: Exchange Web Services (EWS)

For older Exchange servers or specific enterprise setups:

```bash
pip install exchangelib
```

Example configuration:
```python
from exchangelib import Credentials, Account

credentials = Credentials(username='user@company.com', password='password')
account = Account('user@company.com', credentials=credentials, autodiscover=True)

# Access calendar
for item in account.calendar.all():
    print(item.subject, item.start, item.end)
```

## Current Implementation Status

The current implementation includes:

**Public ICS URL Method:**
- ✅ Direct ICS file parsing (same as Google/Apple Calendar)
- ✅ No authentication required
- ✅ Works with published/shared Outlook calendars
- ✅ Event fetching and formatting
- ✅ Simple one-file configuration

**Microsoft Graph API Method:**
- ✅ Full Microsoft Graph API integration
- ✅ OAuth 2.0 Authorization Code flow with delegated permissions
- ✅ Interactive user authentication via web interface
- ✅ Automatic token management and refresh
- ✅ Support for both personal and organizational accounts
- ✅ Private calendar access
- ✅ Error handling and logging

**Not Implemented:**
- ❌ Exchange Web Services integration (not needed for modern accounts)

## Setup Method Comparison

| Feature | Public ICS URL | Microsoft Graph API |
|---------|----------------|---------------------|
| Setup Complexity | ⭐ Very Easy | ⭐⭐⭐ Complex |
| Authentication Required | ❌ None | ✅ OAuth 2.0 |
| Calendar Privacy | 📖 Published/Shared only | 🔒 Private calendars |
| API Registration | ❌ Not required | ✅ Azure AD required |
| Real-time Updates | ⏱️ ICS refresh intervals | ⚡ Real-time API |
| Recommended For | Public calendars, simple setup | Private calendars, enterprise |

**Recommendation:** Start with the Public ICS URL method for most use cases. Only use Microsoft Graph API if you need access to private calendars or real-time updates.

## Troubleshooting

### Authentication Issues
- Verify client ID, secret, and tenant ID are correct
- Check that redirect URI matches exactly in Azure portal
- Ensure proper API permissions are granted

### API Call Failures
- Check access token is valid and not expired
- Verify Microsoft Graph API permissions
- Monitor rate limits and implement proper error handling

### Permission Errors
- Ensure admin consent has been granted for organizational accounts
- Check that user has necessary calendar permissions
- Verify scopes requested match permissions granted

## Security Considerations

- Store credentials securely, never in version control
- Use HTTPS in production for redirect URIs  
- Implement proper token storage and refresh
- Follow OAuth 2.0 security best practices
- Regularly rotate client secrets

## API Limits and Quotas

- Microsoft Graph has throttling limits
- Personal accounts: 10,000 requests per 10 minutes
- Enterprise accounts: Higher limits available
- Implement retry logic and respect rate limiting headers

## Testing

### Test with Microsoft Graph Explorer
1. Go to [Graph Explorer](https://developer.microsoft.com/en-us/graph/graph-explorer)
2. Sign in with your Microsoft account
3. Test calendar queries: `GET /me/events`
4. Verify permissions and data access

## Production Considerations

- Use certificate-based authentication for higher security
- Implement proper error handling and logging
- Cache tokens appropriately with refresh logic
- Monitor API usage and costs
- Consider using Microsoft Graph SDK for Python

## Next Steps

After successful setup, Outlook Calendar events will appear with a blue color indicator in the dashboard.

For production deployment:
1. Register a production redirect URI
2. Configure proper secret management
3. Implement token refresh logic
4. Add comprehensive error handling