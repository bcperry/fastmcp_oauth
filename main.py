from fastmcp import FastMCP
from fastmcp.server.auth.providers.azure import AzureProvider
from dotenv import load_dotenv
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()  # Load environment variables from a .env file if present

client_id = os.environ.get("MicrosoftAppId") or os.environ.get("AZURE_CLIENT_ID")
client_secret = os.environ.get("MicrosoftAppPassword") or os.environ.get("AZURE_CLIENT_SECRET")
tenant_id = os.environ.get("MicrosoftAppTenantId") or os.environ.get("AZURE_TENANT_ID")
user_scopes = os.environ.get("graphUserScopes", "").split(" ") if os.environ.get("graphUserScopes") else []


# The AzureProvider handles Azure's token format and validation
auth_provider = AzureProvider(
    client_id=client_id,
    client_secret=client_secret,
    tenant_id=tenant_id,
    base_url="http://localhost:8000",
    required_scopes=['read'],
    identifier_uri=f"api://{client_id}",
    additional_authorize_scopes=user_scopes
)

mcp = FastMCP(name="Azure Secured App", auth=auth_provider)

# Add a protected tool to test authentication
@mcp.tool
async def get_user_info() -> dict:
    """Returns information about the authenticated Azure user."""
    from fastmcp.server.dependencies import get_access_token

    token = get_access_token()
    # The AzureProvider stores user data in token claims
    logger.info(f"Token claims: {token.claims}")
    return {
        "azure_id": token.claims.get("sub"),
        "email": token.claims.get("preferred_username"),
        "name": token.claims.get("name"),

    }

if __name__ == "__main__":
    mcp.run(transport="streamable-http", port=8000)