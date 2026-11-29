using Contoso.Billing;
using Microsoft.EntityFrameworkCore;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddDbContext<BillingDb>(o => o.UseSqlite(builder.Configuration.GetConnectionString("Billing") ?? "Data Source=billing.db"));
builder.Services.AddSingleton(TimeProvider.System);
builder.Services.AddSingleton<InvoiceCalculator>();
builder.Services.AddSingleton<ICustomerDirectory, StaticCustomerDirectory>();
builder.Services.AddScoped<DiscountPolicy>();
builder.Services.AddScoped<IInvoiceRepository, EfInvoiceRepository>();
builder.Services.AddScoped<BillingService>();
builder.Services.AddProblemDetails();

var app = builder.Build();
using (var scope = app.Services.CreateScope())
    scope.ServiceProvider.GetRequiredService<BillingDb>().Database.EnsureCreated();

app.MapPost("/invoices", async (InvoiceRequest request, BillingService billing) =>
{
    var (id, invoice) = await billing.IssueAsync(request);
    return TypedResults.Created($"/invoices/{id}", invoice);
});
app.MapGet("/invoices/{id:int}", async (int id, IInvoiceRepository repository) =>
    await repository.FindAsync(id) is { } invoice ? Results.Ok(invoice) : Results.NotFound());

app.Run();

public partial class Program;
