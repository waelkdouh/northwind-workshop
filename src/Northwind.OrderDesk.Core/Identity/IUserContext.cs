namespace Northwind.OrderDesk.Core.Identity
{
    /// <summary>
    /// The signed-in staff member's name, used as the audit "who" (CreatedBy / ChangedBy).
    /// The name is the identity's name claim, trimmed, exactly as issued (US-NET-020).
    /// </summary>
    public interface IUserContext
    {
        string UserName { get; }
    }
}
