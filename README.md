# FastMCP Server with Azure OAuth Authentication

This project demonstrates how to set up a FastMCP server with Azure Active Directory (Microsoft Entra ID) OAuth authentication.

## Prerequisites

- Python 3.8+
- Azure subscription with access to Microsoft Entra ID
- `uv` package manager (or `pip`)

## Azure App Registration Setup

Your FastMCP server with Azure authentication requires specific Azure App Registration settings. Follow these steps carefully:

### 1. Create an App Registration

1. Go to [Azure Portal](https://portal.azure.com/)
2. Navigate to **Microsoft Entra ID** → **App registrations**
3. Click **"New registration"**
4. Provide a name (e.g., "FastMCP Server")
5. Select the appropriate account type
6. Click **"Register"**
7. Note down your **Application (client) ID** and **Directory (tenant) ID**

### 2. Configure "Expose an API" (REQUIRED)

1. In your app registration, click **"Expose an API"** in the left sidebar
2. Click **"Set"** next to "Application ID URI"
   - Default format: `api://<your-client-id>`
   - Accept the default or customize as needed
3. Click **"Add a scope"** to create at least one scope:
   - **Scope name**: `read` (or `write`, `access`, etc.)
   - **Who can consent**: Admins and users (or Admins only, depending on your needs)
   - **Admin consent display name**: "Read access to FastMCP"
   - **Admin consent description**: "Allows reading from FastMCP server"
   - **User consent display name**: "Read your data"
   - **User consent description**: "Allows the app to read your data"
   - **State**: Enabled
4. Click **"Add scope"**
5. Note the full scope name (e.g., `api://<client-id>/read`)

### 3. Set Access Token Version to 2 (REQUIRED)

1. In your app registration, click **"Manifest"** in the left sidebar
2. Find the `api` section (around line 5-10)
3. Ensure it looks like this:
   ```json
   "api": {
       "requestedAccessTokenVersion": 2
   }
   ```
4. If `requestedAccessTokenVersion` is `1` or `null`, change it to `2`
5. Click **"Save"** at the top

### 4. Configure Redirect URI

1. Click **"Authentication"** in the left sidebar
2. Click **"Add a platform"** → **"Web"**
3. Add your redirect URI:
   - For local development: `http://localhost:8000/auth/callback`
   - For production: `https://yourdomain.com/auth/callback`
4. Click **"Configure"**

### 5. Optional: Configure Client Secret (if needed)

1. Click **"Certificates & secrets"** in the left sidebar
2. Click **"New client secret"**
3. Provide a description and select expiration period
4. Click **"Add"**
5. **Copy the secret value immediately** (you won't be able to see it again)

## Configuration

Update your FastMCP server code with your Azure credentials:

```python
from fastmcp import FastMCP
from fastmcp.auth.azure import AzureAuthProvider

mcp = FastMCP(
    "Your Server Name",
    auth=AzureAuthProvider(
        client_id="<YOUR_CLIENT_ID>",
        tenant_id="<YOUR_TENANT_ID>",
        redirect_uri="http://localhost:8000/auth/callback",
        required_scopes=['read'],  # Use the EXACT scope name(s) you created in Azure
        # Optional: Add additional Microsoft Graph scopes if needed
        # additional_authorize_scopes=['User.Read']
    )
)
```

### Important Configuration Notes

- **`client_id`**: Your Application (client) ID from Azure App Registration
- **`tenant_id`**: Your Directory (tenant) ID from Azure App Registration
- **`redirect_uri`**: Must exactly match the URI configured in Azure
- **`required_scopes`**: Unprefixed scope names from YOUR app (e.g., `['read']`, not `api://<id>/read`)
- **`additional_authorize_scopes`**: Optional upstream scopes like Microsoft Graph (e.g., `['User.Read']`)
- At least ONE scope in `required_scopes` is mandatory for Azure OAuth
- Access token v2 is required for FastMCP's Azure integration

## Running the Server

### Local Development

```bash
# Install dependencies
uv sync

# Run the server
uv run main.py
```

The server will start on `http://localhost:8000/mcp/`

## Testing with MCP Inspector

1. Start your server (see above)

2. In MCP Inspector, connect to:
   ```
   http://localhost:8000/mcp/
   ```

3. When prompted, select **OAuth** authentication

4. Your browser will open to Microsoft login - sign in with an account in your Azure tenant

5. Grant the requested permissions

6. You should be redirected back and authenticated!

## Common Issues

### Error: "AADSTS650053: The application asked for scope that doesn't exist"
- **Cause**: The scope in `required_scopes` doesn't exist in your Azure App registration
- **Fix**: Create the scope under "Expose an API" or change `required_scopes` to match an existing scope

### Error: "AADSTS700016: Application not found in the directory"
- **Cause**: Wrong tenant ID or client ID
- **Fix**: Verify your tenant ID and client ID are correct

### Error: Token validation fails
- **Cause**: Access token version is not set to 2
- **Fix**: Update manifest to set `requestedAccessTokenVersion: 2`

### Error: "AADSTS50011: The reply URL specified in the request does not match"
- **Cause**: Redirect URI mismatch between code and Azure configuration
- **Fix**: Ensure the redirect URI in your code exactly matches the one in Azure App Registration

### Authentication prompt doesn't appear
- **Cause**: Browser blocking popups or redirect URI not accessible
- **Fix**: Check browser console for errors and ensure localhost server is running

## Security Best Practices

1. **Never commit secrets**: Use environment variables or secure vaults for client secrets
2. **Use HTTPS in production**: Only use HTTP for local development
3. **Scope principle of least privilege**: Only request the scopes your application needs
4. **Rotate secrets regularly**: Set expiration dates and rotate client secrets periodically
5. **Monitor sign-ins**: Use Azure's sign-in logs to monitor authentication activity

## Environment Variables

For production deployments, use environment variables:

```python
import os

mcp = FastMCP(
    "Your Server Name",
    auth=AzureAuthProvider(
        client_id=os.getenv("AZURE_CLIENT_ID"),
        tenant_id=os.getenv("AZURE_TENANT_ID"),
        redirect_uri=os.getenv("AZURE_REDIRECT_URI"),
        required_scopes=os.getenv("AZURE_SCOPES", "read").split(","),
    )
)
```

## Additional Resources

- [FastMCP Documentation](https://github.com/jlowin/fastmcp)
- [Microsoft Entra ID Documentation](https://learn.microsoft.com/en-us/entra/identity/)
- [OAuth 2.0 in Azure AD](https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-auth-code-flow)
- [MCP Inspector](https://github.com/modelcontextprotocol/inspector)

