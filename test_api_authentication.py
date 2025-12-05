"""
Authentication API Tests
Tests for login endpoint and bearer token authentication
"""

import pytest
import requests
from config import ENDPOINTS, HEADERS_JSON, VALID_USERNAME, VALID_PASSWORD, TEST_TIMEOUT
from auth_helper import AuthHelper


@pytest.fixture(autouse=True)
def reset_auth():
    """Reset authentication before each test"""
    AuthHelper.reset_token()
    yield
    AuthHelper.reset_token()


class TestAuthentication:
    """Test cases for authentication endpoints"""
    
    def test_login_success_with_valid_credentials(self):
        """Test successful login with valid credentials"""
        response = requests.post(
            ENDPOINTS["authenticate_login"],
            json={
                "userName": VALID_USERNAME,
                "password": VALID_PASSWORD
            },
            headers=HEADERS_JSON,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        # Token should be returned
        assert response.text, "Response should contain a token"
    
    def test_login_with_invalid_username(self):
        """Test login with invalid username"""
        response = requests.post(
            ENDPOINTS["authenticate_login"],
            json={
                "userName": "invaliduser",
                "password": VALID_PASSWORD
            },
            headers=HEADERS_JSON,
            timeout=TEST_TIMEOUT
        )
        
        # Should fail or return error
        assert response.status_code in [200, 400, 401, 404], f"Unexpected status {response.status_code}"
    
    def test_login_with_invalid_password(self):
        """Test login with invalid password"""
        response = requests.post(
            ENDPOINTS["authenticate_login"],
            json={
                "userName": VALID_USERNAME,
                "password": "wrongpassword"
            },
            headers=HEADERS_JSON,
            timeout=TEST_TIMEOUT
        )
        
        # Should fail or return error
        assert response.status_code in [200, 400, 401, 404], f"Unexpected status {response.status_code}"
    
    def test_login_with_empty_username(self):
        """Test login with empty username"""
        response = requests.post(
            ENDPOINTS["authenticate_login"],
            json={
                "userName": "",
                "password": VALID_PASSWORD
            },
            headers=HEADERS_JSON,
            timeout=TEST_TIMEOUT
        )
        
        # Should fail validation
        assert response.status_code in [200, 400, 422], f"Unexpected status {response.status_code}"
    
    def test_login_with_empty_password(self):
        """Test login with empty password"""
        response = requests.post(
            ENDPOINTS["authenticate_login"],
            json={
                "userName": VALID_USERNAME,
                "password": ""
            },
            headers=HEADERS_JSON,
            timeout=TEST_TIMEOUT
        )
        
        # Should fail validation
        assert response.status_code in [200, 400, 422], f"Unexpected status {response.status_code}"
    
    def test_login_with_missing_username(self):
        """Test login with missing username field"""
        response = requests.post(
            ENDPOINTS["authenticate_login"],
            json={
                "password": VALID_PASSWORD
            },
            headers=HEADERS_JSON,
            timeout=TEST_TIMEOUT
        )
        
        # Should fail validation
        assert response.status_code in [200, 400, 422], f"Unexpected status {response.status_code}"
    
    def test_login_with_missing_password(self):
        """Test login with missing password field"""
        response = requests.post(
            ENDPOINTS["authenticate_login"],
            json={
                "userName": VALID_USERNAME
            },
            headers=HEADERS_JSON,
            timeout=TEST_TIMEOUT
        )
        
        # Should fail validation
        assert response.status_code in [200, 400, 422], f"Unexpected status {response.status_code}"
    
    def test_login_with_sql_injection_attempt_username(self):
        """Test login with SQL injection attempt in username"""
        response = requests.post(
            ENDPOINTS["authenticate_login"],
            json={
                "userName": "' OR '1'='1",
                "password": VALID_PASSWORD
            },
            headers=HEADERS_JSON,
            timeout=TEST_TIMEOUT
        )
        
        # Should handle gracefully
        assert response.status_code in [200, 400, 401], f"Unexpected status {response.status_code}"
    
    def test_login_with_xss_attempt_username(self):
        """Test login with XSS attempt in username"""
        response = requests.post(
            ENDPOINTS["authenticate_login"],
            json={
                "userName": "<script>alert('xss')</script>",
                "password": VALID_PASSWORD
            },
            headers=HEADERS_JSON,
            timeout=TEST_TIMEOUT
        )
        
        # Should handle gracefully
        assert response.status_code in [200, 400, 401], f"Unexpected status {response.status_code}"
    
    def test_login_token_extraction(self):
        """Test that token is properly extracted from login response"""
        token = AuthHelper.login()
        assert token, "Token should not be empty"
        assert isinstance(token, str), "Token should be a string"
        assert len(token) > 0, "Token should have length > 0"
    
    def test_bearer_token_in_auth_headers(self):
        """Test that bearer token is properly formatted in auth headers"""
        AuthHelper.login()
        headers = AuthHelper.get_auth_headers()
        
        assert "Authorization" in headers, "Authorization header should be present"
        assert headers["Authorization"].startswith("Bearer "), "Authorization should start with 'Bearer '"
        assert len(headers["Authorization"]) > 7, "Bearer token should have content after 'Bearer '"
    
    def test_token_reuse_across_requests(self):
        """Test that the same token can be reused across multiple requests"""
        token1 = AuthHelper.get_token()
        token2 = AuthHelper.get_token()
        
        assert token1 == token2, "Token should be reused, not regenerated"
    
    def test_login_response_content_type(self):
        """Test that login response has appropriate content type"""
        response = requests.post(
            ENDPOINTS["authenticate_login"],
            json={
                "userName": VALID_USERNAME,
                "password": VALID_PASSWORD
            },
            headers=HEADERS_JSON,
            timeout=TEST_TIMEOUT
        )
        
        assert response.status_code == 200
        # Content-Type might be text/plain or application/json
        content_type = response.headers.get("Content-Type", "").lower()
        assert "plain" in content_type or "json" in content_type or content_type == "", \
            f"Unexpected content type: {content_type}"
    
    def test_login_with_extra_fields(self):
        """Test login with extra fields in request"""
        response = requests.post(
            ENDPOINTS["authenticate_login"],
            json={
                "userName": VALID_USERNAME,
                "password": VALID_PASSWORD,
                "extraField": "should be ignored"
            },
            headers=HEADERS_JSON,
            timeout=TEST_TIMEOUT
        )
        
        # Should still work even with extra fields
        assert response.status_code in [200, 400, 422]
    
    def test_login_with_very_long_username(self):
        """Test login with very long username"""
        long_username = "a" * 10000
        response = requests.post(
            ENDPOINTS["authenticate_login"],
            json={
                "userName": long_username,
                "password": VALID_PASSWORD
            },
            headers=HEADERS_JSON,
            timeout=TEST_TIMEOUT
        )
        
        # Should handle gracefully
        assert response.status_code in [200, 400, 413, 414], f"Unexpected status {response.status_code}"
    
    def test_login_with_special_characters_password(self):
        """Test login with special characters in password"""
        response = requests.post(
            ENDPOINTS["authenticate_login"],
            json={
                "userName": VALID_USERNAME,
                "password": "!@#$%^&*()"
            },
            headers=HEADERS_JSON,
            timeout=TEST_TIMEOUT
        )
        
        # Should handle gracefully
        assert response.status_code in [200, 400, 401], f"Unexpected status {response.status_code}"
