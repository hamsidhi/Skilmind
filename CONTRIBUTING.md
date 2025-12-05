# Contributing to SKILMIND AI

Thank you for your interest in contributing to **SKILMIND AI**! This document provides guidelines and instructions for contributing to the project.

---

## 🎯 How to Contribute

We welcome contributions in all forms:
- 🐛 Bug reports & fixes
- ✨ Feature requests & implementations
- 📝 Documentation improvements
- 🧪 Test coverage
- 🎨 UI/UX improvements
- 💡 Ideas & suggestions

---

## 🚀 Getting Started

### 1. Fork the Repository

```bash
git clone https://github.com/YOUR_USERNAME/skilmind-ai-backend.git
cd skilmind-ai-backend
```

### 2. Set Up Development Environment

```bash
# Create virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1  # Windows
source venv/bin/activate    # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Install development tools
pip install black pylint mypy pytest
```

### 3. Create a Branch

Use descriptive branch names:

```bash
git checkout -b feature/add-advanced-rag
# or
git checkout -b fix/persona-scoring-bug
# or
git checkout -b docs/api-documentation
```

**Branch Naming Convention:**
- `feature/` - New features
- `fix/` - Bug fixes
- `docs/` - Documentation
- `refactor/` - Code cleanup
- `test/` - Test improvements

---

## 📋 Code Standards

### Python Style Guide

We follow **PEP 8** with tools:

#### Black (Code Formatting)
```bash
black backend/ tests/
```

#### Pylint (Code Quality)
```bash
pylint backend/ tests/
```

#### MyType (Type Checking)
```bash
mypy backend/ --ignore-missing-imports
```

#### isort (Import Sorting)
```bash
isort backend/ tests/
```

### Code Style Rules

**DO:**
- ✅ Use type hints for all functions
- ✅ Write docstrings for functions/classes
- ✅ Keep functions small (<50 lines)
- ✅ Use descriptive variable names
- ✅ Handle errors gracefully
- ✅ Write unit tests for new code

**DON'T:**
- ❌ Use wildcard imports (`from x import *`)
- ❌ Leave TODO comments without context
- ❌ Hardcode values (use config/env)
- ❌ Ignore linting warnings
- ❌ Add large files (>10MB)

### Example Code

**Good:**
```python
def classify_persona(
    user_id: str, 
    q1: str, 
    q2: str, 
    q3: str
) -> Dict[str, Any]:
    """
    Classify user into one of 7 learner personas.
    
    Args:
        user_id: UUID of the user
        q1: Response to learning journey question
        q2: Response to time/lifestyle question
        q3: Response to feelings/vision question
    
    Returns:
        Dictionary with persona, confidence, and signals
    
    Raises:
        ValueError: If responses are empty
    """
    if not q1 or not q2 or not q3:
        raise ValueError("All responses are required")
    
    scores = {}
    for persona in PERSONAS:
        score = calculate_match_score(persona, q1, q2, q3)
        scores[persona.name] = score
    
    best_persona = max(scores, key=scores.get)
    confidence = scores[best_persona] / 100.0
    
    return {
        "primary_persona": best_persona,
        "confidence_score": confidence
    }
```

**Bad:**
```python
def classify_persona(q1, q2, q3):
    # TODO: add better scoring
    scores = {}
    for p in PERSONAS:
        s = calculate_match_score(p, q1, q2, q3)
        scores[p.name] = s
    best = max(scores, key=scores.get)
    return {"primary_persona": best, "confidence_score": scores[best]}
```

---

## 🧪 Testing Requirements

### Write Tests for New Features

```python
# tests/test_agents.py
import pytest
from backend.agents.agent1_classifier import agent1

def test_persona_classification():
    """Test basic persona classification."""
    result = agent1.classify_persona(
        user_id="test-123",
        q1="I want to build web applications quickly...",
        q2="I have 5-10 hours per week...",
        q3="I feel eager but overwhelmed..."
    )
    
    assert result["primary_persona"] in VALID_PERSONAS
    assert 0 <= result["confidence_score"] <= 100

def test_classification_with_empty_response():
    """Test that classification fails gracefully with empty input."""
    with pytest.raises(ValueError):
        agent1.classify_persona("test-123", "", "", "")
```

### Run Tests Locally

```bash
# Run all tests
pytest

# Run specific test
pytest tests/test_agents.py::test_persona_classification

# Run with coverage
pytest --cov=backend tests/
```

---

## 📝 Commit Messages

