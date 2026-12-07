using System;
using System.Linq;
using System.Net;
using System.Net.Http;
using System.Net.Http.Headers;
using System.Text.RegularExpressions;
using System.Threading.Tasks;
using Microsoft.Extensions.Logging;
using Microsoft.VisualStudio.TestTools.UnitTesting;
using Northwind.OrderDesk.Core.Domain;
using Northwind.OrderDesk.Core.Logging;
using static Northwind.OrderDesk.Tests.Web.OrderDeskWebFactory;

namespace Northwind.OrderDesk.Tests.Web
{
    /// <summary>Error page and error logging (US-NET-007 AC3, US-NET-009 AC3, US-NET-014) and the pinned request culture (council).</summary>
    [TestClass]
    public class ErrorAndCultureTests
    {
        // fr-FR group separator: a (narrow) no-break space, which the HTML encoder writes as a numeric character reference
        // (as HttpUtility.HtmlEncode did in MVC 5 for characters above 159).
        private const string Group = @"(?:\s|&#x[0-9A-Fa-f]+;|&#[0-9]+;)";

        private static void AssertGenericErrorBody(string html)
        {
            StringAssert.Contains(html, "Something went wrong");
            Assert.IsFalse(html.Contains("boom"), "No exception message.");
            Assert.IsFalse(html.Contains("secret-detail"), "No exception message.");
            Assert.IsFalse(html.Contains("InvalidOperationException"), "No exception type.");
            Assert.IsFalse(html.Contains("StackTrace"), "No stack trace.");
            Assert.IsFalse(Regex.IsMatch(html, @"\bat Northwind\."), "No stack frame.");
        }

        [TestMethod]
        public async Task Unknown_path_is_404_with_a_generic_page_for_a_signed_in_user_and_is_challenged_when_anonymous()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var response = await factory.CreateStaffClient().GetAsync("/Nope/Nope");
                var html = await response.Content.ReadAsStringAsync();

                Assert.AreEqual(HttpStatusCode.NotFound, response.StatusCode);
                StringAssert.Contains(html, "Page not found");
                Assert.IsFalse(Regex.IsMatch(html, @"\bat Northwind\."));

