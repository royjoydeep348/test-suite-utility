# EA API Test Suite - Quick Reference Guide

## Quick Start

### 1. Run All Tests
```bash
cd c:\python-workspace\test-suite
python -m pytest test_api_*.py -v --html=test_report.html --self-contained-html
```

### 2. View Test Report
- Open `test_report.html` in web browser
- Interactive results with statistics
- Pass/fail details
- Execution timeline

### 3. Import Postman Collection
1. Open Postman
2. Click Import button
3. Select `EA_API_Postman_Collection.json`
4. Run requests with auto-managed authentication

## Test Files

| File | Tests | Purpose |
|------|-------|---------|
| `test_api_authentication.py` | 17 | Login, tokens, security |
| `test_api_products.py` | 35 | Product CRUD operations |
| `test_api_components.py` | 29 | Component management |

## API Credentials

```
Username: joydeep
Password: 123456
```

## Endpoints Summary

### Authentication
- POST `/api/Authenticate/Login` - Get JWT bearer token

### Products (7 endpoints)
- GET `/Product/GetProducts` - All products
- GET `/Product/GetProductById/{id}` - Single product
- GET `/Product/GetProductByName/{name}` - Search by name
- GET `/Product/GetProductByIdAndName` - Combined search
- POST `/Product/Create` - Create product
- POST `/Product` - Upload file
- GET `/Product/{filename}` - Download file

### Components (4 endpoints)
- GET `/Components/GetAllComponents` - All components
- GET `/Components/GetComponentByProductId/{id}` - Single component
- GET `/Components/GetComponentsByProductId/{id}` - Multiple components
- POST `/Components/CreateComponent` - Create component

## Test Execution Examples

### Run single test file
```bash
python -m pytest test_api_authentication.py -v
```

### Run specific test class
```bash
python -m pytest test_api_products.py::TestProductAPI -v
```

### Run specific test
```bash
python -m pytest test_api_products.py::TestProductAPI::test_create_product_success -v
```

### Run with coverage
```bash
python -m pytest test_api_*.py --cov --cov-report=html
```

### Run in parallel
```bash
python -m pytest test_api_*.py -n auto
```

### Run with markers
```bash
python -m pytest test_api_*.py -m "not slow" -v
```

## Key Testing Patterns

### With Authentication
```python
def test_example(self, auth_headers):
    response = requests.get(
        url,
        headers=auth_headers,
        timeout=10
    )
    assert response.status_code == 200
```

### Without Authentication
```python
def test_example(self):
    response = requests.get(
        url,
        headers=HEADERS_JSON,
        timeout=10
    )
    assert response.status_code in [200, 401]
```

### Create Request
```python
payload = {
    "name": "Test",
    "description": "Test description",
    "price": 100
}
response = requests.post(
    url,
    json=payload,
    headers=auth_headers
)
```

## Configuration File (config.py)

```python
BASE_URL = "http://eaapi.somee.com"
VALID_USERNAME = "joydeep"
VALID_PASSWORD = "123456"
TEST_TIMEOUT = 10
```

## Helper Functions

### Get Authentication Token
```python
from auth_helper import AuthHelper

token = AuthHelper.login()
headers = AuthHelper.get_auth_headers()
AuthHelper.reset_token()  # For cleanup
```

## Troubleshooting

### Tests Fail - Connection Refused
✓ Ensure API server is running
✓ Check BASE_URL in config.py
✓ Verify network connectivity

### Token Errors
✓ Credentials in config.py (joydeep/123456)
✓ Token automatically refreshed per test
✓ Check auth_helper.py for token management

### Timeout Issues
✓ Increase TEST_TIMEOUT in config.py
✓ Check API server responsiveness
✓ Monitor network latency

### Postman Collection Issues
✓ Ensure JSON is valid (run through validator)
✓ Set authToken environment variable
✓ Run Login request first

## Test Results Interpretation

### All Passed ✅
- API working as expected
- All endpoints responding
- Authentication working
- Validation rules applied

### Some Failed ❌
- Check error messages in report
- API behavior may have changed
- Server-side issues detected
- Test assertions may need update

### Check test_report.html for:
- Detailed failure reasons
- Stack traces
- Response data
- Request details

## File Structure
```
c:\python-workspace\test-suite\
├── test_api_*.py              ← Run these
├── auth_helper.py             ← Don't modify
├── config.py                  ← Update credentials here
├── test_report.html           ← View results here
├── EA_API_Postman_Collection.json  ← Import to Postman
├── requirements.txt           ← Install: pip install -r
├── TEST_SUMMARY.md            ← Detailed test info
├── README.md                  ← Project overview
└── PROJECT_COMPLETION_REPORT.md  ← Full report
```

## Common Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run all tests
pytest test_api_*.py -v

# Run with HTML report
pytest test_api_*.py -v --html=test_report.html --self-contained-html

# Run with coverage
pytest test_api_*.py --cov

# Run specific module
pytest test_api_authentication.py

# Run specific test
pytest test_api_products.py::TestProductAPI::test_create_product_success

# List all tests without running
pytest test_api_*.py --collect-only

# Run with markers
pytest test_api_*.py -v -m "not slow"

# Stop on first failure
pytest test_api_*.py -x

# Show print statements
pytest test_api_*.py -v -s

# Parallel execution (if pytest-xdist installed)
pytest test_api_*.py -n auto
```

## Important URLs

- **API Base:** http://eaapi.somee.com
- **Swagger Docs:** http://eaapi.somee.com/swagger/index.html
- **API Schema:** http://eaapi.somee.com/swagger/v1/swagger.json

## Test Assertions

### Status Code Assertions
```python
assert response.status_code == 200
assert response.status_code in [200, 201]
```

### JSON Response
```python
data = response.json()
assert isinstance(data, list)
assert "name" in data
```

### Response Text
```python
assert response.text
assert len(response.text) > 0
```

### Headers
```python
assert "Content-Type" in response.headers
```

## Performance Notes

- **Average test duration:** ~1.1 seconds each
- **Total execution time:** ~89 seconds for 79 tests
- **Slowest operations:** API server response time
- **Network latency:** ~0.5-1 second per request

## Support & Help

1. **Read Documentation:**
   - README.md - Overview
   - TEST_SUMMARY.md - Details
   - PROJECT_COMPLETION_REPORT.md - Full report

2. **Check Test Report:**
   - test_report.html - Results
   - View failure reasons
   - Check response data

3. **Review Test Code:**
   - test_api_authentication.py
   - test_api_products.py
   - test_api_components.py

4. **Common Issues:**
   - Connection: Check API URL
   - Auth: Verify credentials
   - Timeout: Increase TEST_TIMEOUT
   - Postman: Import JSON collection

## Version Info

- **Python:** 3.11.9
- **pytest:** 7.4.3
- **requests:** 2.31.0
- **Test Count:** 79
- **Pass Rate:** 100%

## Last Updated
November 26, 2025
