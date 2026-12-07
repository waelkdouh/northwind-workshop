using System;
using System.Collections.Generic;
using System.Net;
using System.Security.Claims;
using System.Threading.Tasks;
using Microsoft.AspNetCore.Authentication.OpenIdConnect;
using Microsoft.AspNetCore.Http;
using Microsoft.Extensions.Options;
using Microsoft.IdentityModel.Protocols.OpenIdConnect;
using Microsoft.VisualStudio.TestTools.UnitTesting;
using Northwind.OrderDesk.Core.Domain;
using Northwind.OrderDesk.Web.Infrastructure;
using static Northwind.OrderDesk.Tests.Web.OrderDeskWebFactory;

namespace Northwind.OrderDesk.Tests.Web
{
    /// <summary>Draft store, audit name and OpenID Connect options (US-NET-016..021).</summary>
    [TestClass]
    public class DraftAndIdentityTests
    {
        private static Order ThreeLineDraft()
        {
            var draft = new Order { CustomerId = 100, DeliveryAddress = "12 rue Mercière, 69002 Lyon", Channel = OrderChannel.Email, OrderDiscountPercent = 2m, Total = 99.5m };
            for (var i = 1; i <= 3; i++)
            {
                draft.Lines.Add(new OrderLine { LineNumber = i, ProductId = i, Sku = "SKU-" + i, ProductName = "Product " + i, Quantity = i * 2, UnitPrice = i + 0.25m, DiscountPercent = 5m, LineTotal = i * 3.5m });
            }

            return draft;
        }

        private static InMemoryDraftOrderStore NewStore(MutableTimeProvider time, int idleMinutes = 60)
        {
            return new InMemoryDraftOrderStore(Options.Create(new DraftOrderOptions { IdleMinutes = idleMinutes }), time);
        }

        [TestMethod]
        public void Draft_survives_a_json_round_trip_with_every_field_and_all_lines()
        {
            var original = ThreeLineDraft();

            var restored = DraftOrderJson.FromJson(DraftOrderJson.ToJson(original));

            Assert.AreEqual(3, restored.Lines.Count, "A naive restore of the private-setter list would give 0.");
            Assert.AreEqual(original.CustomerId, restored.CustomerId);
            Assert.AreEqual(original.DeliveryAddress, restored.DeliveryAddress);
            Assert.AreEqual(OrderStatus.Received, restored.Status);
            Assert.AreEqual(original.Channel, restored.Channel);
            Assert.AreEqual(original.Total, restored.Total);
            Assert.AreEqual(original.OrderDiscountPercent, restored.OrderDiscountPercent);
            for (var i = 0; i < 3; i++)
            {
                Assert.AreEqual(original.Lines[i].LineNumber, restored.Lines[i].LineNumber);
                Assert.AreEqual(original.Lines[i].ProductId, restored.Lines[i].ProductId);
                Assert.AreEqual(original.Lines[i].Sku, restored.Lines[i].Sku);
                Assert.AreEqual(original.Lines[i].ProductName, restored.Lines[i].ProductName);
                Assert.AreEqual(original.Lines[i].Quantity, restored.Lines[i].Quantity);
                Assert.AreEqual(original.Lines[i].UnitPrice, restored.Lines[i].UnitPrice);
                Assert.AreEqual(original.Lines[i].DiscountPercent, restored.Lines[i].DiscountPercent);
                Assert.AreEqual(original.Lines[i].LineTotal, restored.Lines[i].LineTotal);
            }
        }

        [TestMethod]
        public void Store_keeps_each_users_draft_private_and_returns_a_copy()
        {
            var store = NewStore(new MutableTimeProvider(DateTimeOffset.UtcNow));
            store.Save("user.a@example.test", ThreeLineDraft());

            Assert.IsNull(store.Get("user.b@example.test"));
            Assert.IsNull(store.Get(null));
            var first = store.Get("user.a@example.test");
            first.Lines[0].Quantity = 99;
            Assert.AreEqual(2, store.Get("user.a@example.test").Lines[0].Quantity, "A change is kept only after Save.");

            store.Remove("user.a@example.test");
            Assert.IsNull(store.Get("user.a@example.test"));
        }

