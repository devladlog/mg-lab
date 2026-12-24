namespace Contoso.EquipmentRental;

page 50120 "CER Equipment List"
{
    ApplicationArea = All;
    Caption = 'Equipment';
    CardPageId = "CER Equipment Card";
    Editable = false;
    PageType = List;
    SourceTable = "CER Equipment";
    UsageCategory = Lists;

    layout
    {
        area(Content)
        {
            repeater(Lines)
            {
                field("No."; Rec."No.")
                {
                    ToolTip = 'Specifies the number of the piece of equipment.';
                }
                field(Description; Rec.Description)
                {
                    ToolTip = 'Specifies a description of the piece of equipment.';
                }
                field("Daily Rate"; Rec."Daily Rate")
                {
                    ToolTip = 'Specifies the price for one day of rental.';
                }
                field("Pricing Method"; Rec."Pricing Method")
                {
                    ToolTip = 'Specifies how the rental price is calculated.';
                }
                field(Blocked; Rec.Blocked)
                {
                    ToolTip = 'Specifies that the equipment can''t be rented out.';
                }
            }
        }
    }
}
