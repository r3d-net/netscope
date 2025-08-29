# NetScope - Network Monitoring System

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Docker](https://img.shields.io/badge/docker-20.10+-blue.svg)](https://www.docker.com/)
[![.NET](https://img.shields.io/badge/.NET-8.0-blue.svg)](https://dotnet.microsoft.com/)

A comprehensive network monitoring and analysis system built with modern technologies for real-time network traffic monitoring, device discovery, and system metrics collection.

## 🌟 Features

- **Real-time Network Monitoring**: Live packet capture and analysis
- **Device Discovery**: Automatic network device detection and mapping
- **System Metrics**: CPU, memory, disk, and network performance monitoring
- **Port Scanning**: Automated port scanning for discovered devices
- **Web Dashboard**: Modern, responsive web interface
- **Multi-platform Support**: Linux and Windows compatibility
- **Docker Integration**: Easy deployment with Docker Compose
- **Standalone Client**: Remote metrics collection capability
- **RESTful API**: Comprehensive API for integration
- **Database Storage**: PostgreSQL for data persistence

## 🏗️ Architecture

```
NetScope/
├── frontend/          # Blazor WebAssembly UI
├── backend/           # ASP.NET Core API
├── collector/         # Python data collection service
├── docker-compose.yml # Container orchestration
└── docs/             # Documentation
```

## 🚀 Quick Start

### Prerequisites

- **Docker & Docker Compose**
- **Python 3.8+** (for standalone client)
- **Git**

### Docker Deployment (Recommended)

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-username/netscope.git
   cd netscope
   ```

2. **Start the application**
   ```bash
   docker-compose up -d
   ```

3. **Access the application**
   - Web Interface: http://localhost:8080
   - API Documentation: http://localhost:5000/swagger

### Manual Installation

#### Backend Setup
```bash
cd backend
dotnet restore
dotnet build
dotnet run
```

#### Frontend Setup
```bash
cd frontend
dotnet restore
dotnet build
dotnet run
```

#### Collector Setup
```bash
cd collector
pip install -r requirements.txt
python collector.py
```

## 📊 System Requirements

### Minimum Requirements
- **CPU**: Dual-core 2.0 GHz
- **RAM**: 4 GB
- **Storage**: 10 GB
- **Network**: Ethernet or Wi-Fi

### Recommended Requirements
- **CPU**: Quad-core 3.0 GHz
- **RAM**: 16 GB
- **Storage**: 50 GB SSD
- **Network**: Gigabit Ethernet

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the root directory:

```env
# Database Configuration
DB_HOST=localhost
DB_PORT=5432
DB_NAME=netscope
DB_USER=netscope_user
DB_PASSWORD=secure_password

# Redis Configuration
REDIS_HOST=localhost
REDIS_PORT=6379

# Application Configuration
APP_ENV=production
DEBUG=False
SECRET_KEY=your-secret-key-here

# Network Configuration
INTERFACE=eth0
CAPTURE_FILTER=tcp or udp
```

### Network Interface Configuration

The system automatically detects available network interfaces. You can configure the primary monitoring interface through the web dashboard.

## 📱 Standalone Client

For monitoring remote devices, use the standalone Python client:

```bash
# Install dependencies
pip install -r client_requirements.txt

# Run the client
python netscope_client.py
```

### Client Configuration

Set environment variables or modify the script:

```bash
export NETSCOPE_SERVER=http://your-server:5000
export COLLECTION_INTERVAL=30
export CUSTOM_HOSTNAME=my-device
```

## 🧪 Testing

### Functional Testing
```bash
# Run backend tests
cd backend
dotnet test

# Run frontend tests
cd frontend
dotnet test
```

### Integration Testing
```bash
# Test the complete system
docker-compose up -d
./test_integration.sh
```

## 📈 Monitoring Features

### Network Monitoring
- **Packet Capture**: Real-time packet analysis
- **Traffic Analysis**: Protocol and port monitoring
- **Bandwidth Usage**: Network throughput tracking
- **Device Discovery**: Automatic network mapping

### System Metrics
- **CPU Monitoring**: Usage, frequency, and load
- **Memory Tracking**: Usage, available, and swap
- **Disk Monitoring**: Usage, I/O, and performance
- **Network I/O**: Bytes sent/received, packets

### Security Features
- **Port Scanning**: Automated vulnerability assessment
- **Traffic Filtering**: Custom capture filters
- **Alert System**: Configurable thresholds
- **Access Control**: Role-based permissions

## 🔍 API Documentation

### Core Endpoints

#### Network Devices
```http
GET /api/network/devices
POST /api/network/devices
GET /api/network/summary
POST /api/network/scan
```

#### System Metrics
```http
GET /api/metrics/summary
GET /api/metrics/devices
GET /api/metrics/device/{ipAddress}
POST /api/metrics
```

#### Port Scanning
```http
POST /api/network/port-scan/{ipAddress}
GET /api/network/port-scan/{ipAddress}
```

### Authentication

The API uses JWT authentication. Include the token in the Authorization header:

```http
Authorization: Bearer <your-jwt-token>
```

## 🐳 Docker Configuration

### Services

- **frontend**: Blazor WebAssembly application (port 8080)
- **backend**: ASP.NET Core API (port 5000)
- **collector**: Python data collection service
- **postgres**: PostgreSQL database (port 5432)

### Customization

Modify `docker-compose.yml` to customize:
- Port mappings
- Environment variables
- Volume mounts
- Resource limits

## 🔧 Development

### Project Structure

```
netscope/
├── frontend/                 # Blazor WebAssembly
│   ├── Pages/               # Razor pages
│   ├── Shared/              # Shared components
│   └── wwwroot/             # Static files
├── backend/                 # ASP.NET Core API
│   ├── Controllers/         # API controllers
│   ├── Models/              # Data models
│   ├── Data/                # Database context
│   └── Services/            # Business logic
├── collector/               # Python collector
│   ├── collector.py         # Main collector script
│   └── requirements.txt     # Python dependencies
├── docs/                    # Documentation
├── docker-compose.yml       # Container orchestration
└── README.md               # This file
```

### Building from Source

```bash
# Backend
cd backend
dotnet restore
dotnet build -c Release
dotnet publish -c Release -o ./publish

# Frontend
cd frontend
dotnet restore
dotnet build -c Release
dotnet publish -c Release -o ./publish
```

## 🚨 Troubleshooting

### Common Issues

#### Docker Issues
```bash
# Check container status
docker-compose ps

# View logs
docker-compose logs [service-name]

# Restart services
docker-compose restart
```

#### Network Issues
```bash
# Check network interfaces
ip addr show

# Test connectivity
ping 8.8.8.8

# Verify port availability
netstat -tulpn | grep :5000
```

#### Database Issues
```bash
# Check database connection
docker exec -it netscope-postgres psql -U netscope_user -d netscope

# Reset database
docker-compose down -v
docker-compose up -d
```

### Logs

- **Application Logs**: `docker-compose logs backend`
- **Collector Logs**: `docker-compose logs collector`
- **Database Logs**: `docker-compose logs postgres`

## 📚 Documentation

- [Installation Guide](docs/INSTALLATION.md)
- [API Documentation](docs/API.md)
- [Configuration Guide](docs/CONFIGURATION.md)
- [Troubleshooting Guide](docs/TROUBLESHOOTING.md)
- [Development Guide](docs/DEVELOPMENT.md)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Setup

```bash
# Clone your fork
git clone https://github.com/your-username/netscope.git
cd netscope

# Add upstream remote
git remote add upstream https://github.com/original-owner/netscope.git

# Create development branch
git checkout -b development
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [ASP.NET Core](https://dotnet.microsoft.com/) - Backend framework
- [Blazor](https://blazor.net/) - Frontend framework
- [Python](https://python.org/) - Data collection
- [Docker](https://docker.com/) - Containerization
- [PostgreSQL](https://postgresql.org/) - Database
- [psutil](https://pypi.org/project/psutil/) - System metrics
- [python-nmap](https://pypi.org/project/python-nmap/) - Network scanning

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/your-username/netscope/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-username/netscope/discussions)
- **Documentation**: [Wiki](https://github.com/your-username/netscope/wiki)

## 🔄 Version History

- **v1.0.0** - Initial release with core monitoring features
- **v1.1.0** - Added port scanning and device discovery
- **v1.2.0** - Enhanced web dashboard and API
- **v1.3.0** - Added standalone client and Docker support

---

**Made with ❤️ by the NetScope Development Team**