        [TestMethod]
        public void Store_expires_an_idle_draft_after_60_minutes_and_each_access_restarts_the_period()
        {
            var time = new MutableTimeProvider(new DateTimeOffset(2026, 12, 6, 10, 0, 0, TimeSpan.Zero));
            var store = NewStore(time);
            store.Save("u", ThreeLineDraft());

            time.Advance(TimeSpan.FromMinutes(59));
            Assert.IsNotNull(store.Get("u"), "10:59 finds the draft saved at 10:00.");

            time.Advance(TimeSpan.FromMinutes(50));
            Assert.IsNotNull(store.Get("u"), "11:49 is within 60 minutes of the 10:59 access.");

            time.Advance(TimeSpan.FromMinutes(61));
            Assert.IsNull(store.Get("u"), "More than 60 minutes without access.");
        }

        [TestMethod]
        public void Draft_options_must_be_positive_and_the_message_names_the_setting()
        {
            var result = new DraftOrderOptionsValidator().Validate(null, new DraftOrderOptions { IdleMinutes = 0 });

            Assert.IsTrue(result.Failed);
            StringAssert.Contains(result.FailureMessage, "DraftOrder:IdleMinutes");
        }

        [TestMethod]
        public void Draft_options_without_idle_minutes_fail_startup_naming_the_setting()
        {
            var result = new DraftOrderOptionsValidator().Validate(null, new DraftOrderOptions());

            Assert.IsTrue(result.Failed);
            StringAssert.Contains(result.FailureMessage, "DraftOrder:IdleMinutes");
            StringAssert.Contains(result.FailureMessage, "not configured");
        }

        [TestMethod]
        public void Draft_options_max_drafts_must_be_positive()
        {
            var result = new DraftOrderOptionsValidator().Validate(null, new DraftOrderOptions { IdleMinutes = 60, MaxDrafts = 0 });

            Assert.IsTrue(result.Failed);
            StringAssert.Contains(result.FailureMessage, "DraftOrder:MaxDrafts");
        }

        [TestMethod]
        public void Store_never_holds_more_than_max_drafts_and_drops_the_least_recently_used_first()
        {
            var time = new MutableTimeProvider(new DateTimeOffset(2026, 12, 6, 10, 0, 0, TimeSpan.Zero));
            var store = new InMemoryDraftOrderStore(Options.Create(new DraftOrderOptions { IdleMinutes = 60, MaxDrafts = 2 }), time);

            store.Save("a", ThreeLineDraft());
            time.Advance(TimeSpan.FromMinutes(1));
            store.Save("b", ThreeLineDraft());
            time.Advance(TimeSpan.FromMinutes(1));
            Assert.IsNotNull(store.Get("a"), "Reading 'a' makes 'b' the least recently used.");
            time.Advance(TimeSpan.FromMinutes(1));
            store.Save("c", ThreeLineDraft());

            Assert.IsNull(store.Get("b"), "The least recently used draft was evicted.");
            Assert.IsNotNull(store.Get("a"));
            Assert.IsNotNull(store.Get("c"));

            store.Save("c", ThreeLineDraft());
            Assert.IsNotNull(store.Get("a"), "Replacing an existing draft does not evict another one.");
        }

        [TestMethod]
        public void Store_prefers_dropping_expired_drafts_before_a_live_one()
        {
            var time = new MutableTimeProvider(new DateTimeOffset(2026, 12, 6, 10, 0, 0, TimeSpan.Zero));
            var store = new InMemoryDraftOrderStore(Options.Create(new DraftOrderOptions { IdleMinutes = 10, MaxDrafts = 2 }), time);
            store.Save("old", ThreeLineDraft());
            time.Advance(TimeSpan.FromMinutes(9));
            store.Save("live", ThreeLineDraft());
            time.Advance(TimeSpan.FromMinutes(2));

            store.Save("new", ThreeLineDraft());

            Assert.IsNotNull(store.Get("live"));
            Assert.IsNotNull(store.Get("new"));
            Assert.IsNull(store.Get("old"));
        }

        private sealed class FixedAccessor : IHttpContextAccessor
        {
            public HttpContext HttpContext { get; set; }
        }

