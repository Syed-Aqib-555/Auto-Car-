using System.Data;
using System.Globalization;
using auto.Models;
using Microsoft.Data.SqlClient;

namespace auto.Services;

public sealed class ServiceBookingRepository
{
    private readonly string _connectionString;

    public ServiceBookingRepository(IConfiguration configuration)
    {
        _connectionString = configuration.GetConnectionString("AutoCarePlus")
            ?? throw new InvalidOperationException("Missing AutoCarePlus connection string.");
    }

    public async Task<List<ServiceBooking>> GetAllAsync()
    {
        var bookings = new List<ServiceBooking>();

        await using var connection = new SqlConnection(_connectionString);
        using var command = new SqlCommand("""
            SELECT BookingId, CustomerName, VehicleNumber, ServiceType, AppointmentDate
            FROM dbo.ServiceBookings
            ORDER BY AppointmentDate, BookingId;
            """, connection);
        using var adapter = new SqlDataAdapter(command);
        var dataSet = new DataSet();

        await connection.OpenAsync();
        adapter.Fill(dataSet, "ServiceBookings");

        if (!dataSet.Tables.Contains("ServiceBookings"))
        {
            return bookings;
        }

        foreach (DataRow row in dataSet.Tables["ServiceBookings"]!.Rows)
        {
            bookings.Add(MapFromRow(row));
        }

        return bookings;
    }

    public async Task<ServiceBooking?> GetByIdAsync(int bookingId)
    {
        await using var connection = new SqlConnection(_connectionString);
        using var command = new SqlCommand("""
            SELECT BookingId, CustomerName, VehicleNumber, ServiceType, AppointmentDate
            FROM dbo.ServiceBookings
            WHERE BookingId = @BookingId;
            """, connection);

        command.Parameters.Add("@BookingId", SqlDbType.Int).Value = bookingId;

        await connection.OpenAsync();
        await using var reader = await command.ExecuteReaderAsync();

        return await reader.ReadAsync() ? MapFromReader(reader) : null;
    }

    public async Task<int> CreateAsync(ServiceBooking booking)
    {
        await using var connection = new SqlConnection(_connectionString);
        using var command = new SqlCommand("""
            INSERT INTO dbo.ServiceBookings (CustomerName, VehicleNumber, ServiceType, AppointmentDate)
            VALUES (@CustomerName, @VehicleNumber, @ServiceType, @AppointmentDate);
            SELECT CAST(SCOPE_IDENTITY() AS int);
            """, connection);

        AddBookingParameters(command, booking);

        await connection.OpenAsync();
        var newId = await command.ExecuteScalarAsync();

        return Convert.ToInt32(newId, CultureInfo.InvariantCulture);
    }

    public async Task<bool> UpdateAsync(ServiceBooking booking)
    {
        await using var connection = new SqlConnection(_connectionString);
        using var command = new SqlCommand("""
            UPDATE dbo.ServiceBookings
            SET CustomerName = @CustomerName,
                VehicleNumber = @VehicleNumber,
                ServiceType = @ServiceType,
                AppointmentDate = @AppointmentDate
            WHERE BookingId = @BookingId;
            """, connection);

        command.Parameters.Add("@BookingId", SqlDbType.Int).Value = booking.BookingId;
        AddBookingParameters(command, booking);

        await connection.OpenAsync();
        var rowsAffected = await command.ExecuteNonQueryAsync();

        return rowsAffected > 0;
    }

    public async Task<bool> DeleteAsync(int bookingId)
    {
        await using var connection = new SqlConnection(_connectionString);
        using var command = new SqlCommand("""
            DELETE FROM dbo.ServiceBookings
            WHERE BookingId = @BookingId;
            """, connection);

        command.Parameters.Add("@BookingId", SqlDbType.Int).Value = bookingId;

        await connection.OpenAsync();
        var rowsAffected = await command.ExecuteNonQueryAsync();

        return rowsAffected > 0;
    }

    private static void AddBookingParameters(SqlCommand command, ServiceBooking booking)
    {
        command.Parameters.Add("@CustomerName", SqlDbType.NVarChar, 100).Value = booking.CustomerName.Trim();
        command.Parameters.Add("@VehicleNumber", SqlDbType.NVarChar, 30).Value = booking.VehicleNumber.Trim().ToUpperInvariant();
        command.Parameters.Add("@ServiceType", SqlDbType.NVarChar, 60).Value = booking.ServiceType.Trim();
        command.Parameters.Add("@AppointmentDate", SqlDbType.DateTime2).Value = booking.AppointmentDate;
    }

    private static ServiceBooking MapFromRow(DataRow row)
    {
        return new ServiceBooking
        {
            BookingId = Convert.ToInt32(row["BookingId"], CultureInfo.InvariantCulture),
            CustomerName = row["CustomerName"].ToString() ?? string.Empty,
            VehicleNumber = row["VehicleNumber"].ToString() ?? string.Empty,
            ServiceType = row["ServiceType"].ToString() ?? string.Empty,
            AppointmentDate = Convert.ToDateTime(row["AppointmentDate"], CultureInfo.InvariantCulture)
        };
    }

    private static ServiceBooking MapFromReader(SqlDataReader reader)
    {
        return new ServiceBooking
        {
            BookingId = reader.GetInt32(reader.GetOrdinal("BookingId")),
            CustomerName = reader.GetString(reader.GetOrdinal("CustomerName")),
            VehicleNumber = reader.GetString(reader.GetOrdinal("VehicleNumber")),
            ServiceType = reader.GetString(reader.GetOrdinal("ServiceType")),
            AppointmentDate = reader.GetDateTime(reader.GetOrdinal("AppointmentDate"))
        };
    }
}
