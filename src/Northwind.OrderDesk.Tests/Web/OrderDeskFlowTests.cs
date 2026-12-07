using System;
using System.Linq;
using System.Net;
using System.Threading.Tasks;
using Microsoft.VisualStudio.TestTools.UnitTesting;
using Northwind.OrderDesk.Core.Domain;
using static Northwind.OrderDesk.Tests.Web.OrderDeskWebFactory;

namespace Northwind.OrderDesk.Tests.Web
{
    /// <summary>
    /// The staff flow through the ported pages in the in-process host, against InMemoryOrderDesk
    /// (US-NET-007, 008, 016..018, 020). One test or more for each of the 9 actions.
    /// </summary>
    [TestClass]
    public class OrderDeskFlowTests
    {
        private static Order DeliveredOrder(OrderDeskWebFactory factory, string invoiceNumber = FakeInvoiceStore.KnownInvoice)
        {
            var order = factory.Desk.AddExistingOrder(
                InMemoryCustomer.Gold,
                Tuple.Create(Fakes.InMemoryOrderDesk.OliveOil, 2),
                Tuple.Create(Fakes.InMemoryOrderDesk.Pasta, 3));
            order.InvoiceNumber = invoiceNumber;
            return order;
        }

        private static class InMemoryCustomer
        {
            public const int Gold = Fakes.InMemoryOrderDesk.GoldCustomerId;
        }

        [TestMethod]
        public async Task Home_Index_shows_the_signed_in_name()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var client = factory.CreateStaffClient();

                var response = await client.GetAsync("/");
                var html = await response.Content.ReadAsStringAsync();

