using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.Authentication.Cookies;
using Microsoft.AspNetCore.Authentication.OpenIdConnect;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;

namespace Northwind.OrderDesk.Web.Controllers
{
    /// <summary>
    /// Sign-in return and sign-out (US-NET-021). Every return address is accepted only when it is local
    /// (<c>Url.IsLocalUrl</c>); anything else lands on the home page.
    /// </summary>
    public class AccountController : Controller
    {
        /// <summary>
        /// Anonymous callers are challenged by the fallback authorization policy before this runs, and come back here
        /// after sign-in. The return address is only followed when it is local.
        /// </summary>
        [HttpGet]
        public IActionResult SignIn(string returnUrl)
        {
            return Redirect(LocalOrHome(returnUrl));
        }

        /// <summary>Ends the cookie session and the Entra session. POST only; the anti-forgery check is global.</summary>
        [HttpPost]
        [ActionName("SignOut")]
        public IActionResult SignOutUser()
        {
            // The post-logout address is a constant local path, never taken from the request.
            var properties = new AuthenticationProperties { RedirectUri = Url.Action("SignedOut", "Account") };
            return SignOut(properties, CookieAuthenticationDefaults.AuthenticationScheme, OpenIdConnectDefaults.AuthenticationScheme);
        }

        [HttpGet]
        [AllowAnonymous]
        public IActionResult SignedOut()
        {
            return View();
        }

        private string LocalOrHome(string returnUrl)
        {
            return !string.IsNullOrEmpty(returnUrl) && Url.IsLocalUrl(returnUrl) ? returnUrl : Url.Action("Index", "Home");
        }
    }
}
