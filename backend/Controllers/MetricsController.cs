using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using NetScope.API.Data;
using NetScope.API.Models;

namespace NetScope.API.Controllers
{
    [ApiController]
    [Route("api/[controller]")]
    public class MetricsController : ControllerBase
    {
        private readonly NetScopeDbContext _context;
        private readonly ILogger<MetricsController> _logger;

        public MetricsController(NetScopeDbContext context, ILogger<MetricsController> logger)
        {
            _context = context;
            _logger = logger;
        }

        // POST: api/metrics
        [HttpPost]
        public async Task<IActionResult> PostMetrics([FromBody] SystemMetricsDto metricsDto)
        {
            try
            {
                // Debug logging to see what we're receiving
                _logger.LogInformation("Received metrics - CPU: {CpuUsage}%, Memory: {MemoryUsage}%, Disk: {DiskUsage}%", 
                    metricsDto.Cpu?.UsagePercent, metricsDto.Memory?.UsagePercent, metricsDto.Disk?.UsagePercent);
                
                // Parse timestamps to UTC DateTime with validation
                if (string.IsNullOrEmpty(metricsDto.Timestamp))
                {
                    _logger.LogWarning("Received empty timestamp, using current UTC time");
                    metricsDto.Timestamp = DateTime.UtcNow.ToString("O");
                }
                
                if (string.IsNullOrEmpty(metricsDto.System.BootTime))
                {
                    _logger.LogWarning("Received empty boot time, using current UTC time");
                    metricsDto.System.BootTime = DateTime.UtcNow.ToString("O");
                }
                
                var timestamp = DateTime.Parse(metricsDto.Timestamp).ToUniversalTime();
                var bootTime = DateTime.Parse(metricsDto.System.BootTime).ToUniversalTime();
                
                var metrics = new SystemMetrics
                {
                    Timestamp = timestamp,
                    CpuUsagePercent = metricsDto.Cpu.UsagePercent,
                    CpuCount = metricsDto.Cpu.Count,
                    CpuFrequencyMhz = metricsDto.Cpu.FrequencyMhz,
                    MemoryTotalGb = metricsDto.Memory.TotalGb,
                    MemoryAvailableGb = metricsDto.Memory.AvailableGb,
                    MemoryUsedGb = metricsDto.Memory.UsedGb,
                    MemoryUsagePercent = metricsDto.Memory.UsagePercent,
                    DiskTotalGb = metricsDto.Disk.TotalGb,
                    DiskUsedGb = metricsDto.Disk.UsedGb,
                    DiskFreeGb = metricsDto.Disk.FreeGb,
                    DiskUsagePercent = metricsDto.Disk.UsagePercent,
                    NetworkBytesSent = metricsDto.Network.BytesSent,
                    NetworkBytesRecv = metricsDto.Network.BytesRecv,
                    NetworkPacketsSent = metricsDto.Network.PacketsSent,
                    NetworkPacketsRecv = metricsDto.Network.PacketsRecv,
                    SystemBootTime = bootTime,
                    Hostname = metricsDto.System.Hostname,
                    IpAddress = metricsDto.System.IpAddress
                };

                _context.SystemMetrics.Add(metrics);
                await _context.SaveChangesAsync();

                _logger.LogInformation("System metrics received and stored: CPU {Cpu}%, Memory {Memory}%", 
                    metrics.CpuUsagePercent, metrics.MemoryUsagePercent);

                return Ok(new { message = "Metrics stored successfully", id = metrics.Id });
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error storing system metrics");
                return StatusCode(500, "Internal server error");
            }
        }

        // GET: api/metrics
        [HttpGet]
        public async Task<ActionResult<IEnumerable<SystemMetrics>>> GetMetrics([FromQuery] int limit = 100)
        {
            try
            {
                var metrics = await _context.SystemMetrics
                    .OrderByDescending(m => m.Timestamp)
                    .Take(limit)
                    .ToListAsync();

                return Ok(metrics);
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error retrieving system metrics");
                return StatusCode(500, "Internal server error");
            }
        }

        // GET: api/metrics/devices
        [HttpGet("devices")]
        public async Task<ActionResult<object>> GetMetricsByDevice([FromQuery] int limit = 50)
        {
            try
            {
                // Get the latest metrics for each device
                var deviceMetrics = await _context.SystemMetrics
                    .Where(m => !string.IsNullOrEmpty(m.IpAddress))
                    .GroupBy(m => m.IpAddress)
                    .Select(g => new
                    {
                        IpAddress = g.Key,
                        Hostname = g.OrderByDescending(m => m.Timestamp).First().Hostname ?? "Unknown",
                        LatestMetrics = g.OrderByDescending(m => m.Timestamp).First(),
                        MetricsCount = g.Count(),
                        LastSeen = g.Max(m => m.Timestamp)
                    })
                    .OrderByDescending(d => d.LastSeen)
                    .Take(limit)
                    .ToListAsync();

                return Ok(deviceMetrics);
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error retrieving metrics by device");
                return StatusCode(500, "Internal server error");
            }
        }

