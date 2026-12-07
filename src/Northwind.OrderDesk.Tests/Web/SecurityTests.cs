using System;
using System.Collections.Generic;
using System.Linq;
using System.Net;
using System.Net.Http;
using System.Threading.Tasks;
using Microsoft.AspNetCore.WebUtilities;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc.Abstractions;
using Microsoft.AspNetCore.Mvc.Controllers;
using Microsoft.AspNetCore.Mvc.Infrastructure;
using Microsoft.AspNetCore.Routing;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.VisualStudio.TestTools.UnitTesting;
using Northwind.OrderDesk.Core.Domain;
using static Northwind.OrderDesk.Tests.Web.OrderDeskWebFactory;

namespace Northwind.OrderDesk.Tests.Web
{
    /// <summary>Sign-in, deny-by-default, anti-forgery, return-address, cookie and transport rules (US-NET-009, 019, 021; council conditions).</summary>
    [TestClass]
    public class SecurityTests
    {
        private static List<ControllerActionDescriptor> AllActions(OrderDeskWebFactory factory)
        {
            factory.CreateAnonymousClient().Dispose();
            return factory.Services.GetRequiredService<IActionDescriptorCollectionProvider>()
                .ActionDescriptors.Items.OfType<ControllerActionDescriptor>().ToList();
        }

        private static Dictionary<string, string> Query(string query)
        {
            return QueryHelpers.ParseQuery(query).ToDictionary(p => p.Key, p => p.Value.ToString());
        }

        private static string Key(ControllerActionDescriptor a)
        {
            return a.ControllerName + "." + a.ActionName;
        }

        private static string[] Methods(ControllerActionDescriptor a)
        {
            return a.EndpointMetadata.OfType<HttpMethodMetadata>().SelectMany(m => m.HttpMethods).Distinct().ToArray();
        }

        private static bool IsWebAction(ControllerActionDescriptor a)
        {
            return a.ControllerTypeInfo.Assembly == typeof(Northwind.OrderDesk.Web.Controllers.HomeController).Assembly;
        }

        [TestMethod]
        public async Task Every_action_challenges_an_anonymous_request_except_error_and_signed_out()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var actions = AllActions(factory);
                var anonymous = factory.CreateAnonymousClient();
                var checkedActions = new List<string>();

                foreach (var action in actions)
                {
                    var method = Methods(action).FirstOrDefault() ?? "GET";
                    var request = new HttpRequestMessage(new HttpMethod(method), "/" + action.ControllerName + "/" + action.ActionName);
                    if (method == "POST")
                    {
                        request.Content = new FormUrlEncodedContent(new Dictionary<string, string>());
                    }

                    var response = await anonymous.SendAsync(request);
                    var allowsAnonymous = action.EndpointMetadata.OfType<IAllowAnonymous>().Any();
                    var key = Key(action) + " " + method;
                    checkedActions.Add(key);

                    if (allowsAnonymous)
                    {
                        Assert.AreEqual(HttpStatusCode.OK, response.StatusCode, key + " is [AllowAnonymous] and must be served.");
                    }
                    else
                    {
                        Assert.AreEqual(HttpStatusCode.Redirect, response.StatusCode, key + " must challenge an anonymous request.");
                        StringAssert.StartsWith(response.Headers.Location.OriginalString, AuthorizeEndpoint, key);
                    }
                }

