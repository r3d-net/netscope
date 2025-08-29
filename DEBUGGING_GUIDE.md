# NetScope Debugging Guide

This guide will help you troubleshoot and debug the NetScope monitoring system.

## 🚨 Current Issues Found & Fixed

### 1. ✅ Missing Frontend Components
- **Issue**: Missing `RedirectToLogin` component referenced in `App.razor`
- **Fix**: Created `frontend/Shared/RedirectToLogin.razor`
- **Status**: ✅ RESOLVED

### 2. ✅ Missing Navigation Pages
- **Issue**: Navigation sidebar references pages that don't exist
- **Fix**: Created missing pages:
  - `frontend/Pages/Metrics.razor`
  - `frontend/Pages/Network.razor`
  - `frontend/Pages/Alerts.razor`
  - `frontend/Pages/Settings.razor`
- **Status**: ✅ RESOLVED

### 3. ✅ Backend Database Seeding Issue
- **Issue**: `DateTime.UtcNow` in seeding causes migration problems
- **Fix**: Changed to fixed datetime `new DateTime(2024, 1, 1, 0, 0, 0, DateTimeKind.Utc)`
- **Status**: ✅ RESOLVED

### 4. ✅ Python Collector Method Name Mismatch
- **Issue**: Method `collectAndSend` vs `collect_andSend` naming inconsistency
- **Fix**: Standardized to `collect_and_send` (snake_case)
- **Status**: ✅ RESOLVED

### 5. ✅ Frontend Authentication State Update
- **Issue**: Login doesn't properly update authentication state
- **Fix**: Added proper call to `CustomAuthStateProvider.MarkUserAsAuthenticated()`
- **Status**: ✅ RESOLVED

## 🔧 How to Test Individual Components

### Test Python Collector (Without Docker)
```bash
# Install dependencies
pip install -r collector/requirements.txt

# Run test script
python test_collector.py
```

**Expected Output**: ✅ All imports successful, system metrics collected, network devices found

### Test Backend API (Without Docker)
```bash
# Navigate to backend directory
cd backend

# Restore packages
dotnet restore

# Build the project
dotnet build

# Run the API
dotnet run
```

**Expected Output**: API running on http://localhost:5000 with Swagger UI available

### Test Frontend (Without Docker)
```bash
# Navigate to frontend directory
cd frontend

# Restore packages
dotnet restore

# Build the project
dotnet build

# Run the application
dotnet run
```

**Expected Output**: Blazor app running with login page accessible

## 🐳 Docker Issues & Solutions

### Issue: Docker Desktop Not Running
**Symptoms**: 
- `error during connect: Get "http://%2F%2F.%2Fpipe%2FdockerDesktopLinuxEngine/v1.46/containers/json?all=1&filters=%7B%22label%22%3A%7B%22com.docker.compose.config-hash%22%3Atrue%2C%22com.docker.compose.project%3Dnetscope%22%3Atrue%7D%7D": open //./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified.`

**Solutions**:
1. **Manual Start**: Open Docker Desktop from Start Menu or desktop shortcut
2. **Service Start**: Run as Administrator and try `Start-Service com.docker.service`
3. **Restart Computer**: Sometimes Docker Desktop needs a fresh start
4. **Check Windows Features**: Ensure "Windows Subsystem for Linux" and "Virtual Machine Platform" are enabled

### Issue: Port Conflicts
**Symptoms**: 
- `Error starting userland proxy: listen tcp 0.0.0.0:5000: bind: address already in use`

**Solutions**:
1. **Change Ports**: Modify `docker-compose.yml` to use different ports
2. **Kill Conflicting Processes**: Use `netstat -ano | findstr :5000` to find and kill processes
3. **Stop Other Services**: Ensure no other applications are using the required ports

## 🧪 Testing the Complete System

### Step 1: Start Docker Desktop
1. Open Docker Desktop from Start Menu
2. Wait for it to fully start (whale icon in system tray should be steady)
3. Verify with: `docker --version` and `docker-compose --version`

