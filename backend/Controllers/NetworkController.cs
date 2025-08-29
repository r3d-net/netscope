using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using NetScope.API.Data;
using NetScope.API.Models;

namespace NetScope.API.Controllers
{
    [ApiController]
    [Route("api/network")]
    public class NetworkController : ControllerBase
    {
        private readonly NetScopeDbContext _context;
        private readonly ILogger<NetworkController> _logger;

        public NetworkController(NetScopeDbContext context, ILogger<NetworkController> logger)
        {
            _context = context;
            _logger = logger;
        }

        // POST: api/network/devices
        [HttpPost("devices")]
        public async Task<IActionResult> PostNetworkDevices([FromBody] List<NetworkDeviceDto> devicesDto)
        {
            try
            {
                var newDevices = new List<NetworkDevice>();
                var updatedDevices = new List<NetworkDevice>();

                foreach (var deviceDto in devicesDto)
                {
                    var existingDevice = await _context.NetworkDevices
                        .FirstOrDefaultAsync(d => d.IpAddress == deviceDto.IpAddress);

                    if (existingDevice == null)
                    {
                        // New device discovered
                        if (string.IsNullOrEmpty(deviceDto.LastSeen))
                        {
                            _logger.LogWarning("Received empty last seen time for device {IpAddress}, using current UTC time", deviceDto.IpAddress);
                            deviceDto.LastSeen = DateTime.UtcNow.ToString("O");
                        }
                        var lastSeen = DateTime.Parse(deviceDto.LastSeen).ToUniversalTime();
                        var newDevice = new NetworkDevice
                        {
                            IpAddress = deviceDto.IpAddress,
                            MacAddress = deviceDto.MacAddress,
                            Hostname = deviceDto.Hostname,
                            Status = deviceDto.Status,
                            LastSeen = lastSeen,
                            FirstSeen = DateTime.UtcNow,
                            IsActive = true
                        };
                        newDevices.Add(newDevice);
                        _logger.LogInformation("New network device discovered: {IpAddress}", deviceDto.IpAddress);
                    }
                    else
                    {
                        // Update existing device
                        if (string.IsNullOrEmpty(deviceDto.LastSeen))
                        {
                            _logger.LogWarning("Received empty last seen time for device {IpAddress}, using current UTC time", deviceDto.IpAddress);
                            deviceDto.LastSeen = DateTime.UtcNow.ToString("O");
                        }
                        var lastSeen = DateTime.Parse(deviceDto.LastSeen).ToUniversalTime();
                        existingDevice.LastSeen = lastSeen;
                        existingDevice.Status = deviceDto.Status;
                        existingDevice.IsActive = true;
                        
                        // Update hostname and MAC address if provided
                        if (!string.IsNullOrEmpty(deviceDto.Hostname))
                        {
                            existingDevice.Hostname = deviceDto.Hostname;
                        }
                        if (!string.IsNullOrEmpty(deviceDto.MacAddress))
                        {
                            existingDevice.MacAddress = deviceDto.MacAddress;
                        }
                        
                        updatedDevices.Add(existingDevice);
                    }
                }

                // Mark devices not seen in this scan as inactive
                var currentIps = devicesDto.Select(d => d.IpAddress).ToList();
                var inactiveDevices = await _context.NetworkDevices
                    .Where(d => !currentIps.Contains(d.IpAddress))
                    .ToListAsync();

                foreach (var device in inactiveDevices)
                {
                    device.IsActive = false;
                    device.Status = "offline";
                }

                if (newDevices.Any())
                {
                    _context.NetworkDevices.AddRange(newDevices);
                }
                
                try
                {
                    await _context.SaveChangesAsync();
                }
                catch (DbUpdateException dbEx)
                {
                    _logger.LogWarning(dbEx, "Database constraint violation, attempting to handle gracefully");
                    // Try to save changes one by one to handle duplicates
                    foreach (var device in newDevices)
                    {
                        try
                        {
                            _context.NetworkDevices.Add(device);
                            await _context.SaveChangesAsync();
                        }
                        catch (DbUpdateException)
                        {
                            // Device already exists, skip
                            _context.Entry(device).State = EntityState.Detached;
                        }
                    }
                }

                var result = new
                {
                    newDevices = newDevices.Count,
                    updatedDevices = updatedDevices.Count,
                    inactiveDevices = inactiveDevices.Count,
                    totalDevices = await _context.NetworkDevices.CountAsync()
                };

                return Ok(result);
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error processing network devices");
                return StatusCode(500, "Internal server error");
            }
        }

