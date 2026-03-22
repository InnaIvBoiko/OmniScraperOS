# Contributing to OmniScraper OS

## Welcome Contributors! 👋

Thank you for your interest in contributing to OmniScraper OS. This document provides guidelines for contributing to the project, whether you're fixing bugs, adding features, or improving documentation.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Workflow](#development-workflow)
- [Code Style Guidelines](#code-style-guidelines)
- [Testing Guidelines](#testing-guidelines)
- [Documentation Standards](#documentation-standards)
- [Pull Request Process](#pull-request-process)
- [Issue Reporting](#issue-reporting)
- [Feature Requests](#feature-requests)

## Code of Conduct

### Our Pledge

We are committed to making participation in this project a harassment-free experience for everyone, regardless of age, body size, disability, ethnicity, sex characteristics, gender identity and expression, level of experience, education, socio-economic status, nationality, personal appearance, race, religion, or sexual identity and orientation.

### Our Standards

**Positive behaviors include:**
- Using welcoming and inclusive language
- Being respectful of differing viewpoints and experiences
- Gracefully accepting constructive criticism
- Focusing on what is best for the community
- Showing empathy towards other community members

**Unacceptable behaviors include:**
- The use of sexualized language or imagery and unwelcome sexual attention or advances
- Trolling, insulting/derogatory comments, and personal or political attacks
- Public or private harassment
- Publishing others' private information without explicit permission
- Other conduct which could reasonably be considered inappropriate

## Getting Started

### Prerequisites

- Python 3.11+
- PostgreSQL 12+
- Git
- Code editor (VS Code recommended)

### Local Development Setup

1. **Fork and Clone**
   ```bash
   git clone https://github.com/your-username/OmniScraperOS.git
   cd OmniScraperOS
   ```

2. **Set Up Environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # or .venv\Scripts\activate on Windows
   pip install -r requirements.txt
   ```

3. **Configure Environment Variables**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys (see README.md for details)
   ```

4. **Set Up Database**
   ```bash
   # Create PostgreSQL database
   createdb omniscraper
   ```

5. **Run Tests**
   ```bash
   pytest -v
   ```

6. **Start Development Servers**
   ```bash
   # Terminal 1 - Backend
   uvicorn main:app --reload --port 8001
   
   # Terminal 2 - Frontend  
   reflex run --frontend-port 3000 --backend-port 8000
   ```

## Development Workflow

### Branch Naming Convention

- `feature/feature-name` - New features
- `bugfix/bug-description` - Bug fixes
- `docs/documentation-update` - Documentation improvements
- `refactor/component-name` - Code refactoring
- `test/test-description` - Test improvements

### Commit Message Format

We follow the [Conventional Commits](https://www.conventionalcommits.org/) specification:

```
<type>(<scope>): <description>

[optional body]

[optional footer(s)]
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation only changes
- `style`: Changes that do not affect code meaning (white-space, formatting, etc.)
- `refactor`: Code change that neither fixes a bug nor adds a feature
- `perf`: Performance improvement
- `test`: Adding missing tests or correcting existing tests
- `build`: Changes that affect the build system or external dependencies
- `ci`: Changes to CI configuration files and scripts
- `chore`: Other changes that don't modify src or test files

**Examples:**
```bash
feat(agents): add retry mechanism for external API calls
fix(ui): resolve dark mode toggle persistence issue
docs(api): update endpoint documentation with examples
refactor(database): optimize query performance for job listings
test(agents): add integration tests for search agent
```

### Development Process

1. **Create Feature Branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make Changes**
   - Write code following our style guidelines
   - Add or update tests as needed
   - Update documentation if required

3. **Run Quality Checks**
   ```bash
   # Run tests
   pytest -v
   
   # Type checking (if using mypy)
   mypy app/
   
   # Code formatting
   black app/ tests/
   isort app/ tests/
   
   # Linting
   flake8 app/ tests/
   ```

4. **Commit Changes**
   ```bash
   git add .
   git commit -m "feat(scope): description of changes"
   ```

5. **Push and Create PR**
   ```bash
   git push origin feature/your-feature-name
   ```

## Code Style Guidelines

### Python Code Style

We follow PEP 8 with some modifications:

- **Line Length**: 100 characters (not 79)
- **Imports**: Use `isort` for import organization
- **Formatting**: Use `black` for automatic code formatting
- **Type Hints**: Use type hints for all function signatures

### Code Organization

```python
"""
Module docstring explaining the module's purpose.

Classes and functions should be documented with comprehensive docstrings
following the Google/NumPy docstring format.
"""

import standard_library_imports
import third_party_imports

import local_imports

# Constants
CONSTANT_VALUE = "value"

# Classes
class ExampleClass:
    """Brief description of the class.
    
    Longer description if needed, explaining the class purpose,
    usage patterns, and important implementation details.
    
    Attributes:
        attr_name: Description of the attribute.
        
    Example:
        Basic usage example:
        
        >>> obj = ExampleClass()
        >>> obj.method()
    """
    
    def __init__(self, param: str) -> None:
        """Initialize the class.
        
        Args:
            param: Description of the parameter.
        """
        self.param = param
    
    def method(self, arg: int) -> str:
        """Method description.
        
        Args:
            arg: Description of the argument.
            
        Returns:
            Description of the return value.
            
        Raises:
            ValueError: When the argument is invalid.
        """
        return f"{self.param}: {arg}"

# Functions
def function_name(param: str, optional: bool = False) -> tuple[str, bool]:
    """Function description.
    
    Args:
        param: Required parameter description.
        optional: Optional parameter description. Defaults to False.
        
    Returns:
        A tuple containing the processed string and success status.
        
    Raises:
        TypeError: If param is not a string.
    """
    if not isinstance(param, str):
        raise TypeError("param must be a string")
    
    return param.upper(), True
```

### API Endpoint Guidelines

```python
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

router = APIRouter(prefix="/api/resource", tags=["Resource"])

@router.get("/", response_model=List[ResourceResponse])
def list_resources(
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(50, ge=1, le=200, description="Maximum number of items to return"),
    filter_param: Optional[str] = Query(None, description="Optional filter parameter"),
    db: Session = Depends(get_db),
):
    """
    Retrieve a list of resources.
    
    This endpoint supports pagination and filtering. Results are ordered
    by creation date in descending order (newest first).
    
    Args:
        skip: Number of records to skip for pagination.
        limit: Maximum number of records to return.
        filter_param: Optional filter to apply to the results.
        db: Database session dependency.
        
    Returns:
        List of resource objects matching the criteria.
        
    Raises:
        HTTPException: 400 if parameters are invalid.
    """
    query = db.query(Resource)
    
    if filter_param:
        query = query.filter(Resource.field.contains(filter_param))
    
    return query.order_by(Resource.created_at.desc()).offset(skip).limit(limit).all()
```

### Frontend Component Guidelines

```python
import reflex as rx
from typing import List

def component_name(
    items: List[str],
    is_active: bool = False,
    on_click: rx.EventHandler = None,
) -> rx.Component:
    """
    Component description.
    
    Args:
        items: List of items to display.
        is_active: Whether the component is in active state.
        on_click: Event handler for click events.
        
    Returns:
        A Reflex component representing the UI element.
    """
    return rx.box(
        rx.foreach(
            items,
            lambda item: rx.text(item)
        ),
        background=rx.cond(is_active, "active-bg", "default-bg"),
        on_click=on_click,
        class_name="component-name",
    )
```

## Testing Guidelines

### Test Structure

Tests are organized by component type:
```
tests/
├── conftest.py          # Shared fixtures
├── test_agents.py       # AI agent tests
├── test_api_jobs.py     # Job API tests
├── test_api_notes.py    # Notes API tests
├── test_api_todos.py    # Todo API tests
└── test_security.py     # Security utility tests
```

### Writing Tests

```python
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock

class TestJobsAPI:
    """Test suite for Jobs API endpoints."""
    
    def test_create_job_success(self, client: TestClient):
        """Test successful job creation."""
        payload = {
            "title": "Software Engineer",
            "company": "Tech Corp",
            "location": "Remote"
        }
        
        response = client.post("/api/jobs/", json=payload)
        
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == payload["title"]
        assert data["company"] == payload["company"]
        assert "id" in data
        assert "created_at" in data
    
    def test_create_job_validation_error(self, client: TestClient):
        """Test job creation with invalid data."""
        payload = {
            "title": "",  # Invalid: empty title
            "company": "Tech Corp"
        }
        
        response = client.post("/api/jobs/", json=payload)
        
        assert response.status_code == 422
        errors = response.json()["detail"]
        assert any("title" in error["loc"] for error in errors)
    
    @patch('app.agents.job_agent.GoogleSearch')
    def test_search_jobs_success(self, mock_search, client: TestClient):
        """Test successful job search via external API."""
        # Mock external API response
        mock_instance = MagicMock()
        mock_instance.get_dict.return_value = {
            "jobs_results": [
                {
                    "title": "Python Developer",
                    "company_name": "Example Corp",
                    "location": "New York, NY"
                }
            ]
        }
        mock_search.return_value = mock_instance
        
        response = client.get("/api/jobs/search?query=python")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["title"] == "Python Developer"
```

### Test Categories

1. **Unit Tests**: Test individual functions and methods in isolation
2. **Integration Tests**: Test API endpoints with database interactions
3. **Agent Tests**: Test AI agents with mocked external APIs
4. **Security Tests**: Test input validation and sanitization

### Coverage Requirements

- Minimum 80% code coverage for new features
- All public API endpoints must have tests
- All security-critical functions must have comprehensive tests

```bash
# Run with coverage
pytest --cov=app --cov-report=html --cov-report=term-missing
```

## Documentation Standards

### Code Documentation

- **Modules**: Every module should have a docstring explaining its purpose
- **Classes**: Document the class purpose, attributes, and usage examples
- **Functions**: Document parameters, return values, and exceptions
- **Type Hints**: Use comprehensive type hints for all public APIs

### API Documentation

- All API endpoints automatically generate OpenAPI documentation
- Include example requests and responses in endpoint docstrings
- Document error responses and status codes
- Add parameter descriptions with validation rules

### User Documentation

- Keep README.md up to date with installation and usage instructions
- Update API_DOCS.md when adding new endpoints
- Document configuration changes in environment variable sections
- Include troubleshooting guides for common issues

## Pull Request Process

### Before Submitting

- [ ] Code follows style guidelines
- [ ] Tests pass locally
- [ ] New tests added for new functionality
- [ ] Documentation updated if needed
- [ ] Commit messages follow convention
- [ ] No merge conflicts with main branch

### PR Template

```markdown
## Description
Brief description of the changes and their purpose.

## Type of Change
- [ ] Bug fix (non-breaking change which fixes an issue)
- [ ] New feature (non-breaking change which adds functionality)
- [ ] Breaking change (fix or feature that would cause existing functionality to not work as expected)
- [ ] Documentation update

## Testing
- [ ] Tests pass locally
- [ ] New tests added to cover the changes
- [ ] Manual testing performed (describe scenarios)

## Screenshots (if applicable)
Include screenshots or GIFs for UI changes.

## Checklist
- [ ] Code follows the project's style guidelines
- [ ] Self-review of the code completed
- [ ] Commented code, particularly in hard-to-understand areas
- [ ] Made corresponding changes to the documentation
- [ ] Changes generate no new warnings
- [ ] Added tests that prove the fix is effective or feature works
- [ ] New and existing unit tests pass locally
```

### Review Process

1. **Automated Checks**: CI pipeline runs tests and code quality checks
2. **Code Review**: At least one maintainer reviews the code
3. **Testing**: Reviewers test the changes in their local environment
4. **Approval**: PR gets approved after addressing all feedback
5. **Merge**: Maintainer merges the PR using squash merge

## Issue Reporting

### Bug Reports

Use the following template when reporting bugs:

```markdown
**Bug Description**
A clear and concise description of what the bug is.

**To Reproduce**
Steps to reproduce the behavior:
1. Go to '...'
2. Click on '....'
3. Scroll down to '....'
4. See error

**Expected Behavior**
A clear and concise description of what you expected to happen.

**Screenshots**
If applicable, add screenshots to help explain your problem.

**Environment**
- OS: [e.g. macOS 14, Ubuntu 22.04]
- Python version: [e.g. 3.11.5]
- Browser: [e.g. Chrome 120, Safari 17]

**Additional Context**
Add any other context about the problem here.
```

### Security Issues

**Do not create public issues for security vulnerabilities.**

Instead, email security concerns to: [your-security-email]

Include:
- Description of the vulnerability
- Steps to reproduce
- Potential impact assessment
- Suggested fix (if you have one)

## Feature Requests

### Feature Request Template

```markdown
**Is your feature request related to a problem?**
A clear and concise description of what the problem is.

**Describe the solution you'd like**
A clear and concise description of what you want to happen.

**Describe alternatives you've considered**
A clear and concise description of any alternative solutions or features you've considered.

**Additional context**
Add any other context or screenshots about the feature request here.

**Implementation Ideas**
If you have ideas about how this could be implemented, please share them.
```

### Feature Development Process

1. **Discussion**: Feature requests are discussed in issues
2. **Design**: For complex features, create a design document
3. **Implementation**: Follow the development workflow
4. **Review**: Thorough code review and testing
5. **Documentation**: Update user and developer documentation
6. **Release**: Include in next version with changelog entry

## Development Environment Tips

### Recommended VS Code Extensions

- Python
- Pylance
- Black Formatter
- isort
- autoDocstring
- Thunder Client (for API testing)
- PostgreSQL (for database queries)

### Git Hooks

Set up pre-commit hooks to ensure code quality:

```bash
pip install pre-commit
pre-commit install
```

Create `.pre-commit-config.yaml`:
```yaml
repos:
- repo: https://github.com/psf/black
  rev: 23.7.0
  hooks:
  - id: black
    language_version: python3.11

- repo: https://github.com/pycqa/isort
  rev: 5.12.0
  hooks:
  - id: isort

- repo: https://github.com/pycqa/flake8
  rev: 6.0.0
  hooks:
  - id: flake8
```

### Debugging Tips

1. **Backend Debugging**: Use uvicorn with `--reload` flag
2. **Database Queries**: Set `echo=True` in SQLAlchemy engine
3. **API Testing**: Use the automatic `/docs` endpoint
4. **Frontend Debugging**: Use Reflex dev tools and browser inspector

## Getting Help

- **GitHub Issues**: For bug reports and feature requests
- **Discussions**: For questions and general discussion
- **Documentation**: Check README.md and wiki pages
- **Code Examples**: Look at existing implementations in the codebase

## Recognition

Contributors will be recognized in:
- `CONTRIBUTORS.md` file
- Release notes for significant contributions
- GitHub contributor graphs and statistics

Thank you for contributing to OmniScraper OS! 🚀
