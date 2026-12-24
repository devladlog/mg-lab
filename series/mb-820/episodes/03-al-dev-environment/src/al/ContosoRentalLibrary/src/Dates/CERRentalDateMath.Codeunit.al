namespace Contoso.EquipmentRental.Library;

codeunit 50100 "CER Rental Date Math"
{
    /// <summary>Number of rental days between two dates, counting the start day and the end day.</summary>
    procedure RentalDays(StartDate: Date; EndDate: Date): Integer
    begin
        if (StartDate = 0D) or (EndDate = 0D) then
            exit(0);
        if EndDate < StartDate then
            Error(EndBeforeStartErr, EndDate, StartDate);
        exit(EndDate - StartDate + 1);
    end;

    var
        EndBeforeStartErr: Label 'The end date %1 is before the start date %2.', Comment = '%1 = end date, %2 = start date';
}
