using System;
using Microsoft.Data.SqlClient;

namespace Northwind.OrderDesk.Core.Data
{
    /// <summary>
    /// Creates unopened <see cref="SqlConnection"/> objects. The connection string carries no credentials (ES-17).
    /// An access token is attached only when the string selects no other authentication
    /// (no Authentication, User ID, Password or Windows integrated sign-in keyword). Encrypt and TrustServerCertificate are
    /// applied only when configured; otherwise the Microsoft.Data.SqlClient defaults stay (never a silent trust).
    /// The connection string and the token are never logged.
    /// </summary>
    public class SqlConnectionFactory
    {
        private readonly string _connectionString;
        private readonly IAccessTokenProvider _tokenProvider;
        private readonly bool _useAccessToken;

        public SqlConnectionFactory(string connectionString, IAccessTokenProvider tokenProvider, bool? encrypt = null, bool? trustServerCertificate = null)
        {
            if (string.IsNullOrWhiteSpace(connectionString))
            {
                throw new InvalidOperationException("Connection string 'ConnectionStrings:OrderDesk' is not configured.");
            }

            var builder = new SqlConnectionStringBuilder(connectionString);
            if (encrypt.HasValue)
            {
                builder.Encrypt = encrypt.Value ? SqlConnectionEncryptOption.Mandatory : SqlConnectionEncryptOption.Optional;
            }

            if (trustServerCertificate.HasValue)
            {
                builder.TrustServerCertificate = trustServerCertificate.Value;
            }

            _useAccessToken = builder.Authentication == SqlAuthenticationMethod.NotSpecified
                && string.IsNullOrEmpty(builder.UserID)
                && string.IsNullOrEmpty(builder.Password)
                && !builder.IntegratedSecurity;

            if (_useAccessToken && tokenProvider == null)
            {
                throw new ArgumentNullException("tokenProvider");
            }

            _connectionString = builder.ConnectionString;
            _tokenProvider = tokenProvider;
        }

        public SqlConnection Create()
        {
            var connection = new SqlConnection(_connectionString);
            if (_useAccessToken)
            {
                connection.AccessToken = _tokenProvider.GetAccessToken();
            }

            return connection;
        }
    }
}
