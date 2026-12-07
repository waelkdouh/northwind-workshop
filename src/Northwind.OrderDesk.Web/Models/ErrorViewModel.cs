namespace Northwind.OrderDesk.Web.Models
{
    /// <summary>Replaces HandleErrorInfo, which does not exist in ASP.NET Core. Holds no exception detail.</summary>
    public class ErrorViewModel
    {
        public string RequestId { get; set; }
        public int StatusCode { get; set; }
    }
}
