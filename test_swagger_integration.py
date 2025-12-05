"""
Quick test script for Swagger parser functionality
"""

from swagger_parser import SwaggerParser
from test_generator import TestGenerator

print("Testing Swagger Parser...")
print("=" * 60)

# Test with Petstore API
url = "https://petstore.swagger.io/v2/swagger.json"

try:
    print(f"Loading Swagger from: {url}")
    parser = SwaggerParser()
    parser.load_from_url(url)
    
    print("\nAPI Info:")
    info = parser.get_info()
    for key, value in info.items():
        print(f"  {key}: {value}")
    
    print("\nEndpoints Summary:")
    print(parser.get_endpoints_summary())
    
    print("\nGenerating tests...")
    generator = TestGenerator(parser, auth_required=False)
    test_file = generator.generate_tests("test_petstore_api.py")
    
    print(f"\n✅ Test file generated: {test_file}")
    print(generator.get_test_summary())
    
except Exception as e:
    print(f"❌ Error: {str(e)}")
    import traceback
    traceback.print_exc()
