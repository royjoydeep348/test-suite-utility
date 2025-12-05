"""
Configuration for API testing
"""

BASE_URL = "http://eaapi.somee.com"
LOGIN_ENDPOINT = "/api/Authenticate/Login"
AUTHENTICATE_GET = "/api/Authenticate/Get"

# Authentication credentials
VALID_USERNAME = "joydeep"
VALID_PASSWORD = "123456"

# Test data
TEST_TIMEOUT = 10

# Headers
HEADERS_JSON = {"Content-Type": "application/json"}

# API Endpoints
ENDPOINTS = {
    "authenticate_login": f"{BASE_URL}{LOGIN_ENDPOINT}",
    "authenticate_get": f"{BASE_URL}{AUTHENTICATE_GET}",
    "product_get_all": f"{BASE_URL}/Product/GetProducts",
    "product_get_by_id": f"{BASE_URL}/Product/GetProductById",
    "product_get_by_name": f"{BASE_URL}/Product/GetProductByName",
    "product_get_by_id_and_name": f"{BASE_URL}/Product/GetProductByIdAndName",
    "product_create": f"{BASE_URL}/Product/Create",
    "product_upload": f"{BASE_URL}/Product",
    "product_download": f"{BASE_URL}/Product",
    "components_get_all": f"{BASE_URL}/Components/GetAllComponents",
    "components_get_by_product_id": f"{BASE_URL}/Components/GetComponentByProductId",
    "components_get_by_product_ids": f"{BASE_URL}/Components/GetComponentsByProductId",
    "components_create": f"{BASE_URL}/Components/CreateComponent",
}
