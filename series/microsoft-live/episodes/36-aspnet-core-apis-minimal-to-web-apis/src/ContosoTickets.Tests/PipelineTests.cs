using System.Net;
using System.Net.Http.Json;

namespace ContosoTickets.Tests;

public class PipelineTests
{
    private static readonly object ValidTicket = new { title = "Teams camera frozen", requester = "jordan@contoso.com", priority = 2 };

    private static async Task<List<HttpStatusCode>> PostSeven(TicketsApiFactory factory)
    {
        var client = factory.Writer();
        var codes = new List<HttpStatusCode>();
        for (var i = 0; i < 7; i++)
            codes.Add((await client.PostAsJsonAsync("/v1/tickets", ValidTicket)).StatusCode);
        return codes;
    }

    [Fact]
    public async Task Rate_limiter_after_routing_allows_five_writes_then_429()
    {
        await using var factory = new TicketsApiFactory();
        var codes = await PostSeven(factory);
        Assert.Equal(5, codes.Count(c => c == HttpStatusCode.Created));
        Assert.Equal(2, codes.Count(c => c == HttpStatusCode.TooManyRequests));
    }

    [Fact]
    public async Task Rate_limiter_before_routing_never_sees_the_endpoint_policy()
    {
        await using var factory = new TicketsApiFactory { WrongOrder = true };
        var codes = await PostSeven(factory);
        Assert.All(codes, c => Assert.Equal(HttpStatusCode.Created, c));
    }

    [Fact]
    public async Task Reads_are_not_rate_limited()
    {
        await using var factory = new TicketsApiFactory();
        var client = factory.CreateClient();
        for (var i = 0; i < 20; i++)
            Assert.Equal(HttpStatusCode.OK, (await client.GetAsync("/v1/tickets")).StatusCode);
    }

    [Fact]
    public async Task OpenAPI_document_is_version_3_1_in_json_and_yaml()
    {
        await using var factory = new TicketsApiFactory();
        var client = factory.CreateClient();
        Assert.Contains("\"openapi\": \"3.1", await client.GetStringAsync("/openapi/v1.json"));
        var yaml = await client.GetStringAsync("/openapi/v1.yaml");
        Assert.Contains("openapi: '3.1", yaml);
        Assert.Contains("/v1/tickets/{id}", yaml);
        Assert.DoesNotContain("/boom", yaml);
        Assert.Contains("minLength: 5", yaml);      // property-targeted attributes reach the schema
        Assert.Contains("maximum: 4", yaml);
    }

    [Fact]
    public async Task Controller_validation_is_automatic_with_ApiController()
    {
        await using var factory = new TicketsApiFactory();
        var response = await factory.CreateClient().PostAsJsonAsync("/api/assets", new { tag = "bad", model = "" });
        Assert.Equal(HttpStatusCode.BadRequest, response.StatusCode);
        var body = await response.Content.ReadAsStringAsync();
        Assert.Contains("Tag", body);
        Assert.Contains("AssignedTo", body);   // non-nullable string: implicitly required
    }

    [Fact]
    public async Task Controller_create_returns_201_with_CreatedAtAction_location()
    {
        await using var factory = new TicketsApiFactory();
        var response = await factory.CreateClient().PostAsJsonAsync("/api/assets",
            new { tag = "CON-1003", model = "Surface Laptop 7", assignedTo = "taylor" });
        Assert.Equal(HttpStatusCode.Created, response.StatusCode);
        Assert.EndsWith("/api/assets/CON-1003", response.Headers.Location?.ToString());
    }
}
