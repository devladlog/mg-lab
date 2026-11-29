using System.ComponentModel.DataAnnotations;
using Microsoft.AspNetCore.Mvc;

namespace Contoso.Tickets.Assets;

public record Asset(string Tag, string Model, string AssignedTo);

public record CreateAsset([Required, RegularExpression("^CON-[0-9]{4}$")] string Tag, [Required] string Model, string AssignedTo);

[ApiController]
[Route("api/assets")]
public class AssetsController : ControllerBase
{
    private static readonly List<Asset> Assets =
    [
        new("CON-1001", "Surface Laptop 7", "alex"),
        new("CON-1002", "Surface Pro 11", "riley"),
    ];

    [HttpGet]
    public IEnumerable<Asset> List() => Assets;

    [HttpGet("{tag}")]
    [ProducesResponseType<Asset>(StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status404NotFound)]
    public ActionResult<Asset> Get(string tag) =>
        Assets.FirstOrDefault(a => a.Tag == tag) is { } asset ? asset : NotFound();

    [HttpPost]
    public ActionResult<Asset> Create(CreateAsset request)
    {
        var asset = new Asset(request.Tag, request.Model, request.AssignedTo);
        lock (Assets) Assets.Add(asset);
        return CreatedAtAction(nameof(Get), new { tag = asset.Tag }, asset);
    }
}
