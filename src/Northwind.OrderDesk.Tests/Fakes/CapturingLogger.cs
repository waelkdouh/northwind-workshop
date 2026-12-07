using System;
using System.Collections.Generic;
using Microsoft.Extensions.Logging;

namespace Northwind.OrderDesk.Tests.Fakes
{
    /// <summary>Captures what is written through ILogger so tests can assert on it.</summary>
    public class CapturingLogger<T> : ILogger<T>
    {
        public List<KeyValuePair<LogLevel, string>> Entries { get; } = new List<KeyValuePair<LogLevel, string>>();
        public List<Exception> Exceptions { get; } = new List<Exception>();

        public IDisposable BeginScope<TState>(TState state) where TState : notnull
        {
            return null;
        }

        public bool IsEnabled(LogLevel logLevel)
        {
            return true;
        }

        public void Log<TState>(LogLevel logLevel, EventId eventId, TState state, Exception exception, Func<TState, Exception, string> formatter)
        {
            Entries.Add(new KeyValuePair<LogLevel, string>(logLevel, formatter(state, exception)));
            if (exception != null)
            {
                Exceptions.Add(exception);
            }
        }
    }
}
