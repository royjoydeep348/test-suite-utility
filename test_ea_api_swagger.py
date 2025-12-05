"""
Test EA API Swagger URL
"""

from swagger_parser import SwaggerParser
from test_generator import TestGenerator

print("Testing EA API Swagger...")
print("=" * 60)

url = "http://eaapi.somee.com/swagger/v1/swagger.json"

try:
    print(f"Loading Swagger from: {url}")
    parser = SwaggerParser()
    parser.load_from_url(url)
    
    print("\n✅ Swagger loaded successfully!\n")
    
    # Get API info
    api_info = parser.get_info()
    print("API Information:")
    for key, value in api_info.items():
        print(f"  {key}: {value}")
    
    print("\n" + "=" * 60)
    print("Endpoints Summary:")
    print("=" * 60)
    print(parser.get_endpoints_summary())
    
    print("\n" + "=" * 60)
    print("Generating tests...")
    print("=" * 60)
    generator = TestGenerator(parser, auth_required=True)
    test_file = generator.generate_tests("test_ea_api_generated.py")
    
    print(f"\n✅ Test file generated: {test_file}")
    print(generator.get_test_summary())
    
except Exception as e:
    print(f"\n❌ Error: {str(e)}")
    import traceback
    traceback.print_exc()
