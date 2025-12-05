"""
Dynamic Test Generator
Generates pytest test cases from Swagger/OpenAPI specifications
"""

import os
import re
import json
from typing import Dict, List, Any
from datetime import datetime
from swagger_parser import SwaggerParser


class TestGenerator:
    """Generates pytest test cases from Swagger specifications"""
    
    def __init__(self, parser: SwaggerParser, auth_required: bool = True):
        self.parser = parser
        self.auth_required = auth_required
        self.test_cases = []
        self.generate_negative_tests = True  # Generate negative test cases
        
    def generate_tests(self, output_file: str = "test_generated_api.py") -> str:
        """
        Generate pytest test file from Swagger specification
        
        Args:
            output_file: Name of the output test file
            
        Returns:
            str: Path to the generated test file
        """
        endpoints = self.parser.get_all_endpoints()
        base_url = self.parser.get_base_url()
        api_info = self.parser.get_info()
        
        # Start building the test file content
        test_content = self._generate_header(api_info)
        test_content += self._generate_imports()
        test_content += self._generate_config_section(base_url, endpoints)
        test_content += self._generate_fixtures()
        
        # Group endpoints by tags
        tagged_endpoints = self._group_by_tags(endpoints)
        
        # Generate test classes for each tag
        for tag, tag_endpoints in tagged_endpoints.items():
            test_content += self._generate_test_class(tag, tag_endpoints)
        
        # Write to file
        output_path = os.path.join(os.getcwd(), output_file)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(test_content)
        
        return output_path
    
    def _generate_header(self, api_info: Dict) -> str:
        """Generate file header with API information"""
        header = f'''"""
Auto-generated API Tests from Swagger/OpenAPI Specification
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

API Information:
- Title: {api_info['title']}
- Version: {api_info['version']}
- Description: {api_info['description'][:100] if api_info['description'] else 'N/A'}
- Base URL: {api_info['base_url']}
- Total Endpoints: {api_info['total_endpoints']}
- Authentication: {api_info['authentication_type']}

IMPORTANT: Run these tests using pytest, not directly with Python:
    pytest {os.path.basename(os.getcwd())}/test_generated_api.py -v
    
Or from the Gradio UI "Run Tests" tab.
"""

'''
        return header
    
    def _generate_imports(self) -> str:
        """Generate import statements"""
        imports = '''import pytest
import requests
import json
from typing import Dict, Any

'''
        return imports
    
    def _generate_config_section(self, base_url: str, endpoints: List[Dict]) -> str:
        """Generate configuration section"""
        # Use base_url if provided, otherwise use a placeholder with instructions
        if not base_url or base_url.strip() == "":
            base_url_value = "http://eaapi.somee.com"  # Default fallback
            base_url_line = f'BASE_URL = "{base_url_value}"  # TODO: Update this with your API base URL'
        else:
            base_url_value = base_url
            base_url_line = f'BASE_URL = "{base_url_value}"'
        
        config = f'''
# Configuration
{base_url_line}
TEST_TIMEOUT = 10
HEADERS_JSON = {{"Content-Type": "application/json"}}

# Endpoints
ENDPOINTS = {{
'''
        
        for endpoint in endpoints:
            endpoint_name = self._generate_endpoint_name(endpoint)
            # Build full URL with BASE_URL prefix
            full_url = f"{base_url_value}{endpoint['path']}"
            config += f'    "{endpoint_name}": "{full_url}",\n'
        
        config += '}\n\n'
        return config
    
    def _generate_fixtures(self) -> str:
        """Generate pytest fixtures"""
        fixtures = ''
        
        if self.auth_required:
            fixtures += '''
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

'''
        else:
            fixtures += '''
@pytest.fixture
def api_headers():
    """Get headers for API requests"""
    return HEADERS_JSON.copy()

'''
        
        return fixtures
    
    def _group_by_tags(self, endpoints: List[Dict]) -> Dict[str, List[Dict]]:
        """Group endpoints by tags"""
        tagged = {}
        
        for endpoint in endpoints:
            tags = endpoint['tags'] if endpoint['tags'] else ['General']
            
            for tag in tags:
                if tag not in tagged:
                    tagged[tag] = []
                tagged[tag].append(endpoint)
        
        return tagged
    
    def _generate_test_class(self, tag: str, endpoints: List[Dict]) -> str:
        """Generate test class for a tag"""
        class_name = self._sanitize_class_name(tag)
        
        test_class = f'''
class Test{class_name}:
    """Test cases for {tag} endpoints"""
    
'''
        
        for endpoint in endpoints:
            # Generate positive test
            test_class += self._generate_test_method(endpoint, is_negative=False)
            
            # Generate negative tests if enabled
            if self.generate_negative_tests:
                test_class += self._generate_negative_tests(endpoint)
        
        return test_class
    
    def _generate_test_method(self, endpoint: Dict, is_negative: bool = False) -> str:
        """Generate test method for an endpoint"""
        method_name = self._generate_test_method_name(endpoint)
        if is_negative:
            method_name += "_negative"
        
        endpoint_name = self._generate_endpoint_name(endpoint)
        http_method = endpoint['method'].lower()
        
        # Build docstring
        summary_text = endpoint["summary"] or f"Test {endpoint['method']} {endpoint['path']}"
        suffix = " (Negative Test)" if is_negative else " (Positive Test)"
        docstring = f'        """{summary_text}{suffix}'
        if endpoint['description']:
            docstring += f'\n        \n        {endpoint["description"][:200]}'
        docstring += '"""\n'
        
        # Start method
        test_method = f'    def test_{method_name}(self'
        if self.auth_required and self._needs_auth(endpoint):
            test_method += ', auth_headers'
        test_method += '):\n'
        test_method += docstring
        
        # Build request parameters
        path_params = [p for p in endpoint['parameters'] if p['in'] == 'path']
        query_params = [p for p in endpoint['parameters'] if p['in'] == 'query']
        
        # Generate URL with path parameters
        url = f'ENDPOINTS["{endpoint_name}"]'
        if path_params:
            test_method += '        # Path parameters\n'
            for param in path_params:
                example_value = self._get_example_value(param)
                test_method += f'        {param["name"]} = {example_value}\n'
                url = url.replace(f'{{{param["name"]}}}', f'{{{param["name"]}}}')
        
        # Generate query parameters
        if query_params:
            test_method += '        # Query parameters\n'
            test_method += '        params = {\n'
            for param in query_params:
                if param['required']:
                    example_value = self._get_example_value(param)
                    test_method += f'            "{param["name"]}": {example_value},\n'
            test_method += '        }\n'
        
        # Generate request body
        if endpoint['request_body']:
            test_method += '        # Request body\n'
            test_method += '        data = {\n'
            schema = endpoint['request_body'].get('schema', {})
            if 'properties' in schema:
                for prop_name, prop_schema in schema['properties'].items():
                    required = prop_name in schema.get('required', [])
                    if required:
                        example_value = self._get_example_value_from_schema(prop_schema)
                        test_method += f'            "{prop_name}": {example_value},\n'
            test_method += '        }\n'
        
        # Make the request
        test_method += '        \n'
        test_method += f'        response = requests.{http_method}(\n'
        test_method += f'            {url},\n'
        
        if query_params:
            test_method += '            params=params,\n'
        
        if endpoint['request_body']:
            test_method += '            json=data,\n'
        
        if self.auth_required and self._needs_auth(endpoint):
            test_method += '            headers=auth_headers,\n'
        else:
            test_method += '            headers=HEADERS_JSON,\n'
        
        test_method += '            timeout=TEST_TIMEOUT\n'
        test_method += '        )\n'
        test_method += '        \n'
        
        # Add assertions
        test_method += '        # Assertions\n'
        success_codes = [200, 201, 204]
        expected_codes = [int(code) for code in endpoint['responses'].keys() if code.isdigit()]
        
        if expected_codes:
            if len(expected_codes) == 1:
                test_method += f'        assert response.status_code == {expected_codes[0]}, '
                test_method += f'f"Expected {expected_codes[0]}, got {{response.status_code}}"\n'
            else:
                test_method += f'        assert response.status_code in {expected_codes}, '
                test_method += f'f"Unexpected status {{response.status_code}}"\n'
        else:
            test_method += f'        assert response.status_code in {success_codes}, '
            test_method += f'f"Expected success status, got {{response.status_code}}"\n'
        
        # Check response content for 200/201 responses
        if http_method == 'get' or '200' in endpoint['responses']:
            test_method += '        \n'
            test_method += '        # Validate response\n'
            test_method += '        if response.status_code in [200, 201]:\n'
            test_method += '            if "application/json" in response.headers.get("Content-Type", ""):\n'
            test_method += '                try:\n'
            test_method += '                    response_data = response.json()\n'
            test_method += '                    assert response_data is not None\n'
            test_method += '                except json.JSONDecodeError:\n'
            test_method += '                    pass  # Non-JSON response is acceptable\n'
        
        test_method += '    \n'
        return test_method
    
    def _generate_negative_tests(self, endpoint: Dict) -> str:
        """Generate negative test cases for an endpoint"""
        negative_tests = ''
        
        # Test 1: Without authentication (if auth required)
        if self.auth_required and self._needs_auth(endpoint):
            negative_tests += self._generate_no_auth_test(endpoint)
        
        # Test 2: Invalid parameters
        if endpoint['parameters']:
            negative_tests += self._generate_invalid_params_test(endpoint)
        
        # Test 3: Missing required fields in request body
        if endpoint['request_body'] and endpoint['request_body'].get('required'):
            negative_tests += self._generate_missing_body_test(endpoint)
        
        return negative_tests
    
    def _generate_no_auth_test(self, endpoint: Dict) -> str:
        """Generate test for missing authentication"""
        method_name = self._generate_test_method_name(endpoint)
        endpoint_name = self._generate_endpoint_name(endpoint)
        http_method = endpoint['method'].lower()
        
        test_method = f'    def test_{method_name}_without_auth(self):\n'
        test_method += f'        """Test {endpoint["method"]} {endpoint["path"]} without authentication - should fail"""\n'
        
        # Build URL
        path_params = [p for p in endpoint['parameters'] if p['in'] == 'path']
        url = f'ENDPOINTS["{endpoint_name}"]'
        
        if path_params:
            test_method += '        # Path parameters\n'
            for param in path_params:
                example_value = self._get_example_value(param)
                test_method += f'        {param["name"]} = {example_value}\n'
                url = url.replace(f'{{{param["name"]}}}', f'{{{param["name"]}}}')
        
        test_method += '        \n'
        test_method += f'        response = requests.{http_method}(\n'
        test_method += f'            {url},\n'
        test_method += '            headers=HEADERS_JSON,\n'
        test_method += '            timeout=TEST_TIMEOUT\n'
        test_method += '        )\n'
        test_method += '        \n'
        test_method += '        # Should return 401 Unauthorized\n'
        test_method += '        assert response.status_code in [401, 403], f"Expected 401/403, got {response.status_code}"\n'
        test_method += '    \n'
        
        return test_method
    
    def _generate_invalid_params_test(self, endpoint: Dict) -> str:
        """Generate test with invalid parameters"""
        method_name = self._generate_test_method_name(endpoint)
        endpoint_name = self._generate_endpoint_name(endpoint)
        http_method = endpoint['method'].lower()
        
        test_method = f'    def test_{method_name}_invalid_params(self'
        if self.auth_required and self._needs_auth(endpoint):
            test_method += ', auth_headers'
        test_method += '):\n'
        test_method += f'        """Test {endpoint["method"]} {endpoint["path"]} with invalid parameters"""\n'
        
        path_params = [p for p in endpoint['parameters'] if p['in'] == 'path']
        
        if path_params:
            test_method += '        # Invalid path parameters\n'
            for param in path_params:
                test_method += f'        {param["name"]} = "invalid_value"\n'
        
        url = f'ENDPOINTS["{endpoint_name}"]'
        for param in path_params:
            url = url.replace(f'{{{param["name"]}}}', f'{{{param["name"]}}}')
        
        test_method += '        \n'
        test_method += f'        response = requests.{http_method}(\n'
        test_method += f'            {url},\n'
        
        if self.auth_required and self._needs_auth(endpoint):
            test_method += '            headers=auth_headers,\n'
        else:
            test_method += '            headers=HEADERS_JSON,\n'
        
        test_method += '            timeout=TEST_TIMEOUT\n'
        test_method += '        )\n'
        test_method += '        \n'
        test_method += '        # Should return error status\n'
        test_method += '        assert response.status_code in [400, 404, 422], f"Expected error status, got {response.status_code}"\n'
        test_method += '    \n'
        
        return test_method
    
    def _generate_missing_body_test(self, endpoint: Dict) -> str:
        """Generate test with missing required body fields"""
        method_name = self._generate_test_method_name(endpoint)
        endpoint_name = self._generate_endpoint_name(endpoint)
        http_method = endpoint['method'].lower()
        
        test_method = f'    def test_{method_name}_missing_body(self'
        if self.auth_required and self._needs_auth(endpoint):
            test_method += ', auth_headers'
        test_method += '):\n'
        test_method += f'        """Test {endpoint["method"]} {endpoint["path"]} with missing required body fields"""\n'
        
        test_method += '        # Empty request body\n'
        test_method += '        data = {}\n'
        test_method += '        \n'
        
        url = f'ENDPOINTS["{endpoint_name}"]'
        
        test_method += f'        response = requests.{http_method}(\n'
        test_method += f'            {url},\n'
        test_method += '            json=data,\n'
        
        if self.auth_required and self._needs_auth(endpoint):
            test_method += '            headers=auth_headers,\n'
        else:
            test_method += '            headers=HEADERS_JSON,\n'
        
        test_method += '            timeout=TEST_TIMEOUT\n'
        test_method += '        )\n'
        test_method += '        \n'
        test_method += '        # Should return validation error\n'
        test_method += '        assert response.status_code in [400, 422], f"Expected 400/422, got {response.status_code}"\n'
        test_method += '    \n'
        
        return test_method
    
    def _needs_auth(self, endpoint: Dict) -> bool:
        """Check if endpoint needs authentication"""
        return self.auth_required or len(endpoint.get('security', [])) > 0
    
    def _generate_endpoint_name(self, endpoint: Dict) -> str:
        """Generate endpoint name for configuration"""
        if endpoint['operation_id']:
            name = endpoint['operation_id']
        else:
            path_parts = [p for p in endpoint['path'].split('/') if p and not p.startswith('{')]
            name = '_'.join(path_parts) if path_parts else 'endpoint'
            name = f"{endpoint['method'].lower()}_{name}"
        
        return self._sanitize_name(name)
    
    def _generate_test_method_name(self, endpoint: Dict) -> str:
        """Generate test method name"""
        name = self._generate_endpoint_name(endpoint)
        summary = endpoint['summary'].lower() if endpoint['summary'] else ''
        
        if summary:
            # Extract key words from summary
            words = re.findall(r'\w+', summary)
            key_words = [w for w in words[:5] if len(w) > 3]
            if key_words:
                name = '_'.join(key_words[:3])
        
        return self._sanitize_name(name)
    
    def _sanitize_name(self, name: str) -> str:
        """Sanitize name for Python identifier"""
        # Replace non-alphanumeric with underscore
        name = re.sub(r'[^a-zA-Z0-9_]', '_', name)
        # Remove leading digits
        name = re.sub(r'^[0-9]+', '', name)
        # Remove multiple underscores
        name = re.sub(r'_+', '_', name)
        # Remove leading/trailing underscores
        name = name.strip('_')
        
        return name.lower() if name else 'test'
    
    def _sanitize_class_name(self, name: str) -> str:
        """Sanitize class name"""
        name = self._sanitize_name(name)
        # Convert to PascalCase
        parts = name.split('_')
        return ''.join(p.capitalize() for p in parts if p)
    
    def _get_example_value(self, param: Dict) -> str:
        """Get example value for parameter"""
        if param.get('example'):
            if isinstance(param['example'], str):
                return f'"{param["example"]}"'
            return str(param['example'])
        
        param_type = param.get('type', param.get('schema', {}).get('type', 'string'))
        
        return self._get_example_value_by_type(param_type)
    
    def _get_example_value_from_schema(self, schema: Dict) -> str:
        """Get example value from schema"""
        if 'example' in schema:
            if isinstance(schema['example'], str):
                return f'"{schema["example"]}"'
            return str(schema['example'])
        
        schema_type = schema.get('type', 'string')
        return self._get_example_value_by_type(schema_type)
    
    def _get_example_value_by_type(self, param_type: str) -> str:
        """Get example value by type"""
        type_examples = {
            'string': '"test_value"',
            'integer': '1',
            'number': '1.0',
            'boolean': 'True',
            'array': '[]',
            'object': '{}'
        }
        
        return type_examples.get(param_type, '"test_value"')
    
    def get_test_summary(self) -> str:
        """Get summary of tests that will be generated"""
        endpoints = self.parser.get_all_endpoints()
        tagged = self._group_by_tags(endpoints)
        
        summary = f"Test Generation Summary:\n"
        summary += f"Total Endpoints: {len(endpoints)}\n"
        summary += f"Total Test Classes: {len(tagged)}\n\n"
        
        for tag, tag_endpoints in tagged.items():
            summary += f"{tag}: {len(tag_endpoints)} tests\n"
        
        return summary
