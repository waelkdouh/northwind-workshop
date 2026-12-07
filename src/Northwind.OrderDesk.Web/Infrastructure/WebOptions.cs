using System;
using System.Collections.Generic;
using System.Globalization;
using System.Net;
using Microsoft.AspNetCore.HostFiltering;
using Microsoft.Extensions.Hosting;
using Microsoft.Extensions.Options;

namespace Northwind.OrderDesk.Web.Infrastructure
{
    /// <summary>Draft order settings, section "DraftOrder".</summary>
    public class DraftOrderOptions
    {
        public const string SectionName = "DraftOrder";

        /// <summary>
        /// Minutes of inactivity after which a draft is dropped. Setting: DraftOrder:IdleMinutes. Required: no in-code default
        /// (appsettings.json carries 60 = the old session timeout), so a missing value stops start-up.
        /// </summary>
        public int? IdleMinutes { get; set; }

        /// <summary>
        /// Most drafts the in-memory store holds at once. Setting: DraftOrder:MaxDrafts. When a new draft would exceed it, expired
        /// drafts go first, then the least recently used one (ADR-021 amendment, council condition C11).
        /// </summary>
        public int MaxDrafts { get; set; } = 1000;
    }

    public class DraftOrderOptionsValidator : IValidateOptions<DraftOrderOptions>
    {
        public ValidateOptionsResult Validate(string name, DraftOrderOptions options)
        {
            if (options == null || options.IdleMinutes == null)
            {
                return ValidateOptionsResult.Fail("Setting 'DraftOrder:IdleMinutes' is not configured.");
            }

            if (options.IdleMinutes <= 0)
            {
                return ValidateOptionsResult.Fail("Setting 'DraftOrder:IdleMinutes' must be a positive whole number.");
            }

            if (options.MaxDrafts <= 0)
            {
                return ValidateOptionsResult.Fail("Setting 'DraftOrder:MaxDrafts' must be a positive whole number.");
            }

            return ValidateOptionsResult.Success;
        }
    }

    /// <summary>
    /// Marker registered only by an in-process test host (never by the application, never from configuration or an
    /// environment name). It allows plain-HTTP behaviour, the 'None' sign-in credential and wildcard hosts in tests (M-06).
    /// </summary>
    public sealed class TestHostMarker
    {
    }

    /// <summary>Rejects a wildcard or empty AllowedHosts outside Development and test hosts (M-05).</summary>
    public class AllowedHostsValidator : IValidateOptions<HostFilteringOptions>
    {
        private readonly IHostEnvironment _environment;
        private readonly IEnumerable<TestHostMarker> _testHost;

        public AllowedHostsValidator(IHostEnvironment environment, IEnumerable<TestHostMarker> testHost)
        {
            _environment = environment;
            _testHost = testHost;
        }

        public ValidateOptionsResult Validate(string name, HostFilteringOptions options)
        {
            if (_environment.IsDevelopment() || System.Linq.Enumerable.Any(_testHost))
            {
                return ValidateOptionsResult.Success;
            }

            if (options == null || options.AllowedHosts == null || options.AllowedHosts.Count == 0
                || System.Linq.Enumerable.Any(options.AllowedHosts, h => string.IsNullOrWhiteSpace(h) || h.Trim() == "*"))
            {
                return ValidateOptionsResult.Fail(
                    "Setting 'AllowedHosts' must list the public host name(s); an empty value or '*' is accepted only in Development.");
            }

            return ValidateOptionsResult.Success;
        }
    }

    /// <summary>Holds the SQL connection string (no credentials, ES-17) so a missing value fails at start-up.</summary>
    public class SqlConnectionSettings
    {
        public string ConnectionString { get; set; }
    }

    public class SqlConnectionSettingsValidator : IValidateOptions<SqlConnectionSettings>
    {
        public ValidateOptionsResult Validate(string name, SqlConnectionSettings options)
        {
            if (options == null || string.IsNullOrWhiteSpace(options.ConnectionString))
            {
                return ValidateOptionsResult.Fail("Setting 'ConnectionStrings:OrderDesk' is not configured.");
            }

            return ValidateOptionsResult.Success;
        }
    }

    /// <summary>
    /// Web hosting settings, section "OrderDeskWeb": request culture, data-protection key location and the reverse proxy
    /// that may set the forwarded headers.
    /// </summary>
    public class HostingOptions
    {
        public const string SectionName = "OrderDeskWeb";

        /// <summary>
        /// Request culture for amounts and dates. Setting: OrderDeskWeb:Culture.
        /// ASSUMPTION: fr-FR. The old host culture is not documented (RO-13 is OPEN); the azure track's AC-12 proposes fr-FR.
        /// </summary>
        public string Culture { get; set; } = "fr-FR";

        /// <summary>
        /// Folder where ASP.NET Core data-protection keys (sign-in cookie, anti-forgery, TempData) are kept.
        /// Setting: OrderDeskWeb:DataProtectionKeyPath. Empty = the framework default (per-machine profile folder).
        /// Production must set a persistent folder outside the repository; keys are never committed.
        /// </summary>
        public string DataProtectionKeyPath { get; set; }

