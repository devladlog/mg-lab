using System.ComponentModel.DataAnnotations;

namespace Contoso.Tickets.Tickets;

public enum TicketStatus { Open, InProgress, Closed }

public record Ticket(int Id, string Title, string Requester, int Priority, TicketStatus Status, DateTimeOffset Created);

public record CreateTicket(
    [property: Required, StringLength(80, MinimumLength = 5)] string Title,
    [property: Required, EmailAddress] string Requester,
    [property: Range(1, 4)] int Priority);

public record TicketV2(int Id, string Title, string Priority, string Status);
