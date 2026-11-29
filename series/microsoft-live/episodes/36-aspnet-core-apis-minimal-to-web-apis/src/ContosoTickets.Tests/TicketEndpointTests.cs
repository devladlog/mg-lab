using System.Net;
using System.Net.Http.Json;
using System.Text.Json;
using Contoso.Tickets.Tickets;

namespace ContosoTickets.Tests;

public class TicketEndpointTests(TicketsApiFactory factory) : IClassFixture<TicketsApiFactory>
{
    private static readonly object ValidTicket = new { title = "Teams camera frozen", requester = "jordan@contoso.com", priority = 2 };

    [Fact]
    public async Task List_returns_the_seeded_tickets_with_status_as_text()
    {
        var json = await factory.CreateClient().GetStringAsync("/v1/tickets");
        Assert.Contains("\"title\":\"VPN drops every hour\"", json);
        Assert.Contains("\"status\":\"Open\"", json);
    }

    [Fact]
    public async Task Get_by_id_returns_200_or_404_problem_details()
    {
        var client = factory.CreateClient();
        Assert.Equal(HttpStatusCode.OK, (await client.GetAsync("/v1/tickets/1")).StatusCode);
        var missing = await client.GetAsync("/v1/tickets/999");
        Assert.Equal(HttpStatusCode.NotFound, missing.StatusCode);
        Assert.Equal("application/problem+json", missing.Content.Headers.ContentType?.MediaType);
    }

    [Fact]
    public async Task Unknown_enum_value_in_the_query_is_400()
    {
        var response = await factory.CreateClient().GetAsync("/v1/tickets?status=Lost");
        Assert.Equal(HttpStatusCode.BadRequest, response.StatusCode);
    }

    [Fact]
    public async Task Route_constraint_rejects_a_non_numeric_id()
    {
        var response = await factory.CreateClient().GetAsync("/v1/tickets/abc");
        Assert.Equal(HttpStatusCode.NotFound, response.StatusCode);
    }

    [Fact]
    public async Task Post_without_a_token_is_401()
    {
        var response = await factory.CreateClient().PostAsJsonAsync("/v1/tickets", ValidTicket);
        Assert.Equal(HttpStatusCode.Unauthorized, response.StatusCode);
    }

    [Fact]
    public async Task Post_with_the_wrong_scope_is_403()
    {
        var client = factory.CreateClient();
        client.DefaultRequestHeaders.Add("X-Test-Scope", "tickets:read");
        var response = await client.PostAsJsonAsync("/v1/tickets", ValidTicket);
        Assert.Equal(HttpStatusCode.Forbidden, response.StatusCode);
    }

    [Fact]
    public async Task Post_with_the_write_scope_creates_a_ticket_with_a_location()
    {
        var response = await factory.Writer().PostAsJsonAsync("/v1/tickets", ValidTicket);
        Assert.Equal(HttpStatusCode.Created, response.StatusCode);
        var ticket = await response.Content.ReadFromJsonAsync<JsonElement>();
        Assert.Equal($"/v1/tickets/{ticket.GetProperty("id").GetInt32()}", response.Headers.Location?.OriginalString);
    }

    [Fact]
    public async Task Invalid_body_is_400_with_one_error_per_field()
    {
        var response = await factory.Writer().PostAsJsonAsync("/v1/tickets", new { title = "x", requester = "nope", priority = 9 });
        Assert.Equal(HttpStatusCode.BadRequest, response.StatusCode);
        var problem = await response.Content.ReadFromJsonAsync<JsonElement>();
        var errors = problem.GetProperty("errors");
        Assert.True(errors.TryGetProperty("Title", out _));
        Assert.True(errors.TryGetProperty("Requester", out _));
        Assert.True(errors.TryGetProperty("Priority", out _));
    }

    [Fact]
    public async Task Close_sets_the_status()
    {
        var response = await factory.Writer().PostAsync("/v1/tickets/3/close", null);
        var ticket = await response.Content.ReadFromJsonAsync<JsonElement>();
        Assert.Equal("Closed", ticket.GetProperty("status").GetString());
    }

    [Fact]
    public async Task Unhandled_exception_becomes_a_500_problem_without_a_stack_trace()
    {
        var response = await factory.CreateClient().GetAsync("/v1/tickets/boom");
        Assert.Equal(HttpStatusCode.InternalServerError, response.StatusCode);
        var body = await response.Content.ReadAsStringAsync();
        Assert.Contains("traceId", body);
        Assert.DoesNotContain("on fire", body);
    }

    [Fact]
    public async Task Every_response_has_a_correlation_id_and_echoes_the_callers()
    {
        var client = factory.CreateClient();
        var generated = await client.GetAsync("/v1/tickets");
        Assert.StartsWith("req-", generated.Headers.GetValues("X-Correlation-Id").Single());
        var request = new HttpRequestMessage(HttpMethod.Get, "/v1/tickets");
        request.Headers.Add("X-Correlation-Id", "contoso-42");
        var echoed = await client.SendAsync(request);
        Assert.Equal("contoso-42", echoed.Headers.GetValues("X-Correlation-Id").Single());
    }

    [Fact]
    public async Task V2_returns_priority_labels()
    {
        var json = await factory.CreateClient().GetStringAsync("/v2/tickets");
        Assert.Contains("\"priority\":\"high\"", json);
        Assert.DoesNotContain("requester", json);
    }

    [Theory]
    [InlineData(1, "critical")]
    [InlineData(2, "high")]
    [InlineData(3, "normal")]
    [InlineData(4, "low")]
    public void Priority_labels(int priority, string label) => Assert.Equal(label, TicketEndpoints.PriorityLabel(priority));

    [Fact]
    public void Handlers_are_plain_methods_you_can_unit_test()
    {
        var store = new TicketStore();
        var result = TicketEndpoints.GetById(2, store);
        var ok = Assert.IsType<Microsoft.AspNetCore.Http.HttpResults.Ok<Ticket>>(result.Result);
        Assert.Equal("New laptop for Riley", ok.Value!.Title);
    }
}
