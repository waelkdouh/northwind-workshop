using System.IO;

namespace Northwind.OrderDesk.Core.Invoices
{
    /// <summary>
    /// Reads invoice PDFs from the invoice share. Seam over <see cref="InvoiceStore"/> (file-path implementation only).
    /// </summary>
    public interface IInvoiceStore
    {
        string GetInvoicePath(string invoiceNumber, System.DateTime invoiceDate);
        Stream OpenInvoice(string invoiceNumber, System.DateTime invoiceDate);
    }
}
