using System.ComponentModel.DataAnnotations;

namespace auto.Models;

public sealed class ServiceBooking
{
    public int BookingId { get; set; }

    [Required(ErrorMessage = "Customer name is required.")]
    [StringLength(100, ErrorMessage = "Customer name must be 100 characters or fewer.")]
    public string CustomerName { get; set; } = string.Empty;

    [Required(ErrorMessage = "Vehicle number is required.")]
    [StringLength(30, ErrorMessage = "Vehicle number must be 30 characters or fewer.")]
    public string VehicleNumber { get; set; } = string.Empty;

    [Required(ErrorMessage = "Service type is required.")]
    [StringLength(60, ErrorMessage = "Service type must be 60 characters or fewer.")]
    public string ServiceType { get; set; } = string.Empty;

    [Required(ErrorMessage = "Appointment date is required.")]
    public DateTime AppointmentDate { get; set; } = DateTime.Today.AddHours(9);
}
