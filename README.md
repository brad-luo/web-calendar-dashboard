# Calendar Dashboard

A unified web-based dashboard that aggregates events from multiple calendar sources including Google Calendar, Apple Calendar, and Microsoft Outlook Calendar.

## Features

- 📅 **Unified Dashboard**: View all your calendar events in one place
- 🔗 **Multiple Integrations**: Support for Google, Apple, and Outlook calendars
- 🎨 **Clean Interface**: Modern, responsive web design
- 🔄 **Real-time Sync**: Fetch events on-demand with refresh functionality
- 🏷️ **Source Identification**: Color-coded events by calendar source
- 📱 **Mobile Friendly**: Responsive design works on all devices

## Project Structure

```
web-calendar/
├── app.py                          # Main Flask application
├── templates/
│   └── dashboard.html              # Web interface template
├── docs/                           # Documentation
│   ├── google-calendar-setup.md    # Google Calendar integration guide
│   ├── apple-calendar-setup.md     # Apple Calendar integration guide
│   └── outlook-calendar-setup.md   # Outlook Calendar integration guide
├── credentials/                    # API credentials (not in version control)
│   ├── google_credentials.json     # Google OAuth credentials (OAuth method)
│   ├── google_calendar_config.json # Google Calendar config (public URL method)
│   ├── google_token.json          # Google access token (auto-generated)
│   ├── apple_calendar_config.json  # Apple Calendar config
│   └── outlook_config.json         # Outlook Calendar config
├── venv/                           # Python virtual environment
├── requirements.txt                # Python dependencies
└── README.md                       # This file
```

## Quick Start

### Prerequisites

- Python 3.8 or higher
- Google account with calendar access (optional)
- Apple iCloud account with Calendar access (optional)
- Web browser

### Installation

1. **Clone or download this project:**
   ```bash
   cd web-calendar
   ```

2. **Create and activate virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up calendar integrations (optional):**
   - **Google Calendar**: Follow [docs/google-calendar-setup.md](docs/google-calendar-setup.md) - supports public URL or OAuth
   - **Apple Calendar**: Follow [docs/apple-calendar-setup.md](docs/apple-calendar-setup.md) - uses iCloud sharing

5. **Run the application:**
   ```bash
   source venv/bin/activate  # Make sure virtual environment is active
   python app.py
   ```

6. **Open your browser:**
   - Navigate to `http://localhost:8080`
   - Authenticate calendars as needed
   - Your calendar events will appear in the unified dashboard

## Calendar Integration Setup

The application supports three calendar sources. Each requires different setup procedures:

### 🔵 Google Calendar

**Status: ✅ Fully integrated with dual access methods**

**Method 1: Public/Secret URL (Recommended - Default)**
1. Get your calendar's public or secret ICS URL from Google Calendar settings
2. Create `credentials/google_calendar_config.json` with the URL
3. Events sync automatically (no authentication required)

**Method 2: OAuth Authentication (Advanced)**
1. Follow the detailed guide: [docs/google-calendar-setup.md](docs/google-calendar-setup.md)
2. Set up Google Cloud project and enable Calendar API
3. Create "Web application" OAuth client with redirect URI: `http://localhost:8080/auth/callback`
4. Download OAuth credentials to `credentials/google_credentials.json`
5. Authenticate through the web interface when prompted

### 🍎 Apple Calendar

**Status: ✅ Fully integrated with iCloud Calendar sharing**

1. Follow the guide: [docs/apple-calendar-setup.md](docs/apple-calendar-setup.md)
2. Share your iCloud calendar publicly to get a webcal:// URL
3. Configure the URL in `credentials/apple_calendar_config.json`
4. Events will automatically sync from your shared Apple Calendar

### 🔵 Microsoft Outlook

**Status: ⚠️ Requires additional setup**

1. Follow the guide: [docs/outlook-calendar-setup.md](docs/outlook-calendar-setup.md)
2. Register application in Azure Portal
3. Configure Microsoft Graph API permissions
4. Current version shows mock data - follow docs for full integration

## Usage

### Starting the Dashboard

```bash
# Activate virtual environment
source venv/bin/activate

# Run the application
python app.py
```

### Accessing the Web Interface

1. **Open web browser:** Navigate to `http://localhost:8080`
2. **First-time setup:** If Google Calendar shows "(Setup Required)":
   - Click **"Authenticate Google Calendar"** button
   - Complete Google OAuth authentication in your browser
   - You'll be redirected back to the dashboard
3. **View events:** Click "Refresh Events" to see your calendar
4. **Share the dashboard:** Anyone can visit `http://localhost:8080` to see your calendar (no login required for visitors)

### API Endpoints

The application also provides REST API endpoints:

- `GET /api/events` - Fetch all calendar events
- `GET /api/calendars` - Get available calendar sources and status

Example API usage:
```bash
curl http://localhost:8080/api/events
curl http://localhost:8080/api/events?days=7  # Next 7 days only
curl http://localhost:8080/api/calendars     # Check authentication status
```

## Configuration