        /// <summary>IP addresses of reverse proxies whose X-Forwarded-* headers are trusted. Setting: OrderDeskWeb:KnownProxies.</summary>
        public List<string> KnownProxies { get; set; } = new List<string>();

        /// <summary>CIDR networks of reverse proxies whose X-Forwarded-* headers are trusted. Setting: OrderDeskWeb:KnownNetworks.</summary>
        public List<string> KnownNetworks { get; set; } = new List<string>();
    }

    public class HostingOptionsValidator : IValidateOptions<HostingOptions>
    {
        public ValidateOptionsResult Validate(string name, HostingOptions options)
        {
            if (options == null || string.IsNullOrWhiteSpace(options.Culture))
            {
                return ValidateOptionsResult.Fail("Setting 'OrderDeskWeb:Culture' is not configured.");
            }

            try
            {
                CultureInfo.GetCultureInfo(options.Culture, true);
            }
            catch (CultureNotFoundException)
            {
                return ValidateOptionsResult.Fail("Setting 'OrderDeskWeb:Culture' is not a known culture name.");
            }

            foreach (var proxy in options.KnownProxies)
            {
                IPAddress ignored;
                if (!IPAddress.TryParse(proxy, out ignored))
                {
                    return ValidateOptionsResult.Fail("Setting 'OrderDeskWeb:KnownProxies' holds a value that is not an IP address.");
                }
            }

            foreach (var network in options.KnownNetworks)
            {
                IPNetwork ignored;
                if (!IPNetwork.TryParse(network, out ignored))
                {
                    return ValidateOptionsResult.Fail("Setting 'OrderDeskWeb:KnownNetworks' holds a value that is not a CIDR network.");
                }
            }

            return ValidateOptionsResult.Success;
        }
    }

    /// <summary>
    /// Staff sign-in settings, section "Authentication:Staff" (US-NET-019). There is no secret setting: the client
    /// credential comes from <see cref="IClientAssertionProvider"/> (federated identity), never from a file.
    /// </summary>
    public class StaffAuthenticationOptions
    {
        public const string SectionName = "Authentication:Staff";
        public const string FederatedIdentity = "FederatedIdentity";
        public const string NoCredential = "None";

        /// <summary>Entra ID authority, for example https://login.microsoftonline.com/{tenant}/v2.0. Setting: Authentication:Staff:Authority.</summary>
        public string Authority { get; set; }

        /// <summary>Application (client) id of the app registration. Setting: Authentication:Staff:ClientId.</summary>
        public string ClientId { get; set; }

        /// <summary>
        /// How the app proves its identity to the token endpoint. FederatedIdentity (default) = managed-identity client
        /// assertion. None is accepted only in the Development environment and in an in-process test host (TestHostMarker).
        /// </summary>
        public string CredentialType { get; set; } = FederatedIdentity;

        /// <summary>Client id of a user-assigned managed identity; empty = system-assigned.</summary>
        public string ManagedIdentityClientId { get; set; }
    }

    public class StaffAuthenticationOptionsValidator : IValidateOptions<StaffAuthenticationOptions>
    {
        private static readonly string[] MultiTenantAuthorities = { "common", "organizations", "consumers" };

        private readonly IHostEnvironment _environment;
        private readonly IEnumerable<TestHostMarker> _testHost;

        public StaffAuthenticationOptionsValidator(IHostEnvironment environment, IEnumerable<TestHostMarker> testHost)
        {
            _environment = environment;
            _testHost = testHost;
        }

        public ValidateOptionsResult Validate(string name, StaffAuthenticationOptions options)
        {
            if (options == null || string.IsNullOrWhiteSpace(options.Authority))
            {
                return ValidateOptionsResult.Fail("Setting 'Authentication:Staff:Authority' is not configured.");
            }

            Uri authority;
            if (!Uri.TryCreate(options.Authority, UriKind.Absolute, out authority) || authority.Scheme != Uri.UriSchemeHttps)
            {
                return ValidateOptionsResult.Fail("Setting 'Authentication:Staff:Authority' must be an absolute https address.");
            }

            var tenantSegment = authority.AbsolutePath.Trim('/').Split('/')[0];
            if (System.Linq.Enumerable.Contains(MultiTenantAuthorities, tenantSegment, StringComparer.OrdinalIgnoreCase))
            {
                return ValidateOptionsResult.Fail(
                    "Setting 'Authentication:Staff:Authority' must be the tenant's own authority; 'common', 'organizations' and 'consumers' are not accepted.");
            }

            if (string.IsNullOrWhiteSpace(options.ClientId))
            {
                return ValidateOptionsResult.Fail("Setting 'Authentication:Staff:ClientId' is not configured.");
            }

            if (options.CredentialType == StaffAuthenticationOptions.FederatedIdentity)
            {
                return ValidateOptionsResult.Success;
            }

            if (options.CredentialType == StaffAuthenticationOptions.NoCredential
                && (_environment.IsDevelopment() || System.Linq.Enumerable.Any(_testHost)))
            {
                return ValidateOptionsResult.Success;
            }

            return ValidateOptionsResult.Fail(
                "Setting 'Authentication:Staff:CredentialType' must be 'FederatedIdentity' ('None' is accepted only in Development).");
        }
    }
}
