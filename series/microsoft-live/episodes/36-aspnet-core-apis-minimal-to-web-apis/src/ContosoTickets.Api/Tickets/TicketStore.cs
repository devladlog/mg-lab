using System.Collections.Concurrent;

namespace Contoso.Tickets.Tickets;

public class TicketStore
{
    private readonly ConcurrentDictionary<int, Ticket> _tickets = new();
    private int _nextId;

    public TicketStore()
    {
        var created = new DateTimeOffset(2026, 11, 24, 9, 0, 0, TimeSpan.Zero);
        Add("VPN drops every hour", "alex@contoso.com", 2, created);
        Add("New laptop for Riley", "riley@contoso.com", 3, created.AddMinutes(20));
        Add("Printer on floor 2 is offline", "sam@contoso.com", 4, created.AddMinutes(45));
    }

    public IReadOnlyList<Ticket> All() => _tickets.Values.OrderBy(t => t.Id).ToList();

    public Ticket? Find(int id) => _tickets.GetValueOrDefault(id);

    public Ticket Add(string title, string requester, int priority, DateTimeOffset created)
    {
        var id = Interlocked.Increment(ref _nextId);
        var ticket = new Ticket(id, title, requester, priority, TicketStatus.Open, created);
        _tickets[id] = ticket;
        return ticket;
    }

    public Ticket? Close(int id)
    {
        if (!_tickets.TryGetValue(id, out var t)) return null;
        var closed = t with { Status = TicketStatus.Closed };
        _tickets[id] = closed;
        return closed;
    }
}
