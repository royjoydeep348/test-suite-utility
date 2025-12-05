"""
Auto-generated API Tests from Swagger/OpenAPI Specification
Generated: 2025-11-30 09:11:43

API Information:
- Title: GraphQLProductApp
- Version: v1
- Description: N/A
- Base URL: 
- Total Endpoints: 13
- Authentication: apiKey

IMPORTANT: Run these tests using pytest, not directly with Python:
    pytest test-suite/test_generated_api.py -v
    
Or from the Gradio UI "Run Tests" tab.
"""

import pytest
import requests
import json
from typing import Dict, Any


# Configuration
BASE_URL = "http://eaapi.somee.com"  # TODO: Update this with your API base URL
TEST_TIMEOUT = 10
HEADERS_JSON = {"Content-Type": "application/json"}

# Endpoints
ENDPOINTS = {
    "post_api_authenticate_login": "http://eaapi.somee.com/api/Authenticate/Login",
    "get_api_authenticate_get": "http://eaapi.somee.com/api/Authenticate/Get",
    "get_components_getcomponentbyproductid": "http://eaapi.somee.com/Components/GetComponentByProductId/{id}",
    "get_components_getcomponentsbyproductid": "http://eaapi.somee.com/Components/GetComponentsByProductId/{id}",
    "post_components_createcomponent": "http://eaapi.somee.com/Components/CreateComponent",
    "get_components_getallcomponents": "http://eaapi.somee.com/Components/GetAllComponents",
    "get_product_getproductbyid": "http://eaapi.somee.com/Product/GetProductById/{id}",
    "get_product_getproductbyidandname": "http://eaapi.somee.com/Product/GetProductByIdAndName",
    "get_product_getproductbyname": "http://eaapi.somee.com/Product/GetProductByName/{name}",
    "get_product_getproducts": "http://eaapi.somee.com/Product/GetProducts",
    "post_product_create": "http://eaapi.somee.com/Product/Create",
    "post_product": "http://eaapi.somee.com/Product",
    "myfile": "http://eaapi.somee.com/Product/{filename}",
}


@pytest.fixture(scope="session")
def auth_token():
    """Get authentication token for the session"""
    login_url = f"{BASE_URL}/api/Authenticate/Login"
    login_data = {
        "userName": "joydeep",
        "password": "123456"
    }
    
    try:
        response = requests.post(login_url, json=login_data, headers=HEADERS_JSON, timeout=TEST_TIMEOUT)
        if response.status_code == 200:
            # Try to extract token from response
            try:
                data = response.json()
                token = data.get("token", response.text.strip('"'))
            except:
                token = response.text.strip('"')
            return token
        else:
            pytest.fail(f"Authentication failed: {response.status_code} - {response.text}")
    except Exception as e:
        pytest.fail(f"Authentication error: {str(e)}")


@pytest.fixture
def auth_headers(auth_token):
    """Get headers with authentication token"""
    headers = HEADERS_JSON.copy()
    headers["Authorization"] = f"Bearer {auth_token}"
    return headers


