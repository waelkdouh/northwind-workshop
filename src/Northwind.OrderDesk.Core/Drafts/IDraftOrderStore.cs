using Northwind.OrderDesk.Core.Domain;

namespace Northwind.OrderDesk.Core.Drafts
{
    /// <summary>
    /// Holds the draft order of one signed-in user between requests. Seam only in this stage;
    /// the implementation (per-user, 60-minute idle expiry) belongs to the Web stage.
    /// </summary>
    public interface IDraftOrderStore
    {
        Order Get(string userName);
        void Save(string userName, Order draft);
        void Remove(string userName);
    }
}
