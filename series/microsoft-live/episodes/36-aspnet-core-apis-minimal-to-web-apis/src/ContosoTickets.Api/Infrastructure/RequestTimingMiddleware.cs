using System.Diagnostics;

namespace Contoso.Tickets.Infrastructure;

public class RequestTimingMiddleware(RequestDelegate next, ILogger<RequestTimingMiddleware> logger)
{
    public async Task InvokeAsync(HttpContext context)
    {
        var correlationId = context.Request.Headers["X-Correlation-Id"].FirstOrDefault()
                            ?? $"req-{Interlocked.Increment(ref _counter):D4}";
        context.Response.Headers["X-Correlation-Id"] = correlationId;
        var watch = Stopwatch.StartNew();
        try
        {
            await next(context);
            logger.LogInformation("{CorrelationId} {Method} {Path} -> {Status} in {Elapsed} ms", correlationId,
                context.Request.Method, context.Request.Path, context.Response.StatusCode, watch.ElapsedMilliseconds);
        }
        catch (Exception ex)
        {
            logger.LogWarning("{CorrelationId} {Method} {Path} -> threw {Exception} after {Elapsed} ms", correlationId,
                context.Request.Method, context.Request.Path, ex.GetType().Name, watch.ElapsedMilliseconds);
            throw;
        }
    }

    private static int _counter;
}
