# Contributing to Multi-Elevator Control System

Thank you for your interest in contributing to the Multi-Elevator Control System! This document provides guidelines for contributing to the project.

## 🚀 Getting Started

### Prerequisites
- Python 3.6+
- Git
- Basic understanding of Python and Tkinter
- Familiarity with threading and GUI programming

### Development Setup
1. Fork the repository
2. Clone your fork:
   ```bash
   git clone https://github.com/yourusername/multi-elevator-system.git
   cd multi-elevator-system
   ```
3. Create a virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
4. Run tests to ensure everything works:
   ```bash
   python multi_elevator_test.py
   ```

## 📋 How to Contribute

### Reporting Bugs
- Use the GitHub issue tracker
- Provide detailed description of the bug
- Include steps to reproduce
- Add screenshots if applicable
- Specify your Python version and operating system

### Suggesting Features
- Open an issue with the "enhancement" label
- Describe the feature and its benefits
- Provide examples if possible

### Code Contributions

#### Branch Naming
- `feature/description` - for new features
- `bugfix/description` - for bug fixes
- `docs/description` - for documentation updates
- `refactor/description` - for code refactoring

#### Coding Standards
- Follow PEP 8 style guidelines
- Use meaningful variable and function names
- Add docstrings to all functions and classes
- Keep functions small and focused
- Write comments for complex logic

#### Example Code Style
```python
def calculate_efficiency_score(self, request_floor, request_direction):
    """
    Calculate the efficiency score for handling a request.
    
    Args:
        request_floor (int): Target floor number
        request_direction (Direction): Request direction (UP/DOWN)
    
    Returns:
        float: Efficiency score (lower is better)
    """
    # Calculate base distance
    distance = abs(self.current_floor - request_floor)
    
    # Apply direction bonus/penalty
    direction_bonus = self._get_direction_bonus(request_direction)
    
    # Apply load penalty
    load_penalty = self.load * self.LOAD_PENALTY_MULTIPLIER
    
    return distance + direction_bonus + load_penalty
```

### Testing Requirements
- All new features must include tests
- Bug fixes should include regression tests
- Run the full test suite before submitting
- Test on multiple Python versions if possible

### Documentation
- Update README.md for significant changes
- Add docstrings to new functions/classes
- Update API documentation if applicable
- Include examples in documentation

## 🔄 Pull Request Process

### Before Submitting
1. Ensure all tests pass
2. Update documentation
3. Add yourself to contributors if desired
4. Rebase your branch on the latest main

### Pull Request Template
```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Code refactoring

## Testing
- [ ] All existing tests pass
- [ ] New tests added for new functionality
- [ ] Manual testing completed

## Screenshots (if applicable)
Add screenshots for UI changes

## Checklist
- [ ] Code follows project style guidelines
- [ ] Self-review completed
- [ ] Comments added to complex code
- [ ] Documentation updated
```

## 🎯 Development Focus Areas

### High Priority
- Performance optimizations
- Additional test coverage
- GUI improvements
- Algorithm enhancements

### Medium Priority
- Code documentation
- Error handling improvements
- Configuration options
- Accessibility features

### Future Enhancements
- Web interface
- Mobile companion app
- IoT integration
- Machine learning optimization

## 🛠️ Architecture Guidelines

### Core Principles
- Maintain separation of concerns
- Keep elevator logic independent
- Ensure thread safety
- Design for extensibility

### File Organization
```
elevator_system.py    # Main application and GUI
├── ElevatorManager   # Central coordination
├── Elevator          # Individual elevator logic
└── ElevatorGUI       # User interface

multi_elevator_test.py # Test suite
elevator_demo.py      # Demonstration examples
```

### Adding New Features

#### New Elevator Algorithms
1. Create algorithm class inheriting from base
2. Implement required methods
3. Add configuration options
4. Include comprehensive tests
5. Update documentation

#### GUI Enhancements
1. Maintain consistent visual style
2. Ensure accessibility
3. Test on different screen sizes
4. Update user documentation

## 🧪 Testing Guidelines

### Test Categories
- Unit tests for individual components
- Integration tests for system interactions
- Performance tests for load handling
- UI tests for interface functionality

### Test Data
- Use realistic building configurations
- Test edge cases (1 floor, maximum floors)
- Include stress testing scenarios
- Test error conditions

## 📚 Documentation Standards

### Code Documentation
- Comprehensive docstrings
- Inline comments for complex logic
- Type hints where beneficial
- Examples in documentation

### User Documentation
- Clear installation instructions
- Usage examples
- Troubleshooting guide
- FAQ section

## 🤝 Community Guidelines

### Code of Conduct
- Be respectful and inclusive
- Provide constructive feedback
- Help others learn and grow
- Maintain professional communication

### Getting Help
- Check existing issues and documentation
- Ask questions in GitHub discussions
- Provide context when asking for help
- Be patient and respectful

## 🏆 Recognition

Contributors will be recognized in:
- README.md contributors section
- Release notes for significant contributions
- Project documentation

## 📞 Contact

For questions about contributing:
- Open a GitHub issue
- Start a discussion in the repository
- Contact maintainers directly

Thank you for contributing to the Multi-Elevator Control System!