                Assert.AreEqual(HttpStatusCode.OK, response.StatusCode);
                StringAssert.Contains(html, "Signed in as " + TestUser + ".");
                StringAssert.Contains(html, "Order Desk 3.4");
            }
        }

        [TestMethod]
        public async Task Home_FindCustomer_redirects_to_the_customer_orders()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var client = factory.CreateStaffClient();

                var response = await PostFormAsync(client, "/Home/FindCustomer", Field("customerId", "100"));

                Assert.AreEqual(HttpStatusCode.Redirect, response.StatusCode);
                // Same URL shape MVC 5 generated: the default action name is left out.
                Assert.AreEqual("/Orders?customerId=100", response.Headers.Location.OriginalString);
            }
        }

        [TestMethod]
        public async Task Orders_Index_lists_the_orders_of_customer_100()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var order = DeliveredOrder(factory);
                var client = factory.CreateStaffClient();

                var response = await client.GetAsync("/Orders/Index?customerId=100");
                var html = await response.Content.ReadAsStringAsync();

                Assert.AreEqual(HttpStatusCode.OK, response.StatusCode);
                StringAssert.Contains(html, "(C-0100)");
                StringAssert.Contains(html, "Orders from the last 24 months.");
                StringAssert.Contains(html, order.OrderNumber);
                StringAssert.Contains(html, "Copy to new order");
            }
        }

        [TestMethod]
        public async Task Orders_Index_for_an_unknown_customer_is_404()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var response = await factory.CreateStaffClient().GetAsync("/Orders/Index?customerId=999");

                Assert.AreEqual(HttpStatusCode.NotFound, response.StatusCode);
            }
        }

        [TestMethod]
        public async Task Orders_Index_history_cut_off_comes_from_the_business_clock()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var order = DeliveredOrder(factory);
                order.OrderDate = new DateTime(2024, 12, 5);
                var client = factory.CreateStaffClient();

                var html = await client.GetStringAsync("/Orders/Index?customerId=100");
                StringAssert.Contains(html, "<tbody>");
                Assert.IsFalse(html.Contains(order.OrderNumber), "An order older than 24 months before the clock date is not listed.");

                order.OrderDate = new DateTime(2024, 12, 7);
                html = await client.GetStringAsync("/Orders/Index?customerId=100");
                StringAssert.Contains(html, order.OrderNumber);
            }
        }

        [TestMethod]
        public async Task Orders_Details_shows_the_order_and_404_for_an_unknown_id()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var order = DeliveredOrder(factory);
                var client = factory.CreateStaffClient();

                var response = await client.GetAsync("/Orders/Details/" + order.Id);
                var html = await response.Content.ReadAsStringAsync();

                Assert.AreEqual(HttpStatusCode.OK, response.StatusCode);
                StringAssert.Contains(html, "Order " + order.OrderNumber);
                StringAssert.Contains(html, "NW-OIL-001");
                StringAssert.Contains(html, "Download invoice " + FakeInvoiceStore.KnownInvoice);
                StringAssert.Contains(html, "Back to customer orders");

                Assert.AreEqual(HttpStatusCode.NotFound, (await client.GetAsync("/Orders/Details/424242")).StatusCode);
            }
        }

        [TestMethod]
        public async Task Orders_Invoice_returns_the_pdf_for_a_delivered_order()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var order = DeliveredOrder(factory);

                var response = await factory.CreateStaffClient().GetAsync("/Orders/Invoice/" + order.Id);

                Assert.AreEqual(HttpStatusCode.OK, response.StatusCode);
                Assert.AreEqual("application/pdf", response.Content.Headers.ContentType.MediaType);
                Assert.AreEqual(FakeInvoiceStore.KnownInvoice + ".pdf", response.Content.Headers.ContentDisposition.FileName.Trim('"'));
                CollectionAssert.AreEqual(FakeInvoiceStore.PdfBytes, await response.Content.ReadAsByteArrayAsync());
            }
        }

        [TestMethod]
        public async Task Orders_Invoice_is_404_when_not_delivered_or_without_an_invoice_number_or_without_a_file()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var client = factory.CreateStaffClient();

                var notDelivered = DeliveredOrder(factory);
                notDelivered.Status = OrderStatus.Shipped;
                var noNumber = DeliveredOrder(factory, invoiceNumber: "");
                var noFile = DeliveredOrder(factory, invoiceNumber: "INV-MISSING");

                Assert.AreEqual(HttpStatusCode.NotFound, (await client.GetAsync("/Orders/Invoice/" + notDelivered.Id)).StatusCode);
                Assert.AreEqual(HttpStatusCode.NotFound, (await client.GetAsync("/Orders/Invoice/" + noNumber.Id)).StatusCode);
                Assert.AreEqual(HttpStatusCode.NotFound, (await client.GetAsync("/Orders/Invoice/" + noFile.Id)).StatusCode);
            }
        }

        [TestMethod]
        public async Task Copy_then_Draft_then_submit_creates_the_order_with_the_signed_in_name()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var source = DeliveredOrder(factory);
                var client = factory.CreateStaffClient();

                var copy = await PostFormAsync(client, "/Orders/Copy/" + source.Id + "?customerId=100");
                Assert.AreEqual(HttpStatusCode.Redirect, copy.StatusCode);
                Assert.AreEqual("/Orders/Draft", copy.Headers.Location.OriginalString);

                var draftPage = await client.GetAsync("/Orders/Draft");
                var draftHtml = await draftPage.Content.ReadAsStringAsync();
                Assert.AreEqual(HttpStatusCode.OK, draftPage.StatusCode);
                StringAssert.Contains(draftHtml, "New order from copy");
                StringAssert.Contains(draftHtml, "name=\"Quantities[0]\"");
                StringAssert.Contains(draftHtml, "name=\"Quantities[1]\"");
                StringAssert.Contains(draftHtml, "value=\"Phone\"");
                Assert.IsFalse(draftHtml.Contains("Portal"), "The Portal channel stays out of the staff list (A3).");

                var submit = await PostFormAsync(
                    client,
                    "/Orders/Draft",
                    Field("Quantities[0]", "4"),
                    Field("Quantities[1]", "0"),
                    Field("DeliveryAddress", "  1 Quai des Chartrons, 33000 Bordeaux  "),
                    Field("Channel", "Email"));

                Assert.AreEqual(HttpStatusCode.Redirect, submit.StatusCode);
                var saved = factory.Desk.SavedOrders.Single(o => o.OrderNumber.StartsWith("NW-0"));
                Assert.AreEqual("/Orders/Details/" + saved.Id, submit.Headers.Location.OriginalString);
                Assert.AreEqual(TestUser, saved.CreatedBy);
                Assert.AreEqual(OrderChannel.Email, saved.Channel);
                Assert.AreEqual(1, saved.Lines.Count);
                Assert.AreEqual(4, saved.Lines[0].Quantity);
                Assert.AreEqual("1 Quai des Chartrons, 33000 Bordeaux", saved.DeliveryAddress);

                var details = await client.GetStringAsync(submit.Headers.Location.OriginalString);
                StringAssert.Contains(details, "Order " + saved.OrderNumber + " was created.");

                var again = await client.GetAsync("/Orders/Draft");
                Assert.AreEqual(HttpStatusCode.Redirect, again.StatusCode, "The draft is removed after a successful submit.");
            }
        }

        [TestMethod]
        public async Task Draft_submit_with_no_quantity_shows_the_error_and_keeps_the_draft()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var source = DeliveredOrder(factory);
                var client = factory.CreateStaffClient();
                await PostFormAsync(client, "/Orders/Copy/" + source.Id + "?customerId=100");

                var submit = await PostFormAsync(
                    client, "/Orders/Draft", Field("Quantities[0]", "0"), Field("Quantities[1]", "0"), Field("Channel", "Phone"));
                var html = await submit.Content.ReadAsStringAsync();

                Assert.AreEqual(HttpStatusCode.OK, submit.StatusCode);
                StringAssert.Contains(html, "An order needs at least one line with a quantity.");
                Assert.AreEqual(0, factory.Desk.SavedOrders.Count(o => o.OrderNumber.StartsWith("NW-0")));
                Assert.AreEqual(HttpStatusCode.OK, (await client.GetAsync("/Orders/Draft")).StatusCode);
            }
        }

        [TestMethod]
        public async Task Draft_is_private_to_the_user_who_copied_the_order()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var source = DeliveredOrder(factory);
                var userA = factory.CreateStaffClient("user.a@example.test");
                var userB = factory.CreateStaffClient("user.b@example.test");

                await PostFormAsync(userA, "/Orders/Copy/" + source.Id + "?customerId=100");

                Assert.AreEqual(HttpStatusCode.OK, (await userA.GetAsync("/Orders/Draft")).StatusCode);
                var other = await userB.GetAsync("/Orders/Draft");
                Assert.AreEqual(HttpStatusCode.Redirect, other.StatusCode);
                Assert.IsTrue(other.Headers.Location.OriginalString == "/" || other.Headers.Location.OriginalString == "/Home");
            }
        }

        [TestMethod]
        public async Task Draft_expires_after_the_idle_period_and_each_access_restarts_it()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var source = DeliveredOrder(factory);
                var client = factory.CreateStaffClient();
                await PostFormAsync(client, "/Orders/Copy/" + source.Id + "?customerId=100");

                factory.Time.Advance(TimeSpan.FromMinutes(59));
                Assert.AreEqual(HttpStatusCode.OK, (await client.GetAsync("/Orders/Draft")).StatusCode);

                factory.Time.Advance(TimeSpan.FromMinutes(59));
                Assert.AreEqual(HttpStatusCode.OK, (await client.GetAsync("/Orders/Draft")).StatusCode, "The access above restarted the 60 minutes.");

                factory.Time.Advance(TimeSpan.FromMinutes(61));
                Assert.AreEqual(HttpStatusCode.Redirect, (await client.GetAsync("/Orders/Draft")).StatusCode);
            }
        }

        [TestMethod]
        public async Task Copy_of_an_order_of_another_customer_is_refused_by_the_service()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var source = DeliveredOrder(factory);
                var client = factory.CreateStaffClient();

                var response = await PostFormAsync(client, "/Orders/Copy/" + source.Id + "?customerId=200");

                Assert.AreEqual(HttpStatusCode.InternalServerError, response.StatusCode, "Unchanged from 4.8: the exception is not caught in the action.");
            }
        }

        [TestMethod]
        public async Task ChangeStatus_applies_the_change_for_the_signed_in_name_and_redirects_to_Details()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var order = DeliveredOrder(factory);
                order.Status = OrderStatus.Received;
                var client = factory.CreateStaffClient();

                var response = await PostFormAsync(client, "/Orders/ChangeStatus/" + order.Id, Field("status", ((int)OrderStatus.Confirmed).ToString()));

                Assert.AreEqual(HttpStatusCode.Redirect, response.StatusCode);
                Assert.AreEqual("/Orders/Details/" + order.Id, response.Headers.Location.OriginalString);
                Assert.AreEqual(1, factory.Desk.StatusChanges.Count);
                Assert.AreEqual(order.Id, factory.Desk.StatusChanges[0].Item1);
                Assert.AreEqual(OrderStatus.Confirmed, factory.Desk.StatusChanges[0].Item2);
                Assert.AreEqual(TestUser, factory.Desk.StatusChanges[0].Item3);
            }
        }

        [TestMethod]
        public async Task ChangeStatus_with_a_refused_transition_shows_the_message_and_changes_nothing()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var order = DeliveredOrder(factory);
                var client = factory.CreateStaffClient();

                var response = await PostFormAsync(client, "/Orders/ChangeStatus/" + order.Id, Field("status", ((int)OrderStatus.Received).ToString()));
                var details = await client.GetStringAsync(response.Headers.Location.OriginalString);

                Assert.AreEqual(HttpStatusCode.Redirect, response.StatusCode);
                StringAssert.Contains(details, "cannot move from Delivered to Received");
                Assert.AreEqual(0, factory.Desk.StatusChanges.Count);
            }
        }

        [TestMethod]
        public async Task Static_stylesheet_keeps_its_url()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var response = await factory.CreateAnonymousClient().GetAsync("/Content/site.css");

                Assert.AreEqual(HttpStatusCode.OK, response.StatusCode);
                StringAssert.Contains(await response.Content.ReadAsStringAsync(), "#1f3a5f");
            }
        }

        [TestMethod]
        public async Task Forms_carry_exactly_one_anti_forgery_token()
        {
            using (var factory = new OrderDeskWebFactory())
            {
                var order = DeliveredOrder(factory);
                var client = factory.CreateStaffClient();

                foreach (var page in new[] { "/", "/Orders/Details/" + order.Id, "/Orders/Index?customerId=100" })
                {
                    var html = await client.GetStringAsync(page);
                    var forms = System.Text.RegularExpressions.Regex.Matches(html, "<form[ >]").Count;
                    var tokens = System.Text.RegularExpressions.Regex.Matches(html, "name=\"__RequestVerificationToken\"").Count;
                    Assert.AreEqual(forms, tokens, page + ": one token per form.");
                }
            }
        }
    }
}
