using System;
using Microsoft.Data.SqlClient;
using Microsoft.Extensions.Logging;
using Microsoft.VisualStudio.TestTools.UnitTesting;
using Northwind.OrderDesk.Core.Configuration;
using Northwind.OrderDesk.Core.Data;
using Northwind.OrderDesk.Core.Domain;
using Northwind.OrderDesk.Core.Invoices;
using Northwind.OrderDesk.Core.Logging;
using Northwind.OrderDesk.Core.Pricing;
using Northwind.OrderDesk.Core.Services;
using Northwind.OrderDesk.Tests.Fakes;

namespace Northwind.OrderDesk.Tests
{
    /// <summary>Tests for the configuration, logging, data access and clock seams (US-NET-010, 011, 015, 022).</summary>
    [TestClass]
    public class SeamTests
    {
        private const string TokenValue = "test-access-token";
        private const string ServerOnly = "Data Source=test-server;Initial Catalog=TestOrders";

        private sealed class FixedTokenProvider : IAccessTokenProvider
        {
            public int Calls { get; private set; }

            public string GetAccessToken()
            {
                Calls++;
                return TokenValue;
            }
        }

        [TestMethod]
        public void OptionsWithAllSettingsAreValid()
        {
            var result = new OrderDeskOptionsValidator().Validate(null, new OrderDeskOptions { InvoiceSharePath = "/invoices", OrderHistoryMonths = 24 });

            Assert.IsTrue(result.Succeeded);
        }

        [TestMethod]
        public void OptionsWithoutOrderHistoryMonthsFailStartupNamingTheSetting()
        {
            var result = new OrderDeskOptionsValidator().Validate(null, new OrderDeskOptions { InvoiceSharePath = "/invoices" });

            Assert.IsTrue(result.Failed);
            StringAssert.Contains(result.FailureMessage, "OrderDesk:OrderHistoryMonths");
            StringAssert.Contains(result.FailureMessage, "not configured");
        }

        [TestMethod]
        public void OptionsFailureNamesTheMissingSetting()
        {
            var validator = new OrderDeskOptionsValidator();

            var missingPath = validator.Validate(null, new OrderDeskOptions());
            Assert.IsTrue(missingPath.Failed);
            StringAssert.Contains(missingPath.FailureMessage, "OrderDesk:InvoiceSharePath");

            var badMonths = validator.Validate(null, new OrderDeskOptions { InvoiceSharePath = "/invoices", OrderHistoryMonths = 0 });
            StringAssert.Contains(badMonths.FailureMessage, "OrderDesk:OrderHistoryMonths");

            var badZone = validator.Validate(null, new OrderDeskOptions { InvoiceSharePath = "/invoices", OrderHistoryMonths = 24, BusinessTimeZoneId = "Mars/Olympus" });
            StringAssert.Contains(badZone.FailureMessage, "OrderDesk:BusinessTimeZoneId");
        }

        [TestMethod]
        public void InvoiceStoreWithoutPathNamesTheSetting()
        {
            var ex = Assert.ThrowsExactly<InvalidOperationException>(() => new InvoiceStore(" "));

            StringAssert.Contains(ex.Message, "OrderDesk:InvoiceSharePath");
        }

        [TestMethod]
        public void InvoiceStoreIsUsableThroughItsInterface()
        {
            IInvoiceStore store = new InvoiceStore("/invoices");

            var path = store.GetInvoicePath("INV-1", new DateTime(2026, 3, 1));

            StringAssert.EndsWith(path, "INV-1.pdf");
            StringAssert.Contains(path, "2026");
        }

        [TestMethod]
        public void AccessTokenIsSetOnAnUnopenedConnectionWhenTheStringHasNoAuthentication()
        {
            var provider = new FixedTokenProvider();

            using (var connection = new SqlConnectionFactory(ServerOnly, provider).Create())
            {
                Assert.AreEqual(TokenValue, connection.AccessToken);
                Assert.AreEqual(System.Data.ConnectionState.Closed, connection.State);
            }
        }

