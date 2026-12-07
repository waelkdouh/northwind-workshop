using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Net.Http;
using System.Security.Claims;
using System.Text.Encodings.Web;
using System.Text.RegularExpressions;
using System.Threading.Tasks;
using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.Authentication.OpenIdConnect;
using Microsoft.AspNetCore.Builder;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.AspNetCore.TestHost;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.DependencyInjection.Extensions;
using Microsoft.Extensions.Logging;
using Microsoft.Extensions.Options;
using Microsoft.IdentityModel.Protocols;
using Microsoft.IdentityModel.Protocols.OpenIdConnect;
using Northwind.OrderDesk.Core.Data;
using Northwind.OrderDesk.Core.Invoices;
using Northwind.OrderDesk.Core.Services;
using Northwind.OrderDesk.Tests.Fakes;
using Northwind.OrderDesk.Web.Infrastructure;

namespace Northwind.OrderDesk.Tests.Web
{
    /// <summary>
    /// In-process Order Desk host for tests: fakes only (InMemoryOrderDesk, a fake invoice store, a fake clock), no real
    /// database, file share or identity provider. TEST ONLY: sign-in is the header-driven <see cref="TestAuthHandler"/>;
    /// the production OpenID Connect scheme stays registered as the challenge scheme, pointed at a static fake discovery
    /// document so no network call is made.
    /// </summary>
    public class OrderDeskWebFactory : WebApplicationFactory<Program>
    {
        public const string TestUser = "staff.user@example.test";
        public const string AuthorizeEndpoint = "https://login.example.test/tenant/oauth2/v2.0/authorize";
        public const string EndSessionEndpoint = "https://login.example.test/tenant/oauth2/v2.0/logout";
        public const string ClientId = "11111111-2222-3333-4444-555555555555";

        public InMemoryOrderDesk Desk { get; } = new InMemoryOrderDesk();
        public FakeInvoiceStore Invoices { get; } = new FakeInvoiceStore();
        public CapturingLoggerProvider Logs { get; } = new CapturingLoggerProvider();
        public MutableTimeProvider Time { get; } = new MutableTimeProvider(new DateTimeOffset(2026, 12, 6, 10, 0, 0, TimeSpan.Zero));
        public Dictionary<string, string> Settings { get; } = new Dictionary<string, string>
        {
            { "OrderDesk:InvoiceSharePath", "test-invoices" },
            { "Authentication:Staff:Authority", "https://login.example.test/tenant/v2.0" },
            { "Authentication:Staff:ClientId", ClientId },
            { "Authentication:Staff:CredentialType", "None" }
        };

        public string EnvironmentName { get; set; } = "Staging";

        /// <summary>
        /// TEST ONLY switch: registers <see cref="TestHostMarker"/> (plain HTTP allowed, 'None' credential, wildcard hosts).
        /// It is a service registered by this factory, not a setting or an environment name, so the application cannot be
        /// put in this mode from configuration. Set to false to exercise the real non-Development behaviour.
        /// </summary>
        public bool TestHost { get; set; } = true;
        public bool ThrowingLogProvider { get; set; }

        /// <summary>When set, the test server reports this remote address (a reverse proxy), so forwarded headers can be tested.</summary>
        public string RemoteIpAddress { get; set; }

        /// <summary>Base address of the clients; a host name other than localhost is needed to see HSTS.</summary>
        public string BaseAddress { get; set; } = "https://localhost";

