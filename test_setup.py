"""
Test script to verify the Computer Use Agent setup
"""

import asyncio
import os
import sys
from dotenv import load_dotenv

def test_imports():
    """Test if all required modules can be imported"""
    print("Testing imports...")
    try:
        import streamlit
        print("✓ Streamlit imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import Streamlit: {e}")
        return False
    
    try:
        import openai
        print("✓ OpenAI imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import OpenAI: {e}")
        return False
    
    try:
        from azure.identity import DefaultAzureCredential
        print("✓ Azure Identity imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import Azure Identity: {e}")
        return False
    
    try:
        from playwright.async_api import async_playwright
        print("✓ Playwright imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import Playwright: {e}")
        return False
    
    try:
        from agent_core import ComputerUseAgent, AgentConfig
        print("✓ Agent core imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import agent_core: {e}")
        return False
    
    return True

def test_environment():
    """Test environment configuration"""
    print("\nTesting environment configuration...")
    load_dotenv()
    
    warnings = []
    
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    if not endpoint:
        warnings.append("AZURE_OPENAI_ENDPOINT not set in .env")
    elif endpoint == "https://YOUR-RESOURCE-NAME.openai.azure.com/openai/v1/":
        warnings.append("AZURE_OPENAI_ENDPOINT still has placeholder value")
    else:
        print(f"✓ Endpoint configured: {endpoint[:30]}...")
    
    use_azure_ad = os.getenv("USE_AZURE_AD", "false").lower() == "true"
    if not use_azure_ad:
        api_key = os.getenv("AZURE_OPENAI_API_KEY")
        if not api_key:
            warnings.append("AZURE_OPENAI_API_KEY not set in .env")
        elif api_key == "your-api-key-here":
            warnings.append("AZURE_OPENAI_API_KEY still has placeholder value")
        else:
            print(f"✓ API Key configured (length: {len(api_key)})")
    else:
        print("✓ Using Azure AD authentication")
    
    deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME")
    if not deployment:
        warnings.append("AZURE_OPENAI_DEPLOYMENT_NAME not set")
    else:
        print(f"✓ Deployment name: {deployment}")
    
    return warnings

async def test_playwright():
    """Test Playwright browser launch"""
    print("\nTesting Playwright browser...")
    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            await page.goto("https://www.example.com")
            title = await page.title()
            await browser.close()
            print(f"✓ Playwright working - loaded page with title: {title}")
            return True
    except Exception as e:
        print(f"✗ Playwright test failed: {e}")
        print("  Try running: playwright install chromium")
        return False

def main():
    """Run all tests"""
    print("=" * 50)
    print("Computer Use Agent POC - Setup Test")
    print("=" * 50)
    
    # Test imports
    if not test_imports():
        print("\n❌ Import test failed. Please run setup.bat first.")
        sys.exit(1)
    
    # Test environment
    warnings = test_environment()
    
    # Test Playwright
    playwright_ok = asyncio.run(test_playwright())
    
    # Summary
    print("\n" + "=" * 50)
    print("Test Summary")
    print("=" * 50)
    
    if warnings:
        print("\n⚠️ Configuration warnings:")
        for warning in warnings:
            print(f"  - {warning}")
        print("\nPlease edit the .env file with your Azure OpenAI credentials.")
    
    if not playwright_ok:
        print("\n⚠️ Playwright is not properly installed.")
        print("Run: playwright install chromium")
    
    if not warnings and playwright_ok:
        print("\n✅ All tests passed! The POC is ready to use.")
        print("\nRun 'run.bat' or 'streamlit run app.py' to start the application.")
    else:
        print("\n⚠️ Please fix the issues above before running the application.")

if __name__ == "__main__":
    main()