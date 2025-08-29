# Contributing to NetScope

Thank you for your interest in contributing to NetScope! This document provides guidelines and information for contributors.

## 🤝 How to Contribute

### Reporting Issues

Before creating an issue, please:

1. **Search existing issues** to avoid duplicates
2. **Use the issue template** and provide detailed information
3. **Include system information** (OS, version, etc.)
4. **Describe the expected vs actual behavior**
5. **Include logs and screenshots** when relevant

### Feature Requests

When requesting features:

1. **Explain the problem** you're trying to solve
2. **Describe the proposed solution**
3. **Consider the impact** on existing functionality
4. **Provide use cases** and examples

### Code Contributions

#### Getting Started

1. **Fork the repository**
2. **Clone your fork**
   ```bash
   git clone https://github.com/your-username/netscope.git
   cd netscope
   ```
3. **Add upstream remote**
   ```bash
   git remote add upstream https://github.com/original-owner/netscope.git
   ```
4. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

#### Development Setup

1. **Set up the development environment**
   ```bash
   # Backend
   cd backend
   dotnet restore
   dotnet build
   
   # Frontend
   cd frontend
   dotnet restore
   dotnet build
   
   # Collector
   cd collector
   pip install -r requirements.txt
   ```

2. **Run tests**
   ```bash
   # Backend tests
   cd backend
   dotnet test
   
   # Frontend tests
   cd frontend
   dotnet test
   ```

3. **Start the application**
   ```bash
   docker-compose up -d
   ```

#### Coding Standards

##### C# (.NET) Guidelines

- Follow **Microsoft C# Coding Conventions**
- Use **meaningful variable and method names**
- Add **XML documentation** for public APIs
- Keep methods **small and focused**
- Use **async/await** for I/O operations
- Implement **proper error handling**

```csharp
/// <summary>
/// Retrieves system metrics for a specific device.
/// </summary>
/// <param name="ipAddress">The IP address of the device</param>
/// <param name="timeRange">The time range for metrics</param>
/// <returns>A collection of system metrics</returns>
public async Task<IEnumerable<SystemMetrics>> GetDeviceMetricsAsync(
    string ipAddress, 
    TimeRange timeRange)
{
    try
    {
        // Implementation
    }
    catch (Exception ex)
    {
        _logger.LogError(ex, "Failed to retrieve metrics for {IpAddress}", ipAddress);
        throw;
    }
}
```

##### Python Guidelines

- Follow **PEP 8** style guidelines
- Use **type hints** for function parameters
- Add **docstrings** for functions and classes
- Use **virtual environments**
- Implement **proper logging**

```python
import logging
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)

def collect_system_metrics(hostname: str, interval: int = 30) -> Dict[str, float]:
    """
    Collect system metrics from the specified host.
    
    Args:
        hostname: The hostname to collect metrics from
        interval: Collection interval in seconds
        
    Returns:
        Dictionary containing system metrics
        
    Raises:
        ConnectionError: If unable to connect to the host
    """
    try:
        # Implementation
        pass
    except Exception as e:
        logger.error(f"Failed to collect metrics from {hostname}: {e}")
        raise
```

##### JavaScript/TypeScript Guidelines

- Use **ES6+ features**
- Follow **Airbnb JavaScript Style Guide**
- Use **TypeScript** for type safety
- Implement **proper error handling**
- Use **async/await** for promises

```typescript
interface SystemMetrics {
  cpuUsage: number;
  memoryUsage: number;
  diskUsage: number;
  timestamp: Date;
}

async function fetchSystemMetrics(deviceId: string): Promise<SystemMetrics> {
  try {
    const response = await fetch(`/api/metrics/device/${deviceId}`);
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    return await response.json();
  } catch (error) {
    console.error('Failed to fetch system metrics:', error);
    throw error;
  }
}
```

#### Commit Guidelines

Use **conventional commits** format:

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Examples:**
```
feat(api): add port scanning endpoint
fix(frontend): resolve memory leak in dashboard
docs: update installation instructions
test(collector): add unit tests for network scanning
```

#### Pull Request Process

1. **Ensure your code follows the style guidelines**
2. **Add tests** for new functionality
3. **Update documentation** as needed
4. **Test your changes** thoroughly
5. **Create a descriptive PR title and description**

**PR Template:**
```markdown
## Description
Brief description of the changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] Tests added/updated
```

## 🧪 Testing

### Running Tests

```bash
# Backend tests
cd backend
dotnet test

# Frontend tests
cd frontend
dotnet test

# Integration tests
./test_integration.sh
```

### Writing Tests

- **Unit tests** for individual functions/methods
- **Integration tests** for component interactions
- **End-to-end tests** for complete workflows
- **Performance tests** for critical paths

### Test Coverage

Maintain **minimum 80% test coverage** for new code.

## 📚 Documentation

### Code Documentation

- **XML comments** for C# public APIs
- **Docstrings** for Python functions and classes
- **JSDoc comments** for JavaScript/TypeScript
- **README updates** for new features

### User Documentation

- **Installation guides** for new features
- **Configuration examples**
- **Troubleshooting guides**
- **API documentation**

## 🔧 Development Tools

### Recommended Tools

- **Visual Studio Code** with extensions:
  - C# Dev Kit
  - Python
  - Docker
  - GitLens
- **Docker Desktop** for containerization
- **Postman** for API testing
- **Git** for version control

### Code Quality Tools

```bash
# C# formatting
dotnet format

# Python linting
pip install flake8 black
flake8 .
black .

# Type checking
mypy collector/
```

## 🚀 Release Process

### Versioning

We use **Semantic Versioning** (SemVer):

- **MAJOR**: Breaking changes
- **MINOR**: New features (backward compatible)
- **PATCH**: Bug fixes (backward compatible)

### Release Checklist

- [ ] All tests pass
- [ ] Documentation updated
- [ ] Changelog updated
- [ ] Version numbers updated
- [ ] Release notes prepared
- [ ] Docker images built and tested

## 🐛 Bug Reports

When reporting bugs, include:

1. **Environment details**
   - OS and version
   - .NET version
   - Python version
   - Docker version

2. **Steps to reproduce**
   - Clear, step-by-step instructions
   - Sample data if applicable

3. **Expected vs actual behavior**
   - What you expected to happen
   - What actually happened

4. **Additional information**
   - Error messages and logs
   - Screenshots if relevant
   - System resources (CPU, memory, etc.)

## 💡 Feature Requests

When requesting features:

1. **Problem description**
   - What problem are you trying to solve?
   - Why is this important?

2. **Proposed solution**
   - How should it work?
   - What would the interface look like?

3. **Use cases**
   - Who would use this feature?
   - What scenarios would it support?

4. **Alternatives considered**
   - What other approaches were considered?
   - Why was this approach chosen?

## 📞 Getting Help

- **GitHub Issues**: For bugs and feature requests
- **GitHub Discussions**: For questions and general discussion
- **Documentation**: Check the wiki and README files
- **Code Examples**: Look at existing code for patterns

## 🙏 Recognition

Contributors will be recognized in:

- **README.md** contributors section
- **Release notes**
- **GitHub contributors page**
- **Project documentation**

## 📄 License

By contributing to NetScope, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing to NetScope! 🚀
