"""
Postman Collection Generator
Generates Postman collection from test execution results and Swagger specification
"""

import json
import os
from typing import Dict, List, Any, Optional
from datetime import datetime
from swagger_parser import SwaggerParser


class PostmanGenerator:
    """Generate Postman collection from Swagger and test results"""
    
    def __init__(self, parser: SwaggerParser, auth_required: bool = True):
        self.parser = parser
        self.auth_required = auth_required
        self.collection = None
        
    def generate_collection(self, collection_name: str = None) -> Dict:
        """
        Generate Postman collection from Swagger specification
        
        Args:
            collection_name: Name for the collection
            
        Returns:
            dict: Postman collection structure
        """
        api_info = self.parser.get_info()
        
        if not collection_name:
            collection_name = f"{api_info['title']} - Auto-generated Tests"
        
        # Create collection structure
        self.collection = {
            "info": {
                "name": collection_name,
                "description": f"Auto-generated from Swagger/OpenAPI\n\n{api_info['description']}",
                "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
                "_postman_id": self._generate_id(),
                "_exporter_id": "autogen"
            },
            "item": [],
            "variable": [
                {
                    "key": "base_url",
                    "value": api_info['base_url'] or "http://eaapi.somee.com",
                    "type": "string"
                },
                {
                    "key": "bearer_token",
                    "value": "",
                    "type": "string"
                }
            ],
            "auth": self._generate_auth() if self.auth_required else None
        }
        
        # Group endpoints by tags
        tagged_endpoints = self._group_by_tags(self.parser.get_all_endpoints())
        
        # Generate folders for each tag
        for tag, endpoints in tagged_endpoints.items():
            folder = self._generate_folder(tag, endpoints)
            self.collection["item"].append(folder)
        
        return self.collection
    
    def _generate_auth(self) -> Dict:
        """Generate authentication configuration"""
        return {
            "type": "bearer",
            "bearer": [
                {
                    "key": "token",
                    "value": "{{bearer_token}}",
                    "type": "string"
                }
            ]
        }
    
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
    
    def _generate_folder(self, tag: str, endpoints: List[Dict]) -> Dict:
        """Generate folder for a tag"""
        folder = {
            "name": tag,
            "item": []
        }
        
        for endpoint in endpoints:
            request_item = self._generate_request(endpoint)
            folder["item"].append(request_item)
        
        return folder
    
    def _generate_request(self, endpoint: Dict) -> Dict:
        """Generate Postman request from endpoint"""
        method = endpoint['method'].upper()
        path = endpoint['path']
        summary = endpoint['summary'] or f"{method} {path}"
        
        # Build URL
        url_parts = {
            "raw": f"{{{{base_url}}}}{path}",
            "host": ["{{base_url}}"],
            "path": [p for p in path.split('/') if p]
        }
        
        # Handle path parameters
        path_params = [p for p in endpoint['parameters'] if p['in'] == 'path']
        if path_params:
            url_parts["variable"] = []
            for param in path_params:
                url_parts["variable"].append({
                    "key": param['name'],
                    "value": self._get_example_value(param),
                    "description": param.get('description', '')
                })
        
        # Handle query parameters
        query_params = [p for p in endpoint['parameters'] if p['in'] == 'query']
        if query_params:
            url_parts["query"] = []
            for param in query_params:
                url_parts["query"].append({
                    "key": param['name'],
                    "value": self._get_example_value(param),
                    "description": param.get('description', ''),
                    "disabled": not param.get('required', False)
                })
        
        # Build request
        request = {
            "name": summary,
            "request": {
                "method": method,
                "header": [
                    {
                        "key": "Content-Type",
                        "value": "application/json",
                        "type": "text"
                    }
                ],
                "url": url_parts,
                "description": endpoint.get('description', '')
            },
            "response": []
        }
        
        # Add authentication
        if self.auth_required and self._needs_auth(endpoint):
            request["request"]["auth"] = {
                "type": "bearer",
                "bearer": [
                    {
                        "key": "token",
                        "value": "{{bearer_token}}",
                        "type": "string"
                    }
                ]
            }
        
        # Add request body
        if endpoint['request_body']:
            body = self._generate_request_body(endpoint['request_body'])
            request["request"]["body"] = body
        
        # Add tests
        request["event"] = self._generate_tests(endpoint)
        
        return request
    
    def _generate_request_body(self, request_body: Dict) -> Dict:
        """Generate request body"""
        schema = request_body.get('schema', {})
        example_data = {}
        
        if 'properties' in schema:
            for prop_name, prop_schema in schema['properties'].items():
                example_data[prop_name] = self._get_example_from_schema(prop_schema)
        
        return {
            "mode": "raw",
            "raw": json.dumps(example_data, indent=2),
            "options": {
                "raw": {
                    "language": "json"
                }
            }
        }
    
    def _generate_tests(self, endpoint: Dict) -> List[Dict]:
        """Generate Postman test scripts"""
        tests = []
        
        # Pre-request script for login endpoints
        if '/login' in endpoint['path'].lower() or '/authenticate' in endpoint['path'].lower():
            pre_request = {
                "listen": "test",
                "script": {
                    "type": "text/javascript",
                    "exec": [
                        "// Extract and save token",
                        "if (pm.response.code === 200) {",
                        "    try {",
                        "        const response = pm.response.json();",
                        "        const token = response.token || pm.response.text().replace(/\"/g, '');",
                        "        pm.collectionVariables.set('bearer_token', token);",
                        "        console.log('Token saved:', token);",
                        "    } catch (e) {",
                        "        const token = pm.response.text().replace(/\"/g, '');",
                        "        pm.collectionVariables.set('bearer_token', token);",
                        "    }",
                        "}"
                    ]
                }
            }
            tests.append(pre_request)
        
        # Standard test script
        expected_codes = [int(code) for code in endpoint['responses'].keys() if code.isdigit()]
        if not expected_codes:
            expected_codes = [200, 201, 204]
        
        test_script = {
            "listen": "test",
            "script": {
                "type": "text/javascript",
                "exec": [
                    "// Status code test",
                    f"pm.test('Status code is {expected_codes[0]}', function () {{",
                    f"    pm.expect(pm.response.code).to.be.oneOf({expected_codes});",
                    "});",
                    "",
                    "// Response time test",
                    "pm.test('Response time is less than 5000ms', function () {",
                    "    pm.expect(pm.response.responseTime).to.be.below(5000);",
                    "});",
                    "",
                    "// JSON validation for successful responses",
                    "if (pm.response.code === 200 || pm.response.code === 201) {",
                    "    pm.test('Response has valid JSON', function () {",
                    "        pm.response.to.have.jsonBody();",
                    "    });",
                    "}"
                ]
            }
        }
        
        if not any(t.get('listen') == 'test' for t in tests):
            tests.append(test_script)
        
        return tests
    
    def _needs_auth(self, endpoint: Dict) -> bool:
        """Check if endpoint needs authentication"""
        # Skip auth for login/authenticate endpoints
        if '/login' in endpoint['path'].lower() or '/authenticate/login' in endpoint['path'].lower():
            return False
        return self.auth_required or len(endpoint.get('security', [])) > 0
    
    def _get_example_value(self, param: Dict) -> str:
        """Get example value for parameter"""
        if param.get('example'):
            return str(param['example'])
        
        param_type = param.get('type', param.get('schema', {}).get('type', 'string'))
        
        examples = {
            'string': '1',
            'integer': '1',
            'number': '1',
            'boolean': 'true',
            'array': '[]',
            'object': '{}'
        }
        
        return examples.get(param_type, '1')
    
    def _get_example_from_schema(self, schema: Dict) -> Any:
        """Get example value from schema"""
        if 'example' in schema:
            return schema['example']
        
        schema_type = schema.get('type', 'string')
        
        examples = {
            'string': 'test_value',
            'integer': 1,
            'number': 1.0,
            'boolean': True,
            'array': [],
            'object': {}
        }
        
        return examples.get(schema_type, 'test_value')
    
    def _generate_id(self) -> str:
        """Generate a unique ID"""
        import uuid
        return str(uuid.uuid4())
    
    def save_collection(self, filename: str) -> str:
        """
        Save collection to file
        
        Args:
            filename: Output filename
            
        Returns:
            str: Path to saved file
        """
        if not self.collection:
            raise Exception("No collection generated. Call generate_collection() first.")
        
        filepath = os.path.join(os.getcwd(), filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.collection, f, indent=2)
        
        return filepath
    
    def add_login_request(self, username: str = "joydeep", password: str = "123456"):
        """Add a login request to the beginning of the collection"""
        if not self.collection:
            return
        
        login_request = {
            "name": "Login (Run this first)",
            "request": {
                "method": "POST",
                "header": [
                    {
                        "key": "Content-Type",
                        "value": "application/json"
                    }
                ],
                "body": {
                    "mode": "raw",
                    "raw": json.dumps({
                        "userName": username,
                        "password": password
                    }, indent=2),
                    "options": {
                        "raw": {
                            "language": "json"
                        }
                    }
                },
                "url": {
                    "raw": "{{base_url}}/api/Authenticate/Login",
                    "host": ["{{base_url}}"],
                    "path": ["api", "Authenticate", "Login"]
                },
                "description": "Login to get authentication token"
            },
            "event": [
                {
                    "listen": "test",
                    "script": {
                        "type": "text/javascript",
                        "exec": [
                            "// Extract and save token",
                            "if (pm.response.code === 200) {",
                            "    try {",
                            "        const response = pm.response.json();",
                            "        const token = response.token || pm.response.text().replace(/\"/g, '');",
                            "        pm.collectionVariables.set('bearer_token', token);",
                            "        console.log('Token saved successfully');",
                            "        pm.test('Login successful', function() {",
                            "            pm.expect(token).to.not.be.empty;",
                            "        });",
                            "    } catch (e) {",
                            "        const token = pm.response.text().replace(/\"/g, '');",
                            "        pm.collectionVariables.set('bearer_token', token);",
                            "    }",
                            "}"
                        ]
                    }
                }
            ],
            "response": []
        }
        
        # Insert at the beginning
        self.collection["item"].insert(0, {
            "name": "Authentication",
            "item": [login_request]
        })