### Environment Variables

You can configure the application using environment variables:

```bash
export FLASK_DEBUG=True          # Enable debug mode
export FLASK_PORT=8080           # Set custom port (default: 8080)
export CALENDAR_DAYS_AHEAD=30    # Default event range
```

### Credential Files

All credential files should be placed in the `credentials/` directory:

```
credentials/
├── google_credentials.json      # OAuth client from Google Cloud Console (OAuth method)
├── google_calendar_config.json  # Google Calendar public URL configuration
├── google_token.json           # Auto-generated after OAuth authentication
├── apple_calendar_config.json   # Apple Calendar configuration
└── outlook_config.json          # Outlook/Microsoft configuration (future)
```

**Important**: Never commit credential files to version control!

## Development

### Adding New Calendar Sources

To add support for additional calendar services:

1. Create a new method in the `CalendarAggregator` class
2. Follow the existing pattern for event formatting
3. Add the new source to the `get_all_events()` method
4. Create documentation in the `docs/` directory

### Customizing the Interface

The web interface can be customized by editing:
- `templates/dashboard.html` - HTML structure and styling
- Modify the CSS styles in the `<style>` section
- Update JavaScript for additional functionality

### Running in Development Mode

```bash
export FLASK_DEBUG=True
python app.py
```

This enables auto-reload when files change and provides detailed error messages.

## Security Considerations

### Credential Security

- Never commit credential files to version control
- Add `credentials/` to `.gitignore`
- Use environment variables for sensitive configuration in production
- Regularly rotate API keys and OAuth tokens

### Network Security

- Use HTTPS in production environments
- Configure proper CORS settings for API access
- Implement rate limiting for API endpoints
- Validate and sanitize all user inputs

### Access Control

- Review OAuth permission scopes regularly
- Use principle of least privilege for API access
- Monitor API usage and access logs
- Implement proper session management for multi-user scenarios

## Troubleshooting

### Common Issues

1. **"Credentials file not found"**
   - Ensure credential files are in the `credentials/` directory
   - Check file names match exactly what the app expects
   - Verify file permissions are readable

2. **"Permission denied" errors**
   - Review OAuth consent and permissions
   - Check that APIs are enabled in respective consoles
   - Verify user has calendar access permissions

3. **"No events showing"**
   - Check that calendars have events in the specified date range
   - Verify API credentials are working
   - Look for errors in the browser console or terminal output

4. **Port already in use**
   ```bash
   python app.py --port 8000  # Use different port
   ```

### Debugging

Enable debug mode for detailed error information:
```bash
export FLASK_DEBUG=True
python app.py
```

Check browser developer tools (F12) for JavaScript errors and network requests.

### Getting Help

1. Check the integration guides in the `docs/` directory
2. Review API documentation for each calendar service
3. Look for error messages in the terminal and browser console
4. Verify all prerequisites and setup steps were completed

## Deployment

### Local Network Access

The dashboard is already configured to accept connections from other devices on your network. After authentication, anyone on your local network can access:

```
http://[your-local-ip]:8080
```

To find your local IP:
- **Mac/Linux:** `ifconfig | grep inet`
- **Windows:** `ipconfig`

### Production Deployment

For production deployment, consider:

1. **Web Server**: Use a proper WSGI server like Gunicorn
2. **Reverse Proxy**: Configure nginx or Apache
3. **HTTPS**: Set up SSL certificates
4. **Environment**: Use environment variables for configuration
5. **Monitoring**: Implement logging and monitoring
6. **Scaling**: Consider database storage for tokens and caching

Example production setup:
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

## Dependencies

Core dependencies (see `requirements.txt` for complete list):

- **Flask**: Web framework
- **google-api-python-client**: Google Calendar API integration
- **google-auth**: Google authentication
- **icalendar**: Apple Calendar ICS parsing
- **requests**: HTTP client library
- **python-dateutil**: Date parsing and formatting

Install all dependencies with:
```bash
pip install -r requirements.txt
```

## Contributing

1. Fork the project
2. Create a feature branch
3. Follow the existing code style
4. Add documentation for new features
5. Test your changes thoroughly
6. Submit a pull request

## License

This project is provided as-is for educational and personal use. Please review and comply with the terms of service for each calendar service you integrate with.

## Roadmap

### Upcoming Features

- [ ] Event creation and editing capabilities
- [ ] Calendar synchronization and conflict resolution
- [ ] Email notifications for upcoming events
- [ ] Advanced filtering and search functionality
- [ ] Multiple time zone support
- [ ] Export functionality (ICS, PDF)
- [ ] Mobile app companion

### Integration Improvements

- [x] Apple Calendar integration via iCloud sharing
- [ ] Full Microsoft Graph API implementation
- [ ] Support for additional calendar services (CalDAV, etc.)
- [ ] Offline mode with local caching
- [ ] Two-way synchronization

## Support

For issues, questions, or contributions, please refer to the documentation in the `docs/` directory or create an issue in the project repository.

---

**Built with ❤️ using Python and Flask**