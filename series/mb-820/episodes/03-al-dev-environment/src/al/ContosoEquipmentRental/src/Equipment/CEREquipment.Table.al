namespace Contoso.EquipmentRental;

using Contoso.EquipmentRental.Library;

table 50120 "CER Equipment"
{
    Caption = 'Equipment';
    DataClassification = CustomerContent;
    LookupPageId = "CER Equipment List";
    DrillDownPageId = "CER Equipment List";

    fields
    {
        field(1; "No."; Code[20])
        {
            Caption = 'No.';
            NotBlank = true;
        }
        field(2; Description; Text[100])
        {
            Caption = 'Description';
        }
        field(3; "Daily Rate"; Decimal)
        {
            Caption = 'Daily Rate';
            AutoFormatType = 2;
            MinValue = 0;
        }
        field(4; "Pricing Method"; Enum "CER Pricing Method")
        {
            Caption = 'Pricing Method';
        }
        field(5; Blocked; Boolean)
        {
            Caption = 'Blocked';
        }
        field(6; "Deposit %"; Decimal)
        {
            Caption = 'Deposit %';
            DecimalPlaces = 0 : 2;
            MinValue = 0;
            MaxValue = 100;
        }
    }

    keys
    {
        key(PK; "No.")
        {
            Clustered = true;
        }
        key(Description; Description)
        {
        }
    }

    fieldgroups
    {
        fieldgroup(DropDown; "No.", Description, "Daily Rate")
        {
        }
    }
}
