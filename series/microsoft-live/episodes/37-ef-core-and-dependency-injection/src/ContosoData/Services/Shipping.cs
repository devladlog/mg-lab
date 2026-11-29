using System.ComponentModel.DataAnnotations;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Options;

namespace Contoso.Data.Services;

public interface IShippingCalculator
{
    decimal Cost(decimal subtotal);
}

public class StandardShipping(IOptions<ShippingOptions> options) : IShippingCalculator
{
    public decimal Cost(decimal subtotal) => subtotal >= options.Value.FreeShippingThreshold ? 0m : options.Value.StandardFee;
}

public class ExpressShipping(IOptions<ShippingOptions> options) : IShippingCalculator
{
    public decimal Cost(decimal subtotal) => options.Value.ExpressFee;
}

public class Checkout([FromKeyedServices("express")] IShippingCalculator express, IShippingCalculator standard)
{
    public string Quote(decimal subtotal) =>
        $"subtotal {subtotal:0.00}: standard {standard.Cost(subtotal):0.00}, express {express.Cost(subtotal):0.00}";
}

public class ShippingOptions
{
    public const string Section = "Shipping";

    [Range(0, 10_000)]
    public decimal FreeShippingThreshold { get; set; }

    [Range(0, 100)]
    public decimal StandardFee { get; set; }

    [Range(0, 100)]
    public decimal ExpressFee { get; set; }
}