        protected override void ConfigureWebHost(IWebHostBuilder builder)
        {
            builder.UseEnvironment(EnvironmentName);
            builder.ConfigureAppConfiguration((context, configuration) => configuration.AddInMemoryCollection(Settings));
            builder.ConfigureLogging(logging =>
            {
                logging.ClearProviders();
                logging.AddProvider(Logs);
                if (ThrowingLogProvider)
                {
                    logging.AddProvider(new ThrowingLoggerProvider(typeof(Northwind.OrderDesk.Core.Logging.LoggingErrorLogger).FullName));
                }
            });
            builder.ConfigureTestServices(services =>
            {
                if (TestHost)
                {
                    services.AddSingleton<TestHostMarker>();
                }

                services.RemoveAll<IOrderRepository>();
                services.RemoveAll<IProductCatalog>();
                services.RemoveAll<IPriceAgreementSource>();
                services.AddSingleton<IOrderRepository>(Desk);
                services.AddSingleton<IProductCatalog>(Desk);
                services.AddSingleton<IPriceAgreementSource>(Desk);

                services.RemoveAll<IInvoiceStore>();
                services.AddSingleton<IInvoiceStore>(Invoices);

                services.RemoveAll<IBusinessClock>();
                services.AddSingleton<IBusinessClock>(new FixedBusinessClock(new DateTime(2026, 12, 6, 11, 0, 0)));

                services.RemoveAll<TimeProvider>();
                services.AddSingleton<TimeProvider>(Time);

                if (RemoteIpAddress != null)
                {
                    services.AddTransient<IStartupFilter>(sp => new RemoteIpStartupFilter(System.Net.IPAddress.Parse(RemoteIpAddress)));
                }

                // A test controller (throws on demand) lives in this assembly.
                services.AddControllersWithViews().AddApplicationPart(typeof(OrderDeskWebFactory).Assembly);

                // TEST ONLY sign-in scheme; the OpenID Connect scheme remains the challenge scheme.
                services.AddAuthentication().AddScheme<AuthenticationSchemeOptions, TestAuthHandler>(TestAuthHandler.SchemeName, o => { });
                services.PostConfigure<AuthenticationOptions>(o => o.DefaultAuthenticateScheme = TestAuthHandler.SchemeName);
                services.PostConfigure<OpenIdConnectOptions>(OpenIdConnectDefaults.AuthenticationScheme, o =>
                {
                    var configuration = new OpenIdConnectConfiguration
                    {
                        Issuer = "https://login.example.test/tenant/v2.0",
                        AuthorizationEndpoint = AuthorizeEndpoint,
                        EndSessionEndpoint = EndSessionEndpoint,
                        TokenEndpoint = "https://login.example.test/tenant/oauth2/v2.0/token"
                    };
                    o.Configuration = configuration;
                    o.ConfigurationManager = new StaticConfigurationManager<OpenIdConnectConfiguration>(configuration);
                });
            });
        }

        /// <summary>A client that follows no redirects, keeps cookies, talks https, and is signed in as the test user unless told otherwise.</summary>
        public HttpClient CreateStaffClient(string userName = TestUser)
        {
            var client = CreateAnonymousClient();
            client.DefaultRequestHeaders.Add(TestAuthHandler.UserHeader, userName);
            return client;
        }

        /// <summary>A signed-in identity that has no name claim.</summary>
        public HttpClient CreateNamelessClient()
        {
            var client = CreateAnonymousClient();
            client.DefaultRequestHeaders.Add(TestAuthHandler.NoNameHeader, "true");
            return client;
        }

        public HttpClient CreateAnonymousClient()
        {
            return CreateClient(new WebApplicationFactoryClientOptions
            {
                AllowAutoRedirect = false,
                HandleCookies = true,
                BaseAddress = new Uri(BaseAddress)
            });
        }

        public static async Task<string> GetAntiforgeryTokenAsync(HttpClient client, string page = "/")
        {
            var html = await client.GetStringAsync(page);
            var match = Regex.Match(html, "name=\"__RequestVerificationToken\"[^>]*value=\"([^\"]+)\"");
            if (!match.Success)
            {
                throw new InvalidOperationException("No anti-forgery token on " + page);
            }

            return match.Groups[1].Value;
        }

        public static async Task<HttpResponseMessage> PostFormAsync(HttpClient client, string url, params KeyValuePair<string, string>[] fields)
        {
            var token = await GetAntiforgeryTokenAsync(client);
            var all = fields.Concat(new[] { new KeyValuePair<string, string>("__RequestVerificationToken", token) });
            return await client.PostAsync(url, new FormUrlEncodedContent(all));
        }

        public static KeyValuePair<string, string> Field(string name, string value)
        {
            return new KeyValuePair<string, string>(name, value);
        }
    }

    /// <summary>TEST ONLY: signs a user in from a request header. Never registered by the application.</summary>
    public class TestAuthHandler : AuthenticationHandler<AuthenticationSchemeOptions>
    {
        public const string SchemeName = "Test";
        public const string UserHeader = "X-Test-User";
        public const string NoNameHeader = "X-Test-NoName";

        public TestAuthHandler(IOptionsMonitor<AuthenticationSchemeOptions> options, ILoggerFactory logger, UrlEncoder encoder)
            : base(options, logger, encoder)
        {
        }

        protected override Task<AuthenticateResult> HandleAuthenticateAsync()
        {
            ClaimsIdentity identity;
            if (Request.Headers.ContainsKey(UserHeader))
            {
                // Same name claim type as production (preferred_username, inbound claim mapping off).
                identity = new ClaimsIdentity(
                    new[] { new Claim("preferred_username", Request.Headers[UserHeader].ToString()) },
                    SchemeName,
                    "preferred_username",
                    "roles");
            }
            else if (Request.Headers.ContainsKey(NoNameHeader))
            {
                identity = new ClaimsIdentity(new[] { new Claim("sub", "no-name-subject") }, SchemeName, "preferred_username", "roles");
            }
            else
            {
                return Task.FromResult(AuthenticateResult.NoResult());
            }

            return Task.FromResult(AuthenticateResult.Success(new AuthenticationTicket(new ClaimsPrincipal(identity), SchemeName)));
        }
    }

