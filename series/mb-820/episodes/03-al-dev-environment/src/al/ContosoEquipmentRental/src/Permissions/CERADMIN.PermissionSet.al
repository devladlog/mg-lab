namespace Contoso.EquipmentRental;

permissionset 50120 "CER ADMIN"
{
    Assignable = true;
    Caption = 'Contoso Equipment Rental - Admin';

    Permissions =
        tabledata "CER Equipment" = RIMD,
        table "CER Equipment" = X,
        page "CER Equipment List" = X,
        page "CER Equipment Card" = X;
}
