using Microsoft.VisualStudio.TestTools.UnitTesting;
using Northwind.OrderDesk.Core.Domain;
using Northwind.OrderDesk.Core.Pricing;
using Northwind.OrderDesk.Tests.Fakes;

namespace Northwind.OrderDesk.Tests
{
    /// <summary>
    /// Added with the .NET migration (US-NET-004). Pins the pricing thresholds and rounding so a runtime change cannot move them.
    /// These are new tests; the existing pricing tests are unchanged.
    /// </summary>
    [TestClass]
    public class PricingGuardTests
    {
        private InMemoryOrderDesk _desk;
        private PricingService _pricing;

        [TestInitialize]
        public void SetUp()
        {
            _desk = new InMemoryOrderDesk();
            _pricing = new PricingService(_desk, _desk);
        }

        [TestMethod]
        public void VolumeBoundaries49_50_99_100()
        {
            AssertLine(49, 0m, 156.80m);
            AssertLine(50, 5m, 152.00m);
            AssertLine(99, 5m, 300.96m);
            AssertLine(100, 8m, 294.40m);
        }

        [TestMethod]
        public void GoldDiscountStartsAtExactly1000()
        {
            // Comte 30 x 22.00 (agreement price) + Honey 17 x 20.00 = 1000.00
            var atThreshold = PriceGold(Line(InMemoryOrderDesk.Comte, 30), Line(InMemoryOrderDesk.Honey, 17));
            Assert.AreEqual(1000.00m, atThreshold.LinesSubtotal);
            Assert.AreEqual(2m, atThreshold.OrderDiscountPercent);
            Assert.AreEqual(980.00m, atThreshold.Total);

            // Comte 30 x 22.00 + Honey 16 x 20.00 + Pasta 6 x 3.20 = 999.20
            var below = PriceGold(Line(InMemoryOrderDesk.Comte, 30), Line(InMemoryOrderDesk.Honey, 16), Line(InMemoryOrderDesk.Pasta, 6));
            Assert.AreEqual(999.20m, below.LinesSubtotal);
            Assert.AreEqual(0m, below.OrderDiscountPercent);
            Assert.AreEqual(999.20m, below.Total);
        }

        [TestMethod]
        public void HalfCentRoundsAwayFromZero()
        {
            // 51 x 1.30 x 0.95 = 62.985 -> 62.99 (banker's rounding would give 62.98)
            var order = new Order { CustomerId = InMemoryOrderDesk.StandardCustomerId };
            order.Lines.Add(Line(InMemoryOrderDesk.Baguette, 51));
            _pricing.PriceOrder(order, _desk.GetCustomer(InMemoryOrderDesk.StandardCustomerId));

            Assert.AreEqual(62.99m, order.Lines[0].LineTotal);
            Assert.AreEqual(62.99m, order.Total);
        }

        private void AssertLine(int quantity, decimal expectedPercent, decimal expectedTotal)
        {
            var order = new Order { CustomerId = InMemoryOrderDesk.StandardCustomerId };
            order.Lines.Add(Line(InMemoryOrderDesk.Pasta, quantity));
            _pricing.PriceOrder(order, _desk.GetCustomer(InMemoryOrderDesk.StandardCustomerId));

            Assert.AreEqual(expectedPercent, order.Lines[0].DiscountPercent);
            Assert.AreEqual(expectedTotal, order.Lines[0].LineTotal);
        }

        private Order PriceGold(params OrderLine[] lines)
        {
            var order = new Order { CustomerId = InMemoryOrderDesk.GoldCustomerId };
            foreach (var line in lines)
            {
                order.Lines.Add(line);
            }

            _pricing.PriceOrder(order, _desk.GetCustomer(InMemoryOrderDesk.GoldCustomerId));
            return order;
        }

        private static OrderLine Line(int productId, int quantity)
        {
            return new OrderLine { ProductId = productId, Quantity = quantity };
        }
    }
}
