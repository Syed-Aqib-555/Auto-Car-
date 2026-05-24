# AutoCare+ Service Bookings

Blazor Server booking dashboard for Assignment 4. The app uses ADO.NET with SQL Server to create, update, list, find, and delete records from the `ServiceBookings` table.

## Requirements Covered

- `ServiceBooking` model class.
- ADO.NET CRUD operations with `SqlConnection`, `SqlCommand`, `SqlDataAdapter`, and `DataSet`.
- Parameterized SQL queries.
- Blazor `<EditForm>` for new bookings and updates.
- Dashboard that loops through all bookings.
- Reusable `ServiceCard` component with `EventCallback` notifications for edit and delete actions.

## Database Setup

Run `DatabaseScripts/create-database.sql` in SQL Server Management Studio or Azure Data Studio. The app expects this connection string in `appsettings.json`:

```json
"ConnectionStrings": {
  "AutoCarePlus": "Server=(localdb)\\MSSQLLocalDB;Database=AutoCarePlusDb;Trusted_Connection=True;TrustServerCertificate=True;"
}
```

Update the server name if your SQL Server instance is different.
