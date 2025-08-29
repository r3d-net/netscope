using System.ComponentModel.DataAnnotations;

namespace NetScope.API.Models
{
    public class NetworkDevice
    {
        [Key]
        public int Id { get; set; }
        
        [Required]
        [MaxLength(45)] // IPv6 compatible
        public string IpAddress { get; set; } = string.Empty;
        
        [MaxLength(17)] // MAC address format
        public string? MacAddress { get; set; }
        
        [MaxLength(255)]
        public string? Hostname { get; set; }
        
        [Required]
        [MaxLength(20)]
        public string Status { get; set; } = "online";
        
        [Required]
        public DateTime LastSeen { get; set; }
        
        public DateTime FirstSeen { get; set; } = DateTime.UtcNow;
        
        public bool IsActive { get; set; } = true;
    }
}
