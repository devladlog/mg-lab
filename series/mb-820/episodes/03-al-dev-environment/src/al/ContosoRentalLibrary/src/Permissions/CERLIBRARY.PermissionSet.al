namespace Contoso.EquipmentRental.Library;

permissionset 50100 "CER LIBRARY"
{
    Assignable = false;
    Caption = 'Contoso Rental Library - Objects';

    Permissions =
        codeunit "CER Rental Date Math" = X;
}
