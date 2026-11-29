namespace Contoso.Tickets.Infrastructure;

public class AuditFilter(ILogger<AuditFilter> logger) : IEndpointFilter
{
    public async ValueTask<object?> InvokeAsync(EndpointFilterInvocationContext context, EndpointFilterDelegate next)
    {
        var who = context.HttpContext.User.Identity?.Name ?? "anonymous";
        var result = await next(context);
        logger.LogInformation("audit: {Method} {Path} by {User}",
            context.HttpContext.Request.Method, context.HttpContext.Request.Path, who);
        return result;
    }
}
