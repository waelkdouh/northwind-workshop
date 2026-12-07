using System.Diagnostics;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Northwind.OrderDesk.Web.Models;

namespace Northwind.OrderDesk.Web.Controllers
{
    public class HomeController : Controller
    {
        public IActionResult Index()
        {
            ViewBag.UserName = User.Identity.Name;
            return View();
        }

        [HttpPost]
        public IActionResult FindCustomer(int customerId)
        {
            return RedirectToAction("Index", "Orders", new { customerId });
        }

        /// <summary>
        /// Generic error page (exception handler and status-code pages re-execute here). It shows no exception detail.
        /// The handler may re-execute a POST, so no anti-forgery check applies; the action changes nothing.
        /// </summary>
        [AllowAnonymous]
        [IgnoreAntiforgeryToken]
        [ResponseCache(Duration = 0, Location = ResponseCacheLocation.None, NoStore = true)]
        public IActionResult Error(int? code)
        {
            var model = new ErrorViewModel
            {
                RequestId = Activity.Current != null ? Activity.Current.Id : HttpContext.TraceIdentifier,
                StatusCode = code ?? Response.StatusCode
            };
            return View(model);
        }
    }
}
