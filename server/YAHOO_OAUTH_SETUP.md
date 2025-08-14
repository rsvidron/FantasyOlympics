# Yahoo OAuth Setup Guide

This guide will help you set up Yahoo OAuth integration for the Fantasy Olympics application.

## Prerequisites

1. A Yahoo account
2. Access to the Yahoo Developer Console

## Step 1: Create a Yahoo App

1. Go to [Yahoo Developer Console](https://developer.yahoo.com/apps/)
2. Click "Create an App"
3. Fill in the application details:
   - **Application Name**: Fantasy Olympics (or your preferred name)
   - **Description**: Tournament management for Fantasy Olympics
   - **Application Type**: Select "Web Application"
   - **Callback Domain**: `localhost:3001` (for development)
   - **Callback URL**: `http://localhost:3001/api/auth/yahoo/callback`

4. Under "API Permissions", select:
   - **OpenID Connect Permissions**: 
     - Read user profile
     - Read user email

5. Click "Create App"

## Step 2: Get Your Credentials

After creating the app:

1. Note down your **Client ID** and **Client Secret**
2. These will be displayed in your app dashboard

## Step 3: Configure Environment Variables

Create a `.env` file in the `server/` directory with the following variables:

```env
# Yahoo OAuth Configuration
YAHOO_CLIENT_ID=your_client_id_here
YAHOO_CLIENT_SECRET=your_client_secret_here

# Application URLs (adjust for production)
FRONTEND_URL=http://localhost:5173
BACKEND_URL=http://localhost:3001
YAHOO_REDIRECT_URI=http://localhost:3001/api/auth/yahoo/callback

# JWT Secret (change this in production!)
JWT_SECRET=your_secure_jwt_secret_here
```

## Step 4: Production Setup

For production deployment:

1. **Update Yahoo App Settings**:
   - Add your production domain to "Callback Domain"
   - Update "Callback URL" to your production backend URL
   - Example: `https://your-api-domain.com/api/auth/yahoo/callback`

2. **Update Environment Variables**:
   ```env
   FRONTEND_URL=https://your-frontend-domain.com
   BACKEND_URL=https://your-api-domain.com
   YAHOO_REDIRECT_URI=https://your-api-domain.com/api/auth/yahoo/callback
   ```

## Step 5: Test the Integration

1. Start the backend server: `./start.sh`
2. Start the frontend: `npm run dev`
3. Navigate to the login page
4. Click "Continue with Yahoo"
5. You should be redirected to Yahoo for authentication
6. After approval, you'll be redirected back to the app

## Troubleshooting

### Common Issues:

1. **"Invalid redirect URI"**
   - Check that your callback URL in the Yahoo app matches exactly
   - Ensure no trailing slashes

2. **"Client ID not found"**
   - Verify your YAHOO_CLIENT_ID environment variable
   - Check that your app is properly created in Yahoo Developer Console

3. **"Invalid client secret"**
   - Verify your YAHOO_CLIENT_SECRET environment variable
   - Regenerate the secret if necessary

4. **CORS issues**
   - The backend handles redirects, so CORS shouldn't be an issue
   - If you see CORS errors, check your frontend/backend URLs

### Useful Links:

- [Yahoo OAuth 2.0 Documentation](https://developer.yahoo.com/oauth2/guide/)
- [Yahoo Developer Console](https://developer.yahoo.com/apps/)
- [OpenID Connect with Yahoo](https://developer.yahoo.com/oauth2/guide/openid_connect/)

## Security Notes

- Never commit your `.env` file to version control
- Use strong, unique JWT secrets in production
- Consider using environment-specific secrets management
- Regularly rotate your OAuth credentials 