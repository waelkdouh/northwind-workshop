using System;
using System.Threading;
using System.Threading.Tasks;
using Microsoft.AspNetCore.Diagnostics;
using Microsoft.AspNetCore.Http;
using Northwind.OrderDesk.Core.Identity;
using Northwind.OrderDesk.Core.Logging;

namespace Northwind.OrderDesk.Web.Infrastructure
{
    /// <summary>
    /// The signed-in user's name for the audit columns: the identity's name claim (preferred_username), trimmed,
    /// exactly as issued (US-NET-020).
    /// </summary>
    public class HttpContextUserContext : IUserContext
    {
        private readonly IHttpContextAccessor _accessor;

        public HttpContextUserContext(IHttpContextAccessor accessor)
        {
            _accessor = accessor;
        }

        public string UserName
        {
            get
            {
                var context = _accessor.HttpContext;
                var name = context == null || context.User == null || context.User.Identity == null ? null : context.User.Identity.Name;
                return name == null ? null : name.Trim();
            }
        }
    }

    /// <summary>
    /// Writes every unhandled request exception through <see cref="IErrorLogger"/> (the job of the old Application_Error
    /// handler). Returns false so the error page is still produced; a failing logger never breaks the error page.
    /// The default framework entry for the same exception is switched off in appsettings, so there is one entry.
    /// </summary>
    public class UnhandledExceptionLogger : IExceptionHandler
    {
        private readonly IErrorLogger _logger;

        public UnhandledExceptionLogger(IErrorLogger logger)
        {
            _logger = logger;
        }

        public ValueTask<bool> TryHandleAsync(HttpContext httpContext, Exception exception, CancellationToken cancellationToken)
        {
            try
            {
                _logger.LogError("Unhandled error in Order Desk.", exception);
            }
            catch (Exception)
            {
                // The logging provider failed; the user still gets the error page.
            }

            return new ValueTask<bool>(false);
        }
    }
}