        // GET: api/metrics/device/{ipAddress}
        [HttpGet("device/{ipAddress}")]
        public async Task<ActionResult<object>> GetMetricsForDevice(string ipAddress, [FromQuery] int limit = 100)
        {
            try
            {
                var metrics = await _context.SystemMetrics
                    .Where(m => m.IpAddress == ipAddress)
                    .OrderByDescending(m => m.Timestamp)
                    .Take(limit)
                    .ToListAsync();

                if (!metrics.Any())
                {
                    return NotFound($"No metrics found for device {ipAddress}");
                }

                var deviceInfo = new
                {
                    IpAddress = ipAddress,
                    Hostname = metrics.First().Hostname ?? "Unknown",
                    MetricsCount = metrics.Count,
                    LatestMetrics = metrics.First(),
                    HistoricalMetrics = metrics
                };

                return Ok(deviceInfo);
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error retrieving metrics for device {IpAddress}", ipAddress);
                return StatusCode(500, "Internal server error");
            }
        }

        // GET: api/metrics/latest
        [HttpGet("latest")]
        public async Task<ActionResult<SystemMetrics>> GetLatestMetrics()
        {
            try
            {
                var latestMetrics = await _context.SystemMetrics
                    .OrderByDescending(m => m.Timestamp)
                    .FirstOrDefaultAsync();

                if (latestMetrics == null)
                    return NotFound("No metrics found");

                return Ok(latestMetrics);
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error retrieving latest metrics");
                return StatusCode(500, "Internal server error");
            }
        }

        // GET: api/metrics/summary
        [HttpGet("summary")]
        public async Task<ActionResult<object>> GetMetricsSummary()
        {
            try
            {
                var latestMetrics = await _context.SystemMetrics
                    .OrderByDescending(m => m.Timestamp)
                    .FirstOrDefaultAsync();

                if (latestMetrics == null)
                    return NotFound("No metrics found");

                var summary = new
                {
                    CurrentCpu = latestMetrics.CpuUsagePercent,
                    CurrentMemory = latestMetrics.MemoryUsagePercent,
                    CurrentDisk = latestMetrics.DiskUsagePercent,
                    LastUpdated = latestMetrics.Timestamp,
                    SystemUptime = DateTime.UtcNow - latestMetrics.SystemBootTime,
                    Hostname = latestMetrics.Hostname,
                    IpAddress = latestMetrics.IpAddress
                };

                return Ok(summary);
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error retrieving metrics summary");
                return StatusCode(500, "Internal server error");
            }
        }
    }

    // DTOs for incoming data
    public class SystemMetricsDto
    {
        public string Timestamp { get; set; } = "";
        public CpuDto Cpu { get; set; } = new();
        public MemoryDto Memory { get; set; } = new();
        public DiskDto Disk { get; set; } = new();
        public NetworkDto Network { get; set; } = new();
        public SystemDto System { get; set; } = new();
    }

    public class CpuDto
    {
        [System.Text.Json.Serialization.JsonPropertyName("usage_percent")]
        public double UsagePercent { get; set; }
        public int Count { get; set; }
        [System.Text.Json.Serialization.JsonPropertyName("frequency_mhz")]
        public double? FrequencyMhz { get; set; }
    }

    public class MemoryDto
    {
        [System.Text.Json.Serialization.JsonPropertyName("total_gb")]
        public double TotalGb { get; set; }
        [System.Text.Json.Serialization.JsonPropertyName("available_gb")]
        public double AvailableGb { get; set; }
        [System.Text.Json.Serialization.JsonPropertyName("used_gb")]
        public double UsedGb { get; set; }
        [System.Text.Json.Serialization.JsonPropertyName("usage_percent")]
        public double UsagePercent { get; set; }
    }

    public class DiskDto
    {
        [System.Text.Json.Serialization.JsonPropertyName("total_gb")]
        public double TotalGb { get; set; }
        [System.Text.Json.Serialization.JsonPropertyName("used_gb")]
        public double UsedGb { get; set; }
        [System.Text.Json.Serialization.JsonPropertyName("free_gb")]
        public double FreeGb { get; set; }
        [System.Text.Json.Serialization.JsonPropertyName("usage_percent")]
        public double UsagePercent { get; set; }
    }

    public class NetworkDto
    {
        [System.Text.Json.Serialization.JsonPropertyName("bytes_sent")]
        public long BytesSent { get; set; }
        [System.Text.Json.Serialization.JsonPropertyName("bytes_recv")]
        public long BytesRecv { get; set; }
        [System.Text.Json.Serialization.JsonPropertyName("packets_sent")]
        public long PacketsSent { get; set; }
        [System.Text.Json.Serialization.JsonPropertyName("packets_recv")]
        public long PacketsRecv { get; set; }
    }

    public class SystemDto
    {
        [System.Text.Json.Serialization.JsonPropertyName("boot_time")]
        public string BootTime { get; set; } = "";
        [System.Text.Json.Serialization.JsonPropertyName("hostname")]
        public string? Hostname { get; set; }
        [System.Text.Json.Serialization.JsonPropertyName("ip_address")]
        public string? IpAddress { get; set; }
    }
}
