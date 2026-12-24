namespace Contoso.EquipmentRental;

page 50121 "CER Equipment Card"
{
    ApplicationArea = All;
    Caption = 'Equipment Card';
    PageType = Card;
    SourceTable = "CER Equipment";

    layout
    {
        area(Content)
        {
            group(General)
            {
                Caption = 'General';

                field("No."; Rec."No.")
                {
                    ToolTip = 'Specifies the number of the piece of equipment.';
                }
                field(Description; Rec.Description)
                {
                    ToolTip = 'Specifies a description of the piece of equipment.';
                }
                field(Blocked; Rec.Blocked)
                {
                    ToolTip = 'Specifies that the equipment can''t be rented out.';
                }
            }
            group(Pricing)
            {
                Caption = 'Pricing';

                field("Daily Rate"; Rec."Daily Rate")
                {
                    ToolTip = 'Specifies the price for one day of rental.';
                }
                field("Pricing Method"; Rec."Pricing Method")
                {
                    ToolTip = 'Specifies how the rental price is calculated.';
                }
                field("Deposit %"; Rec."Deposit %")
                {
                    ToolTip = 'Specifies the deposit, as a percentage of the rental amount.';
                }
            }
        }
    }
}
