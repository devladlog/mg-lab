namespace Contoso.EquipmentRental.Test;

using Contoso.EquipmentRental.Library;

codeunit 50170 "CER Smoke Tests"
{
    Subtype = Test;

    [Test]
    procedure RentalDaysCountsStartAndEndDay()
    var
        DateMath: Codeunit "CER Rental Date Math";
    begin
        // [GIVEN] a rental from Monday 4 January to Friday 8 January 2027
        // [WHEN] the library counts the rental days
        // [THEN] both the start day and the end day count
        if DateMath.RentalDays(20270104D, 20270108D) <> 5 then
            Error('Expected 5 rental days.');
    end;
}
