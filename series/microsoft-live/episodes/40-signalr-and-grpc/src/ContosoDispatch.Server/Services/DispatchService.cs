using Contoso.Dispatch.Grpc;
using Grpc.Core;

namespace Contoso.Dispatch.Services;

public class DispatchService(TicketBoard board) : Grpc.Dispatch.DispatchBase
{
    public override Task<Ticket> GetTicket(TicketRequest request, ServerCallContext context) =>
        board.Find(request.Id) is { } ticket
            ? Task.FromResult(ticket)
            : throw new RpcException(new Status(StatusCode.NotFound, $"Ticket {request.Id} not found"));

    public override async Task WatchRegion(RegionRequest request, IServerStreamWriter<TicketEvent> responseStream, ServerCallContext context)
    {
        for (var i = 0; i < request.Count && !context.CancellationToken.IsCancellationRequested; i++)
        {
            await responseStream.WriteAsync(new TicketEvent
            {
                Sequence = i + 1,
                TicketId = 42,
                Status = TicketBoard.Statuses[i % TicketBoard.Statuses.Length],
            }, context.CancellationToken);
            await Task.Delay(250, context.CancellationToken);
        }
    }

    public override async Task<Report> BuildReport(ReportRequest request, ServerCallContext context)
    {
        try
        {
            // context.CancellationToken fires when the client's deadline passes: stop working, nobody is waiting
            await Task.Delay(request.WorkMs, context.CancellationToken);
        }
        catch (OperationCanceledException) when (context.Deadline <= DateTime.UtcNow)
        {
            throw new RpcException(new Status(StatusCode.DeadlineExceeded, "Report cancelled at the deadline"));
        }
        return new Report { Region = request.Region, OpenTickets = board.OpenIn(request.Region) };
    }
}
