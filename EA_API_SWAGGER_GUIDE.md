# EA API - Swagger URL Reference

## ✅ Correct URL for EA API

**Use this URL in Gradio UI:**
```
http://eaapi.somee.com/swagger/v1/swagger.json
```

## ❌ Common Mistake

**DON'T use the Swagger UI page URL:**
```
http://eaapi.somee.com/swagger/index.html  ❌
```

This is an HTML page, not the JSON specification file.

## 🎯 Quick Test

Successfully parsed EA API Swagger:
- **API Title**: GraphQLProductApp
- **Version**: v1
- **Total Endpoints**: 13
- **Authentication**: apiKey (Bearer token)

### Endpoints Found:

**Authenticate (2 endpoints):**
- POST /api/Authenticate/Login
- GET /api/Authenticate/Get

**Components (4 endpoints):**
- GET /Components/GetComponentByProductId/{id}
- GET /Components/GetComponentsByProductId/{id}
- POST /Components/CreateComponent
- GET /Components/GetAllComponents

**Product (7 endpoints):**
- GET /Product/GetProductById/{id}
- GET /Product/GetProductByIdAndName
- GET /Product/GetProductByName/{name}
- GET /Product/GetProducts
- POST /Product/Create
- POST /Product
- GET /Product/{filename}

## 🚀 Using in Gradio

1. Start Gradio:
   ```bash
   python gradio_app.py
   ```

2. In the UI:
   - Enter URL: `http://eaapi.somee.com/swagger/v1/swagger.json`
   - **Check** "API requires authentication"
   - Click "Load from URL"

3. Generated test file: `test_ea_api_generated.py`
   - 13 test cases created
   - Authentication integrated
   - All endpoints covered

## 🔍 Finding Swagger URLs

If you only have the Swagger UI page URL, use the helper script:

```bash
python find_swagger_url.py http://eaapi.somee.com/swagger/index.html
```

This will automatically find and test potential Swagger JSON URLs.

## 📝 Manual Method

1. Open Swagger UI page in browser
2. Press F12 to open Developer Tools
3. Go to Network tab
4. Refresh the page
5. Look for request to `swagger.json`
6. Copy that URL

## ✅ Verification

Test the URL works:
```bash
python test_ea_api_swagger.py
```

This will:
- Load the Swagger spec
- Display API information
- Generate test cases
- Show endpoint summary

## 🎉 Result

Successfully generated pytest tests for all 13 EA API endpoints with:
- ✅ Proper authentication headers
- ✅ Path and query parameters
- ✅ Request body handling
- ✅ Response validation
- ✅ Grouped by categories

All tests integrate with your existing `auth_helper.py` and `config.py`!