                // The fallback policy also covers URLs that match no endpoint: anonymous callers are asked to sign in first.
                var anonymous = await factory.CreateAnonymousClient().GetAsync("/Nope/Nope");
                Assert.AreEqual(HttpStatusCode.Redirect, anonymous.StatusCode);
                StringAssert.StartsWith(anonymous.Headers.Location.OriginalString, AuthorizeEndpoint);
            }
        }

        [TestMethod]
        public async Task Unhandled_exception_gives_500_the_error_view_no_detail_and_exactly_one_error_entry()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var response = await factory.CreateStaffClient().GetAsync("/Fault/Boom");
                var html = await response.Content.ReadAsStringAsync();

                Assert.AreEqual(HttpStatusCode.InternalServerError, response.StatusCode);
                AssertGenericErrorBody(html);
                StringAssert.Contains(html, "The error has been logged.");

                var errors = factory.Logs.Snapshot().Where(e => e.Level == LogLevel.Error && e.Exception != null).ToList();
                Assert.AreEqual(1, errors.Count, "Exactly one Error entry holds the exception.");
                Assert.AreEqual("boom", errors[0].Exception.Message);
                Assert.AreEqual(typeof(LoggingErrorLogger).FullName, errors[0].Category);
            }
        }

        [TestMethod]
        public async Task Error_entry_holds_no_connection_string_token_or_request_body()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var client = factory.CreateStaffClient();
                var token = await GetAntiforgeryTokenAsync(client);
                var response = await client.PostAsync("/Fault/BoomPost", new FormUrlEncodedContent(new[]
                {
                    Field("__RequestVerificationToken", token),
                    Field("note", "request-body-marker")
                }));

                Assert.AreEqual(HttpStatusCode.InternalServerError, response.StatusCode, "A POST that fails is handled too.");
                AssertGenericErrorBody(await response.Content.ReadAsStringAsync());

                var all = string.Join("\n", factory.Logs.Snapshot().Select(e => e.Message));
                Assert.IsFalse(all.Contains("request-body-marker"));
                Assert.IsFalse(all.Contains(token));
                Assert.IsFalse(all.Contains("Data Source="));
                Assert.IsFalse(all.Contains("Initial Catalog"));
                Assert.IsFalse(all.ToLowerInvariant().Contains("access_token"));
            }
        }

        [TestMethod]
        public async Task A_failing_log_destination_still_gives_the_error_page_with_500()
        {
            using (var factory = new OrderDeskWebFactory { ThrowingLogProvider = true })
            {
                var response = await factory.CreateStaffClient().GetAsync("/Fault/Boom");
                var html = await response.Content.ReadAsStringAsync();

                Assert.AreEqual(HttpStatusCode.InternalServerError, response.StatusCode);
                AssertGenericErrorBody(html);
            }
        }

        [TestMethod]
        public async Task Exception_detail_is_shown_only_in_the_development_environment()
        {
            using (var factory = new OrderDeskWebFactory { EnvironmentName = "Development" })
            {
                var client = factory.CreateStaffClient();
                client.DefaultRequestHeaders.Accept.Add(new MediaTypeWithQualityHeaderValue("text/html"));

                var response = await client.GetAsync("/Fault/Boom");
                var html = await response.Content.ReadAsStringAsync();

                Assert.AreEqual(HttpStatusCode.InternalServerError, response.StatusCode);
                StringAssert.Contains(html, "boom");
            }
        }

        private static async Task<Order> OrderWithTotal(OrderDeskWebFactory factory)
        {
            await Task.CompletedTask;
            var order = factory.Desk.AddExistingOrder(100, Tuple.Create(Fakes.InMemoryOrderDesk.OliveOil, 1));
            order.Lines[0].UnitPrice = 1234.5m;
            order.Lines[0].LineTotal = 1234.5m;
            order.Total = 1234.5m;
            order.OrderDiscountPercent = 2.5m;
            order.OrderDate = new DateTime(2026, 9, 1, 14, 5, 0);
            return order;
        }

        [TestMethod]
        public async Task Amounts_and_dates_use_the_pinned_culture_not_the_browser_language()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var order = await OrderWithTotal(factory);

                foreach (var language in new[] { null, "en-US", "de-DE" })
                {
                    var client = factory.CreateStaffClient();
                    if (language != null)
                    {
                        client.DefaultRequestHeaders.AcceptLanguage.ParseAdd(language);
                    }

                    var details = await client.GetStringAsync("/Orders/Details/" + order.Id);

                    // fr-FR: group separator is a (narrow) no-break space, decimal separator a comma.
                    Assert.IsTrue(Regex.IsMatch(details, "1" + Group + "234,50"), "Unit price and line total, language " + language);
                    Assert.IsTrue(Regex.IsMatch(details, "<strong>Total: 1" + Group + "234,50 EUR</strong>"), "Total, language " + language);
                    StringAssert.Contains(details, "2,5 %");
                    StringAssert.Contains(details, "2026-09-01 14:05");

                    var list = await client.GetStringAsync("/Orders/Index?customerId=100");
                    Assert.IsTrue(Regex.IsMatch(list, "1" + Group + "234,50 EUR"), "Order list, language " + language);
                    StringAssert.Contains(list, "2026-09-01");
                }
            }
        }

        [TestMethod]
        public async Task The_culture_setting_is_honoured()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                factory.Settings["OrderDeskWeb:Culture"] = "en-US";
                var order = await OrderWithTotal(factory);

                var details = await factory.CreateStaffClient().GetStringAsync("/Orders/Details/" + order.Id);

                StringAssert.Contains(details, "Total: 1,234.50 EUR");
            }
        }

        [TestMethod]
        public void An_unknown_culture_fails_start_up_naming_the_setting()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                factory.Settings["OrderDeskWeb:Culture"] = "xx-NOPE-12345";

                StringAssert.Contains(SecurityTests.StartupFailure(factory), "OrderDeskWeb:Culture");
            }
        }
    }
}
