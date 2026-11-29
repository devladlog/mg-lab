namespace Contoso.Billing.Legacy;

// The class every team has: it works, nobody dares to touch it. Characterization tests pin its behaviour first.
public class InvoiceProcessor
{
    public static List<string> Outbox = new();

    public string Process(string customerType, string country, decimal[] lines, DateTime? when = null)
    {
        var d = when ?? DateTime.Now;
        decimal t = 0;
        for (int i = 0; i < lines.Length; i++)
        {
            if (lines[i] < 0) throw new Exception("bad line");
            t = t + lines[i];
        }
        decimal disc = 0;
        if (customerType == "gold")
        {
            if (t > 1000) disc = t * 0.15m; else disc = t * 0.10m;
        }
        else if (customerType == "silver")
        {
            if (t > 1000) disc = t * 0.05m;
        }
        else if (customerType == "staff")
        {
            disc = t * 0.30m;
        }
        decimal net = t - disc;
        decimal vat;
        if (country == "PT") vat = net * 0.23m;
        else if (country == "DE") vat = net * 0.19m;
        else if (country == "FR") vat = net * 0.20m;
        else vat = 0;
        if (d.Month == 12 && customerType != "staff") net = net - 5;
        var total = Math.Round(net + vat, 2);
        if (total > 5000)
        {
            Outbox.Add("review: " + customerType + " " + total);
        }
        Console.WriteLine("INVOICE " + customerType + " " + country + " " + total);
        return total.ToString("0.00", System.Globalization.CultureInfo.InvariantCulture);
    }
}
