# Gradio UI for API Testing

## Overview

This Gradio-based web interface allows you to:
- Load Swagger/OpenAPI specifications from URL or file upload
- Automatically generate pytest test cases
- Run tests and generate HTML reports
- View generated test code

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Launch the Gradio UI:**
   ```bash
   python gradio_app.py
   ```

3. **Access the interface:**
   - The app will open in your browser automatically
   - Default URL: http://localhost:7860

## Features

### 1. Load Swagger Specification

**Option 1: From URL**
- Enter the URL to your Swagger/OpenAPI specification
- Example: `https://petstore.swagger.io/v2/swagger.json`
- Click "Load from URL"

**Option 2: Upload File**
- Upload a JSON or YAML Swagger file
- Supports OpenAPI 3.x and Swagger 2.0
- Click "Load from File"

### 2. Authentication Support

- Check "API requires authentication" if your API uses Bearer token authentication
- The generated tests will use your existing `auth_helper.py` for authentication
- Make sure `config.py` has valid credentials configured

### 3. View Generated Tests

- Switch to "View Generated Tests" tab
- Review the auto-generated pytest test code
- Tests are saved as `test_generated_api.py` in your workspace

### 4. Run Tests

- Go to "Run Tests" tab
- Choose verbose or quiet mode
- Click "Run Tests" to execute all generated tests
- View results in real-time
- HTML reports are saved as `test_report_TIMESTAMP.html`

## Architecture

### Components

1. **swagger_parser.py**
   - Parses Swagger/OpenAPI specifications
   - Extracts endpoints, parameters, schemas
   - Supports both URL and file input
   - Handles OpenAPI 3.x and Swagger 2.0

2. **test_generator.py**
   - Generates pytest test cases from parsed Swagger data
   - Creates test classes grouped by tags
   - Handles authentication integration
   - Generates proper assertions and validations

3. **gradio_app.py**
   - Web UI built with Gradio
   - Provides intuitive interface for all operations
   - Real-time feedback and status updates
   - Integrated test execution

### Integration with Existing Code

The Gradio app integrates seamlessly with your existing test suite:
- Uses `auth_helper.py` for authentication
- Follows same patterns as `test_api_authentication.py`
- Compatible with existing `config.py` settings
- Generates standard pytest tests

## Usage Examples

### Example 1: Test Petstore API

1. Enter URL: `https://petstore.swagger.io/v2/swagger.json`
2. Uncheck "API requires authentication" (public API)
3. Click "Load from URL"
4. Review generated tests in "View Generated Tests" tab
5. Run tests in "Run Tests" tab

### Example 2: Test Your Private API

1. Upload your `swagger.json` or `swagger.yaml` file
2. Check "API requires authentication"
3. Ensure `auth_helper.py` and `config.py` are configured
4. Click "Load from File"
5. Review and run generated tests

## Generated Test Structure

The generated tests follow this structure:

```python
class TestTagName:
    """Test cases for TagName endpoints"""
    
    def test_endpoint_name(self, api_headers):
        """Test description from Swagger"""
        # Path parameters
        id = 1
        
        # Query parameters
        params = {
            "filter": "value"
        }
        
        # Request body
        data = {
            "name": "test_value"
        }
        
        # Make request
        response = requests.post(
            ENDPOINTS["endpoint_name"],
            params=params,
            json=data,
            headers=api_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Assertions
        assert response.status_code == 200
```

## Configuration

### Authentication Setup

If your API requires authentication, ensure `config.py` has:

```python
VALID_USERNAME = "your_username"
VALID_PASSWORD = "your_password"
```

And `auth_helper.py` is properly configured to obtain Bearer tokens.

### Custom Base URL

If the Swagger specification doesn't include the correct base URL:
1. Load the Swagger spec
2. Edit the generated `test_generated_api.py`
3. Update the `BASE_URL` constant

## Troubleshooting

### "Module not found" errors
```bash
pip install -r requirements.txt
```

### Port already in use
The app uses port 7860 by default. To use a different port, edit `gradio_app.py`:
```python
ui.launch(share=False, server_port=YOUR_PORT)
```

### Authentication failures
- Verify credentials in `config.py`
- Check that `auth_helper.py` is working: `pytest test_api_authentication.py`
- Ensure the API endpoint for authentication is correct

### Swagger parsing errors
- Verify your Swagger/OpenAPI file is valid
- Use online validators: https://editor.swagger.io/
- Check that the file format (JSON/YAML) is correct

## Supported Features

✅ OpenAPI 3.x and Swagger 2.0
✅ JSON and YAML formats
✅ URL and file upload
✅ GET, POST, PUT, PATCH, DELETE methods
✅ Path, query, and header parameters
✅ Request body schemas
✅ Authentication (Bearer token)
✅ Multiple endpoints and tags
✅ Test execution and reporting
✅ HTML report generation

## Limitations

- Complex schema references ($ref) may not be fully resolved
- File upload endpoints require manual testing
- OAuth flows other than Bearer token need manual configuration
- Response validation is basic (can be enhanced)

## Future Enhancements

- Support for more authentication types (OAuth2, API Key, etc.)
- Advanced response validation against schemas
- Data-driven testing with multiple test cases per endpoint
- Support for file upload/download endpoints
- Mock data generation from schemas
- CI/CD integration examples

## License

This tool is part of the EA API Test Suite project.
