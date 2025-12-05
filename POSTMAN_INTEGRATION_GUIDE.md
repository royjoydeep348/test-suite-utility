# Postman Collection Integration Guide

## 📮 Overview

The test suite now automatically generates Postman collections after test execution, allowing you to import and run tests in Postman with full authentication support.

## 🚀 How It Works

### Automatic Generation

When you run tests through the Gradio UI:

1. **Load Swagger** → Parse API specification
2. **Generate Tests** → Create pytest test cases  
3. **Run Tests** → Execute tests with pytest
4. **Generate Reports** → Create HTML test report **AND** Postman collection

### Generated Files

After running tests, you'll find:
- `test_report_TIMESTAMP.html` - HTML test report
- `postman_collection_TIMESTAMP.json` - Postman collection

## 📥 Importing into Postman

### Step 1: Locate the Collection
After running tests in Gradio, note the path shown:
```
Postman Collection: c:\python-workspace\test-suite\postman_collection_20251130_123456.json
```

### Step 2: Import into Postman
1. Open Postman
2. Click **File → Import** (or click Import button)
3. Select the `postman_collection_TIMESTAMP.json` file
4. Click **Import**

### Step 3: Configure Environment (Optional)
The collection includes a `base_url` variable. To customize:
1. Create a new environment in Postman
2. Add variable: `base_url` = `http://eaapi.somee.com` (or your API URL)
3. Select the environment before running requests

## 🔐 Authentication Setup

### Login Request (Run First!)

The collection includes a special **"Login (Run this first)"** request:

**Location:** Top of the collection

**What it does:**
- Sends POST request to `/api/Authenticate/Login`
- Credentials: `joydeep` / `123456`
- Extracts the token from response
- Automatically saves to `auth_token` variable

**How to run:**
1. Expand the collection in Postman
2. Find "Login (Run this first)" request
3. Click **Send**
4. Check the token is saved (View → Console → Variables)

### Authenticated Requests

All other requests automatically use the token:
- Header: `Authorization: Bearer {{auth_token}}`
- The token is automatically inserted from the variable
- No manual copying needed!

## 📋 Collection Structure

```
EA API Test Suite
├── Login (Run this first)          ← Authentication
├── Components
│   ├── POST /api/Components/SaveComponents
│   ├── PUT /api/Components/UpdateComponents
│   └── DELETE /api/Components/DeleteComponents
├── Products  
│   ├── GET /api/Products/GetAllProducts
│   ├── GET /api/Products/GetProductById
│   ├── POST /api/Products/SaveProducts
│   ├── PUT /api/Products/UpdateProducts
│   └── DELETE /api/Products/DeleteProducts
└── Authenticate
    └── POST /api/Authenticate/Login
```

## 🧪 Test Scripts

Each request includes automatic test scripts:

### Status Code Validation
```javascript
pm.test("Status code is 200", function () {
    pm.response.to.have.status(200);
});
```

### Response Body Validation
```javascript
pm.test("Response has body", function () {
    pm.response.to.be.json;
    pm.expect(pm.response.json()).to.not.be.empty;
});
```

### Response Time Validation
```javascript
pm.test("Response time is less than 500ms", function () {
    pm.expect(pm.response.responseTime).to.be.below(500);
});
```

## 🎯 Usage Workflow

### Quick Start
1. **Run Gradio UI** → `python gradio_app.py`
2. **Load Swagger** → Enter URL: `http://eaapi.somee.com/swagger/v1/swagger.json`
3. **Run Tests** → Click "Run Tests" button
4. **Import Collection** → Find Postman JSON in output, import to Postman
5. **Login** → Run "Login (Run this first)" request
6. **Test APIs** → Run any other request with auto-authentication

### Advanced: Manual Collection Editing

You can customize the generated collection:

**Add Variables:**
- Right-click collection → Edit → Variables
- Add: `username`, `password`, `custom_header`, etc.

**Modify Requests:**
- Edit request body with actual test data
- Add custom headers
- Modify test scripts
- Add pre-request scripts