        // GET: api/network/devices
        [HttpGet("devices")]
        public async Task<ActionResult<IEnumerable<NetworkDevice>>> GetNetworkDevices([FromQuery] bool activeOnly = true)
        {
            try
            {
                var query = _context.NetworkDevices.AsQueryable();
                
                if (activeOnly)
                {
                    query = query.Where(d => d.IsActive);
                }

                var devices = await query
                    .OrderByDescending(d => d.LastSeen)
                    .ToListAsync();

                return Ok(devices);
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error retrieving network devices");
                return StatusCode(500, "Internal server error");
            }
        }

        // GET: api/network/devices/{id}
        [HttpGet("devices/{id}")]
        public async Task<ActionResult<NetworkDevice>> GetNetworkDevice(int id)
        {
            try
            {
                var device = await _context.NetworkDevices.FindAsync(id);

                if (device == null)
                    return NotFound("Device not found");

                return Ok(device);
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error retrieving network device {Id}", id);
                return StatusCode(500, "Internal server error");
            }
        }

        // GET: api/network/summary
        [HttpGet("summary")]
        public async Task<ActionResult<object>> GetNetworkSummary()
        {
            try
            {
                var totalDevices = await _context.NetworkDevices.CountAsync();
                var activeDevices = await _context.NetworkDevices.CountAsync(d => d.IsActive);
                var offlineDevices = totalDevices - activeDevices;

                var recentDevices = await _context.NetworkDevices
                    .Where(d => d.LastSeen >= DateTime.UtcNow.AddMinutes(-5))
                    .CountAsync();

                var summary = new
                {
                    TotalDevices = totalDevices,
                    ActiveDevices = activeDevices,
                    OfflineDevices = offlineDevices,
                    RecentlySeen = recentDevices,
                    LastScan = DateTime.UtcNow
                };

                return Ok(summary);
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error retrieving network summary");
                return StatusCode(500, "Internal server error");
            }
        }

        // POST: api/network/scan
        [HttpPost("scan")]
        public async Task<ActionResult<object>> TriggerNetworkScan()
        {
            try
            {
                _logger.LogInformation("Manual network scan triggered from frontend");
                
                // Get the current device count before scan
                var devicesBeforeScan = await _context.NetworkDevices.CountAsync();
                
                // Create a trigger file to signal the collector to perform a scan
                try
                {
                    // Create a shared volume file to trigger the scan
                    var triggerPath = "/tmp/trigger_network_scan";
                    await System.IO.File.WriteAllTextAsync(triggerPath, DateTime.UtcNow.ToString("O"));
                    
                    _logger.LogInformation("Network scan trigger file created");
                    
                    // Wait a moment for the scan to complete and data to be processed
                    await Task.Delay(10000); // Wait 10 seconds for scan to complete
                    
                    // Get updated device count
                    var devicesAfterScan = await _context.NetworkDevices.CountAsync();
                    var newDevices = devicesAfterScan - devicesBeforeScan;
                    
                    var result = new
                    {
                        Success = true,
                        Message = "Network scan completed successfully",
                        DevicesBeforeScan = devicesBeforeScan,
                        DevicesAfterScan = devicesAfterScan,
                        NewDevicesFound = newDevices,
                        ScanTime = DateTime.UtcNow
                    };
                    
                    return Ok(result);
                }
                catch (Exception ex)
                {
                    _logger.LogError(ex, "Error triggering network scan");
                    return StatusCode(500, "Error triggering network scan");
                }
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error in manual network scan");
                return StatusCode(500, "Internal server error");
            }
        }

        // POST: api/network/port-scan/{ipAddress}
        [HttpPost("port-scan/{ipAddress}")]
        public async Task<ActionResult<object>> TriggerPortScan(string ipAddress)
        {
            try
            {
                _logger.LogInformation("Port scan triggered for device: {IpAddress}", ipAddress);
                
                // Add to pending port scans queue
                lock (PendingPortScans)
                {
                    PendingPortScans.Add(ipAddress);
                }
                
                _logger.LogInformation("Port scan request added to queue for {IpAddress}", ipAddress);
                
                var result = new
                {
                    Success = true,
                    Message = $"Port scan request queued for {ipAddress}",
                    IpAddress = ipAddress,
                    ScanTime = DateTime.UtcNow
                };
                
                return Ok(result);
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error in port scan for {IpAddress}", ipAddress);
                return StatusCode(500, "Internal server error");
            }
        }

