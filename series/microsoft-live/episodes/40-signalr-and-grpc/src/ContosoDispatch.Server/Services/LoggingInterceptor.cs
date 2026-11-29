using System.Diagnostics;
using Grpc.Core;
using Grpc.Core.Interceptors;

namespace Contoso.Dispatch.Services;

/// <summary>Server interceptor: one log line per unary call with method, status and duration.</summary>
public class LoggingInterceptor(ILogger<LoggingInterceptor> logger) : Interceptor
{
    public override async Task<TResponse> UnaryServerHandler<TRequest, TResponse>(TRequest request,
        ServerCallContext context, UnaryServerMethod<TRequest, TResponse> continuation)
    {
        var watch = Stopwatch.StartNew();
        try
        {
            var response = await continuation(request, context);
            logger.LogInformation("grpc {Method} OK in {Elapsed} ms", context.Method, watch.ElapsedMilliseconds);
            return response;
        }
        catch (RpcException ex)
        {
            logger.LogWarning("grpc {Method} {Status} in {Elapsed} ms", context.Method, ex.StatusCode, watch.ElapsedMilliseconds);
            throw;
        }
        catch (OperationCanceledException)
        {
            logger.LogWarning("grpc {Method} cancelled after {Elapsed} ms (deadline or client gone)", context.Method, watch.ElapsedMilliseconds);
            throw;
        }
    }
}
