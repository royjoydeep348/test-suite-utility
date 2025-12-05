"""
Swagger/OpenAPI Parser Module
Parses Swagger/OpenAPI specifications and extracts endpoint information
"""

import json
import yaml
import requests
from typing import Dict, List, Any, Optional
from urllib.parse import urlparse


class SwaggerParser:
    """Parser for Swagger/OpenAPI specifications"""
    
    def __init__(self):
        self.spec = None
        self.base_url = None
        self.endpoints = []
        self.schemas = {}
        self.security_schemes = {}
        
    def load_from_url(self, url: str) -> bool:
        """
        Load Swagger specification from URL
        
        Args:
            url: URL to the Swagger JSON or YAML file
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            
            content_type = response.headers.get('Content-Type', '').lower()
            content = response.text.strip()
            
            # Check if this is HTML (Swagger UI page)
            if content.startswith('<!DOCTYPE') or content.startswith('<html') or 'text/html' in content_type:
                raise Exception(
                    "The URL points to an HTML page (Swagger UI interface). "
                    "Please provide the direct URL to the JSON or YAML specification file.\n\n"
                    "Common patterns:\n"
                    "  - Look for 'swagger.json' or 'openapi.json' in the page\n"
                    "  - Try: /swagger/v1/swagger.json\n"
                    "  - Try: /api/swagger.json or /api-docs\n"
                    "  - Check browser Network tab when Swagger UI loads\n\n"
                    "For your API, try:\n"
                    "  - http://eaapi.somee.com/swagger/v1/swagger.json\n"
                    "  - http://eaapi.somee.com/swagger/swagger.json"
                )
            
            # Try to parse as JSON first
            if 'json' in content_type or url.endswith('.json'):
                self.spec = response.json()
            # Try to parse as YAML
            elif 'yaml' in content_type or url.endswith(('.yaml', '.yml')):
                self.spec = yaml.safe_load(content)
            else:
                # Try JSON first, then YAML
                try:
                    self.spec = response.json()
                except:
                    self.spec = yaml.safe_load(content)
            
            self._parse_spec()
            return True
            
        except yaml.YAMLError as e:
            raise Exception(
                f"Failed to parse as YAML. The URL might point to an HTML page instead of a Swagger spec.\n"
                f"Error: {str(e)}\n\n"
                f"Please provide the direct URL to the swagger.json or openapi.yaml file."
            )
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to fetch URL: {str(e)}")
        except Exception as e:
            raise Exception(f"Failed to load Swagger from URL: {str(e)}")
    
    def load_from_file(self, file_content: str, filename: str) -> bool:
        """
        Load Swagger specification from file content
        
        Args:
            file_content: Content of the Swagger file
            filename: Name of the file (to determine format)
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Determine format based on filename
            if filename.endswith('.json'):
                self.spec = json.loads(file_content)
            elif filename.endswith(('.yaml', '.yml')):
                self.spec = yaml.safe_load(file_content)
            else:
                # Try JSON first, then YAML
                try:
                    self.spec = json.loads(file_content)
                except:
                    self.spec = yaml.safe_load(file_content)
            
            self._parse_spec()
            return True
            
        except Exception as e:
            raise Exception(f"Failed to parse Swagger file: {str(e)}")
    
    def _parse_spec(self):
        """Parse the Swagger specification and extract information"""
        if not self.spec:
            raise Exception("No specification loaded")
        
        # Determine OpenAPI version
        openapi_version = self.spec.get('openapi', self.spec.get('swagger', '2.0'))
        
        # Extract base URL
        self._extract_base_url()
        
        # Extract security schemes
        self._extract_security_schemes()
        
        # Extract schemas/definitions
        self._extract_schemas()
        
        # Extract endpoints
        self._extract_endpoints()
    
    def _extract_base_url(self):
        """Extract base URL from the specification"""
        # OpenAPI 3.x
        if 'servers' in self.spec and self.spec['servers']:
            self.base_url = self.spec['servers'][0].get('url', '')
        # Swagger 2.0
        elif 'host' in self.spec:
            scheme = self.spec.get('schemes', ['http'])[0]
            base_path = self.spec.get('basePath', '')
            self.base_url = f"{scheme}://{self.spec['host']}{base_path}"
        else:
            self.base_url = ""
    
    def _extract_security_schemes(self):
        """Extract security schemes from the specification"""
        # OpenAPI 3.x
        if 'components' in self.spec and 'securitySchemes' in self.spec['components']:
            self.security_schemes = self.spec['components']['securitySchemes']
        # Swagger 2.0
        elif 'securityDefinitions' in self.spec:
            self.security_schemes = self.spec['securityDefinitions']
    
    def _extract_schemas(self):
        """Extract data schemas/definitions from the specification"""
        # OpenAPI 3.x
        if 'components' in self.spec and 'schemas' in self.spec['components']:
            self.schemas = self.spec['components']['schemas']
        # Swagger 2.0
        elif 'definitions' in self.spec:
            self.schemas = self.spec['definitions']
    
    def _extract_endpoints(self):
        """Extract all endpoints from the specification"""
        if 'paths' not in self.spec:
            return
        
        self.endpoints = []
        
        for path, path_item in self.spec['paths'].items():
            for method, operation in path_item.items():
                if method.lower() not in ['get', 'post', 'put', 'patch', 'delete', 'options', 'head']:
                    continue
                
                endpoint_info = {
                    'path': path,
                    'method': method.upper(),
                    'operation_id': operation.get('operationId', ''),
                    'summary': operation.get('summary', ''),
                    'description': operation.get('description', ''),
                    'tags': operation.get('tags', []),
                    'parameters': self._extract_parameters(operation, path_item),
                    'request_body': self._extract_request_body(operation),
                    'responses': operation.get('responses', {}),
                    'security': operation.get('security', []),
                    'deprecated': operation.get('deprecated', False)
                }
                
                self.endpoints.append(endpoint_info)
    
    def _extract_parameters(self, operation: Dict, path_item: Dict) -> List[Dict]:
        """Extract parameters from operation"""
        params = []
        
        # Parameters can be at path level or operation level
        path_params = path_item.get('parameters', [])
        operation_params = operation.get('parameters', [])
        
        all_params = path_params + operation_params
        
        for param in all_params:
            # Handle parameter reference
            if '$ref' in param:
                # Skip reference resolution for now
                continue
            
            param_info = {
                'name': param.get('name', ''),
                'in': param.get('in', ''),  # query, path, header, cookie
                'description': param.get('description', ''),
                'required': param.get('required', False),
                'schema': param.get('schema', {}),
                'type': param.get('type', param.get('schema', {}).get('type', '')),
                'format': param.get('format', param.get('schema', {}).get('format', '')),
                'example': param.get('example', param.get('schema', {}).get('example', ''))
            }
            params.append(param_info)
        
        return params
    
    def _extract_request_body(self, operation: Dict) -> Optional[Dict]:
        """Extract request body information from operation"""
        if 'requestBody' not in operation:
            return None
        
        request_body = operation['requestBody']
        content = request_body.get('content', {})
        
        body_info = {
            'required': request_body.get('required', False),
            'description': request_body.get('description', ''),
            'content_types': list(content.keys()),
            'schema': {}
        }
        
        # Get schema from first content type
        if content:
            first_content_type = list(content.keys())[0]
            body_info['schema'] = content[first_content_type].get('schema', {})
        
        return body_info
    
    def get_endpoints_summary(self) -> str:
        """Get a human-readable summary of all endpoints"""
        if not self.endpoints:
            return "No endpoints found"
        
        summary = f"Base URL: {self.base_url}\n"
        summary += f"Total Endpoints: {len(self.endpoints)}\n\n"
        
        # Group by tags
        tagged_endpoints = {}
        for endpoint in self.endpoints:
            tags = endpoint['tags'] if endpoint['tags'] else ['Untagged']
            for tag in tags:
                if tag not in tagged_endpoints:
                    tagged_endpoints[tag] = []
                tagged_endpoints[tag].append(endpoint)
        
        for tag, endpoints in tagged_endpoints.items():
            summary += f"\n{tag}:\n"
            for endpoint in endpoints:
                summary += f"  {endpoint['method']} {endpoint['path']}"
                if endpoint['summary']:
                    summary += f" - {endpoint['summary']}"
                summary += "\n"
        
        return summary
    
    def get_endpoint_details(self, path: str, method: str) -> Optional[Dict]:
        """Get detailed information about a specific endpoint"""
        for endpoint in self.endpoints:
            if endpoint['path'] == path and endpoint['method'] == method.upper():
                return endpoint
        return None
    
    def requires_authentication(self) -> bool:
        """Check if the API requires authentication"""
        return len(self.security_schemes) > 0
    
    def get_authentication_type(self) -> str:
        """Get the type of authentication required"""
        if not self.security_schemes:
            return "none"
        
        # Get first security scheme
        first_scheme = list(self.security_schemes.values())[0]
        auth_type = first_scheme.get('type', 'unknown')
        
        if auth_type == 'http':
            return first_scheme.get('scheme', 'unknown')
        
        return auth_type
    
    def get_all_endpoints(self) -> List[Dict]:
        """Get all parsed endpoints"""
        return self.endpoints
    
    def get_base_url(self) -> str:
        """Get the base URL"""
        return self.base_url
    
    def get_info(self) -> Dict[str, Any]:
        """Get API information from the specification"""
        return {
            'title': self.spec.get('info', {}).get('title', 'Unknown API'),
            'version': self.spec.get('info', {}).get('version', '1.0.0'),
            'description': self.spec.get('info', {}).get('description', ''),
            'base_url': self.base_url,
            'total_endpoints': len(self.endpoints),
            'authentication_type': self.get_authentication_type()
        }
