namespace Northwind.OrderDesk.Core.Data
{
    /// <summary>
    /// Supplies a Microsoft Entra access token for Azure SQL Database (US-NET-011).
    /// Implementations must never log the token.
    /// </summary>
    public interface IAccessTokenProvider
    {
        string GetAccessToken();
    }
}