        // GET: api/network/port-scan/{ipAddress}
        [HttpGet("port-scan/{ipAddress}")]
        public async Task<ActionResult<object>> GetPortScanResults(string ipAddress, [FromQuery] int limit = 100)
        {
            try
            {
                var portScanResults = await _context.PortScanResults
                    .Where(p => p.IpAddress == ipAddress)
                    .OrderByDescending(p => p.Timestamp)
                    .Take(limit)
                    .ToListAsync();

                var result = new
                {
                    IpAddress = ipAddress,
                    TotalPorts = portScanResults.Count,
                    OpenPorts = portScanResults.Count(p => p.State == "open"),
                    ClosedPorts = portScanResults.Count(p => p.State == "closed"),
                    FilteredPorts = portScanResults.Count(p => p.State == "filtered"),
                    LastScan = portScanResults.FirstOrDefault()?.Timestamp,
                    Ports = portScanResults
                };

                return Ok(result);
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error retrieving port scan results for {IpAddress}", ipAddress);
                return StatusCode(500, "Internal server error");
            }
        }

        // POST: api/network/port-scan-results
        [HttpPost("port-scan-results")]
        public async Task<ActionResult<object>> PostPortScanResults([FromBody] List<PortScanResultDto> portScanResults)
        {
            try
            {
                _logger.LogInformation("Received {Count} port scan results", portScanResults.Count);

                var entities = portScanResults.Select(dto => new PortScanResult
                {
                    IpAddress = dto.IpAddress,
                    Timestamp = DateTime.Parse(dto.Timestamp).ToUniversalTime(),
                    Port = dto.Port,
                    Protocol = dto.Protocol,
                    State = dto.State,
                    Service = dto.Service,
                    Version = dto.Version,
                    Banner = dto.Banner
                }).ToList();

                _context.PortScanResults.AddRange(entities);
                await _context.SaveChangesAsync();

                _logger.LogInformation("Port scan results stored successfully");

                return Ok(new { message = "Port scan results stored successfully", count = entities.Count });
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error storing port scan results");
                return StatusCode(500, "Internal server error");
            }
        }

        // GET: api/network/pending-port-scans
        [HttpGet("pending-port-scans")]
        public async Task<ActionResult<object>> GetPendingPortScans()
        {
            try
            {
                // Check for pending port scan requests in memory (simple in-memory queue)
                var pendingScans = PendingPortScans.ToList();
                PendingPortScans.Clear(); // Remove processed requests
                
                _logger.LogInformation("Returning {Count} pending port scans", pendingScans.Count);
                
                return Ok(new { pendingScans });
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error retrieving pending port scans");
                return StatusCode(500, "Internal server error");
            }
        }

        // Static list to store pending port scan requests
        private static readonly List<string> PendingPortScans = new List<string>();
    }

    public class PortScanResultDto
    {
        [System.Text.Json.Serialization.JsonPropertyName("ip_address")]
        public string IpAddress { get; set; } = "";
        [System.Text.Json.Serialization.JsonPropertyName("timestamp")]
        public string Timestamp { get; set; } = "";
        public int Port { get; set; }
        public string Protocol { get; set; } = "tcp";
        public string State { get; set; } = "";
        public string Service { get; set; } = "";
        public string Version { get; set; } = "";
        public string Banner { get; set; } = "";
    }

    // DTO for incoming network device data
    public class NetworkDeviceDto
    {
        [System.Text.Json.Serialization.JsonPropertyName("ip_address")]
        public string IpAddress { get; set; } = string.Empty;
        [System.Text.Json.Serialization.JsonPropertyName("mac_address")]
        public string? MacAddress { get; set; }
        [System.Text.Json.Serialization.JsonPropertyName("hostname")]
        public string? Hostname { get; set; }
        [System.Text.Json.Serialization.JsonPropertyName("status")]
        public string Status { get; set; } = "online";
        [System.Text.Json.Serialization.JsonPropertyName("last_seen")]
        public string LastSeen { get; set; } = "";
    }
}
