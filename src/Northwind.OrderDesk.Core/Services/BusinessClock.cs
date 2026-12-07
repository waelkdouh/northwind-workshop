using System;

namespace Northwind.OrderDesk.Core.Services
{
    /// <summary>
    /// The business clock: the current time in the configured business time zone (setting OrderDesk:BusinessTimeZoneId).
    /// </summary>
    public interface IBusinessClock
    {
        DateTime Now { get; }
        DateTime Today { get; }
    }

    /// <summary>
    /// Converts UTC to the business time zone (Europe/Paris by default). SQL GETDATE()/GETUTCDATE() are not changed (US-NET-022 AC4).
    /// </summary>
    public class BusinessClock : IBusinessClock
    {
        private readonly TimeZoneInfo _zone;
        private readonly Func<DateTime> _utcNow;

        public BusinessClock(string timeZoneId)
            : this(timeZoneId, () => DateTime.UtcNow)
        {
        }

        public BusinessClock(string timeZoneId, Func<DateTime> utcNow)
        {
            if (string.IsNullOrWhiteSpace(timeZoneId)) throw new ArgumentException("A time zone id is required.", "timeZoneId");
            if (utcNow == null) throw new ArgumentNullException("utcNow");
            _zone = TimeZoneInfo.FindSystemTimeZoneById(timeZoneId);
            _utcNow = utcNow;
        }

        public DateTime Now
        {
            get { return TimeZoneInfo.ConvertTimeFromUtc(DateTime.SpecifyKind(_utcNow(), DateTimeKind.Utc), _zone); }
        }

        public DateTime Today
        {
            get { return Now.Date; }
        }
    }
}
