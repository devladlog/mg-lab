using System.Text.Json.Serialization;
using Microsoft.AspNetCore.RateLimiting;
using Contoso.Tickets.Infrastructure;
using Contoso.Tickets.Tickets;

var builder = WebApplication.CreateBuilder(args);

builder.Services.AddSingleton<TicketStore>();
builder.Services.AddProblemDetails();
builder.Services.AddValidation();
builder.Services.Configure<RouteHandlerOptions>(o => o.ThrowOnBadRequest = false);   // binding errors: 400, not an exception
builder.Services.AddOpenApi();
builder.Services.AddControllers()
    .AddJsonOptions(o => o.JsonSerializerOptions.Converters.Add(new JsonStringEnumConverter()));
builder.Services.ConfigureHttpJsonOptions(o => o.SerializerOptions.Converters.Add(new JsonStringEnumConverter()));

builder.Services.AddAuthentication().AddJwtBearer(o =>
{
    o.MapInboundClaims = false;
    o.TokenValidationParameters.NameClaimType = "unique_name";
});
builder.Services.AddAuthorization(o =>
    o.AddPolicy("tickets.write", p => p.RequireClaim("scope", "tickets:write")));

builder.Services.AddRateLimiter(o =>
{
    o.RejectionStatusCode = StatusCodes.Status429TooManyRequests;
    o.AddFixedWindowLimiter("writes", w =>
    {
        w.PermitLimit = 5;
        w.Window = TimeSpan.FromSeconds(10);
        w.QueueLimit = 0;
    });
});

var app = builder.Build();
var wrongOrder = app.Configuration.GetValue<bool>("Demo:WrongOrder");

app.UseExceptionHandler();
app.UseStatusCodePages();
app.UseMiddleware<RequestTimingMiddleware>();

if (wrongOrder)
{
    app.UseRateLimiter();   // before routing: no endpoint chosen yet, so endpoint policies never apply
    app.UseRouting();
}
else
{
    app.UseRouting();
    app.UseRateLimiter();   // after routing: the limiter sees the endpoint and its "writes" policy
}

app.UseAuthentication();
app.UseAuthorization();

app.MapOpenApi();
app.MapOpenApi("/openapi/{documentName}.yaml");
app.MapTicketsV1();
app.MapTicketsV2();
app.MapControllers();
app.MapGet("/", () => "Contoso Tickets API").ExcludeFromDescription();

app.Run();

public partial class Program;
