# Changelog

All notable changes to NetScope will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Enhanced network device discovery with improved hostname detection
- Port scanning functionality for discovered devices
- Standalone Python client for remote metrics collection
- Comprehensive documentation and deployment guides

### Changed
- Improved MAC address detection in network scanning
- Enhanced error handling and logging throughout the application
- Updated Docker configuration for better network visibility

### Fixed
- Resolved empty IP address issues in backend API
- Fixed hostname and MAC address detection problems
- Corrected JSON serialization issues between Python and C#

## [1.3.0] - 2024-12-XX

### Added
- **Standalone Client**: Python client for remote metrics collection
- **Port Scanning**: Automated port scanning for discovered devices
- **Enhanced Device Discovery**: Improved network device detection
- **Docker Support**: Complete containerization with Docker Compose
- **Multi-platform Support**: Linux and Windows compatibility

### Changed
- **Architecture**: Migrated to microservices architecture
- **Database**: Enhanced data models for better performance
- **API**: Expanded RESTful API endpoints
- **Frontend**: Improved user interface and responsiveness

### Fixed
- **Network Scanning**: Resolved MAC address detection issues
- **Data Collection**: Fixed system metrics collection accuracy
- **API Communication**: Improved JSON serialization
- **Error Handling**: Enhanced error reporting and logging

## [1.2.0] - 2024-11-XX

### Added
- **Web Dashboard**: Modern Blazor WebAssembly interface
- **Real-time Monitoring**: Live system metrics display
- **Device Management**: Network device tracking and management
- **Alert System**: Configurable alerting capabilities
- **RESTful API**: Comprehensive API for integration

### Changed
- **Frontend**: Migrated to Blazor WebAssembly
- **Backend**: Enhanced ASP.NET Core API
- **Database**: Improved data models and relationships
- **Performance**: Optimized data collection and storage

### Fixed
- **Data Persistence**: Resolved database connection issues
- **API Endpoints**: Fixed authentication and authorization
- **Frontend Rendering**: Improved component lifecycle management

## [1.1.0] - 2024-10-XX

### Added
- **Network Scanning**: Automatic device discovery
- **System Metrics**: CPU, memory, disk, and network monitoring
- **Database Integration**: PostgreSQL for data persistence
- **Basic API**: Initial RESTful API endpoints

### Changed
- **Architecture**: Introduced layered architecture
- **Data Collection**: Improved metrics collection accuracy
- **Error Handling**: Enhanced error management

### Fixed
- **Performance**: Optimized data collection intervals
- **Memory Usage**: Reduced memory consumption
- **Stability**: Improved application stability

## [1.0.0] - 2024-09-XX

### Added
- **Initial Release**: Core network monitoring functionality
- **Packet Capture**: Basic packet capture and analysis
- **System Monitoring**: CPU and memory usage tracking
- **Basic Web Interface**: Simple monitoring dashboard
- **Data Collection**: Python-based metrics collection

### Features
- Real-time network traffic monitoring
- System performance metrics
- Basic web dashboard
- Data storage and retrieval
- Cross-platform compatibility

---

## Release Notes

### Version 1.3.0
This major release introduces significant improvements to the NetScope network monitoring system, including:

- **Standalone Client**: A new Python client that can be deployed on remote devices to collect and send system metrics to the main NetScope server
- **Port Scanning**: Automated port scanning capabilities for discovered network devices
- **Enhanced Device Discovery**: Improved network device detection with better hostname and MAC address resolution
- **Docker Support**: Complete containerization for easy deployment and scaling
- **Multi-platform Support**: Full compatibility with both Linux and Windows systems

### Version 1.2.0
This release focuses on user experience and interface improvements:

- **Modern Web Dashboard**: Complete redesign using Blazor WebAssembly for a responsive, modern interface
- **Real-time Monitoring**: Live updates of system metrics and network status
- **Enhanced API**: Comprehensive RESTful API for third-party integrations
- **Improved Performance**: Optimized data collection and storage mechanisms

### Version 1.1.0
This release introduces core monitoring capabilities:

- **Network Device Discovery**: Automatic detection and mapping of network devices
- **System Metrics Collection**: Comprehensive monitoring of system resources
- **Database Integration**: Persistent storage using PostgreSQL
- **Basic API**: Initial RESTful API for data access

### Version 1.0.0
The initial release of NetScope provides:

- **Core Monitoring**: Basic network and system monitoring capabilities
- **Web Interface**: Simple dashboard for viewing metrics
- **Data Collection**: Python-based system metrics collection
- **Cross-platform Support**: Works on multiple operating systems

---

## Migration Guide

### Upgrading from 1.2.0 to 1.3.0

1. **Backup your data**
   ```bash
   docker exec netscope-postgres pg_dump -U netscope_user netscope > backup.sql
   ```

2. **Update the application**
   ```bash
   git pull origin main
   docker-compose down
   docker-compose up -d --build
   ```

3. **Verify the upgrade**
   - Check that all services are running
   - Verify data integrity
   - Test new features

### Upgrading from 1.1.0 to 1.2.0

1. **Database migration**
   ```bash
   docker exec netscope-backend dotnet ef database update
   ```

2. **Update configuration**
   - Review and update environment variables
   - Check API endpoint changes

3. **Test functionality**
   - Verify web dashboard access
   - Test API endpoints
   - Check data collection

### Upgrading from 1.0.0 to 1.1.0

1. **Install new dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Database setup**
   ```bash
   python manage.py migrate
   ```

3. **Configuration update**
   - Update environment variables
   - Configure new features

---

## Deprecation Notices

### Version 1.4.0 (Planned)
- The legacy packet capture API will be deprecated
- Old authentication system will be replaced with JWT
- Some deprecated API endpoints will be removed

### Version 1.5.0 (Planned)
- Support for Python 3.8 will be dropped
- Minimum .NET version will be updated to 8.0
- Some deprecated configuration options will be removed

---

## Contributing

To contribute to the changelog:

1. Add your changes to the [Unreleased] section
2. Use the appropriate change type (Added, Changed, Deprecated, Removed, Fixed, Security)
3. Provide a clear description of the change
4. Include any breaking changes or migration notes

---

## Links

- [GitHub Repository](https://github.com/your-username/netscope)
- [Documentation](https://github.com/your-username/netscope/wiki)
- [Issues](https://github.com/your-username/netscope/issues)
- [Releases](https://github.com/your-username/netscope/releases)
