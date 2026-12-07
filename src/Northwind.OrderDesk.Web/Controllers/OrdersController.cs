using System;
using Microsoft.AspNetCore.Mvc;
using Microsoft.Extensions.Options;
using Northwind.OrderDesk.Core.Configuration;
using Northwind.OrderDesk.Core.Data;
using Northwind.OrderDesk.Core.Domain;
using Northwind.OrderDesk.Core.Drafts;
using Northwind.OrderDesk.Core.Identity;
using Northwind.OrderDesk.Core.Invoices;
using Northwind.OrderDesk.Core.Services;
using Northwind.OrderDesk.Web.Models;

namespace Northwind.OrderDesk.Web.Controllers
{
    public class OrdersController : Controller
    {
        /// <summary>CreatedBy / ChangedBy are NVARCHAR(100) (US-NET-020 AC3).</summary>
        private const int AuditNameMaxLength = 100;

        private readonly IOrderRepository _orders;
        private readonly OrderService _orderService;
        private readonly IInvoiceStore _invoices;
        private readonly IDraftOrderStore _drafts;
        private readonly IUserContext _user;
        private readonly IBusinessClock _clock;
        private readonly OrderDeskOptions _options;

        public OrdersController(
            IOrderRepository orders,
            OrderService orderService,
            IInvoiceStore invoices,
            IDraftOrderStore drafts,
            IUserContext user,
            IBusinessClock clock,
            IOptions<OrderDeskOptions> options)
        {
            _orders = orders;
            _orderService = orderService;
            _invoices = invoices;
            _drafts = drafts;
            _user = user;
            _clock = clock;
            _options = options.Value;
        }

        public IActionResult Index(int customerId)
        {
            var customer = _orders.GetCustomer(customerId);
            if (customer == null)
            {
                return NotFound();
            }

            var months = _options.OrderHistoryMonths.Value;
            var model = new OrderListViewModel
            {
                Customer = customer,
                HistoryMonths = months,
                Orders = _orders.GetOrdersForCustomer(customerId, _clock.Today.AddMonths(-months))
            };
            return View(model);
        }

        public IActionResult Details(int id)
        {
            var order = _orders.GetOrder(id);
            if (order == null)
            {
                return NotFound();
            }

            return View(order);
        }

        [HttpPost]
        public IActionResult Copy(int id, int customerId)
        {
            var key = _user.UserName;
            if (string.IsNullOrWhiteSpace(key))
            {
                TempData["Message"] = NoNameMessage;
                return RedirectToAction("Index", "Home");
            }

            var draft = _orderService.CopyOrder(id, customerId);
            _drafts.Save(key, draft);
            return RedirectToAction("Draft");
        }

        [HttpGet]
        public IActionResult Draft()
        {
            var draft = _drafts.Get(_user.UserName);
            if (draft == null)
            {
                return RedirectToAction("Index", "Home");
            }

            return View(draft);
        }

        [HttpPost]
        public IActionResult Draft(DraftOrderInput input)
        {
            var key = _user.UserName;
            var draft = _drafts.Get(key);
            if (draft == null)
            {
                return RedirectToAction("Index", "Home");
            }

            string problem;
            if (!IsValidAuditName(key, out problem))
            {
                ModelState.AddModelError(string.Empty, problem);
                return View(draft);
            }

            for (var i = 0; i < draft.Lines.Count && i < input.Quantities.Count; i++)
            {
                draft.Lines[i].Quantity = input.Quantities[i];
            }

            if (!string.IsNullOrWhiteSpace(input.DeliveryAddress))
            {
                draft.DeliveryAddress = input.DeliveryAddress.Trim();
            }

            try
            {
                var saved = _orderService.Submit(draft, input.Channel, key);
                _drafts.Remove(key);
                TempData["Message"] = "Order " + saved.OrderNumber + " was created.";
                return RedirectToAction("Details", new { id = saved.Id });
            }
            catch (InvalidOperationException ex)
            {
                // The old session object kept the edits after a refused submit; keep them in the store too.
                _drafts.Save(key, draft);
                ModelState.AddModelError(string.Empty, ex.Message);
                return View(draft);
            }
        }

        [HttpPost]
        public IActionResult ChangeStatus(int id, OrderStatus status)
        {
            var user = _user.UserName;
            string problem;
            if (!IsValidAuditName(user, out problem))
            {
                TempData["Message"] = problem;
                return RedirectToAction("Details", new { id });
            }

            try
            {
                _orderService.ChangeStatus(id, status, user);
            }
            catch (InvalidOperationException ex)
            {
                TempData["Message"] = ex.Message;
            }

            return RedirectToAction("Details", new { id });
        }

        public IActionResult Invoice(int id)
        {
            var order = _orders.GetOrder(id);
            if (order == null || order.Status != OrderStatus.Delivered || string.IsNullOrEmpty(order.InvoiceNumber))
            {
                return NotFound();
            }

            var stream = _invoices.OpenInvoice(order.InvoiceNumber, order.OrderDate);
            if (stream == null)
            {
                return NotFound();
            }

            return File(stream, "application/pdf", order.InvoiceNumber + ".pdf");
        }

        private const string NoNameMessage = "Your sign-in has no user name, so nothing was saved.";

        private static bool IsValidAuditName(string name, out string problem)
        {
            if (string.IsNullOrWhiteSpace(name))
            {
                problem = NoNameMessage;
                return false;
            }

            if (name.Length > AuditNameMaxLength)
            {
                problem = "Your sign-in name is longer than " + AuditNameMaxLength + " characters, so nothing was saved.";
                return false;
            }

            problem = null;
            return true;
        }
    }
}
