# Complete Gradio UI Setup & Usage Guide

## 🚀 Quick Start - Gradio Web UI

### Launch the Interface

```bash
# Navigate to project directory
cd c:\python-workspace\test-suite

# Start Gradio UI
python gradio_app.py

# Access at: http://localhost:7860
```

## 📖 Step-by-Step Tutorial

### Example 1: Test Petstore API (Public)

1. **Start Gradio**
   ```bash
   python gradio_app.py
   ```

2. **Load Swagger Specification**
   - In the "Load Swagger Specification" tab
   - Enter URL: `https://petstore.swagger.io/v2/swagger.json`
   - **Uncheck** "API requires authentication"
   - Click "🔗 Load from URL"

3. **Review Results**
   - See API information displayed
   - View 20 endpoints across 3 categories
   - Note: Tests generated as `test_generated_api.py`

4. **View Generated Tests**
   - Switch to "📝 View Generated Tests" tab
   - Click "🔄 Refresh Test Code"
   - Review the auto-generated pytest code

5. **Run Tests**
   - Go to "🧪 Run Tests" tab
   - Check "Verbose output"
   - Click "▶️ Run Tests"
   - Wait for execution to complete
   - View results and report location

6. **Access Report**
   - Note the report filename (e.g., `test_report_20251130_145030.html`)
   - Open in your web browser
   - Browse detailed test results

### Example 2: Test Your Private API

1. **Configure Authentication** (if needed)
   - Edit `config.py`:
   ```python
   VALID_USERNAME = "your_username"
   VALID_PASSWORD = "your_password"
   ```

2. **Start Gradio**
   ```bash
   python gradio_app.py
   ```

3. **Upload Swagger File**
   - In "Load Swagger Specification" tab
   - Click "Upload Swagger File"
   - Select your `swagger.json` or `swagger.yaml`
   - **Check** "API requires authentication"
   - Click "📁 Load from File"

4. **Follow steps 3-6 from Example 1**

## 🎯 Features Overview

### 1. Swagger Input Options

**Option A: URL Input**
- Enter any publicly accessible Swagger/OpenAPI URL
- Supports both JSON and YAML
- Examples:
  - `https://petstore.swagger.io/v2/swagger.json`
  - `https://petstore3.swagger.io/api/v3/openapi.json`
  - Your API's Swagger endpoint

**Option B: File Upload**
- Upload local Swagger/OpenAPI files
- Drag and drop supported
- Accepts `.json`, `.yaml`, `.yml` files
- Supports OpenAPI 3.x and Swagger 2.0

### 2. Authentication Toggle

**When to Check:**
- Your API requires Bearer token authentication
- You have `auth_helper.py` configured
- Credentials are in `config.py`

**When to Uncheck:**
- Public APIs (like Petstore)
- APIs with API key authentication (not Bearer token)
- Testing without authentication first

### 3. Generated Test Features

Tests automatically include:
- ✅ Proper imports and setup
- ✅ Configuration section with endpoints
- ✅ Authentication fixtures (if enabled)
- ✅ Test classes grouped by tags
- ✅ Descriptive test method names
- ✅ Request parameters (path, query, body)
- ✅ Appropriate assertions
- ✅ Response validation

### 4. Test Execution Options

**Verbose Mode** (recommended):
- Shows detailed test execution
- Displays test names and results
- Includes timing information
- Better for debugging

**Quiet Mode**:
- Minimal output
- Only shows summary
- Faster for large test suites

## 📂 Generated Files

After using Gradio UI, you'll find:

```
test_generated_api.py          # Latest generated tests
test_report_TIMESTAMP.html     # Test execution reports
```

## 🔧 Customization

### Change Port

Edit `gradio_app.py`, last line:
```python
ui.launch(share=False, server_port=8080)  # Change from 7860
```

### Customize Test Generation

Edit `test_generator.py`:
- Modify `_get_example_value_by_type()` for different test data
- Adjust `_generate_test_method_name()` for naming conventions
- Update assertions in `_generate_test_method()`

### Customize Authentication

Edit `auth_helper.py`:
- Modify `login()` method for your auth flow
- Adjust token extraction logic
- Change header format if needed

## 🐛 Troubleshooting

### Issue: Gradio won't start

**Solution:**
```bash
# Check Python version
python --version  # Should be 3.11+

# Reinstall gradio
pip uninstall gradio
pip install gradio
```

### Issue: "Module not found" errors

**Solution:**
```bash
pip install -r requirements.txt
```

