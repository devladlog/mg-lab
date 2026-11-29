using Microsoft.Extensions.Logging;

namespace Contoso.Billing.Errors;

// Structured logging: message templates with named values, source-generated for speed. Never interpolate.
public static partial class Log
{
    [LoggerMessage(EventId = 1001, Level = LogLevel.Information, Message = "Invoice issued for {Tier} in {Country}: {Total}")]
    public static partial void InvoiceIssued(ILogger logger, string tier, string country, decimal total);

    [LoggerMessage(EventId = 4001, Level = LogLevel.Warning, Message = "Invoice rejected: {Reason}")]
    public static partial void InvoiceRejected(ILogger logger, string reason);

    [LoggerMessage(EventId = 5001, Level = LogLevel.Error, Message = "Notifier failed for invoice {InvoiceId}")]
    public static partial void NotifierFailed(ILogger logger, Exception error, string invoiceId);
}