                foreach (var expected in new[]
                {
                    "Home.Index", "Home.FindCustomer", "Orders.Index", "Orders.Details", "Orders.Copy",
                    "Orders.Draft", "Orders.ChangeStatus", "Orders.Invoice", "Account.SignIn", "Account.SignOut", "Fault.Boom"
                })
                {
                    Assert.IsTrue(checkedActions.Any(c => c.StartsWith(expected + " ")), expected + " was not covered.");
                }
            }
        }

        [TestMethod]
        public void AllowAnonymous_is_used_only_by_the_error_and_signed_out_actions()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var anonymous = AllActions(factory)
                    .Where(IsWebAction)
                    .Where(a => a.EndpointMetadata.OfType<IAllowAnonymous>().Any())
                    .Select(Key)
                    .OrderBy(k => k)
                    .ToArray();

                CollectionAssert.AreEqual(new[] { "Account.SignedOut", "Home.Error" }, anonymous);
            }
        }

        [TestMethod]
        public async Task Anonymous_request_for_the_orders_page_is_challenged_with_code_flow_and_pkce_and_no_secret()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var response = await factory.CreateAnonymousClient().GetAsync("/Orders/Index?customerId=100");

                Assert.AreEqual(HttpStatusCode.Redirect, response.StatusCode);
                var location = response.Headers.Location;
                StringAssert.StartsWith(location.OriginalString, AuthorizeEndpoint);
                var query = Query(location.Query);
                Assert.AreEqual("code", query["response_type"]);
                Assert.AreEqual(ClientId, query["client_id"]);
                Assert.AreEqual("S256", query["code_challenge_method"]);
                Assert.IsFalse(string.IsNullOrEmpty(query["code_challenge"]));
                Assert.IsFalse(string.IsNullOrEmpty(query["state"]));
                Assert.IsFalse(string.IsNullOrEmpty(query["nonce"]));
                Assert.AreEqual("https://localhost/signin-oidc", query["redirect_uri"]);
                StringAssert.Contains(query["scope"], "openid");
                Assert.IsFalse(location.OriginalString.Contains("secret"), "No secret travels in the authorization request.");

                var cookies = response.Headers.GetValues("Set-Cookie").ToArray();
                Assert.IsTrue(cookies.Length >= 2, "Correlation and nonce cookies are set.");
                foreach (var cookie in cookies)
                {
                    StringAssert.Contains(cookie.ToLowerInvariant(), "secure", cookie);
                }
            }
        }

        [TestMethod]
        public async Task Signed_in_test_user_is_served_the_orders_page()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var response = await factory.CreateStaffClient().GetAsync("/Orders/Index?customerId=100");

                Assert.AreEqual(HttpStatusCode.OK, response.StatusCode);
            }
        }

        [TestMethod]
        public async Task Every_post_action_rejects_a_request_without_an_anti_forgery_token()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var order = factory.Desk.AddExistingOrder(100);
                order.Status = OrderStatus.Received;
                var client = factory.CreateStaffClient();
                var posts = AllActions(factory)
                    .Where(a => Methods(a).Contains("POST"))
                    .Where(a => !a.EndpointMetadata.OfType<Microsoft.AspNetCore.Antiforgery.IAntiforgeryMetadata>().Any(m => !m.RequiresValidation))
                    .ToList();

                foreach (var action in posts)
                {
                    var url = "/" + action.ControllerName + "/" + action.ActionName + "/" + order.Id + "?customerId=100&status=1";
                    var response = await client.PostAsync(url, new FormUrlEncodedContent(new Dictionary<string, string>()));
                    Assert.AreEqual(HttpStatusCode.BadRequest, response.StatusCode, Key(action) + " must validate the anti-forgery token.");
                }

                var covered = posts.Select(Key).ToArray();
                foreach (var expected in new[] { "Home.FindCustomer", "Orders.Copy", "Orders.Draft", "Orders.ChangeStatus", "Account.SignOut" })
                {
                    CollectionAssert.Contains(covered, expected);
                }

                Assert.AreEqual(0, factory.Desk.StatusChanges.Count, "Nothing was changed.");
                Assert.AreEqual(0, factory.Desk.SavedOrders.Count(o => o.OrderNumber.StartsWith("NW-0")));
            }
        }

        [TestMethod]
        public async Task Anti_forgery_cookie_and_tempdata_cookie_are_secure()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var order = factory.Desk.AddExistingOrder(100);
                var client = factory.CreateStaffClient();

                var home = await client.GetAsync("/");
                var antiforgery = home.Headers.GetValues("Set-Cookie").Single(c => c.Contains("Antiforgery")).ToLowerInvariant();
                StringAssert.Contains(antiforgery, "secure");
                StringAssert.Contains(antiforgery, "httponly");

                var change = await PostFormAsync(client, "/Orders/ChangeStatus/" + order.Id, Field("status", "0"));
                var tempData = change.Headers.GetValues("Set-Cookie").Single(c => c.Contains("TempData")).ToLowerInvariant();
                StringAssert.Contains(tempData, "secure");
            }
        }

        [TestMethod]
        public async Task Sign_out_is_a_post_that_ends_the_session_and_returns_to_a_local_page()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var client = factory.CreateStaffClient();

                var get = await client.GetAsync("/Account/SignOut");
                Assert.AreEqual(HttpStatusCode.MethodNotAllowed, get.StatusCode);

                var post = await PostFormAsync(client, "/Account/SignOut");
                Assert.AreEqual(HttpStatusCode.Redirect, post.StatusCode);
                StringAssert.StartsWith(post.Headers.Location.OriginalString, EndSessionEndpoint);
                var query = Query(post.Headers.Location.Query);
                Assert.AreEqual("https://localhost/signout-callback-oidc", query["post_logout_redirect_uri"]);
                Assert.IsTrue(post.Headers.GetValues("Set-Cookie").Any(c => c.Contains(".Northwind.OrderDesk.Auth=;")), "The sign-in cookie is cleared.");

                var after = await factory.CreateAnonymousClient().GetAsync("/Orders/Index?customerId=100");
                Assert.AreEqual(HttpStatusCode.Redirect, after.StatusCode, "Without a session the user is challenged again.");
                StringAssert.StartsWith(after.Headers.Location.OriginalString, AuthorizeEndpoint);

                var signedOut = await factory.CreateAnonymousClient().GetAsync("/Account/SignedOut");
                Assert.AreEqual(HttpStatusCode.OK, signedOut.StatusCode);
            }
        }

        [TestMethod]
        public async Task Sign_out_ignores_any_return_address_in_the_request()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var client = factory.CreateStaffClient();

                var post = await PostFormAsync(client, "/Account/SignOut?returnUrl=https%3A%2F%2Fevil.example%2F", Field("returnUrl", "https://evil.example/"));

                Assert.IsFalse(post.Headers.Location.OriginalString.Contains("evil.example"));
            }
        }

        [TestMethod]
        public async Task Sign_in_returns_only_to_a_local_address()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var client = factory.CreateStaffClient();

                var local = await client.GetAsync("/Account/SignIn?returnUrl=%2FOrders%2FIndex%3FcustomerId%3D100");
                Assert.AreEqual("/Orders/Index?customerId=100", local.Headers.Location.OriginalString);

                foreach (var evil in new[] { "https://evil.example/", "//evil.example/", "/\\evil.example", "http://localhost.evil.example/", "javascript:alert(1)" })
                {
                    var response = await client.GetAsync("/Account/SignIn?returnUrl=" + Uri.EscapeDataString(evil));
                    Assert.AreEqual(HttpStatusCode.Redirect, response.StatusCode, evil);
                    Assert.AreEqual("/", response.Headers.Location.OriginalString, evil + " lands on the home page.");
                }

                var none = await client.GetAsync("/Account/SignIn");
                Assert.AreEqual("/", none.Headers.Location.OriginalString);
            }
        }

        [TestMethod]
        public async Task Anonymous_sign_in_request_is_challenged_first()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var response = await factory.CreateAnonymousClient().GetAsync("/Account/SignIn?returnUrl=https%3A%2F%2Fevil.example%2F");

                Assert.AreEqual(HttpStatusCode.Redirect, response.StatusCode);
                StringAssert.StartsWith(response.Headers.Location.OriginalString, AuthorizeEndpoint);
            }
        }

        [TestMethod]
        public async Task Forwarded_headers_are_ignored_from_an_untrusted_proxy_and_used_from_a_configured_network()
        {
            // Untrusted: the test server reports a remote address that is not configured.
            using (var untrusted = new OrderDeskWebFactory { RemoteIpAddress = "203.0.113.9", BaseAddress = "http://localhost" })
            {
                var client = untrusted.CreateAnonymousClient();
                client.DefaultRequestHeaders.Add("X-Forwarded-Proto", "https");
                var response = await client.GetAsync("/Orders/Index?customerId=100");
                var query = Query(response.Headers.Location.Query);
                Assert.AreEqual("http://localhost/signin-oidc", query["redirect_uri"]);
            }

            using (var trusted = new OrderDeskWebFactory { RemoteIpAddress = "10.1.2.3", BaseAddress = "http://localhost" })
            {
                trusted.Settings["OrderDeskWeb:KnownNetworks:0"] = "10.0.0.0/8";
                var client = trusted.CreateAnonymousClient();
                client.DefaultRequestHeaders.Add("X-Forwarded-Proto", "https");
                var response = await client.GetAsync("/Orders/Index?customerId=100");
                var query = Query(response.Headers.Location.Query);
                Assert.AreEqual("https://localhost/signin-oidc", query["redirect_uri"]);
            }
        }

        [TestMethod]
        public async Task Outside_development_and_testing_http_is_redirected_and_hsts_is_sent()
        {
            using (var factory = new OrderDeskWebFactory
            {
                EnvironmentName = "Production",
                TestHost = false,
                BaseAddress = "https://orderdesk.example.test"
            })
            {
                factory.Settings["Authentication:Staff:CredentialType"] = "FederatedIdentity";
                factory.Settings["AllowedHosts"] = "orderdesk.example.test";
                factory.Settings["HTTPS_PORT"] = "443";

                var secure = await factory.CreateAnonymousClient().GetAsync("/Account/SignedOut");
                Assert.AreEqual(HttpStatusCode.OK, secure.StatusCode);
                Assert.IsTrue(secure.Headers.Contains("Strict-Transport-Security"), "HSTS header is sent.");

                var plain = factory.CreateClient(new Microsoft.AspNetCore.Mvc.Testing.WebApplicationFactoryClientOptions
                {
                    AllowAutoRedirect = false,
                    BaseAddress = new Uri("http://orderdesk.example.test")
                });
                var redirect = await plain.GetAsync("/Account/SignedOut");
                Assert.AreEqual(HttpStatusCode.TemporaryRedirect, redirect.StatusCode);
                Assert.AreEqual("https://orderdesk.example.test/Account/SignedOut", redirect.Headers.Location.OriginalString);
            }
        }

        [TestMethod]
        public void Start_up_fails_naming_the_missing_sign_in_setting_and_never_falls_back_to_anonymous()
        {
            AssertStartupFails("Authentication:Staff:Authority", "Authentication:Staff:Authority");
            AssertStartupFails("Authentication:Staff:ClientId", "Authentication:Staff:ClientId");
            AssertStartupFails("OrderDesk:InvoiceSharePath", "OrderDesk:InvoiceSharePath");
            AssertStartupFails("ConnectionStrings:OrderDesk", "ConnectionStrings:OrderDesk");
        }

        [TestMethod]
        public void Start_up_fails_for_an_insecure_authority_and_for_no_credential_outside_development_and_testing()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                factory.Settings["Authentication:Staff:Authority"] = "http://login.example.test/tenant/v2.0";
                StringAssert.Contains(StartupFailure(factory), "Authentication:Staff:Authority");
            }

            using (var factory = new OrderDeskWebFactory { EnvironmentName = "Production", TestHost = false })
            {
                factory.Settings["AllowedHosts"] = "orderdesk.example.test";
                factory.Settings["Authentication:Staff:CredentialType"] = "None";
                StringAssert.Contains(StartupFailure(factory), "Authentication:Staff:CredentialType");
            }

            // An environment named "Testing" is not a bypass: 'None' still fails (M-06).
            using (var factory = new OrderDeskWebFactory { EnvironmentName = "Testing", TestHost = false })
            {
                factory.Settings["AllowedHosts"] = "orderdesk.example.test";
                factory.Settings["Authentication:Staff:CredentialType"] = "None";
                StringAssert.Contains(StartupFailure(factory), "Authentication:Staff:CredentialType");
            }
        }

        [TestMethod]
        public void Start_up_fails_for_a_multi_tenant_authority()
        {
            foreach (var tenant in new[] { "common", "organizations", "consumers" })
            {
                using (var factory = new OrderDeskWebFactory())
                {
                    factory.Settings["Authentication:Staff:Authority"] = "https://login.example.test/" + tenant + "/v2.0";
                    StringAssert.Contains(StartupFailure(factory), "tenant's own authority");
                }
            }
        }

        [TestMethod]
        public void Start_up_fails_outside_development_when_allowed_hosts_is_a_wildcard_or_empty()
        {
            foreach (var hosts in new[] { "*", "" })
            {
                using (var factory = new OrderDeskWebFactory { EnvironmentName = "Production", TestHost = false })
                {
                    factory.Settings["Authentication:Staff:CredentialType"] = "FederatedIdentity";
                    factory.Settings["AllowedHosts"] = hosts;
                    StringAssert.Contains(StartupFailure(factory), "AllowedHosts");
                }
            }
        }

        [TestMethod]
        public void Production_start_up_fails_when_the_invoice_share_is_not_supplied_by_the_environment()
        {
            using (var factory = new OrderDeskWebFactory { EnvironmentName = "Production", TestHost = false })
            {
                factory.Settings["Authentication:Staff:CredentialType"] = "FederatedIdentity";
                factory.Settings["AllowedHosts"] = "orderdesk.example.test";
                factory.Settings.Remove("OrderDesk:InvoiceSharePath");
                StringAssert.Contains(StartupFailure(factory), "OrderDesk:InvoiceSharePath");
            }
        }

        private static void AssertStartupFails(string missingSetting, string expectedInMessage)
        {
            using (var factory = new OrderDeskWebFactory())
            {
                factory.Settings[missingSetting] = "";
                StringAssert.Contains(StartupFailure(factory), expectedInMessage);
            }
        }

        internal static string StartupFailure(OrderDeskWebFactory factory)
        {
            try
            {
                factory.CreateAnonymousClient().Dispose();
            }
            catch (Exception ex)
            {
                return ex.ToString();
            }

            Assert.Fail("The application started although a setting is invalid.");
            return null;
        }
    }
}