        [TestMethod]
        public void User_context_returns_the_trimmed_name_claim_as_issued()
        {
            var context = new DefaultHttpContext();
            context.User = new ClaimsPrincipal(new ClaimsIdentity(
                new[] { new Claim("preferred_username", "  Staff.User@Example.Test ") }, "Test", "preferred_username", "roles"));

            var name = new HttpContextUserContext(new FixedAccessor { HttpContext = context }).UserName;

            Assert.AreEqual("Staff.User@Example.Test", name, "Trimmed, case unchanged (LB-02).");
            Assert.IsNull(new HttpContextUserContext(new FixedAccessor()).UserName);
        }

        [TestMethod]
        public async Task Order_and_status_change_carry_the_signed_in_name()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var source = factory.Desk.AddExistingOrder(100, Tuple.Create(Fakes.InMemoryOrderDesk.OliveOil, 2));
                source.Status = OrderStatus.Received;
                var client = factory.CreateStaffClient();
                await PostFormAsync(client, "/Orders/Copy/" + source.Id + "?customerId=100");
                await PostFormAsync(client, "/Orders/Draft", Field("Quantities[0]", "3"), Field("Channel", "Phone"));
                await PostFormAsync(client, "/Orders/ChangeStatus/" + source.Id, Field("status", "1"));

