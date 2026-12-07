using System;
using System.Threading;
using System.Threading.Tasks;
using Azure.Core;
using Azure.Identity;
using Microsoft.AspNetCore.Authentication.OpenIdConnect;
using Microsoft.Extensions.Options;
using Microsoft.IdentityModel.Protocols.OpenIdConnect;

namespace Northwind.OrderDesk.Web.Infrastructure
{
    /// <summary>
    /// Seam for the app's own credential at the Entra token endpoint (a signed client assertion). A certificate-based
    /// implementation can be added behind this interface; no secret is ever read from a file.
    /// </summary>
    public interface IClientAssertionProvider
    {
        Task<string> GetAssertionAsync(CancellationToken cancellationToken);
    }

    /// <summary>Federated identity credential: a managed-identity token for api://AzureADTokenExchange used as the client assertion.</summary>
    public class ManagedIdentityClientAssertionProvider : IClientAssertionProvider
    {
        private static readonly string[] Scopes = { "api://AzureADTokenExchange/.default" };
        private readonly TokenCredential _credential;

        public ManagedIdentityClientAssertionProvider(IOptions<StaffAuthenticationOptions> options)
        {
            var clientId = options.Value.ManagedIdentityClientId;
            _credential = string.IsNullOrWhiteSpace(clientId)
                ? new ManagedIdentityCredential(ManagedIdentityId.SystemAssigned)
                : new ManagedIdentityCredential(ManagedIdentityId.FromUserAssignedClientId(clientId));
        }

        public async Task<string> GetAssertionAsync(CancellationToken cancellationToken)
        {
            var token = await _credential.GetTokenAsync(new TokenRequestContext(Scopes), cancellationToken);
            return token.Token;
        }
    }

    /// <summary>
    /// Configures the OpenID Connect handler for staff: authorization-code flow with PKCE, no stored tokens, inbound
    /// claim mapping off and preferred_username as the name claim, secure correlation cookies, constant local
    /// post-logout address. Nothing here logs a token.
    /// </summary>
    public class ConfigureStaffOpenIdConnect : IConfigureNamedOptions<OpenIdConnectOptions>
    {
        public const string NameClaim = "preferred_username";
        public const string SignedOutPath = "/Account/SignedOut";
        private const string JwtBearerAssertionType = "urn:ietf:params:oauth:client-assertion-type:jwt-bearer";

        private readonly StaffAuthenticationOptions _staff;
        private readonly IClientAssertionProvider _assertions;

        public ConfigureStaffOpenIdConnect(IOptions<StaffAuthenticationOptions> staff, IClientAssertionProvider assertions)
        {
            _staff = staff.Value;
            _assertions = assertions;
        }

        public void Configure(OpenIdConnectOptions options)
        {
            Configure(Options.DefaultName, options);
        }

        public void Configure(string name, OpenIdConnectOptions options)
        {
            if (name != OpenIdConnectDefaults.AuthenticationScheme)
            {
                return;
            }

            options.Authority = _staff.Authority;
            options.ClientId = _staff.ClientId;
            options.ResponseType = OpenIdConnectResponseType.Code;
            options.UsePkce = true;
            options.SaveTokens = false;
            options.GetClaimsFromUserInfoEndpoint = false;
            options.MapInboundClaims = false;
            options.TokenValidationParameters.NameClaimType = NameClaim;
            // The authority is tenant-specific (validated at start-up), so the issuer from its discovery document is the
            // only accepted issuer; made explicit so a later change cannot switch it off silently.
            options.TokenValidationParameters.ValidateIssuer = true;
            options.TokenValidationParameters.RoleClaimType = "roles";
            options.SignedOutRedirectUri = SignedOutPath;
            options.CorrelationCookie.SecurePolicy = Microsoft.AspNetCore.Http.CookieSecurePolicy.Always;
            options.NonceCookie.SecurePolicy = Microsoft.AspNetCore.Http.CookieSecurePolicy.Always;

            if (_staff.CredentialType == StaffAuthenticationOptions.FederatedIdentity)
            {
                options.Events.OnAuthorizationCodeReceived = async context =>
                {
                    context.TokenEndpointRequest.ClientAssertionType = JwtBearerAssertionType;
                    context.TokenEndpointRequest.ClientAssertion = await _assertions.GetAssertionAsync(context.HttpContext.RequestAborted);
                };
            }
        }
    }
}
