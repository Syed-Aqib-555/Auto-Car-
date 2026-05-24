IF DB_ID(N'AutoCarePlusDb') IS NULL
BEGIN
    CREATE DATABASE AutoCarePlusDb;
END;
GO

USE AutoCarePlusDb;
GO

IF OBJECT_ID(N'dbo.ServiceBookings', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.ServiceBookings
    (
        BookingId int IDENTITY(1,1) NOT NULL PRIMARY KEY,
        CustomerName nvarchar(100) NOT NULL,
        VehicleNumber nvarchar(30) NOT NULL,
        ServiceType nvarchar(60) NOT NULL,
        AppointmentDate datetime2 NOT NULL
    );
END;
GO

IF NOT EXISTS (SELECT 1 FROM dbo.ServiceBookings)
BEGIN
    INSERT INTO dbo.ServiceBookings (CustomerName, VehicleNumber, ServiceType, AppointmentDate)
    VALUES
        (N'Ayesha Khan', N'LEA-2045', N'Oil Change', DATEADD(hour, 10, CONVERT(datetime2, CONVERT(date, GETDATE())))),
        (N'Bilal Ahmed', N'IDK-7182', N'Brake Inspection', DATEADD(hour, 13, CONVERT(datetime2, CONVERT(date, GETDATE())))),
        (N'Sara Malik', N'RIP-5521', N'Engine Tune-up', DATEADD(day, 1, DATEADD(hour, 9, CONVERT(datetime2, CONVERT(date, GETDATE())))));
END;
GO
