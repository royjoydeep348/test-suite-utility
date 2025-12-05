"""
Helper script to find the Swagger JSON URL from a Swagger UI page
"""

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import re


def find_swagger_json_url(swagger_ui_url: str) -> list:
    """
    Try to find the actual Swagger JSON URL from a Swagger UI page
    
    Args:
        swagger_ui_url: URL to the Swagger UI page (e.g., http://example.com/swagger/index.html)
    
    Returns:
        list: List of potential Swagger JSON URLs to try
    """
    potential_urls = []
    
    try:
        # Parse the base URL
        parsed = urlparse(swagger_ui_url)
        base_url = f"{parsed.scheme}://{parsed.netloc}"
        
        # Common patterns for Swagger JSON URLs
        common_patterns = [
            "/swagger/v1/swagger.json",
            "/swagger/v2/swagger.json",
            "/swagger/v3/swagger.json",
            "/swagger/swagger.json",
            "/api/swagger.json",
            "/api-docs",
            "/v1/api-docs",
            "/v2/api-docs",
            "/openapi.json",
            "/api/openapi.json",
        ]
        
        # Add common patterns
        for pattern in common_patterns:
            potential_urls.append(urljoin(base_url, pattern))
        
        # Try to fetch and parse the HTML page
        print(f"Fetching: {swagger_ui_url}")
        response = requests.get(swagger_ui_url, timeout=10)
        
        if response.status_code == 200:
            # Look for JSON URLs in the HTML content
            content = response.text
            
            # Pattern 1: Look for "url" in JavaScript
            js_url_pattern = r'url:\s*["\']([^"\']+\.json)["\']'
            matches = re.findall(js_url_pattern, content)
            for match in matches:
                full_url = urljoin(base_url, match)
                if full_url not in potential_urls:
                    potential_urls.insert(0, full_url)  # Add to front
            
            # Pattern 2: Look for swagger.json or openapi.json in href/src
            soup = BeautifulSoup(content, 'html.parser')
            for tag in soup.find_all(['a', 'script', 'link']):
                href = tag.get('href') or tag.get('src')
                if href and ('swagger.json' in href or 'openapi.json' in href or 'api-docs' in href):
                    full_url = urljoin(base_url, href)
                    if full_url not in potential_urls:
                        potential_urls.insert(0, full_url)
            
            # Pattern 3: Look for spec URL in meta tags
            for meta in soup.find_all('meta'):
                content_attr = meta.get('content', '')
                if 'swagger.json' in content_attr or 'openapi.json' in content_attr:
                    full_url = urljoin(base_url, content_attr)
                    if full_url not in potential_urls:
                        potential_urls.insert(0, full_url)
    
    except Exception as e:
        print(f"Error fetching page: {e}")
    
    return potential_urls


def test_swagger_url(url: str) -> bool:
    """
    Test if a URL returns valid JSON
    
    Args:
        url: URL to test
    
    Returns:
        bool: True if URL returns valid JSON
    """
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            response.json()  # Try to parse as JSON
            return True
    except:
        pass
    return False


def find_working_swagger_url(swagger_ui_url: str) -> str:
    """
    Find and return the first working Swagger JSON URL
    
    Args:
        swagger_ui_url: URL to the Swagger UI page
    
    Returns:
        str: Working Swagger JSON URL or None
    """
    print("=" * 60)
    print(f"Finding Swagger JSON URL for: {swagger_ui_url}")
    print("=" * 60)
    
    potential_urls = find_swagger_json_url(swagger_ui_url)
    
    if not potential_urls:
        print("❌ No potential URLs found")
        return None
    
    print(f"\nFound {len(potential_urls)} potential URLs to test:\n")
    
    for i, url in enumerate(potential_urls, 1):
        print(f"{i}. Testing: {url}")
        if test_swagger_url(url):
            print(f"   ✅ Success! This URL works.\n")
            print("=" * 60)
            print(f"Use this URL: {url}")
            print("=" * 60)
            return url
        else:
            print(f"   ❌ Not working")
    
    print("\n❌ No working Swagger JSON URL found")
    print("\nTry these steps:")
    print("1. Open the Swagger UI page in your browser")
    print("2. Open Developer Tools (F12)")
    print("3. Go to Network tab")
    print("4. Refresh the page")
    print("5. Look for a request to 'swagger.json' or 'openapi.json'")
    print("6. Copy that URL")
    
    return None


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python find_swagger_url.py <swagger_ui_url>")
        print("\nExample:")
        print("  python find_swagger_url.py http://eaapi.somee.com/swagger/index.html")
        sys.exit(1)
    
    swagger_ui_url = sys.argv[1]
    working_url = find_working_swagger_url(swagger_ui_url)
    
    if working_url:
        print(f"\n✅ Use this URL in Gradio: {working_url}")
    else:
        print("\n❌ Could not find working Swagger JSON URL automatically")
