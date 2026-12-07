using Azure.Core;
using Azure.Identity;

namespace Northwind.OrderDesk.Core.Data
{
    /// <summary>
    /// Default token provider: DefaultAzureCredential (managed identity in Azure, developer sign-in locally).
    /// No secret is read from code or configuration (ES-17). The credential caches tokens.
    /// </summary>
    public class AzureIdentityAccessTokenProvider : IAccessTokenProvider
    {
        private static readonly string[] Scopes = { "https://database.windows.net/.default" };
        private readonly TokenCredential _credential;

        public AzureIdentityAccessTokenProvider()
            : this(new DefaultAzureCredential())
        {
        }

        public AzureIdentityAccessTokenProvider(TokenCredential credential)
        {
            _credential = credential;
        }

        public string GetAccessToken()
        {
            return _credential.GetToken(new TokenRequestContext(Scopes), default(System.Threading.CancellationToken)).Token;
        }
    }
}