class TestAuthenticate:
    """Test cases for Authenticate endpoints"""
    
    def test_post_api_authenticate_login(self, auth_headers):
        """Test POST /api/Authenticate/Login (Positive Test)"""
        # Request body
        data = {
        }
        
        response = requests.post(
            ENDPOINTS["post_api_authenticate_login"],
            json=data,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Assertions
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        # Validate response
        if response.status_code in [200, 201]:
            if "application/json" in response.headers.get("Content-Type", ""):
                try:
                    response_data = response.json()
                    assert response_data is not None
                except json.JSONDecodeError:
                    pass  # Non-JSON response is acceptable
    
    def test_post_api_authenticate_login_without_auth(self):
        """Test POST /api/Authenticate/Login without authentication - should fail"""
        
        response = requests.post(
            ENDPOINTS["post_api_authenticate_login"],
            headers=HEADERS_JSON,
            timeout=TEST_TIMEOUT
        )
        
        # Should return 401 Unauthorized
        assert response.status_code in [401, 403], f"Expected 401/403, got {response.status_code}"
    
    def test_get_api_authenticate_get(self, auth_headers):
        """Test GET /api/Authenticate/Get (Positive Test)"""
        
        response = requests.get(
            ENDPOINTS["get_api_authenticate_get"],
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Assertions
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        # Validate response
        if response.status_code in [200, 201]:
            if "application/json" in response.headers.get("Content-Type", ""):
                try:
                    response_data = response.json()
                    assert response_data is not None
                except json.JSONDecodeError:
                    pass  # Non-JSON response is acceptable
    
    def test_get_api_authenticate_get_without_auth(self):
        """Test GET /api/Authenticate/Get without authentication - should fail"""
        
        response = requests.get(
            ENDPOINTS["get_api_authenticate_get"],
            headers=HEADERS_JSON,
            timeout=TEST_TIMEOUT
        )
        
        # Should return 401 Unauthorized
        assert response.status_code in [401, 403], f"Expected 401/403, got {response.status_code}"
    

class TestComponents:
    """Test cases for Components endpoints"""
    
    def test_get_components_getcomponentbyproductid(self, auth_headers):
        """Test GET /Components/GetComponentByProductId/{id} (Positive Test)"""
        # Path parameters
        id = 1
        
        response = requests.get(
            ENDPOINTS["get_components_getcomponentbyproductid"],
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Assertions
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        # Validate response
        if response.status_code in [200, 201]:
            if "application/json" in response.headers.get("Content-Type", ""):
                try:
                    response_data = response.json()
                    assert response_data is not None
                except json.JSONDecodeError:
                    pass  # Non-JSON response is acceptable
    
    def test_get_components_getcomponentbyproductid_without_auth(self):
        """Test GET /Components/GetComponentByProductId/{id} without authentication - should fail"""
        # Path parameters
        id = 1
        
        response = requests.get(
            ENDPOINTS["get_components_getcomponentbyproductid"],
            headers=HEADERS_JSON,
            timeout=TEST_TIMEOUT
        )
        
        # Should return 401 Unauthorized
        assert response.status_code in [401, 403], f"Expected 401/403, got {response.status_code}"
    
    def test_get_components_getcomponentbyproductid_invalid_params(self, auth_headers):
        """Test GET /Components/GetComponentByProductId/{id} with invalid parameters"""
        # Invalid path parameters
        id = "invalid_value"
        
        response = requests.get(
            ENDPOINTS["get_components_getcomponentbyproductid"],
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Should return error status
        assert response.status_code in [400, 404, 422], f"Expected error status, got {response.status_code}"
    
    def test_get_components_getcomponentsbyproductid(self, auth_headers):
        """Test GET /Components/GetComponentsByProductId/{id} (Positive Test)"""
        # Path parameters
        id = 1
        
        response = requests.get(
            ENDPOINTS["get_components_getcomponentsbyproductid"],
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Assertions
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        # Validate response
        if response.status_code in [200, 201]:
            if "application/json" in response.headers.get("Content-Type", ""):
                try:
                    response_data = response.json()
                    assert response_data is not None
                except json.JSONDecodeError:
                    pass  # Non-JSON response is acceptable
    
    def test_get_components_getcomponentsbyproductid_without_auth(self):
        """Test GET /Components/GetComponentsByProductId/{id} without authentication - should fail"""
        # Path parameters
        id = 1
        
        response = requests.get(
            ENDPOINTS["get_components_getcomponentsbyproductid"],
            headers=HEADERS_JSON,
            timeout=TEST_TIMEOUT
        )
        
        # Should return 401 Unauthorized
        assert response.status_code in [401, 403], f"Expected 401/403, got {response.status_code}"
    
    def test_get_components_getcomponentsbyproductid_invalid_params(self, auth_headers):
        """Test GET /Components/GetComponentsByProductId/{id} with invalid parameters"""
        # Invalid path parameters
        id = "invalid_value"
        
        response = requests.get(
            ENDPOINTS["get_components_getcomponentsbyproductid"],
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Should return error status
        assert response.status_code in [400, 404, 422], f"Expected error status, got {response.status_code}"
    
    def test_post_components_createcomponent(self, auth_headers):
        """Test POST /Components/CreateComponent (Positive Test)"""
        # Request body
        data = {
        }
        
        response = requests.post(
            ENDPOINTS["post_components_createcomponent"],
            json=data,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Assertions
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        # Validate response
        if response.status_code in [200, 201]:
            if "application/json" in response.headers.get("Content-Type", ""):
                try:
                    response_data = response.json()
                    assert response_data is not None
                except json.JSONDecodeError:
                    pass  # Non-JSON response is acceptable
    
    def test_post_components_createcomponent_without_auth(self):
        """Test POST /Components/CreateComponent without authentication - should fail"""
        
        response = requests.post(
            ENDPOINTS["post_components_createcomponent"],
            headers=HEADERS_JSON,
            timeout=TEST_TIMEOUT
        )
        
        # Should return 401 Unauthorized
        assert response.status_code in [401, 403], f"Expected 401/403, got {response.status_code}"
    
    def test_get_components_getallcomponents(self, auth_headers):
        """Test GET /Components/GetAllComponents (Positive Test)"""
        
        response = requests.get(
            ENDPOINTS["get_components_getallcomponents"],
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Assertions
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        # Validate response
        if response.status_code in [200, 201]:
            if "application/json" in response.headers.get("Content-Type", ""):
                try:
                    response_data = response.json()
                    assert response_data is not None
                except json.JSONDecodeError:
                    pass  # Non-JSON response is acceptable
    
    def test_get_components_getallcomponents_without_auth(self):
        """Test GET /Components/GetAllComponents without authentication - should fail"""
        
        response = requests.get(
            ENDPOINTS["get_components_getallcomponents"],
            headers=HEADERS_JSON,
            timeout=TEST_TIMEOUT
        )
        
        # Should return 401 Unauthorized
        assert response.status_code in [401, 403], f"Expected 401/403, got {response.status_code}"
    

class TestProduct:
    """Test cases for Product endpoints"""
    
    def test_get_product_getproductbyid(self, auth_headers):
        """Test GET /Product/GetProductById/{id} (Positive Test)"""
        # Path parameters
        id = 1
        
        response = requests.get(
            ENDPOINTS["get_product_getproductbyid"],
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Assertions
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        # Validate response
        if response.status_code in [200, 201]:
            if "application/json" in response.headers.get("Content-Type", ""):
                try:
                    response_data = response.json()
                    assert response_data is not None
                except json.JSONDecodeError:
                    pass  # Non-JSON response is acceptable
    
    def test_get_product_getproductbyid_without_auth(self):
        """Test GET /Product/GetProductById/{id} without authentication - should fail"""
        # Path parameters
        id = 1
        
        response = requests.get(
            ENDPOINTS["get_product_getproductbyid"],
            headers=HEADERS_JSON,
            timeout=TEST_TIMEOUT
        )
        
        # Should return 401 Unauthorized
        assert response.status_code in [401, 403], f"Expected 401/403, got {response.status_code}"
    
    def test_get_product_getproductbyid_invalid_params(self, auth_headers):
        """Test GET /Product/GetProductById/{id} with invalid parameters"""
        # Invalid path parameters
        id = "invalid_value"
        
        response = requests.get(
            ENDPOINTS["get_product_getproductbyid"],
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Should return error status
        assert response.status_code in [400, 404, 422], f"Expected error status, got {response.status_code}"
    
    def test_get_product_getproductbyidandname(self, auth_headers):
        """Test GET /Product/GetProductByIdAndName (Positive Test)"""
        # Query parameters
        params = {
            "Name": "test_value",
        }
        
        response = requests.get(
            ENDPOINTS["get_product_getproductbyidandname"],
            params=params,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Assertions
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        # Validate response
        if response.status_code in [200, 201]:
            if "application/json" in response.headers.get("Content-Type", ""):
                try:
                    response_data = response.json()
                    assert response_data is not None
                except json.JSONDecodeError:
                    pass  # Non-JSON response is acceptable
    
    def test_get_product_getproductbyidandname_without_auth(self):
        """Test GET /Product/GetProductByIdAndName without authentication - should fail"""
        
        response = requests.get(
            ENDPOINTS["get_product_getproductbyidandname"],
            headers=HEADERS_JSON,
            timeout=TEST_TIMEOUT
        )
        
        # Should return 401 Unauthorized
        assert response.status_code in [401, 403], f"Expected 401/403, got {response.status_code}"
    
    def test_get_product_getproductbyidandname_invalid_params(self, auth_headers):
        """Test GET /Product/GetProductByIdAndName with invalid parameters"""
        
        response = requests.get(
            ENDPOINTS["get_product_getproductbyidandname"],
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Should return error status
        assert response.status_code in [400, 404, 422], f"Expected error status, got {response.status_code}"
    
    def test_get_product_getproductbyname(self, auth_headers):
        """Test GET /Product/GetProductByName/{name} (Positive Test)"""
        # Path parameters
        name = "test_value"
        
        response = requests.get(
            ENDPOINTS["get_product_getproductbyname"],
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Assertions
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        # Validate response
        if response.status_code in [200, 201]:
            if "application/json" in response.headers.get("Content-Type", ""):
                try:
                    response_data = response.json()
                    assert response_data is not None
                except json.JSONDecodeError:
                    pass  # Non-JSON response is acceptable
    
    def test_get_product_getproductbyname_without_auth(self):
        """Test GET /Product/GetProductByName/{name} without authentication - should fail"""
        # Path parameters
        name = "test_value"
        
        response = requests.get(
            ENDPOINTS["get_product_getproductbyname"],
            headers=HEADERS_JSON,
            timeout=TEST_TIMEOUT
        )
        
        # Should return 401 Unauthorized
        assert response.status_code in [401, 403], f"Expected 401/403, got {response.status_code}"
    
    def test_get_product_getproductbyname_invalid_params(self, auth_headers):
        """Test GET /Product/GetProductByName/{name} with invalid parameters"""
        # Invalid path parameters
        name = "invalid_value"
        
        response = requests.get(
            ENDPOINTS["get_product_getproductbyname"],
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Should return error status
        assert response.status_code in [400, 404, 422], f"Expected error status, got {response.status_code}"
    
    def test_get_product_getproducts(self, auth_headers):
        """Test GET /Product/GetProducts (Positive Test)"""
        
        response = requests.get(
            ENDPOINTS["get_product_getproducts"],
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Assertions
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        # Validate response
        if response.status_code in [200, 201]:
            if "application/json" in response.headers.get("Content-Type", ""):
                try:
                    response_data = response.json()
                    assert response_data is not None
                except json.JSONDecodeError:
                    pass  # Non-JSON response is acceptable
    
    def test_get_product_getproducts_without_auth(self):
        """Test GET /Product/GetProducts without authentication - should fail"""
        
        response = requests.get(
            ENDPOINTS["get_product_getproducts"],
            headers=HEADERS_JSON,
            timeout=TEST_TIMEOUT
        )
        
        # Should return 401 Unauthorized
        assert response.status_code in [401, 403], f"Expected 401/403, got {response.status_code}"
    
    def test_post_product_create(self, auth_headers):
        """Test POST /Product/Create (Positive Test)"""
        # Request body
        data = {
        }
        
        response = requests.post(
            ENDPOINTS["post_product_create"],
            json=data,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Assertions
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        # Validate response
        if response.status_code in [200, 201]:
            if "application/json" in response.headers.get("Content-Type", ""):
                try:
                    response_data = response.json()
                    assert response_data is not None
                except json.JSONDecodeError:
                    pass  # Non-JSON response is acceptable
    
    def test_post_product_create_without_auth(self):
        """Test POST /Product/Create without authentication - should fail"""
        
        response = requests.post(
            ENDPOINTS["post_product_create"],
            headers=HEADERS_JSON,
            timeout=TEST_TIMEOUT
        )
        
        # Should return 401 Unauthorized
        assert response.status_code in [401, 403], f"Expected 401/403, got {response.status_code}"
    
    def test_post_product(self, auth_headers):
        """Test POST /Product (Positive Test)"""
        # Request body
        data = {
        }
        
        response = requests.post(
            ENDPOINTS["post_product"],
            json=data,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Assertions
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        # Validate response
        if response.status_code in [200, 201]:
            if "application/json" in response.headers.get("Content-Type", ""):
                try:
                    response_data = response.json()
                    assert response_data is not None
                except json.JSONDecodeError:
                    pass  # Non-JSON response is acceptable
    
    def test_post_product_without_auth(self):
        """Test POST /Product without authentication - should fail"""
        
        response = requests.post(
            ENDPOINTS["post_product"],
            headers=HEADERS_JSON,
            timeout=TEST_TIMEOUT
        )
        
        # Should return 401 Unauthorized
        assert response.status_code in [401, 403], f"Expected 401/403, got {response.status_code}"
    
    def test_myfile(self, auth_headers):
        """Test GET /Product/{filename} (Positive Test)"""
        # Path parameters
        filename = "test_value"
        
        response = requests.get(
            ENDPOINTS["myfile"],
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Assertions
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        
        # Validate response
        if response.status_code in [200, 201]:
            if "application/json" in response.headers.get("Content-Type", ""):
                try:
                    response_data = response.json()
                    assert response_data is not None
                except json.JSONDecodeError:
                    pass  # Non-JSON response is acceptable
    
    def test_myfile_without_auth(self):
        """Test GET /Product/{filename} without authentication - should fail"""
        # Path parameters
        filename = "test_value"
        
        response = requests.get(
            ENDPOINTS["myfile"],
            headers=HEADERS_JSON,
            timeout=TEST_TIMEOUT
        )
        
        # Should return 401 Unauthorized
        assert response.status_code in [401, 403], f"Expected 401/403, got {response.status_code}"
    
    def test_myfile_invalid_params(self, auth_headers):
        """Test GET /Product/{filename} with invalid parameters"""
        # Invalid path parameters
        filename = "invalid_value"
        
        response = requests.get(
            ENDPOINTS["myfile"],
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Should return error status
        assert response.status_code in [400, 404, 422], f"Expected error status, got {response.status_code}"
    
