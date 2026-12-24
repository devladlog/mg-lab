page 50120 "Equipment List"
{
    PageType = List;
    SourceTable = Equipment;
    Caption = 'Equipment';
    UsageCategory = Lists;

    layout
    {
        area(Content)
        {
            repeater(Lines)
            {
                field("No."; Rec."No.") { }
                field(Description; Rec.Description) { }
                field("Daily Rate"; Rec."Daily Rate") { }
            }
        }
    }
}
