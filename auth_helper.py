"""
Authentication helper for API testing
"""

import requests
from config import ENDPOINTS, HEADERS_JSON, VALID_USERNAME, VALID_PASSWORD, TEST_TIMEOUT


class AuthHelper:
    """Helper class for authentication operations"""
    
    _token = None
    
    @staticmethod
    def login():
        """
        Login to the API and return the bearer token
        
        Returns:
            str: Bearer token
            
        Raises:
            Exception: If login fails
        """
        try:
            login_data = {
                "userName": VALID_USERNAME,
                "password": VALID_PASSWORD
            }
            
            response = requests.post(
                ENDPOINTS["authenticate_login"],
                json=login_data,
                headers=HEADERS_JSON,
                timeout=TEST_TIMEOUT
            )
            
            # Check if login was successful
            if response.status_code == 200:
                try:
                    # Try to parse as JSON first
                    data = response.json()
                    token = data.get("token", response.text.strip('"'))
                except:
                    # Fallback to plain text
                    token = response.text.strip('"')
                
                AuthHelper._token = token
                return token
            else:
                raise Exception(f"Login failed with status {response.status_code}: {response.text}")
        
        except Exception as e:
            raise Exception(f"Error during login: {str(e)}")
    
    @staticmethod
    def get_token():
        """Get the current token, login if not already logged in"""
        if not AuthHelper._token:
            AuthHelper.login()
        return AuthHelper._token
    
    @staticmethod
    def get_auth_headers():
        """Get headers with authentication"""
        token = AuthHelper.get_token()
        headers = HEADERS_JSON.copy()
        headers["Authorization"] = f"Bearer {token}"
        return headers
    
    @staticmethod
    def reset_token():
        """Reset the stored token"""
        AuthHelper._token = None
