using System;
using Microsoft.AspNetCore.Mvc;

namespace Northwind.OrderDesk.Tests.Web
{
    /// <summary>TEST ONLY: actions that fail on demand. Lives in the test assembly and is added to the test host only.</summary>
    public class FaultController : Controller
    {
        public IActionResult Boom()
        {
            throw new InvalidOperationException("boom");
        }

        [HttpPost]
        public IActionResult BoomPost()
        {
            throw new InvalidOperationException("boom-post secret-detail");
        }
    }
}
