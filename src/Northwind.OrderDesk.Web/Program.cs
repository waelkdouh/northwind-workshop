using System;
using System.Globalization;
using System.IO;
using System.Net;
using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.Authentication.Cookies;
using Microsoft.AspNetCore.Authentication.OpenIdConnect;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Builder;
using Microsoft.AspNetCore.DataProtection;
using Microsoft.AspNetCore.DataProtection.KeyManagement;
using Microsoft.AspNetCore.DataProtection.Repositories;
using Microsoft.AspNetCore.Http;
using Microsoft.AspNetCore.HostFiltering;
using Microsoft.AspNetCore.HttpOverrides;
using Microsoft.AspNetCore.Localization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.ViewFeatures;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Hosting;
using Microsoft.Extensions.Logging;
using Microsoft.Extensions.Options;
using Microsoft.IdentityModel.Logging;
using Northwind.OrderDesk.Core.Configuration;
using Northwind.OrderDesk.Core.Data;
using Northwind.OrderDesk.Core.Drafts;
using Northwind.OrderDesk.Core.Identity;
using Northwind.OrderDesk.Core.Invoices;
using Northwind.OrderDesk.Core.Logging;
using Northwind.OrderDesk.Core.Pricing;
using Northwind.OrderDesk.Core.Services;
using Northwind.OrderDesk.Web.Infrastructure;

// Never write personal data or tokens into Microsoft.IdentityModel logs (ES-17, NFR-05).
IdentityModelEventSource.ShowPII = false;

var builder = WebApplication.CreateBuilder(args);
var services = builder.Services;
var configuration = builder.Configuration;

// ---- Configuration (ES-15): options pattern, validated at start-up, every message names the setting. -------------
services.AddOptions<OrderDeskOptions>().Bind(configuration.GetSection(OrderDeskOptions.SectionName)).ValidateOnStart();
services.AddSingleton<IValidateOptions<OrderDeskOptions>, OrderDeskOptionsValidator>();

services.AddOptions<SqlConnectionSettings>()
    .Configure(o => o.ConnectionString = configuration.GetConnectionString(OrderDeskOptions.ConnectionStringName))
    .ValidateOnStart();
services.AddSingleton<IValidateOptions<SqlConnectionSettings>, SqlConnectionSettingsValidator>();

services.AddOptions<DraftOrderOptions>().Bind(configuration.GetSection(DraftOrderOptions.SectionName)).ValidateOnStart();
services.AddSingleton<IValidateOptions<DraftOrderOptions>, DraftOrderOptionsValidator>();

services.AddOptions<HostingOptions>().Bind(configuration.GetSection(HostingOptions.SectionName)).ValidateOnStart();
services.AddSingleton<IValidateOptions<HostingOptions>, HostingOptionsValidator>();

// AllowedHosts must name the public host(s) outside Development (an empty value or '*' stops start-up).
services.AddOptions<HostFilteringOptions>().ValidateOnStart();
services.AddSingleton<IValidateOptions<HostFilteringOptions>, AllowedHostsValidator>();

services.AddOptions<StaffAuthenticationOptions>().Bind(configuration.GetSection(StaffAuthenticationOptions.SectionName)).ValidateOnStart();
services.AddSingleton<IValidateOptions<StaffAuthenticationOptions>, StaffAuthenticationOptionsValidator>();

// ---- Application services (built-in dependency injection instead of a static factory). --------------------------
services.AddSingleton(TimeProvider.System);
services.AddSingleton<IAccessTokenProvider, AzureIdentityAccessTokenProvider>();
services.AddScoped<SqlOrderDeskStore>(sp => new SqlOrderDeskStore(
    sp.GetRequiredService<IOptions<SqlConnectionSettings>>().Value.ConnectionString,
    sp.GetRequiredService<IAccessTokenProvider>(),
    sp.GetRequiredService<IOptions<OrderDeskOptions>>().Value));
services.AddScoped<IOrderRepository>(sp => sp.GetRequiredService<SqlOrderDeskStore>());
services.AddScoped<IProductCatalog>(sp => sp.GetRequiredService<SqlOrderDeskStore>());
services.AddScoped<IPriceAgreementSource>(sp => sp.GetRequiredService<SqlOrderDeskStore>());
services.AddScoped<PricingService>();
services.AddSingleton<IErrorLogger, LoggingErrorLogger>();
services.AddSingleton<IBusinessClock>(sp => new BusinessClock(sp.GetRequiredService<IOptions<OrderDeskOptions>>().Value.BusinessTimeZoneId));
services.AddScoped<OrderService>(sp => new OrderService(
    sp.GetRequiredService<IOrderRepository>(),
    sp.GetRequiredService<PricingService>(),
    sp.GetRequiredService<IErrorLogger>(),
    sp.GetRequiredService<IBusinessClock>()));
services.AddSingleton<IInvoiceStore>(sp => new InvoiceStore(sp.GetRequiredService<IOptions<OrderDeskOptions>>().Value.InvoiceSharePath));
services.AddSingleton<IDraftOrderStore, InMemoryDraftOrderStore>();
services.AddHttpContextAccessor();
services.AddScoped<IUserContext, HttpContextUserContext>();