Use clear, descriptive commit messages:

**Format:**
```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types:**
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation
- `style:` Code style (formatting)
- `refactor:` Code reorganization
- `test:` Test improvements
- `chore:` Build/dependency changes

**Examples:**
```
feat(persona): add confidence scoring signals

Add signal analysis to persona classification for better debugging.
Returns detailed match scores for each persona component.

Closes #42
```

```
fix(database): handle null curriculum_json

Prevent crashes when curriculum_json is null.
Add default empty dict fallback.

Fixes #31
```

---

## 🔄 Pull Request Process

### Before You Submit

1. **Update from main:**
   ```bash
   git fetch origin
   git rebase origin/main
   ```

2. **Run all checks:**
   ```bash
   black backend/ tests/
   pylint backend/ tests/
   mypy backend/ --ignore-missing-imports
   pytest --cov=backend tests/
   ```

3. **Update documentation** if needed:
   - Add/update docstrings
   - Update README.md if user-facing
   - Update ARCHITECTURE.md if system-level changes

### Submit Pull Request

**Title:** Use format: `[TYPE] Brief description`

**Description Template:**
```markdown
## Description
Brief explanation of changes.

## Type of Change
- [ ] Bug fix (non-breaking)
- [ ] New feature (non-breaking)
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Added unit tests
- [ ] All existing tests pass
- [ ] Manual testing completed

## Checklist
- [ ] Code follows PEP 8 style
- [ ] Documentation updated
- [ ] No new warnings
- [ ] Commit messages are clear
- [ ] Tests cover changes

## Related Issues
Closes #<issue_number>
```

### PR Review Process

- ✅ At least 1 approval required
- ✅ All CI checks must pass
- ✅ No merge conflicts
- ✅ Code coverage must not decrease

---

## 🐛 Reporting Bugs

### Bug Report Template

```markdown
## Description
What is the bug?

## Steps to Reproduce
1. ...
2. ...
3. ...

## Expected Behavior
What should happen?

## Actual Behavior
What actually happened?

## Environment
- OS: Windows/macOS/Linux
- Python: 3.12
- FastAPI: 0.104

## Screenshots (if applicable)

## Additional Context
```

---

## 💡 Feature Requests

### Feature Request Template

```markdown
## Description
What is the feature?

## Use Case
Why is this needed?

## Proposed Solution
How should it work?

## Alternatives Considered
Other approaches?

## Additional Context
```

---

## 📚 Documentation Guidelines

### Docstring Format

Use Google-style docstrings:

```python
def generate_curriculum(persona: str) -> Dict[str, Any]:
    """Generate personalized curriculum for a learner persona.
    
    This function creates a tailored learning path based on the
    learner's identified persona, adapting pacing, tone, and difficulty.
    
    Args:
        persona: Name of the learner persona (e.g., "Ambitious Placement Seeker")
    
    Returns:
        Dictionary containing:
            - modules: List of learning modules
            - total_hours: Total curriculum duration
            - pacing: Pacing configuration
    
    Raises:
        ValueError: If persona is not in VALID_PERSONAS
        
    Example:
        >>> curriculum = generate_curriculum("Ambitious Placement Seeker")
        >>> print(curriculum["total_hours"])
        48
    """
    pass
```

### README Updates

- Keep it current
- Add your feature in the appropriate section
- Include examples for new APIs

---

## 🚀 Development Workflow Example

```bash
# 1. Create branch
git checkout -b feat/add-persona-signals

# 2. Make changes
# ... edit files ...

# 3. Format code
black backend/
isort backend/

# 4. Run tests
pytest

# 5. Commit
git commit -m "feat(persona): add detailed signal analysis"

# 6. Push
git push origin feat/add-persona-signals

# 7. Create PR on GitHub
# ... fill in PR template ...

# 8. Address review feedback
# ... make changes ...
git commit -m "refactor: simplify signal scoring"
git push

# 9. Merge and cleanup
# ... PR merged ...
git checkout main
git pull origin main
git branch -d feat/add-persona-signals
```

---

## ❓ Questions?

- 📖 Check [ARCHITECTURE.md](docs/ARCHITECTURE.md)
- 💬 Open a [Discussion](https://github.com/hamsidhi/skilmind-ai-backend/discussions)
- 🐛 Create an [Issue](https://github.com/hamsidhi/skilmind-ai-backend/issues)

---

## 📜 License

By contributing, you agree your work is licensed under the MIT License.

---

**Happy Contributing!** 🎉
