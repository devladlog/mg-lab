using Contoso.Dispatch.Grpc;

namespace Contoso.Dispatch.Services;

/// <summary>Fictional data shared by the hub and the gRPC service.</summary>
public class TicketBoard
{
    private static readonly Ticket[] Tickets =
    [
        new() { Id = 41, Title = "Replace badge reader", Region = "north", Technician = "sam", Priority = Priority.Normal },
        new() { Id = 42, Title = "Router down at Porto office", Region = "north", Technician = "alex", Priority = Priority.High },
        new() { Id = 43, Title = "Projector bulb", Region = "south", Technician = "riley", Priority = Priority.Low },
    ];

    public Ticket? Find(int id) => Tickets.FirstOrDefault(t => t.Id == id);

    public int OpenIn(string region) => Tickets.Count(t => t.Region == region);

    public static readonly string[] Statuses = ["assigned", "en route", "on site", "fixed"];
}