### Step 2: Build and Run
```bash
# Build all containers
docker-compose build --no-cache

# Start the system
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

### Step 3: Verify Services
- **Frontend**: http://localhost:8080 (should show login page)
- **Backend API**: http://localhost:5000 (should show Swagger UI)
- **Database**: localhost:5432 (PostgreSQL should be accessible)

### Step 4: Test Login
- **URL**: http://localhost:8080
- **Username**: `admin`
- **Password**: `admin123`

## 🔍 Common Error Messages & Solutions

### Backend Errors

#### Entity Framework Migration Issues
```
System.InvalidOperationException: The entity type 'User' requires a primary key to be defined.
```
**Solution**: Ensure all models have `[Key]` attribute and proper configuration

#### Database Connection Issues
```
System.Net.Sockets.SocketException: No connection could be made because the target machine actively refused it.
```
**Solution**: Check if PostgreSQL container is running and accessible

### Frontend Errors

#### Authentication Issues
```
System.InvalidOperationException: Cannot provide a value for property 'AuthenticationStateProvider' because there is no registered service of type 'AuthenticationStateProvider'.
```
**Solution**: Ensure `CustomAuthStateProvider` is properly registered in `Program.cs`

#### HTTP Client Issues
```
System.Net.Http.HttpRequestException: No connection could be established to the target machine.
```
**Solution**: Check if backend API is running and accessible

### Collector Errors

#### Permission Issues
```
PermissionError: [Errno 13] Permission denied: '/proc/stat'
```
**Solution**: Ensure Docker container has proper permissions or run with `privileged: true`

#### Network Scan Issues
```
nmap.nmap.PortScannerError: Nmap not found in system PATH
```
**Solution**: Ensure nmap is installed in the Docker container

## 📊 Monitoring & Logs

### View Container Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f collector
docker-compose logs -f frontend
docker-compose logs -f postgres
```

### Check Container Status
```bash
docker-compose ps
docker stats
```

### Access Container Shell
```bash
# Backend
docker exec -it netscope-backend /bin/bash

# Collector
docker exec -it netscope-collector /bin/bash

# Frontend
docker exec -it netscope-frontend /bin/sh
```

## 🚀 Performance Optimization

### Database Performance
- **Connection Pooling**: Already configured in `Program.cs`
- **Indexing**: Automatic indexes on timestamp and IP address fields
- **Data Retention**: Consider implementing data cleanup policies

### Network Scanning
- **Scan Frequency**: Currently set to every 60 seconds, adjust based on network size
- **Scan Range**: Currently scans /24 subnet, modify in `collector.py` if needed

### Frontend Performance
- **Data Refresh**: Currently 30 seconds, adjust in individual pages
- **Caching**: Implement browser caching for static assets

## 🔒 Security Considerations

### JWT Configuration
- **Secret Key**: Change default secret in `appsettings.json`
- **Token Expiration**: Currently 60 minutes, adjust as needed
- **HTTPS**: Enable in production

### Network Security
- **Port Exposure**: Only necessary ports are exposed
- **Container Isolation**: Services run in isolated network
- **Privileged Access**: Collector runs with minimal required privileges

## 📞 Getting Help

### Check Logs First
Always start by checking the logs:
```bash
docker-compose logs -f [service-name]
```

### Verify Dependencies
Ensure all required software is installed:
- Docker Desktop 20.10+
- Docker Compose 2.0+
- .NET 7.0 SDK
- Python 3.9+

### Common Issues Checklist
- [ ] Docker Desktop is running
- [ ] No port conflicts
- [ ] All containers are built successfully
- [ ] Database is accessible
- [ ] Backend API responds to requests
- [ ] Frontend can connect to backend

## 🎯 Next Steps

Once the system is running:
1. **Test Data Collection**: Verify metrics are being collected and stored
2. **Test Network Discovery**: Ensure network devices are being discovered
3. **Test Authentication**: Verify login/logout functionality
4. **Test Real-time Updates**: Check if dashboard updates automatically
5. **Performance Testing**: Monitor resource usage under load

---

**Remember**: The system is designed to be self-healing. If containers crash, they will automatically restart. Check logs for the root cause of any issues.
