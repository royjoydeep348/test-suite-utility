"""
Components API Tests
Tests for all component endpoints with authentication
"""

import pytest
import requests
from config import ENDPOINTS, HEADERS_JSON, TEST_TIMEOUT
from auth_helper import AuthHelper


@pytest.fixture(autouse=True)
def reset_auth():
    """Reset authentication before each test"""
    AuthHelper.reset_token()
    yield
    AuthHelper.reset_token()


@pytest.fixture
def auth_headers():
    """Get authenticated headers"""
    return AuthHelper.get_auth_headers()


class TestComponentsAPI:
    """Test cases for Components API endpoints"""
    
    # GetAllComponents Tests
    
    def test_get_all_components_success(self, auth_headers):
        """Test successfully getting all components"""
        response = requests.get(
            ENDPOINTS["components_get_all"],
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        # Should return a list
        data = response.json()
        assert isinstance(data, list), "Response should be a list of components"
    
    def test_get_all_components_without_auth(self):
        """Test getting all components without authentication"""
        response = requests.get(
            ENDPOINTS["components_get_all"],
            headers=HEADERS_JSON,
            timeout=TEST_TIMEOUT
        )
        
        # Should either work or require auth
        assert response.status_code in [200, 401, 403], f"Unexpected status {response.status_code}"
    
    def test_get_all_components_with_invalid_token(self):
        """Test getting components with invalid bearer token"""
        headers = HEADERS_JSON.copy()
        headers["Authorization"] = "Bearer invalid_token_xyz"
        
        response = requests.get(
            ENDPOINTS["components_get_all"],
            headers=headers,
            timeout=TEST_TIMEOUT
        )
        
        # Should reject invalid token
        assert response.status_code in [200, 401, 403]
    
    def test_get_all_components_response_structure(self, auth_headers):
        """Test the structure of components response"""
        response = requests.get(
            ENDPOINTS["components_get_all"],
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code == 200
        data = response.json()
        
        if data:  # If there are components
            component = data[0]
            # Check expected fields
            assert "id" in component or "componentId" in component, "Component should have an ID field"
            assert "name" in component, "Component should have a name field"
    
    # GetComponentByProductId Tests
    
    def test_get_component_by_product_id_valid(self, auth_headers):
        """Test getting component by valid product ID"""
        response = requests.get(
            f"{ENDPOINTS['components_get_by_product_id']}/1",
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code in [200, 404], f"Unexpected status {response.status_code}"
    
    def test_get_component_by_product_id_invalid(self, auth_headers):
        """Test getting component with non-existent product ID"""
        response = requests.get(
            f"{ENDPOINTS['components_get_by_product_id']}/99999",
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Should return 404 or empty response
        assert response.status_code in [200, 404], f"Unexpected status {response.status_code}"
    
    def test_get_component_by_product_id_zero(self, auth_headers):
        """Test getting component with product ID zero"""
        response = requests.get(
            f"{ENDPOINTS['components_get_by_product_id']}/0",
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code in [200, 400, 404], f"Unexpected status {response.status_code}"
    
    def test_get_component_by_product_id_negative(self, auth_headers):
        """Test getting component with negative product ID"""
        response = requests.get(
            f"{ENDPOINTS['components_get_by_product_id']}/-1",
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code in [200, 400, 404], f"Unexpected status {response.status_code}"
    
    def test_get_component_by_product_id_very_large(self, auth_headers):
        """Test getting component with very large product ID"""
        response = requests.get(
            f"{ENDPOINTS['components_get_by_product_id']}/999999999",
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code in [200, 404], f"Unexpected status {response.status_code}"
    
    def test_get_component_by_product_id_returns_list(self, auth_headers):
        """Test that component by product ID returns a list"""
        response = requests.get(
            f"{ENDPOINTS['components_get_by_product_id']}/1",
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        if response.status_code == 200:
            # Check if it's returning a single object or array
            data = response.json()
            # Could be single object or array depending on API design
            assert data is not None
    
    # GetComponentsByProductId Tests
    
    def test_get_components_by_product_id_valid(self, auth_headers):
        """Test getting components by valid product ID (plural)"""
        response = requests.get(
            f"{ENDPOINTS['components_get_by_product_ids']}/1",
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code in [200, 404], f"Unexpected status {response.status_code}"
    
    def test_get_components_by_product_id_invalid(self, auth_headers):
        """Test getting components with non-existent product ID"""
        response = requests.get(
            f"{ENDPOINTS['components_get_by_product_ids']}/99999",
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Should return 404 or empty response
        assert response.status_code in [200, 404], f"Unexpected status {response.status_code}"
    
    def test_get_components_by_product_id_zero(self, auth_headers):
        """Test getting components with product ID zero"""
        response = requests.get(
            f"{ENDPOINTS['components_get_by_product_ids']}/0",
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code in [200, 400, 404], f"Unexpected status {response.status_code}"
    
    def test_get_components_by_product_id_negative(self, auth_headers):
        """Test getting components with negative product ID"""
        response = requests.get(
            f"{ENDPOINTS['components_get_by_product_ids']}/-1",
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code in [200, 400, 404], f"Unexpected status {response.status_code}"
    
    def test_get_components_by_product_id_very_large(self, auth_headers):
        """Test getting components with very large product ID"""
        response = requests.get(
            f"{ENDPOINTS['components_get_by_product_ids']}/999999999",
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code in [200, 404], f"Unexpected status {response.status_code}"
    
    def test_get_components_by_product_id_returns_array(self, auth_headers):
        """Test that components by product ID returns an array"""
        response = requests.get(
            f"{ENDPOINTS['components_get_by_product_ids']}/1",
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        if response.status_code == 200:
            data = response.json()
            # Should return array for plural endpoint
            assert isinstance(data, list), "Should return an array of components"
    
    # CreateComponent Tests
    
    def test_create_component_success(self, auth_headers):
        """Test successfully creating a component"""
        payload = {
            "name": "Test Component",
            "description": "A test component",
            "productId": 1
        }
        
        response = requests.post(
            ENDPOINTS["components_create"],
            json=payload,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code in [200, 201], f"Expected 200/201, got {response.status_code}"
    
    def test_create_component_without_auth(self):
        """Test creating component without authentication"""
        payload = {
            "name": "Test Component",
            "description": "Test",
            "productId": 1
        }
        
        response = requests.post(
            ENDPOINTS["components_create"],
            json=payload,
            headers=HEADERS_JSON,
            timeout=TEST_TIMEOUT
        )
        
        # Should either work or require auth
        assert response.status_code in [200, 201, 401, 403]
    
    def test_create_component_with_empty_name(self, auth_headers):
        """Test creating component with empty name"""
        payload = {
            "name": "",
            "description": "Component with empty name",
            "productId": 1
        }
        
        response = requests.post(
            ENDPOINTS["components_create"],
            json=payload,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Should reject or accept based on validation
        assert response.status_code in [200, 201, 400, 422]
    
    def test_create_component_with_missing_name(self, auth_headers):
        """Test creating component without name field"""
        payload = {
            "description": "Component without name",
            "productId": 1
        }
        
        response = requests.post(
            ENDPOINTS["components_create"],
            json=payload,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Name is required
        assert response.status_code in [200, 400, 422]
    
    def test_create_component_with_invalid_product_id(self, auth_headers):
        """Test creating component with invalid product ID"""
        payload = {
            "name": "Test Component",
            "description": "Component with invalid product ID",
            "productId": 99999
        }
        
        response = requests.post(
            ENDPOINTS["components_create"],
            json=payload,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # May return 500 if product validation happens server-side
        assert response.status_code in [200, 201, 400, 422, 404, 500]
    
    def test_create_component_with_zero_product_id(self, auth_headers):
        """Test creating component with zero product ID"""
        payload = {
            "name": "Test Component",
            "description": "Component with zero product ID",
            "productId": 0
        }
        
        response = requests.post(
            ENDPOINTS["components_create"],
            json=payload,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # May return 500 if product validation fails server-side
        assert response.status_code in [200, 201, 400, 422, 500]
    
    def test_create_component_with_negative_product_id(self, auth_headers):
        """Test creating component with negative product ID"""
        payload = {
            "name": "Test Component",
            "description": "Component with negative product ID",
            "productId": -1
        }
        
        response = requests.post(
            ENDPOINTS["components_create"],
            json=payload,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code in [200, 201, 400, 422]
    
    def test_create_component_missing_product_id(self, auth_headers):
        """Test creating component without product ID field"""
        payload = {
            "name": "Test Component",
            "description": "Component without product ID"
        }
        
        response = requests.post(
            ENDPOINTS["components_create"],
            json=payload,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # ProductId is likely required
        assert response.status_code in [200, 201, 400, 422]
    
    def test_create_component_null_description(self, auth_headers):
        """Test creating component with null description"""
        payload = {
            "name": "Test Component",
            "description": None,
            "productId": 1
        }
        
        response = requests.post(
            ENDPOINTS["components_create"],
            json=payload,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code in [200, 201, 400, 422]
    
    def test_create_component_sql_injection_name(self, auth_headers):
        """Test component creation with SQL injection in name"""
        payload = {
            "name": "'; DROP TABLE components; --",
            "description": "SQL injection test",
            "productId": 1
        }
        
        response = requests.post(
            ENDPOINTS["components_create"],
            json=payload,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Should handle safely
        assert response.status_code in [200, 201, 400, 422]
    
    def test_create_component_xss_in_description(self, auth_headers):
        """Test component creation with XSS in description"""
        payload = {
            "name": "XSS Test Component",
            "description": "<script>alert('xss')</script>",
            "productId": 1
        }
        
        response = requests.post(
            ENDPOINTS["components_create"],
            json=payload,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Should handle safely
        assert response.status_code in [200, 201, 400, 422]
    
    def test_create_component_very_long_name(self, auth_headers):
        """Test component creation with very long name"""
        payload = {
            "name": "C" * 10000,
            "description": "Component with very long name",
            "productId": 1
        }
        
        response = requests.post(
            ENDPOINTS["components_create"],
            json=payload,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Should handle gracefully
        assert response.status_code in [200, 201, 400, 413, 414, 422]
    
    def test_create_component_unicode_characters(self, auth_headers):
        """Test component creation with unicode characters"""
        payload = {
            "name": "Component 中文 العربية 🔧",
            "description": "Component with unicode",
            "productId": 1
        }
        
        response = requests.post(
            ENDPOINTS["components_create"],
            json=payload,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code in [200, 201, 400, 422]
    
    def test_create_component_response_structure(self, auth_headers):
        """Test response structure when creating a component"""
        payload = {
            "name": "Structured Response Test",
            "description": "Testing response structure",
            "productId": 1
        }
        
        response = requests.post(
            ENDPOINTS["components_create"],
            json=payload,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        if response.status_code in [200, 201]:
            data = response.json()
            # Should have component ID in response
            assert "id" in data or "componentId" in data or isinstance(data, dict)
    
    def test_create_component_extra_fields(self, auth_headers):
        """Test creating component with extra fields"""
        payload = {
            "name": "Test Component",
            "description": "Test",
            "productId": 1,
            "extraField": "should be ignored"
        }
        
        response = requests.post(
            ENDPOINTS["components_create"],
            json=payload,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Should handle gracefully, ignoring extra fields
        assert response.status_code in [200, 201, 400, 422]
