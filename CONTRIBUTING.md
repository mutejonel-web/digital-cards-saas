# 🤝 Contributing to Digital Cards SaaS

We love contributions! Whether it's bug fixes, documentation, or new features, your help makes this project better.

## 📋 Code of Conduct

- Be respectful and inclusive
- Ask questions before implementing big changes
- Test your code before submitting
- Update documentation with your changes
- Write clear commit messages

## 🚀 Getting Started

### 1. Fork the Repository
```bash
# Click "Fork" on GitHub
git clone https://github.com/your-username/digital-cards-saas.git
cd digital-cards-saas
```

### 2. Create Development Environment
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

### 3. Create Feature Branch
```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/your-bug-fix
```

## 📝 Development Workflow

### Before Starting Code
1. Check existing issues
2. Create issue if feature doesn't exist
3. Discuss approach with maintainers
4. Get approval before major changes

### While Coding
1. Follow PEP 8 style guide
2. Add type hints
3. Write docstrings
4. Add tests for new features
5. Use meaningful variable names

### Code Style

```python
# Good: Clear, typed, documented
def validate_email(email: str) -> Tuple[bool, str]:
    """
    Validate email format.
    
    Args:
        email: Email address to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if re.match(pattern, email):
        return True, ""
    return False, "Invalid email format"

# Good: Comments for complex logic
def generate_qr_code(card_url: str, card_id: str) -> str:
    """Generate QR code for card"""
    # Create QR code with specific error correction level
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(card_url)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Save QR code with unique identifier
    qr_filename = f"qr_{card_id}.png"
    qr_path = os.path.join(settings.UPLOAD_DIR, qr_filename)
    img.save(qr_path)
    
    return qr_path
```

### Formatting Code
```bash
# Format code with black
black app/ run_*.py

# Check linting
flake8 app/ --max-line-length=100

# Sort imports
isort app/
```

### Running Tests
```bash
# Run all tests
pytest tests/ -v

# Run specific test
pytest tests/test_api.py::TestCardAPI::test_create_card_success

# Run with coverage
pytest tests/ --cov=app --cov-report=html
```

## 🐛 Reporting Bugs

### Create an Issue with:
1. **Title**: Clear, concise description
2. **Description**: What you expected vs. what happened
3. **Steps to Reproduce**: 
   ```
   1. Open Telegram bot
   2. Send /start
   3. Enter name "Test"
   4. Error occurs...
   ```
4. **Environment**:
   - OS (Windows/macOS/Linux)
   - Python version
   - Any error messages

### Example Bug Report
```markdown
## Bug: Images not uploading

### Description
When uploading profile images to the bot, getting error

### Steps to Reproduce
1. Start bot with /start
2. Complete name/title/phone/email/website steps
3. Try to upload image
4. Get error: "File too large"

### Expected
Image should be accepted and resized

### Actual
Error message, card not created

### Environment
- OS: Windows 10
- Python 3.11
- Max file size: 5MB (default)
- Image size: 2MB (should work)
```

## 🎯 Feature Requests

### Suggest Features With:
1. **Use Case**: Why do you need this?
2. **Description**: What should it do?
3. **Example**: How would you use it?
4. **Alternatives**: Other ways to solve it?

### Example Feature Request
```markdown
## Feature: Export all cards as CSV

### Use Case
Admin wants to export user list for reporting

### Description
Add endpoint that exports all cards to CSV format with:
- Username
- Full Name
- Email
- Phone
- Created Date
- Visit Count
- Payment Status

### Example Usage
GET /admin/cards/export?format=csv

Downloads: cards_export_2024-01-15.csv

### Alternative Solutions
- JSON export
- Excel export (.xlsx)
```

## 📦 Pull Request Process

### 1. Before Submitting PR
```bash
# Update from main
git fetch origin
git rebase origin/main

# Run tests locally
pytest tests/ -v

# Format code
make format  # or black app/

# Check linting
flake8 app/ --max-line-length=100
```

### 2. Create Pull Request
```bash
git push origin feature/your-feature-name
```

### 3. PR Description Template
```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation
- [ ] Performance improvement

## Related Issue
Fixes #123

## Changes Made
- Change 1
- Change 2
- Change 3

## Testing
Describe tests run:
- [ ] Unit tests passed
- [ ] Integration tests passed
- [ ] Manual testing done

## Checklist
- [ ] Code follows style guide
- [ ] Added tests for changes
- [ ] Updated documentation
- [ ] No breaking changes
- [ ] Works in Python 3.9+
```

## 🔄 Review Process

### What Reviewers Look For
1. **Code Quality**
   - Following project style
   - Type hints present
   - No unused imports
   - Clear variable names

2. **Functionality**
   - Does it work as intended?
   - Edge cases handled?
   - Error handling present?

3. **Testing**
   - New tests added?
   - Coverage maintained?
   - Tests pass locally?

4. **Documentation**
   - README updated?
   - Docstrings added?
   - API docs updated?

### Responding to Feedback
- Be open to suggestions
- Explain your reasoning if you disagree
- Make requested changes
- Push changes to same branch
- Comment when addressed

## 📚 Documentation

### Update README When:
- Adding new endpoints
- Changing configuration
- Adding dependencies
- Modifying installation steps