**Organize Folders:**
- Drag requests into custom folders
- Create test scenarios
- Add documentation

## 🔧 Technical Details

### Collection Schema
- **Version:** Postman Collection v2.1.0
- **Format:** JSON
- **Encoding:** UTF-8

### Authentication Flow
1. Login request sends credentials
2. Response contains token in body
3. Test script extracts: `pm.collectionVariables.set("auth_token", token)`
4. All requests use: `Authorization: Bearer {{auth_token}}`

### Request Body Handling
- `GET` requests: No body
- `POST/PUT` requests: Example JSON bodies from Swagger schemas
- `DELETE` requests: Path parameters

### Base URL Configuration
- Default: `{{base_url}}` variable
- Can be overridden in environment
- Falls back to Swagger's server URL if not set

## 📝 Example: Testing Products API

### 1. Import Collection
```bash
# From Gradio output
Postman Collection: postman_collection_20251130_094530.json
```

### 2. Run Login
```http
POST {{base_url}}/api/Authenticate/Login
{
  "userName": "joydeep",
  "password": "123456"
}

Response: { "token": "eyJhbGciOi..." }
# Token auto-saved to {{auth_token}}
```

### 3. Test Get All Products
```http
GET {{base_url}}/api/Products/GetAllProducts
Authorization: Bearer {{auth_token}}

Response: 200 OK
[
  {
    "productId": 1,
    "productName": "Product 1",
    ...
  }
]
```

### 4. Test Create Product
```http
POST {{base_url}}/api/Products/SaveProducts
Authorization: Bearer {{auth_token}}
Content-Type: application/json

{
  "productName": "New Product",
  "description": "Test product",
  "price": 99.99
}

Response: 200 OK
```

## 🎨 Customization

### Modify Login Credentials
Edit `postman_generator.py`:
```python
def add_login_request(self, username: str = "your_user", password: str = "your_pass"):
```

### Change Authentication Type
Modify the `_generate_request()` method:
```python
# For API Key auth
"auth": {
    "type": "apikey",
    "apikey": [
        {"key": "x-api-key", "value": "{{api_key}}"}
    ]
}

# For Basic auth
"auth": {
    "type": "basic",
    "basic": [
        {"key": "username", "value": "{{username}}"},
        {"key": "password", "value": "{{password}}"}
    ]
}
```

### Add Custom Headers
Edit generated collection or modify `_generate_request()`:
```python
headers.append({
    "key": "X-Custom-Header",
    "value": "custom-value"
})
```

## 🐛 Troubleshooting

### Token Not Saved
- **Issue:** Requests fail with 401 Unauthorized
- **Solution:** Re-run "Login (Run this first)" request
- **Check:** View → Console, verify `auth_token` variable is set

### Base URL Not Working
- **Issue:** Requests fail with network error
- **Solution:** Create environment with `base_url` variable
- **Alternative:** Edit collection, replace `{{base_url}}` with actual URL

### Request Body Invalid
- **Issue:** 400 Bad Request errors
- **Solution:** Edit request body with valid test data
- **Note:** Generated bodies are examples from Swagger schemas

### Collection Not Generated
- **Issue:** No Postman JSON after running tests
- **Solution:** Check Gradio output for errors
- **Verify:** `postman_generator.py` exists and is imported

## 📚 Additional Resources

### Postman Documentation
- [Importing Collections](https://learning.postman.com/docs/getting-started/importing-and-exporting-data/)
- [Variables](https://learning.postman.com/docs/sending-requests/variables/)
- [Test Scripts](https://learning.postman.com/docs/writing-scripts/test-scripts/)
- [Authentication](https://learning.postman.com/docs/sending-requests/authorization/)

### Project Files
- `postman_generator.py` - Generator implementation
- `gradio_app.py` - UI integration
- `swagger_parser.py` - API spec parser
- `test_generator.py` - Pytest generator

---

**Generated:** 2024-11-30  
**Version:** 1.0  
**Author:** API Testing Suite
