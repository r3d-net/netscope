using System.ComponentModel.DataAnnotations;

namespace NetScope.API.Models
{
    public class SystemMetrics
    {
        [Key]
        public int Id { get; set; }
        
        [Required]
        public DateTime Timestamp { get; set; }
        
        // CPU metrics
        public double CpuUsagePercent { get; set; }
        public int CpuCount { get; set; }
        public double? CpuFrequencyMhz { get; set; }
        
        // Memory metrics
        public double MemoryTotalGb { get; set; }
        public double MemoryAvailableGb { get; set; }
        public double MemoryUsedGb { get; set; }
        public double MemoryUsagePercent { get; set; }
        
        // Disk metrics
        public double DiskTotalGb { get; set; }
        public double DiskUsedGb { get; set; }
        public double DiskFreeGb { get; set; }
        public double DiskUsagePercent { get; set; }
        
        // Network metrics
        public long NetworkBytesSent { get; set; }
        public long NetworkBytesRecv { get; set; }
        public long NetworkPacketsSent { get; set; }
        public long NetworkPacketsRecv { get; set; }
        
        // System info
        public DateTime SystemBootTime { get; set; }
        
        // Host information
        public string? Hostname { get; set; }
        public string? IpAddress { get; set; }
    }
}
