namespace Contoso.EquipmentRental.Library;

enum 50100 "CER Pricing Method"
{
    Caption = 'Pricing Method';
    Extensible = true;

    value(0; Daily)
    {
        Caption = 'Daily';
    }
    value(1; Weekly)
    {
        Caption = 'Weekly';
    }
}