### Issue: Swagger parsing fails

**Solution:**
1. Validate your Swagger file at https://editor.swagger.io/
2. Check if URL is accessible
3. Verify file format (JSON vs YAML)
4. Try downloading and uploading as file instead

### Issue: Tests fail with authentication errors

**Solution:**
1. Verify `config.py` has correct credentials
2. Test authentication separately:
   ```bash
   pytest test_api_authentication.py -v
   ```
3. Check if API endpoint is accessible
4. Verify Bearer token format in `auth_helper.py`

### Issue: Generated tests have errors

**Solution:**
1. Review generated test file manually
2. Check parameter examples are valid
3. Modify `test_generator.py` for your API's needs
4. Manually fix and save as a custom test file

## 💡 Tips & Best Practices

### 1. Test Incrementally
- Start with public APIs (Petstore)
- Verify everything works
- Then move to your private APIs

### 2. Review Before Running
- Always review generated tests first
- Check parameter values make sense
- Verify endpoint URLs are correct

### 3. Save Successful Tests
```bash
# Rename and keep good tests
cp test_generated_api.py test_myapi_v1.py
git add test_myapi_v1.py
git commit -m "Add tests for My API v1"
```

### 4. Iterate and Improve
- Run tests multiple times
- Note which fail and why
- Customize `test_generator.py` for your needs
- Build a library of templates

### 5. Use with CI/CD
- Generate tests once
- Commit to repository
- Run in CI/CD pipeline
- Keep tests up to date with API changes

## 📊 Understanding Results

### Test Output Format

```
test_generated_api.py::TestPet::test_uploads_image PASSED      [10%]
test_generated_api.py::TestPet::test_add_new_store FAILED      [20%]
test_generated_api.py::TestStore::test_returns_inventories PASSED [30%]
...
```

### HTML Report Sections

1. **Summary**: Total tests, pass/fail counts, duration
2. **Results**: List of all tests with status
3. **Failed Tests**: Details of failures with stack traces
4. **Charts**: Visual representation of results
5. **Environment**: System info, Python version, dependencies

## 🎓 Advanced Usage

### Programmatic Test Generation

```python
from swagger_parser import SwaggerParser
from test_generator import TestGenerator

# Parse Swagger
parser = SwaggerParser()
parser.load_from_url("https://api.example.com/swagger.json")

# Customize generator
generator = TestGenerator(parser, auth_required=True)

# Generate with custom filename
test_file = generator.generate_tests("test_custom_api.py")

# Get summary
print(generator.get_test_summary())
```

### Batch Processing

```python
# Generate tests for multiple APIs
apis = [
    ("https://api1.com/swagger.json", "test_api1.py"),
    ("https://api2.com/swagger.json", "test_api2.py"),
]

for url, filename in apis:
    parser = SwaggerParser()
    parser.load_from_url(url)
    generator = TestGenerator(parser)
    generator.generate_tests(filename)
    print(f"Generated: {filename}")
```

### Custom Assertions

Modify generated tests to add custom validations:

```python
# After generation, edit test_generated_api.py
def test_custom_validation(self, api_headers):
    response = requests.get(url, headers=api_headers)
    
    # Add custom assertions
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert isinstance(data["id"], int)
    assert data["name"] is not None
```

## 📚 Additional Resources

- **Main Documentation**: [README.md](README.md)
- **Gradio UI Details**: [GRADIO_UI_README.md](GRADIO_UI_README.md)
- **Implementation Info**: [GRADIO_INTEGRATION_SUMMARY.md](GRADIO_INTEGRATION_SUMMARY.md)
- **API Reference**: [API_REFERENCE.md](API_REFERENCE.md)

## ✅ Checklist

- [ ] Gradio installed and working
- [ ] Can access UI at http://localhost:7860
- [ ] Tested with Petstore API successfully
- [ ] Understood how to load Swagger specs
- [ ] Reviewed generated test code
- [ ] Ran tests successfully
- [ ] Viewed HTML reports
- [ ] Ready to test your own APIs

## 🎯 Next Steps

1. **Master the basics** - Test Petstore API end-to-end
2. **Test your APIs** - Use your own Swagger specs
3. **Customize** - Modify generator for your needs
4. **Integrate** - Add to your CI/CD pipeline
5. **Share** - Push to GitHub repository

---

**Need Help?**
- Check the Help tab in Gradio UI
- Review troubleshooting section above
- Refer to comprehensive documentation files

**Status**: ✅ Complete Guide
**Last Updated**: November 30, 2025
