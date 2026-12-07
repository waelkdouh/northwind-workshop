using System;
using Microsoft.Extensions.Logging;

namespace Northwind.OrderDesk.Core.Logging
{
    /// <summary>
    /// <see cref="IErrorLogger"/> over Microsoft.Extensions.Logging (ES-16). The log destination is chosen by the host's
    /// logging configuration. Callers must not pass tokens or connection strings in messages.
    /// </summary>
    public class LoggingErrorLogger : IErrorLogger
    {
        private readonly ILogger _logger;

        public LoggingErrorLogger(ILogger<LoggingErrorLogger> logger)
        {
            if (logger == null) throw new ArgumentNullException("logger");
            _logger = logger;
        }

        public void LogError(string message, Exception exception)
        {
            _logger.LogError(exception, "{Message}", message);
        }

        public void LogInformation(string message)
        {
            _logger.LogInformation("{Message}", message);
        }
    }
}
