using System;
using System.Collections.Generic;
using System.Text.Json;
using Microsoft.Extensions.Options;
using Northwind.OrderDesk.Core.Domain;
using Northwind.OrderDesk.Core.Drafts;

namespace Northwind.OrderDesk.Web.Infrastructure
{
    /// <summary>
    /// Draft orders held in process memory, private to one signed-in user, replacing the old in-process Session (ADR-009).
    /// The draft is kept as JSON text (a DTO round trip, so no live object is shared between requests). Every access
    /// restarts the idle period. A restart of the process loses drafts, exactly as the old InProc session did; a shared
    /// store is a later decision (OPEN-6). Drafts hold no order identity and are not an order database.
    /// </summary>
    public class InMemoryDraftOrderStore : IDraftOrderStore
    {
        private readonly object _sync = new object();
        private readonly Dictionary<string, Entry> _drafts = new Dictionary<string, Entry>(StringComparer.Ordinal);
        private readonly TimeSpan _idle;
        private readonly int _maxDrafts;
        private readonly TimeProvider _time;

        public InMemoryDraftOrderStore(IOptions<DraftOrderOptions> options, TimeProvider time)
        {
            _idle = TimeSpan.FromMinutes(options.Value.IdleMinutes.Value);
            _maxDrafts = options.Value.MaxDrafts;
            _time = time;
        }

        public Order Get(string userName)
        {
            if (string.IsNullOrWhiteSpace(userName))
            {
                return null;
            }

            lock (_sync)
            {
                Entry entry;
                if (!_drafts.TryGetValue(userName, out entry))
                {
                    return null;
                }

                var now = _time.GetUtcNow();
                if (now - entry.LastAccess > _idle)
                {
                    _drafts.Remove(userName);
                    return null;
                }

                entry.LastAccess = now;
                return DraftOrderJson.FromJson(entry.Json);
            }
        }

        public void Save(string userName, Order draft)
        {
            if (string.IsNullOrWhiteSpace(userName)) throw new ArgumentException("A user name is required.", "userName");
            if (draft == null) throw new ArgumentNullException("draft");

            lock (_sync)
            {
                var now = _time.GetUtcNow();
                RemoveExpired(now);
                while (!_drafts.ContainsKey(userName) && _drafts.Count >= _maxDrafts)
                {
                    RemoveLeastRecentlyUsed();
                }

                _drafts[userName] = new Entry { Json = DraftOrderJson.ToJson(draft), LastAccess = now };
            }
        }

        private void RemoveLeastRecentlyUsed()
        {
            string oldest = null;
            var oldestAccess = DateTimeOffset.MaxValue;
            foreach (var pair in _drafts)
            {
                if (pair.Value.LastAccess < oldestAccess)
                {
                    oldest = pair.Key;
                    oldestAccess = pair.Value.LastAccess;
                }
            }

            _drafts.Remove(oldest);
        }

        public void Remove(string userName)
        {
            if (string.IsNullOrWhiteSpace(userName))
            {
                return;
            }

            lock (_sync)
            {
                _drafts.Remove(userName);
            }
        }

        private void RemoveExpired(DateTimeOffset now)
        {
            var expired = new List<string>();
            foreach (var pair in _drafts)
            {
                if (now - pair.Value.LastAccess > _idle)
                {
                    expired.Add(pair.Key);
                }
            }

            foreach (var key in expired)
            {
                _drafts.Remove(key);
            }
        }

        private class Entry
        {
            public string Json;
            public DateTimeOffset LastAccess;
        }
    }

    /// <summary>JSON form of a draft order. <c>Order.Lines</c> has a private setter, so lines are re-added through the public list.</summary>
    public static class DraftOrderJson
    {
        public static string ToJson(Order order)
        {
            if (order == null) throw new ArgumentNullException("order");

            var dto = new OrderDto
            {
                Id = order.Id,
                OrderNumber = order.OrderNumber,
                CustomerId = order.CustomerId,
                OrderDate = order.OrderDate,
                Status = order.Status,
                Channel = order.Channel,
                DeliveryAddress = order.DeliveryAddress,
                InvoiceNumber = order.InvoiceNumber,
                CreatedBy = order.CreatedBy,
                OrderDiscountPercent = order.OrderDiscountPercent,
                Total = order.Total
            };

            foreach (var line in order.Lines)
            {
                dto.Lines.Add(new LineDto
                {
                    LineNumber = line.LineNumber,
                    ProductId = line.ProductId,
                    Sku = line.Sku,
                    ProductName = line.ProductName,
                    Quantity = line.Quantity,
                    UnitPrice = line.UnitPrice,
                    DiscountPercent = line.DiscountPercent,
                    LineTotal = line.LineTotal
                });
            }

            return JsonSerializer.Serialize(dto);
        }

        public static Order FromJson(string json)
        {
            var dto = JsonSerializer.Deserialize<OrderDto>(json);
            var order = new Order
            {
                Id = dto.Id,
                OrderNumber = dto.OrderNumber,
                CustomerId = dto.CustomerId,
                OrderDate = dto.OrderDate,
                Status = dto.Status,
                Channel = dto.Channel,
                DeliveryAddress = dto.DeliveryAddress,
                InvoiceNumber = dto.InvoiceNumber,
                CreatedBy = dto.CreatedBy,
                OrderDiscountPercent = dto.OrderDiscountPercent,
                Total = dto.Total
            };

            foreach (var line in dto.Lines)
            {
                order.Lines.Add(new OrderLine
                {
                    LineNumber = line.LineNumber,
                    ProductId = line.ProductId,
                    Sku = line.Sku,
                    ProductName = line.ProductName,
                    Quantity = line.Quantity,
                    UnitPrice = line.UnitPrice,
                    DiscountPercent = line.DiscountPercent,
                    LineTotal = line.LineTotal
                });
            }

            return order;
        }

        private class OrderDto
        {
            public int Id { get; set; }
            public string OrderNumber { get; set; }
            public int CustomerId { get; set; }
            public DateTime OrderDate { get; set; }
            public OrderStatus Status { get; set; }
            public OrderChannel Channel { get; set; }
            public string DeliveryAddress { get; set; }
            public string InvoiceNumber { get; set; }
            public string CreatedBy { get; set; }
            public decimal OrderDiscountPercent { get; set; }
            public decimal Total { get; set; }
            public List<LineDto> Lines { get; set; } = new List<LineDto>();
        }

        private class LineDto
        {
            public int LineNumber { get; set; }
            public int ProductId { get; set; }
            public string Sku { get; set; }
            public string ProductName { get; set; }
            public int Quantity { get; set; }
            public decimal UnitPrice { get; set; }
            public decimal DiscountPercent { get; set; }
            public decimal LineTotal { get; set; }
        }
    }
}