                Assert.AreEqual(OrderDeskWebFactory.TestUser, System.Linq.Enumerable.Single(factory.Desk.SavedOrders, o => o.OrderNumber.StartsWith("NW-0")).CreatedBy);
                Assert.AreEqual(OrderDeskWebFactory.TestUser, factory.Desk.StatusChanges[0].Item3);
            }
        }

        [TestMethod]
        public async Task A_user_without_a_name_claim_cannot_start_a_draft_or_change_a_status()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var source = factory.Desk.AddExistingOrder(100, Tuple.Create(Fakes.InMemoryOrderDesk.OliveOil, 2));
                source.Status = OrderStatus.Received;
                var client = factory.CreateNamelessClient();

                var copy = await PostFormAsync(client, "/Orders/Copy/" + source.Id + "?customerId=100");
                Assert.AreEqual(HttpStatusCode.Redirect, copy.StatusCode);
                Assert.AreNotEqual("/Orders/Draft", copy.Headers.Location.OriginalString);
                StringAssert.Contains(await client.GetStringAsync("/"), "no user name");

                var change = await PostFormAsync(client, "/Orders/ChangeStatus/" + source.Id, Field("status", "1"));
                StringAssert.Contains(await client.GetStringAsync(change.Headers.Location.OriginalString), "no user name");

                Assert.AreEqual(0, factory.Desk.StatusChanges.Count, "Nothing saved, no audit row.");
                Assert.AreEqual(HttpStatusCode.Redirect, (await client.GetAsync("/Orders/Draft")).StatusCode);
            }
        }

        [TestMethod]
        public async Task A_name_of_101_characters_is_refused_before_anything_is_saved_and_100_is_accepted()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var source = factory.Desk.AddExistingOrder(100, Tuple.Create(Fakes.InMemoryOrderDesk.OliveOil, 2));
                source.Status = OrderStatus.Received;
                var tooLong = new string('a', 101);
                var longest = new string('b', 100);

                var refused = factory.CreateStaffClient(tooLong);
                await PostFormAsync(refused, "/Orders/Copy/" + source.Id + "?customerId=100");
                var draft = await PostFormAsync(refused, "/Orders/Draft", Field("Quantities[0]", "3"), Field("Channel", "Phone"));
                StringAssert.Contains(await draft.Content.ReadAsStringAsync(), "longer than 100 characters");
                var change = await PostFormAsync(refused, "/Orders/ChangeStatus/" + source.Id, Field("status", "1"));
                StringAssert.Contains(await refused.GetStringAsync(change.Headers.Location.OriginalString), "longer than 100 characters");
                Assert.AreEqual(0, factory.Desk.StatusChanges.Count);
                Assert.AreEqual(0, System.Linq.Enumerable.Count(factory.Desk.SavedOrders, o => o.OrderNumber.StartsWith("NW-0")));

                var accepted = factory.CreateStaffClient(longest);
                await PostFormAsync(accepted, "/Orders/Copy/" + source.Id + "?customerId=100");
                var ok = await PostFormAsync(accepted, "/Orders/Draft", Field("Quantities[0]", "3"), Field("Channel", "Phone"));
                Assert.AreEqual(HttpStatusCode.Redirect, ok.StatusCode);
                Assert.AreEqual(longest, System.Linq.Enumerable.Single(factory.Desk.SavedOrders, o => o.OrderNumber.StartsWith("NW-0")).CreatedBy);
            }
        }

        private class FixedAssertion : IClientAssertionProvider
        {
            public Task<string> GetAssertionAsync(System.Threading.CancellationToken cancellationToken)
            {
                return Task.FromResult("signed-assertion");
            }
        }

        private static OpenIdConnectOptions Configure(string credentialType)
        {
            var staff = new StaffAuthenticationOptions
            {
                Authority = "https://login.example.test/tenant/v2.0",
                ClientId = ClientId,
                CredentialType = credentialType
            };
            var options = new OpenIdConnectOptions();
            new ConfigureStaffOpenIdConnect(Options.Create(staff), new FixedAssertion()).Configure(OpenIdConnectDefaults.AuthenticationScheme, options);
            return options;
        }

        [TestMethod]
        public void OpenIdConnect_is_configured_for_code_flow_with_pkce_explicit_name_claim_and_no_stored_tokens()
        {
            var options = Configure(StaffAuthenticationOptions.FederatedIdentity);

            Assert.AreEqual("code", options.ResponseType);
            Assert.IsTrue(options.UsePkce);
            Assert.IsFalse(options.MapInboundClaims, "Inbound claim mapping is off.");
            Assert.AreEqual("preferred_username", options.TokenValidationParameters.NameClaimType);
            Assert.IsFalse(options.SaveTokens);
            Assert.AreEqual("/Account/SignedOut", options.SignedOutRedirectUri);
            Assert.AreEqual(CookieSecurePolicy.Always, options.CorrelationCookie.SecurePolicy);
            Assert.AreEqual(CookieSecurePolicy.Always, options.NonceCookie.SecurePolicy);
        }

        [TestMethod]
        public async Task Federated_identity_credential_is_sent_as_a_client_assertion_when_the_code_is_redeemed()
        {
            var options = Configure(StaffAuthenticationOptions.FederatedIdentity);
            var context = new Microsoft.AspNetCore.Authentication.OpenIdConnect.AuthorizationCodeReceivedContext(
                new DefaultHttpContext(),
                new Microsoft.AspNetCore.Authentication.AuthenticationScheme("OpenIdConnect", null, typeof(OpenIdConnectHandler)),
                options,
                new Microsoft.AspNetCore.Authentication.AuthenticationProperties())
            {
                TokenEndpointRequest = new OpenIdConnectMessage()
            };

            await options.Events.OnAuthorizationCodeReceived(context);

            Assert.AreEqual("signed-assertion", context.TokenEndpointRequest.ClientAssertion);
            Assert.AreEqual("urn:ietf:params:oauth:client-assertion-type:jwt-bearer", context.TokenEndpointRequest.ClientAssertionType);
            Assert.IsFalse(System.Linq.Enumerable.Any(context.TokenEndpointRequest.Parameters.Keys, k => k.Contains("secret")), "No secret parameter is sent.");
        }

        [TestMethod]
        public void The_none_credential_wires_no_assertion()
        {
            var options = Configure(StaffAuthenticationOptions.NoCredential);

            var context = new Microsoft.AspNetCore.Authentication.OpenIdConnect.AuthorizationCodeReceivedContext(
                new DefaultHttpContext(),
                new Microsoft.AspNetCore.Authentication.AuthenticationScheme("OpenIdConnect", null, typeof(OpenIdConnectHandler)),
                options,
                new Microsoft.AspNetCore.Authentication.AuthenticationProperties())
            {
                TokenEndpointRequest = new OpenIdConnectMessage()
            };
            options.Events.OnAuthorizationCodeReceived(context).GetAwaiter().GetResult();

            Assert.IsNull(context.TokenEndpointRequest.ClientAssertion);
        }
    }
}