### Update API_REFERENCE When:
- Adding API endpoints
- Changing request/response format
- Adding query parameters
- Adding error codes

### Update ARCHITECTURE When:
- Restructuring code
- Adding new components
- Changing data flow
- Database schema changes

## 🧪 Testing Guidelines

### Write Tests For:
- All new functions
- Bug fixes (prevent regression)
- Edge cases
- Error conditions

### Test Naming Convention
```python
# Good test names
def test_valid_email()
def test_invalid_email_format()
def test_create_card_success()
def test_create_card_missing_fields()
def test_get_nonexistent_card()

# Structure: test_[function]_[scenario]
```

### Test Example
```python
def test_create_card_with_all_fields():
    """Test creating card with all optional fields"""
    response = client.post(
        "/api/cards",
        json={
            "full_name": "John Doe",
            "job_title": "Engineer",
            "phone": "+1234567890",
            "email": "john@example.com",
            "website": "https://johndoe.com",
            "company_name": "Tech Corp",
            "location": "NYC",
            "bio": "Developer"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["card"]["full_name"] == "John Doe"
    assert data["card"]["website"] == "https://johndoe.com"
```

## 🚀 Types of Contributions Welcome

### Code Contributions
- [ ] Bug fixes
- [ ] New features
- [ ] Performance improvements
- [ ] Code refactoring

### Documentation
- [ ] README improvements
- [ ] Tutorial creation
- [ ] API documentation
- [ ] Deployment guides

### Testing
- [ ] Test coverage improvement
- [ ] Edge case testing
- [ ] Integration tests
- [ ] Load testing

### DevOps
- [ ] CI/CD improvements
- [ ] Docker optimization
- [ ] Deployment improvements
- [ ] Infrastructure as Code

## 📋 Project Priorities

### High Priority
1. Bug fixes
2. Security improvements
3. Performance optimization
4. Missing tests

### Medium Priority
1. Documentation improvements
2. Code refactoring
3. New requested features
4. DevOps improvements

### Nice to Have
1. Code comments
2. Examples
3. Advanced features
4. Nice-to-have optimizations

## 💬 Communication

### Questions? 
- Create a Discussion
- Comment on related issue
- Check existing documentation

### Found a Security Issue?
- Email instead of creating issue
- Include reproduction steps
- Include impact assessment
- Give us time to patch

## 🎓 Learning Resources

- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Python Telegram Bot](https://python-telegram-bot.org/)
- [SQLAlchemy Docs](https://www.sqlalchemy.org/)
- [Python Best Practices](https://pep8.org/)
- [Testing with Pytest](https://docs.pytest.org/)

## 🏆 Contributor Recognition

Contributors will be:
1. Added to CONTRIBUTORS.md
2. Mentioned in release notes
3. Credited in project README
4. Recognized in GitHub Contributors page

## 📅 Release Process

### Versioning: Semantic Versioning (MAJOR.MINOR.PATCH)

**Example**: v1.2.3
- MAJOR: Breaking changes
- MINOR: New features
- PATCH: Bug fixes

### Release Steps
1. Update version in code
2. Update CHANGELOG.md
3. Create git tag
4. Push to main
5. Create GitHub release
6. Announce in discussions

## 🛠 Common Development Tasks

### Add New API Endpoint
```python
# 1. Create route in main.py
@app.post("/api/new-endpoint")
async def new_endpoint(request: RequestModel, db: Session = Depends(get_db)):
    # Implementation
    pass

# 2. Add tests in test_api.py
def test_new_endpoint():
    response = client.post("/api/new-endpoint", json={...})
    assert response.status_code == 200

# 3. Document in API_REFERENCE.md
### New Endpoint
**Request:** POST /api/new-endpoint
...

# 4. Update README if user-facing
```

### Add New Database Table
```python
# 1. Define model in models.py
class NewTable(Base):
    __tablename__ = "new_table"
    id = Column(String, primary_key=True)
    ...

# 2. Migrations are auto (SQLAlchemy)
# 3. Add tests
# 4. Update ARCHITECTURE.md
```

### Add New Validator
```python
# 1. Add function in validators.py
def validate_new_field(value: str) -> Tuple[bool, str]:
    if valid:
        return True, ""
    return False, "Error message"

# 2. Test it
def test_validate_new_field():
    valid, msg = validate_new_field("valid_value")
    assert valid is True

# 3. Use in API endpoint
is_valid, error = validate_new_field(value)
if not is_valid:
    raise HTTPException(status_code=400, detail=error)
```

## ✅ Pre-Submission Checklist

Before submitting PR:
- [ ] Code is formatted (`black app/`)
- [ ] Linting passes (`flake8 app/`)
- [ ] Tests written and passing (`pytest tests/`)
- [ ] Type hints added
- [ ] Docstrings present
- [ ] Documentation updated
- [ ] No breaking changes
- [ ] Works locally
- [ ] Commit messages are clear
- [ ] PR description is detailed

## 🎉 Thank You!

We appreciate every contribution, no matter how small. Your efforts help make Digital Cards SaaS better for everyone!

---

**Questions?** Create a Discussion or comment on an issue.
**Ready to contribute?** Pick an issue or create a PR!
**Want to lead a feature?** Reach out to maintainers!

Happy contributing! 🚀
