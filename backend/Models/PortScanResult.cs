using System.ComponentModel.DataAnnotations;

namespace NetScope.API.Models
{
    public class PortScanResult
    {
        [Key]
        public int Id { get; set; }
        
        [Required]
        public string IpAddress { get; set; } = "";
        
        [Required]
        public DateTime Timestamp { get; set; }
        
        public int Port { get; set; }
        
        public string Protocol { get; set; } = "tcp";
        
        public string State { get; set; } = ""; // open, closed, filtered
        
        public string Service { get; set; } = "";
        
        public string Version { get; set; } = "";
        
        public string Banner { get; set; } = "";
    }
}
