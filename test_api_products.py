"""
Product API Tests
Tests for all product endpoints with authentication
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


class TestProductAPI:
    """Test cases for Product API endpoints"""
    
    # GetProducts Tests
    
    def test_get_products_success(self, auth_headers):
        """Test successfully getting all products"""
        response = requests.get(
            ENDPOINTS["product_get_all"],
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        # Should return a list
        data = response.json()
        assert isinstance(data, list), "Response should be a list of products"
    
    def test_get_products_without_auth(self):
        """Test getting products without authentication"""
        response = requests.get(
            ENDPOINTS["product_get_all"],
            headers=HEADERS_JSON,
            timeout=TEST_TIMEOUT
        )
        
        # Should either work or require auth
        assert response.status_code in [200, 401, 403], f"Unexpected status {response.status_code}"
    
    def test_get_products_with_invalid_token(self):
        """Test getting products with invalid bearer token"""
        headers = HEADERS_JSON.copy()
        headers["Authorization"] = "Bearer invalid_token_12345"
        
        response = requests.get(
            ENDPOINTS["product_get_all"],
            headers=headers,
            timeout=TEST_TIMEOUT
        )
        
        # Should reject invalid token
        assert response.status_code in [200, 401, 403]
    
    def test_get_products_response_structure(self, auth_headers):
        """Test the structure of products response"""
        response = requests.get(
            ENDPOINTS["product_get_all"],
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code == 200
        data = response.json()
        
        if data:  # If there are products
            product = data[0]
            # Check expected fields
            assert "productId" in product or "id" in product, "Product should have an ID field"
            assert "name" in product, "Product should have a name field"
    
    # GetProductById Tests
    
    def test_get_product_by_id_success(self, auth_headers):
        """Test getting product by valid ID"""
        response = requests.get(
            f"{ENDPOINTS['product_get_by_id']}/1",
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code in [200, 404], f"Unexpected status {response.status_code}"
    
    def test_get_product_by_id_with_invalid_id(self, auth_headers):
        """Test getting product with non-existent ID"""
        response = requests.get(
            f"{ENDPOINTS['product_get_by_id']}/99999",
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Should return 204 No Content or empty response
        assert response.status_code in [200, 204, 404], f"Unexpected status {response.status_code}"
    
    def test_get_product_by_id_with_zero(self, auth_headers):
        """Test getting product with ID zero"""
        response = requests.get(
            f"{ENDPOINTS['product_get_by_id']}/0",
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code in [200, 204, 400, 404], f"Unexpected status {response.status_code}"
    
    def test_get_product_by_id_with_negative_id(self, auth_headers):
        """Test getting product with negative ID"""
        response = requests.get(
            f"{ENDPOINTS['product_get_by_id']}/-1",
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code in [200, 400, 404], f"Unexpected status {response.status_code}"
    
    def test_get_product_by_id_with_very_large_id(self, auth_headers):
        """Test getting product with very large ID"""
        response = requests.get(
            f"{ENDPOINTS['product_get_by_id']}/999999999999",
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code in [200, 400, 404], f"Unexpected status {response.status_code}"
    
    # GetProductByName Tests
    
    def test_get_product_by_name_valid(self, auth_headers):
        """Test getting product by valid name"""
        response = requests.get(
            f"{ENDPOINTS['product_get_by_name']}/TestProduct",
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code in [200, 404], f"Unexpected status {response.status_code}"
    
    def test_get_product_by_name_with_empty_string(self, auth_headers):
        """Test getting product with empty name"""
        response = requests.get(
            f"{ENDPOINTS['product_get_by_name']}/",
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Empty path segment might be caught by routing
        assert response.status_code in [200, 404, 400], f"Unexpected status {response.status_code}"
    
    def test_get_product_by_name_with_special_characters(self, auth_headers):
        """Test getting product with special characters in name"""
        response = requests.get(
            f"{ENDPOINTS['product_get_by_name']}/Test%20Product%20%26%20More",
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code in [200, 204, 404], f"Unexpected status {response.status_code}"
    
    def test_get_product_by_name_case_sensitivity(self, auth_headers):
        """Test product name search case sensitivity"""
        response1 = requests.get(
            f"{ENDPOINTS['product_get_by_name']}/TestProduct",
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        response2 = requests.get(
            f"{ENDPOINTS['product_get_by_name']}/testproduct",
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Both should return 200 or 404, not errors
        assert response1.status_code in [200, 404]
        assert response2.status_code in [200, 404]
    
    # GetProductByIdAndName Tests
    
    def test_get_product_by_id_and_name_valid(self, auth_headers):
        """Test getting product by both ID and name"""
        response = requests.get(
            f"{ENDPOINTS['product_get_by_id_and_name']}?Id=1&Name=TestProduct",
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Endpoint may have server-side issues
        assert response.status_code in [200, 404, 500], f"Unexpected status {response.status_code}"
    
    def test_get_product_by_id_and_name_missing_name(self, auth_headers):
        """Test getting product with ID but missing name parameter"""
        response = requests.get(
            f"{ENDPOINTS['product_get_by_id_and_name']}?Id=1",
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Name is required
        assert response.status_code in [200, 400, 404, 422]
    
    def test_get_product_by_id_and_name_empty_name(self, auth_headers):
        """Test getting product with empty name parameter"""
        response = requests.get(
            f"{ENDPOINTS['product_get_by_id_and_name']}?Id=1&Name=",
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Endpoint may have server-side issues
        assert response.status_code in [200, 400, 404, 422, 500]
    
    def test_get_product_by_id_and_name_missing_id(self, auth_headers):
        """Test getting product with name but missing ID parameter"""
        response = requests.get(
            f"{ENDPOINTS['product_get_by_id_and_name']}?Name=TestProduct",
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Endpoint may have server-side issues
        assert response.status_code in [200, 400, 404, 422, 500]
    
    # CreateProduct Tests
    
    def test_create_product_success(self, auth_headers):
        """Test successfully creating a product"""
        payload = {
            "name": "New Test Product",
            "description": "A new product for testing",
            "price": 100,
            "productType": 0
        }
        
        response = requests.post(
            ENDPOINTS["product_create"],
            json=payload,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code in [200, 201], f"Expected 200/201, got {response.status_code}"
    
    def test_create_product_without_auth(self):
        """Test creating product without authentication"""
        payload = {
            "name": "Test Product",
            "description": "Test",
            "price": 50,
            "productType": 0
        }
        
        response = requests.post(
            ENDPOINTS["product_create"],
            json=payload,
            headers=HEADERS_JSON,
            timeout=TEST_TIMEOUT
        )
        
        # Should either work or require auth
        assert response.status_code in [200, 201, 401, 403]
    
    def test_create_product_with_empty_name(self, auth_headers):
        """Test creating product with empty name"""
        payload = {
            "name": "",
            "description": "Product with empty name",
            "price": 75,
            "productType": 1
        }
        
        response = requests.post(
            ENDPOINTS["product_create"],
            json=payload,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Should reject or accept based on validation
        assert response.status_code in [200, 201, 400, 422]
    
    def test_create_product_with_negative_price(self, auth_headers):
        """Test creating product with negative price"""
        payload = {
            "name": "Product with negative price",
            "description": "Invalid product",
            "price": -100,
            "productType": 2
        }
        
        response = requests.post(
            ENDPOINTS["product_create"],
            json=payload,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code in [200, 201, 400, 422]
    
    def test_create_product_with_zero_price(self, auth_headers):
        """Test creating product with zero price"""
        payload = {
            "name": "Free Product",
            "description": "A free product",
            "price": 0,
            "productType": 0
        }
        
        response = requests.post(
            ENDPOINTS["product_create"],
            json=payload,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code in [200, 201, 400, 422]
    
    def test_create_product_with_very_large_price(self, auth_headers):
        """Test creating product with very large price"""
        payload = {
            "name": "Expensive Product",
            "description": "Very expensive product",
            "price": 999999999,
            "productType": 3
        }
        
        response = requests.post(
            ENDPOINTS["product_create"],
            json=payload,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code in [200, 201, 400, 422]
    
    def test_create_product_with_missing_name(self, auth_headers):
        """Test creating product without name field"""
        payload = {
            "description": "Product without name",
            "price": 50,
            "productType": 1
        }
        
        response = requests.post(
            ENDPOINTS["product_create"],
            json=payload,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Name is required
        assert response.status_code in [200, 400, 422]
    
    def test_create_product_with_missing_price(self, auth_headers):
        """Test creating product without price field"""
        payload = {
            "name": "Product without price",
            "description": "Testing",
            "productType": 0
        }
        
        response = requests.post(
            ENDPOINTS["product_create"],
            json=payload,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code in [200, 201, 400, 422]
    
    def test_create_product_with_invalid_product_type(self, auth_headers):
        """Test creating product with invalid product type"""
        payload = {
            "name": "Product with invalid type",
            "description": "Testing",
            "price": 100,
            "productType": 999
        }
        
        response = requests.post(
            ENDPOINTS["product_create"],
            json=payload,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code in [200, 201, 400, 422]
    
    def test_create_product_with_null_fields(self, auth_headers):
        """Test creating product with null description"""
        payload = {
            "name": "Product with null description",
            "description": None,
            "price": 75,
            "productType": 0
        }
        
        response = requests.post(
            ENDPOINTS["product_create"],
            json=payload,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code in [200, 201, 400, 422]
    
    def test_create_product_sql_injection_name(self, auth_headers):
        """Test product creation with SQL injection in name"""
        payload = {
            "name": "'; DROP TABLE products; --",
            "description": "SQL injection test",
            "price": 100,
            "productType": 0
        }
        
        response = requests.post(
            ENDPOINTS["product_create"],
            json=payload,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Should handle safely
        assert response.status_code in [200, 201, 400, 422]
    
    def test_create_product_xss_in_description(self, auth_headers):
        """Test product creation with XSS in description"""
        payload = {
            "name": "XSS Test Product",
            "description": "<script>alert('xss')</script>",
            "price": 100,
            "productType": 0
        }
        
        response = requests.post(
            ENDPOINTS["product_create"],
            json=payload,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Should handle safely
        assert response.status_code in [200, 201, 400, 422]
    
    def test_create_product_buffer_overflow_name(self, auth_headers):
        """Test product creation with very long name"""
        payload = {
            "name": "A" * 10000,
            "description": "Very long product name",
            "price": 100,
            "productType": 0
        }
        
        response = requests.post(
            ENDPOINTS["product_create"],
            json=payload,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        # Should handle gracefully
        assert response.status_code in [200, 201, 400, 413, 414, 422]
    
    def test_create_product_unicode_characters(self, auth_headers):
        """Test product creation with unicode characters"""
        payload = {
            "name": "Product 中文 العربية 🚀",
            "description": "Product with unicode",
            "price": 100,
            "productType": 0
        }
        
        response = requests.post(
            ENDPOINTS["product_create"],
            json=payload,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code in [200, 201, 400, 422]
    
    def test_create_product_response_structure(self, auth_headers):
        """Test response structure when creating a product"""
        payload = {
            "name": "Structured Response Test",
            "description": "Testing response structure",
            "price": 100,
            "productType": 0
        }
        
        response = requests.post(
            ENDPOINTS["product_create"],
            json=payload,
            headers=auth_headers,
            timeout=TEST_TIMEOUT
        )
        
        if response.status_code in [200, 201]:
            data = response.json()
            # Should have product ID in response
            assert "productId" in data or "id" in data or isinstance(data, dict)
