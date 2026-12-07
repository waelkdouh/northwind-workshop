using System;
using Microsoft.Extensions.Options;

namespace Northwind.OrderDesk.Core.Configuration
{
    /// <summary>
    /// Order Desk settings, bound from the "OrderDesk" configuration section with the options pattern (ES-15).
    /// The SQL connection string itself is read from "ConnectionStrings:OrderDesk" and holds no credentials (ES-17).
    /// </summary>
    public class OrderDeskOptions
    {
        public const string SectionName = "OrderDesk";

        /// <summary>Name of the SQL connection string: ConnectionStrings:OrderDesk (server and database only).</summary>
        public const string ConnectionStringName = "OrderDesk";

        /// <summary>
        /// How many months of order history the order list shows. Setting: OrderDesk:OrderHistoryMonths. Required: there is no
        /// in-code default (appsettings.json carries the legacy value 24), so a missing value stops start-up.
        /// </summary>
        public int? OrderHistoryMonths { get; set; }

        /// <summary>Folder of the invoice share. Setting: OrderDesk:InvoiceSharePath. Required.</summary>
        public string InvoiceSharePath { get; set; }

        /// <summary>Time zone id used for the business date. Setting: OrderDesk:BusinessTimeZoneId.</summary>
        public string BusinessTimeZoneId { get; set; } = "Europe/Paris";

        /// <summary>
        /// Setting: OrderDesk:SqlEncrypt. When not set, the Microsoft.Data.SqlClient default applies (encryption on).
        /// </summary>
        public bool? SqlEncrypt { get; set; }

        /// <summary>
        /// Setting: OrderDesk:SqlTrustServerCertificate. When not set, the Microsoft.Data.SqlClient default applies
        /// (the server certificate is validated). Set it to true only for a local development database, by configuration.
        /// </summary>
        public bool? SqlTrustServerCertificate { get; set; }
    }

    /// <summary>
    /// Validates <see cref="OrderDeskOptions"/> at start-up; every message names the setting (US-NET-010).
    /// </summary>
    public class OrderDeskOptionsValidator : IValidateOptions<OrderDeskOptions>
    {
        public ValidateOptionsResult Validate(string name, OrderDeskOptions options)
        {
            if (options == null)
            {
                return ValidateOptionsResult.Fail("Section 'OrderDesk' is not configured.");
            }

            if (string.IsNullOrWhiteSpace(options.InvoiceSharePath))
            {
                return ValidateOptionsResult.Fail("Setting 'OrderDesk:InvoiceSharePath' is not configured.");
            }

            if (options.OrderHistoryMonths == null)
            {
                return ValidateOptionsResult.Fail("Setting 'OrderDesk:OrderHistoryMonths' is not configured.");
            }

            if (options.OrderHistoryMonths <= 0)
            {
                return ValidateOptionsResult.Fail("Setting 'OrderDesk:OrderHistoryMonths' must be a positive whole number.");
            }

            if (string.IsNullOrWhiteSpace(options.BusinessTimeZoneId))
            {
                return ValidateOptionsResult.Fail("Setting 'OrderDesk:BusinessTimeZoneId' is not configured.");
            }

            try
            {
                TimeZoneInfo.FindSystemTimeZoneById(options.BusinessTimeZoneId);
            }
            catch (TimeZoneNotFoundException)
            {
                return ValidateOptionsResult.Fail("Setting 'OrderDesk:BusinessTimeZoneId' is not a known time zone id.");
            }
            catch (InvalidTimeZoneException)
            {
                return ValidateOptionsResult.Fail("Setting 'OrderDesk:BusinessTimeZoneId' is not a valid time zone id.");
            }

            return ValidateOptionsResult.Success;
        }
    }
}