    public class FixedBusinessClock : IBusinessClock
    {
        private readonly DateTime _now;

        public FixedBusinessClock(DateTime now)
        {
            _now = now;
        }

        public DateTime Now { get { return _now; } }
        public DateTime Today { get { return _now.Date; } }
    }

    public class MutableTimeProvider : TimeProvider
    {
        private DateTimeOffset _now;

        public MutableTimeProvider(DateTimeOffset now)
        {
            _now = now;
        }

        public void Advance(TimeSpan by)
        {
            _now = _now + by;
        }

        public override DateTimeOffset GetUtcNow()
        {
            return _now;
        }
    }

    public class FakeInvoiceStore : IInvoiceStore
    {
        public const string KnownInvoice = "INV-0001";
        public static readonly byte[] PdfBytes = { 0x25, 0x50, 0x44, 0x46, 0x2D };

        public string GetInvoicePath(string invoiceNumber, DateTime invoiceDate)
        {
            return Path.Combine("memory", invoiceNumber + ".pdf");
        }

        public Stream OpenInvoice(string invoiceNumber, DateTime invoiceDate)
        {
            return invoiceNumber == KnownInvoice ? new MemoryStream(PdfBytes) : null;
        }
    }

    public class LogEntry
    {
        public string Category { get; set; }
        public LogLevel Level { get; set; }
        public string Message { get; set; }
        public Exception Exception { get; set; }
    }

    public class CapturingLoggerProvider : ILoggerProvider
    {
        private readonly object _sync = new object();
        private readonly List<LogEntry> _entries = new List<LogEntry>();

        public List<LogEntry> Snapshot()
        {
            lock (_sync)
            {
                return _entries.ToList();
            }
        }

        public ILogger CreateLogger(string categoryName)
        {
            return new Capturing(this, categoryName);
        }

        public void Dispose()
        {
        }

        private class Capturing : ILogger
        {
            private readonly CapturingLoggerProvider _owner;
            private readonly string _category;

            public Capturing(CapturingLoggerProvider owner, string category)
            {
                _owner = owner;
                _category = category;
            }

            public IDisposable BeginScope<TState>(TState state) where TState : notnull
            {
                return null;
            }

            public bool IsEnabled(LogLevel logLevel)
            {
                return logLevel != LogLevel.None;
            }

            public void Log<TState>(LogLevel logLevel, EventId eventId, TState state, Exception exception, Func<TState, Exception, string> formatter)
            {
                lock (_owner._sync)
                {
                    _owner._entries.Add(new LogEntry { Category = _category, Level = logLevel, Message = formatter(state, exception), Exception = exception });
                }
            }
        }
    }

    /// <summary>Sets the remote address before the rest of the pipeline, as a reverse proxy connection would look.</summary>
    public class RemoteIpStartupFilter : IStartupFilter
    {
        private readonly System.Net.IPAddress _address;

        public RemoteIpStartupFilter(System.Net.IPAddress address)
        {
            _address = address;
        }

        public Action<Microsoft.AspNetCore.Builder.IApplicationBuilder> Configure(Action<Microsoft.AspNetCore.Builder.IApplicationBuilder> next)
        {
            return app =>
            {
                app.Use(async (context, nextMiddleware) =>
                {
                    context.Connection.RemoteIpAddress = _address;
                    await nextMiddleware();
                });
                next(app);
            };
        }
    }

    /// <summary>Fails only for one logger category, to simulate the log destination being down while an error is written.</summary>
    public class ThrowingLoggerProvider : ILoggerProvider
    {
        private readonly string _category;

        public ThrowingLoggerProvider(string category)
        {
            _category = category;
        }

        public ILogger CreateLogger(string categoryName)
        {
            return categoryName == _category ? (ILogger)new Throwing() : new Quiet();
        }

        private class Quiet : ILogger
        {
            public IDisposable BeginScope<TState>(TState state) where TState : notnull
            {
                return null;
            }

            public bool IsEnabled(LogLevel logLevel)
            {
                return false;
            }

            public void Log<TState>(LogLevel logLevel, EventId eventId, TState state, Exception exception, Func<TState, Exception, string> formatter)
            {
            }
        }

        public void Dispose()
        {
        }

        private class Throwing : ILogger
        {
            public IDisposable BeginScope<TState>(TState state) where TState : notnull
            {
                return null;
            }

            public bool IsEnabled(LogLevel logLevel)
            {
                return true;
            }

            public void Log<TState>(LogLevel logLevel, EventId eventId, TState state, Exception exception, Func<TState, Exception, string> formatter)
            {
                throw new InvalidOperationException("The log destination is down.");
            }
        }
    }
}