        [TestMethod]
        public void ConnectionStringsThatSelectAuthenticationAreLeftUntouched()
        {
            var provider = new FixedTokenProvider();
            var integrated = new SqlConnectionStringBuilder(ServerOnly) { IntegratedSecurity = true }.ConnectionString;

            using (var withKeyword = new SqlConnectionFactory(ServerOnly + ";Authentication=Active Directory Default", provider).Create())
            using (var withIntegrated = new SqlConnectionFactory(integrated, provider).Create())
            {
                Assert.IsNull(withKeyword.AccessToken);
                Assert.IsNull(withIntegrated.AccessToken);
            }

            Assert.AreEqual(0, provider.Calls);
        }

        [TestMethod]
        public void EncryptionAndCertificateTrustFollowConfigurationNeverASilentTrust()
        {
            var provider = new FixedTokenProvider();

            var defaults = new SqlConnectionStringBuilder(new SqlConnectionFactory(ServerOnly, provider).Create().ConnectionString);
            Assert.IsFalse(defaults.TrustServerCertificate);
            Assert.AreEqual(SqlConnectionEncryptOption.Mandatory, defaults.Encrypt);

            var configured = new SqlConnectionStringBuilder(
                new SqlConnectionFactory(ServerOnly, provider, encrypt: true, trustServerCertificate: true).Create().ConnectionString);
            Assert.IsTrue(configured.TrustServerCertificate);
        }

        [TestMethod]
        public void StoreWithoutConnectionStringNamesTheSetting()
        {
            var ex = Assert.ThrowsExactly<InvalidOperationException>(() => new SqlOrderDeskStore(null, new FixedTokenProvider()));

            StringAssert.Contains(ex.Message, "ConnectionStrings:OrderDesk");
        }

        [TestMethod]
        public void LoggerAdapterWritesThroughILogger()
        {
            var inner = new CapturingLogger<LoggingErrorLogger>();
            IErrorLogger logger = new LoggingErrorLogger(inner);
            var failure = new InvalidOperationException("boom");

            logger.LogInformation("Order NW-0000001 created.");
            logger.LogError("Saving order NW-0000001 failed.", failure);

            Assert.AreEqual(2, inner.Entries.Count);
            Assert.AreEqual(LogLevel.Information, inner.Entries[0].Key);
            Assert.AreEqual("Order NW-0000001 created.", inner.Entries[0].Value);
            Assert.AreEqual(LogLevel.Error, inner.Entries[1].Key);
            Assert.AreSame(failure, inner.Exceptions[0]);
        }

        [TestMethod]
        public void BusinessClockConvertsUtcToParis()
        {
            var clock = new BusinessClock("Europe/Paris", () => new DateTime(2027, 1, 15, 23, 30, 0, DateTimeKind.Utc));

            Assert.AreEqual(new DateTime(2027, 1, 16, 0, 30, 0), clock.Now);
            Assert.AreEqual(new DateTime(2027, 1, 16), clock.Today);
        }

        [TestMethod]
        public void OrderServiceStampsTheOrderDateFromTheBusinessClock()
        {
            var desk = new InMemoryOrderDesk();
            var clock = new BusinessClock("Europe/Paris", () => new DateTime(2027, 1, 15, 23, 30, 0, DateTimeKind.Utc));
            var service = new OrderService(desk, new PricingService(desk, desk), new RecordingLogger(), clock);
            var draft = new Order { CustomerId = InMemoryOrderDesk.StandardCustomerId };
            draft.Lines.Add(new OrderLine { ProductId = InMemoryOrderDesk.Pasta, Quantity = 1 });

            var order = service.Submit(draft, OrderChannel.Phone, "staff.user@example.test");

            Assert.AreEqual(new DateTime(2027, 1, 16, 0, 30, 0), order.OrderDate);
        }
    }
}
