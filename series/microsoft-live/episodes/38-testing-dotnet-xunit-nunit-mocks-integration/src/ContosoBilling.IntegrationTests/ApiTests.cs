using System.Net;
using System.Net.Http.Json;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.AspNetCore.TestHost;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Time.Testing;

namespace ContosoBilling.IntegrationTests;

public sealed class BillingApiFactory : WebApplicationFactory<Program>
{
    public FakeTimeProvider Clock { get; } = new(new DateTimeOffset(2026, 10, 1, 8, 0, 0, TimeSpan.Zero));

    protected override void ConfigureWebHost(IWebHostBuilder builder)
    {
        builder.UseSetting("ConnectionStrings:Billing", $"Data Source=file:billing-{Guid.NewGuid():N}?mode=memory&cache=shared");
        builder.ConfigureTestServices(services => services.AddSingleton<TimeProvider>(Clock));
    }
}

public class ApiTests(BillingApiFactory factory) : IClassFixture<BillingApiFactory>
{
    [Fact]
    public async Task Post_creates_an_invoice_and_Get_returns_it()
    {
        var client = factory.CreateClient();
        var request = new InvoiceRequest("C-042", "ES", [new InvoiceLine("SKU-1", 10, 100m)]);

        var created = await client.PostAsJsonAsync("/invoices", request, TestContext.Current.CancellationToken);
        Assert.Equal(HttpStatusCode.Created, created.StatusCode);
        var invoice = await created.Content.ReadFromJsonAsync<Invoice>(TestContext.Current.CancellationToken);
        Assert.Equal(1149.50m, invoice!.Total);       // 1,000 - 5 % = 950, plus 21 % VAT

        var stored = await client.GetAsync(created.Headers.Location, TestContext.Current.CancellationToken);
        Assert.Equal(HttpStatusCode.OK, stored.StatusCode);
    }

    [Fact]
    public async Task Unknown_invoice_is_404()
    {
        var response = await factory.CreateClient().GetAsync("/invoices/999", TestContext.Current.CancellationToken);
        Assert.Equal(HttpStatusCode.NotFound, response.StatusCode);
    }
}
