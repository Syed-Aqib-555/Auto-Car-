using System.Data;
using Microsoft.Data.SqlClient;

namespace auto.Services;

public sealed class DatabaseInitializer
{
    private readonly string _databaseConnectionString;
    private readonly string _masterConnectionString;

    public DatabaseInitializer(IConfiguration configuration)
    {
        _databaseConnectionString = configuration.GetConnectionString("AutoCarePlus")
            ?? throw new InvalidOperationException("Missing AutoCarePlus connection string.");

        var builder = new SqlConnectionStringBuilder(_databaseConnectionString)
        {
            InitialCatalog = "master"
        };

        _masterConnectionString = builder.ConnectionString;
    }

    public async Task EnsureCreatedAsync()
    {
        await CreateDatabaseAsync();
        await CreateServiceBookingsTableAsync();
        await SeedSampleBookingsAsync();
    }

    private async Task CreateDatabaseAsync()
    {
        await using var connection = new SqlConnection(_masterConnectionString);
        using var command = new SqlCommand("""
            IF DB_ID(N'AutoCarePlusDb') IS NULL
            BEGIN
                CREATE DATABASE AutoCarePlusDb;
            END;
            """, connection);

        await connection.OpenAsync();
        await command.ExecuteNonQueryAsync();
    }

    private async Task CreateServiceBookingsTableAsync()
    {
        await using var connection = new SqlConnection(_databaseConnectionString);
        using var command = new SqlCommand("""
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
            """, connection);

        await connection.OpenAsync();
        await command.ExecuteNonQueryAsync();
    }

    private async Task SeedSampleBookingsAsync()
    {
        await using var connection = new SqlConnection(_databaseConnectionString);
        using var command = new SqlCommand("""
            IF NOT EXISTS (SELECT 1 FROM dbo.ServiceBookings)
            BEGIN
                INSERT INTO dbo.ServiceBookings (CustomerName, VehicleNumber, ServiceType, AppointmentDate)
                VALUES
                    (@CustomerOne, @VehicleOne, @ServiceOne, DATEADD(hour, 10, CONVERT(datetime2, CONVERT(date, GETDATE())))),
                    (@CustomerTwo, @VehicleTwo, @ServiceTwo, DATEADD(hour, 13, CONVERT(datetime2, CONVERT(date, GETDATE())))),
                    (@CustomerThree, @VehicleThree, @ServiceThree, DATEADD(day, 1, DATEADD(hour, 9, CONVERT(datetime2, CONVERT(date, GETDATE())))));
            END;
            """, connection);

        command.Parameters.Add("@CustomerOne", SqlDbType.NVarChar, 100).Value = "Ayesha Khan";
        command.Parameters.Add("@VehicleOne", SqlDbType.NVarChar, 30).Value = "LEA-2045";
        command.Parameters.Add("@ServiceOne", SqlDbType.NVarChar, 60).Value = "Oil Change";
        command.Parameters.Add("@CustomerTwo", SqlDbType.NVarChar, 100).Value = "Bilal Ahmed";
        command.Parameters.Add("@VehicleTwo", SqlDbType.NVarChar, 30).Value = "IDK-7182";
        command.Parameters.Add("@ServiceTwo", SqlDbType.NVarChar, 60).Value = "Brake Inspection";
        command.Parameters.Add("@CustomerThree", SqlDbType.NVarChar, 100).Value = "Sara Malik";
        command.Parameters.Add("@VehicleThree", SqlDbType.NVarChar, 30).Value = "RIP-5521";
        command.Parameters.Add("@ServiceThree", SqlDbType.NVarChar, 60).Value = "Engine Tune-up";

        await connection.OpenAsync();
        await command.ExecuteNonQueryAsync();
    }
}
