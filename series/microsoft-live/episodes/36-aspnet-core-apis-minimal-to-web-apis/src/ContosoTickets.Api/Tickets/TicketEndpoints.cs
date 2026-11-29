using Contoso.Tickets.Infrastructure;
using Microsoft.AspNetCore.Http.HttpResults;

namespace Contoso.Tickets.Tickets;

public static class TicketEndpoints
{
    public static RouteGroupBuilder MapTicketsV1(this IEndpointRouteBuilder app)
    {
        var v1 = app.MapGroup("/v1/tickets")
            .WithTags("Tickets")
            .AddEndpointFilter<AuditFilter>();

        v1.MapGet("/", (TicketStore store, TicketStatus? status) =>
            TypedResults.Ok(store.All().Where(t => status is null || t.Status == status)));

        v1.MapGet("/{id:int}", GetById).WithName("GetTicket");

        v1.MapPost("/", Create)
            .RequireAuthorization("tickets.write")
            .RequireRateLimiting("writes");

        v1.MapPost("/{id:int}/close", Close)
            .RequireAuthorization("tickets.write");

        v1.MapGet("/boom", string () => throw new InvalidOperationException("The ticket database is on fire"))
            .ExcludeFromDescription();

        return v1;
    }

    public static RouteGroupBuilder MapTicketsV2(this IEndpointRouteBuilder app)
    {
        var v2 = app.MapGroup("/v2/tickets").WithTags("Tickets v2");
        v2.MapGet("/", (TicketStore store) => TypedResults.Ok(store.All().Select(ToV2)));
        return v2;
    }

    internal static Results<Ok<Ticket>, NotFound> GetById(int id, TicketStore store) =>
        store.Find(id) is { } ticket ? TypedResults.Ok(ticket) : TypedResults.NotFound();

    internal static Created<Ticket> Create(CreateTicket request, TicketStore store, TimeProvider clock)
    {
        var ticket = store.Add(request.Title, request.Requester, request.Priority, clock.GetUtcNow());
        return TypedResults.Created($"/v1/tickets/{ticket.Id}", ticket);
    }

    internal static Results<Ok<Ticket>, NotFound> Close(int id, TicketStore store) =>
        store.Close(id) is { } ticket ? TypedResults.Ok(ticket) : TypedResults.NotFound();

    internal static TicketV2 ToV2(Ticket t) => new(t.Id, t.Title, PriorityLabel(t.Priority), t.Status.ToString());

    internal static string PriorityLabel(int priority) => priority switch
    {
        1 => "critical",
        2 => "high",
        3 => "normal",
        _ => "low",
    };
}
