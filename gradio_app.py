"""
Gradio UI Interface for API Testing
Provides a web interface to input Swagger specifications and run tests
"""

import gradio as gr
import os
import sys
import subprocess
import tempfile
from typing import Tuple, Optional
from datetime import datetime
from swagger_parser import SwaggerParser
from test_generator import TestGenerator
from postman_generator import PostmanGenerator


class APITestingUI:
    """Gradio UI for API testing with Swagger integration"""
    
    def __init__(self):
        self.parser = None
        self.test_file = None
        self.last_report = None
        self.postman_file = None
        
    def process_swagger_url(self, url: str, auth_required: bool) -> Tuple[str, str, str]:
        """
        Process Swagger URL and generate tests
        
        Args:
            url: URL to Swagger specification
            auth_required: Whether authentication is required
            
        Returns:
            Tuple of (status message, API info, endpoints summary)
        """
        try:
            if not url or not url.strip():
                return "❌ Error: Please provide a Swagger URL", "", ""
            
            # Initialize parser
            self.parser = SwaggerParser()
            
            # Load from URL
            status_msg = f"⏳ Loading Swagger from URL: {url}\n"
            self.parser.load_from_url(url)
            status_msg += "✅ Swagger specification loaded successfully!\n\n"
            
            # Get API info
            api_info = self.parser.get_info()
            info_text = f"""📋 **API Information:**
- **Title:** {api_info['title']}
- **Version:** {api_info['version']}
- **Base URL:** {api_info['base_url']}
- **Total Endpoints:** {api_info['total_endpoints']}
- **Authentication Type:** {api_info['authentication_type']}
"""
            
            # Get endpoints summary
            endpoints_summary = self.parser.get_endpoints_summary()
            
            # Generate tests
            status_msg += "🔨 Generating test cases...\n"
            generator = TestGenerator(self.parser, auth_required=auth_required)
            self.test_file = generator.generate_tests()
            
            status_msg += f"✅ Test file generated: {os.path.basename(self.test_file)}\n"
            status_msg += f"\n{generator.get_test_summary()}"
            
            return status_msg, info_text, endpoints_summary
            
        except Exception as e:
            return f"❌ Error: {str(e)}", "", ""
    
    def process_swagger_file(self, file, auth_required: bool) -> Tuple[str, str, str]:
        """
        Process uploaded Swagger file and generate tests
        
        Args:
            file: Uploaded file object
            auth_required: Whether authentication is required
            
        Returns:
            Tuple of (status message, API info, endpoints summary)
        """
        try:
            if file is None:
                return "❌ Error: Please upload a Swagger file", "", ""
            
            # Read file content
            if hasattr(file, 'name'):
                filename = os.path.basename(file.name)
                with open(file.name, 'r', encoding='utf-8') as f:
                    content = f.read()
            else:
                filename = "swagger.json"
                content = file
            
            # Initialize parser
            self.parser = SwaggerParser()
            
            # Load from file
            status_msg = f"⏳ Loading Swagger from file: {filename}\n"
            self.parser.load_from_file(content, filename)
            status_msg += "✅ Swagger specification loaded successfully!\n\n"
            
            # Get API info
            api_info = self.parser.get_info()
            info_text = f"""📋 **API Information:**
- **Title:** {api_info['title']}
- **Version:** {api_info['version']}
- **Base URL:** {api_info['base_url']}
- **Total Endpoints:** {api_info['total_endpoints']}
- **Authentication Type:** {api_info['authentication_type']}
"""
            
            # Get endpoints summary
            endpoints_summary = self.parser.get_endpoints_summary()
            
            # Generate tests
            status_msg += "🔨 Generating test cases...\n"
            generator = TestGenerator(self.parser, auth_required=auth_required)
            self.test_file = generator.generate_tests()
            
            status_msg += f"✅ Test file generated: {os.path.basename(self.test_file)}\n"
            status_msg += f"\n{generator.get_test_summary()}"
            
            return status_msg, info_text, endpoints_summary
            
        except Exception as e:
            return f"❌ Error: {str(e)}", "", ""
    
    def run_tests(self, verbose: bool = True) -> Tuple[str, str]:
        """
        Run the generated tests
        
        Args:
            verbose: Whether to show verbose output
            
        Returns:
            Tuple of (test results, HTML report path)
        """
        try:
            if not self.test_file or not os.path.exists(self.test_file):
                return "❌ Error: No test file generated. Please load a Swagger specification first.", ""
            
            # Prepare pytest command
            test_filename = os.path.basename(self.test_file)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            report_file = f"test_report_{timestamp}.html"
            
            # Use virtual environment Python if available
            venv_python = os.path.join(os.getcwd(), ".venv", "Scripts", "python.exe")
            python_exe = venv_python if os.path.exists(venv_python) else sys.executable
            
            pytest_args = [
                python_exe, "-m", "pytest",
                test_filename,
                "--html=" + report_file,
                "--self-contained-html",
                "--tb=short"
            ]
            
            if verbose:
                pytest_args.append("-v")
            else:
                pytest_args.append("-q")
            
            # Run tests
            result_msg = f"🧪 Running tests from: {test_filename}\n"
            result_msg += f"📊 Report will be saved to: {report_file}\n\n"
            result_msg += "=" * 60 + "\n"
            
            result = subprocess.run(
                pytest_args,
                capture_output=True,
                text=True,
                cwd=os.getcwd()
            )
            
            # Combine stdout and stderr
            output = result.stdout
            if result.stderr:
                output += "\n" + result.stderr
            
            result_msg += output
            result_msg += "\n" + "=" * 60 + "\n"
            
            if result.returncode == 0:
                result_msg += "\n✅ All tests passed!\n"
            else:
                result_msg += "\n⚠️ Some tests failed. Check the report for details.\n"
            # Save report path
            self.last_report = report_file if os.path.exists(report_file) else None
            report_path = os.path.abspath(report_file) if self.last_report else "Report not generated"
            
            # Generate Postman collection
            postman_msg = ""
            if self.parser:
                try:
                    result_msg += "\n" + "=" * 60 + "\n"
                    result_msg += "🔧 Generating Postman collection...\n"
                    
                    postman_gen = PostmanGenerator(self.parser, auth_required=True)
                    api_info = self.parser.get_info()
                    collection_name = f"{api_info['title']} - Test Collection"
                    
                    postman_gen.generate_collection(collection_name)
                    postman_gen.add_login_request(username="joydeep", password="123456")
                    
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                    postman_filename = f"postman_collection_{timestamp}.json"
                    postman_path = postman_gen.save_collection(postman_filename)
                    
                    self.postman_file = postman_filename
                    result_msg += f"✅ Postman collection generated: {postman_filename}\n"
                    result_msg += f"   Path: {postman_path}\n"
                    result_msg += f"   Import this file into Postman to run the API tests\n"
                    
                    postman_msg = f"\n📮 Postman Collection: {os.path.abspath(postman_filename)}"
                except Exception as e:
                    result_msg += f"\n⚠️ Warning: Could not generate Postman collection: {str(e)}\n"
            
            return result_msg, f"Report saved to: {report_path}{postman_msg}"
            return result_msg, f"Report saved to: {report_path}"
            
        except Exception as e:
            return f"❌ Error running tests: {str(e)}", ""
    
    def view_generated_test_code(self) -> str:
        """View the generated test code"""
        try:
            if not self.test_file or not os.path.exists(self.test_file):
                return "❌ No test file generated yet. Please load a Swagger specification first."
            
            with open(self.test_file, 'r', encoding='utf-8') as f:
                code = f.read()
            
            return code
            
        except Exception as e:
            return f"❌ Error reading test file: {str(e)}"
    
    def create_interface(self):
        """Create Gradio interface"""
        
        with gr.Blocks(title="API Testing Suite - Swagger Integration") as interface:
            gr.Markdown("""
            # 🧪 API Testing Suite - Swagger/OpenAPI Integration
            
            Generate and run automated API tests from Swagger/OpenAPI specifications.
            
            ### Features:
            - ✅ Load Swagger from URL or upload file
            - ✅ Auto-generate pytest test cases
            - ✅ Support for authentication
            - ✅ Run tests and generate HTML reports
            - ✅ View generated test code
            """)
            
            with gr.Tabs():
                # Tab 1: Load Swagger
                with gr.Tab("📥 Load Swagger Specification"):
                    gr.Markdown("### Input Swagger/OpenAPI Specification")
                    
                    auth_required = gr.Checkbox(
                        label="API requires authentication (Bearer Token)",
                        value=True,
                        info="Check if the API requires authentication using the existing auth_helper"
                    )
                    
                    with gr.Row():
                        with gr.Column():
                            gr.Markdown("#### Option 1: From URL")
                            swagger_url = gr.Textbox(
                                label="Swagger URL",
                                placeholder="https://api.example.com/swagger/v1/swagger.json",
                                lines=1,
                                info="⚠️ Must be direct link to .json or .yaml file, not the Swagger UI page"
                            )
                            url_button = gr.Button("🔗 Load from URL", variant="primary")
                        
                        with gr.Column():
                            gr.Markdown("#### Option 2: Upload File")
                            swagger_file = gr.File(
                                label="Upload Swagger File",
                                file_types=[".json", ".yaml", ".yml"],
                                type="filepath"
                            )
                            file_button = gr.Button("📁 Load from File", variant="primary")
                    
                    status_output = gr.Textbox(
                        label="Status",
                        lines=8,
                        interactive=False
                    )
                    
                    with gr.Row():
                        with gr.Column():
                            api_info_output = gr.Markdown(label="API Information")
                        with gr.Column():
                            endpoints_output = gr.Textbox(
                                label="Endpoints Summary",
                                lines=10,
                                interactive=False
                            )
                
                # Tab 2: View Generated Tests
                with gr.Tab("📝 View Generated Tests"):
                    gr.Markdown("### Generated Test Code")
                    
                    refresh_button = gr.Button("🔄 Refresh Test Code", variant="secondary")
                    test_code_output = gr.Code(
                        label="Generated Test File",
                        language="python",
                        lines=20
                    )
                
                # Tab 3: Run Tests
                with gr.Tab("🧪 Run Tests"):
                    gr.Markdown("### Execute Generated Tests")
                    
                    verbose_checkbox = gr.Checkbox(
                        label="Verbose output",
                        value=True,
                        info="Show detailed test execution information"
                    )
                    
                    run_button = gr.Button("▶️ Run Tests", variant="primary", size="lg")
                    
                    test_results_output = gr.Textbox(
                        label="Test Results",
                        lines=20,
                        interactive=False
                    )
                    
                    report_path_output = gr.Textbox(
                        label="Generated Files (HTML Report & Postman Collection)",
                        interactive=False
                    )
                
                # Tab 4: Postman Collection
                with gr.Tab("📮 Postman Collection"):
                    gr.Markdown("### Generated Postman Collection")
                    gr.Markdown("""
                    After running tests, a Postman collection is automatically generated.
                    
                    **How to use:**
                    1. Run tests from the "Run Tests" tab
                    2. Find the generated `postman_collection_TIMESTAMP.json` file
                    3. Import into Postman: File → Import → Choose file
                    4. Set the `base_url` variable if needed
                    5. Run the "Login (Run this first)" request
                    6. The token is automatically saved and used for other requests
                    """)
                    
                    refresh_postman_button = gr.Button("🔄 Refresh Postman Collection", variant="secondary")
                    postman_code_output = gr.Code(
                        label="Postman Collection JSON",
                        language="json",
                        lines=20
                    )
                
                # Tab 5: Help
                with gr.Tab("ℹ️ Help"):
                    gr.Markdown("""
                    ### How to Use
                    
                    1. **Load Swagger Specification**
                       - Enter a URL to a Swagger/OpenAPI JSON or YAML file, OR
                       - Upload a Swagger/OpenAPI file from your computer
                       - Select whether authentication is required
                       - Click the corresponding button
                       
                       ⚠️ **Important**: The URL must point directly to the specification file (.json or .yaml),
                       not the Swagger UI HTML page.
                       
                       **Wrong**: `http://api.example.com/swagger/index.html` ❌
                       
                       **Right**: `http://api.example.com/swagger/v1/swagger.json` ✅ to load
                    
                    2. **Review Generated Tests**
                       - Switch to "View Generated Tests" tab
                       - Review the auto-generated pytest test code
                       - The tests are saved as `test_generated_api.py`
                    
                    3. **Run Tests**
                       - Go to "Run Tests" tab
                       - Choose verbose or quiet mode
                       - Click "Run Tests" to execute
                       - View results and HTML report location
                    
                    4. **View Reports**
                       - Open the HTML report file in your browser
                       - Reports are saved as `test_report_TIMESTAMP.html`
                    
                    ### Authentication
                    
                    If "API requires authentication" is checked, the generated tests will use
                    the existing `auth_helper.py` to obtain and use Bearer tokens.
                    
                    Make sure `config.py` and `auth_helper.py` are properly configured with
                    valid credentials.
                    
                    ### Supported Formats
                    
                    - OpenAPI 3.x (JSON/YAML)
                    - Swagger 2.0 (JSON/YAML)
                    
                    ### Finding the Correct Swagger URL
                    
                    If you only have the Swagger UI page URL:
                    1. Open the Swagger UI page in your browser
                    2. Open browser Developer Tools (F12)
                    3. Go to Network tab
                    4. Refresh the page
                    5. Look for a request to `swagger.json` or `openapi.json`
                    6. Copy that URL
                    
                    Common patterns:
                    - `/swagger/v1/swagger.json`
                    - `/swagger/v2/swagger.json`
                    - `/api-docs`
                    - `/api/swagger.json`
                    - `/openapi.json`
                    
                    ### Example URLs
                    
                    - Petstore: `https://petstore.swagger.io/v2/swagger.json`
                    - OpenAPI 3.0 Example: `https://petstore3.swagger.io/api/v3/openapi.json`
                    """)
            
            # Event handlers
            url_button.click(
                fn=self.process_swagger_url,
                inputs=[swagger_url, auth_required],
                outputs=[status_output, api_info_output, endpoints_output]
            )
            
            file_button.click(
                fn=self.process_swagger_file,
                inputs=[swagger_file, auth_required],
                outputs=[status_output, api_info_output, endpoints_output]
            )
            
            refresh_button.click(
                fn=self.view_generated_test_code,
                outputs=test_code_output
            )
            
            run_button.click(
                fn=self.run_tests,
                inputs=[verbose_checkbox],
                outputs=[test_results_output, report_path_output]
            )
            
            refresh_postman_button.click(
                fn=self.view_postman_collection,
                outputs=postman_code_output
            )
        
        return interface
    
    def view_postman_collection(self) -> str:
        """View the generated Postman collection"""
        try:
            if not self.postman_file or not os.path.exists(self.postman_file):
                return "❌ No Postman collection generated yet. Please run tests first."
            
            with open(self.postman_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            return content
            
        except Exception as e:
            return f"❌ Error reading Postman collection: {str(e)}"
    
    def launch(self, share: bool = False, server_port: int = 7860):
        """Launch the Gradio interface"""
        interface = self.create_interface()
        interface.launch(share=share, server_port=server_port)


def main():
    """Main entry point"""
    print("=" * 80)
    print("API Testing Suite - Swagger/OpenAPI Integration")
    print("=" * 80)
    print()
    
    ui = APITestingUI()
    ui.launch(share=False, server_port=7860)


if __name__ == "__main__":
    main()