// ---- Errors (US-NET-014): log through IErrorLogger, generic page, no detail outside Development. -----------------
services.AddExceptionHandler<UnhandledExceptionLogger>();

// ---- Reverse proxy, data protection, cookies. -------------------------------------------------------------------
services.AddOptions<ForwardedHeadersOptions>().Configure<IOptions<HostingOptions>>((forwarded, hosting) =>
{
    forwarded.ForwardedHeaders = ForwardedHeaders.XForwardedFor | ForwardedHeaders.XForwardedProto;
    foreach (var proxy in hosting.Value.KnownProxies)
    {
        forwarded.KnownProxies.Add(IPAddress.Parse(proxy));
    }

    foreach (var network in hosting.Value.KnownNetworks)
    {
        forwarded.KnownIPNetworks.Add(System.Net.IPNetwork.Parse(network));
    }
});

// Data-protection keys protect the sign-in cookie, anti-forgery tokens and TempData. One instance is assumed (ADR-009);
// production sets OrderDeskWeb:DataProtectionKeyPath to a persistent folder outside the repository.
services.AddDataProtection().SetApplicationName("Northwind.OrderDesk");
services.AddOptions<KeyManagementOptions>().Configure<IOptions<HostingOptions>, ILoggerFactory>((keys, hosting, loggers) =>
{
    var path = hosting.Value.DataProtectionKeyPath;
    if (!string.IsNullOrWhiteSpace(path))
    {
        keys.XmlRepository = new Microsoft.AspNetCore.DataProtection.Repositories.FileSystemXmlRepository(new DirectoryInfo(path), loggers);
    }
});

services.AddAntiforgery(o =>
{
    o.Cookie.Name = ".Northwind.OrderDesk.Antiforgery";
    o.Cookie.SecurePolicy = CookieSecurePolicy.Always;
});
services.Configure<CookieTempDataProviderOptions>(o => o.Cookie.SecurePolicy = CookieSecurePolicy.Always);

// ---- Staff sign-in: in-code OpenID Connect against Entra ID; deny by default (LB-01, US-NET-019). ----------------
services.AddSingleton<IClientAssertionProvider, ManagedIdentityClientAssertionProvider>();
services.AddSingleton<IConfigureOptions<OpenIdConnectOptions>, ConfigureStaffOpenIdConnect>();
services.AddAuthentication(o =>
    {
        o.DefaultScheme = CookieAuthenticationDefaults.AuthenticationScheme;
        o.DefaultChallengeScheme = OpenIdConnectDefaults.AuthenticationScheme;
    })
    .AddCookie(o =>
    {
        o.Cookie.Name = ".Northwind.OrderDesk.Auth";
        o.Cookie.HttpOnly = true;
        o.Cookie.SecurePolicy = CookieSecurePolicy.Always;
        o.Cookie.SameSite = SameSiteMode.Lax;
        o.SlidingExpiration = true;
    })
    .AddOpenIdConnect();
services.AddAuthorization(o => o.FallbackPolicy = new AuthorizationPolicyBuilder().RequireAuthenticatedUser().Build());

// ---- MVC: every POST validates the anti-forgery token (replaces [ValidateAntiForgeryToken] per action). ----------
services.AddControllersWithViews(o => o.Filters.Add(new AutoValidateAntiforgeryTokenAttribute()));

var app = builder.Build();

app.UseForwardedHeaders();

// Plain HTTP (no redirect, no HSTS) only for Development or an in-process test host that registers TestHostMarker;
// an environment name alone never turns transport security off.
var secureTransport = !app.Environment.IsDevelopment() && !System.Linq.Enumerable.Any(app.Services.GetServices<TestHostMarker>());
if (app.Environment.IsDevelopment())
{
    app.UseDeveloperExceptionPage();
}
else
{
    app.UseExceptionHandler("/Home/Error");
}

if (secureTransport)
{
    app.UseHsts();
    app.UseHttpsRedirection();
}

app.UseStatusCodePagesWithReExecute("/Home/Error", "?code={0}");
app.UseStaticFiles();

// Request culture is pinned explicitly (the host culture and Accept-Language are not used).
var culture = CultureInfo.GetCultureInfo(app.Services.GetRequiredService<IOptions<HostingOptions>>().Value.Culture, true);
var localization = new RequestLocalizationOptions
{
    DefaultRequestCulture = new RequestCulture(culture),
    SupportedCultures = new[] { culture },
    SupportedUICultures = new[] { culture }
};
localization.RequestCultureProviders.Clear();
app.UseRequestLocalization(localization);

app.UseRouting();
app.UseAuthentication();
app.UseAuthorization();

app.MapControllerRoute(
    name: "Default",
    pattern: "{controller=Home}/{action=Index}/{id?}");

app.Run();

/// <summary>Entry point type, public so the in-process test host can start the application.</summary>
public partial class Program
{
}
