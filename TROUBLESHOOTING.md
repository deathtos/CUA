# Troubleshooting Setup Issues

## Common Installation Problems and Solutions

### 1. Wheel Building Errors

If you see "Getting requirements to build wheel did not run successfully", try these solutions:

#### Solution A: Install Build Tools
1. Download and install Microsoft C++ Build Tools:
   - Go to: https://visualstudio.microsoft.com/visual-cpp-build-tools/
   - Download and run the installer
   - Select "C++ build tools" workload
   - Restart your computer after installation

#### Solution B: Use Pre-built Wheels
Instead of building from source, install pre-built wheel files:

```bash
# Activate your virtual environment first
venv\Scripts\activate

# Install packages without building
pip install --only-binary :all: streamlit
pip install --only-binary :all: openai
pip install --only-binary :all: playwright
```

#### Solution C: Manual Package Installation
Run the `setup_manual.bat` script which installs packages one by one:

```bash
setup_manual.bat
```

### 2. Python Version Issues

Make sure you have Python 3.8 or higher:

```bash
python --version
```

If you have Python 3.11 or 3.12, some packages might have compatibility issues. Try Python 3.10:
- Download from: https://www.python.org/downloads/release/python-31011/

### 3. Alternative Installation Methods

#### Method 1: Use Conda
If pip is giving you trouble, try Anaconda:

```bash
# Install Anaconda from https://www.anaconda.com/
conda create -n cua python=3.10
conda activate cua
conda install streamlit
pip install openai azure-identity playwright python-dotenv
```

#### Method 2: Install Without Virtual Environment (Not Recommended)
```bash
pip install --user streamlit openai azure-identity playwright python-dotenv Pillow
```

### 4. Package-Specific Issues

#### Streamlit
If Streamlit fails to install:
```bash
pip install streamlit==1.28.0
# or try
pip install --no-cache-dir streamlit
```

#### Azure-Identity
For Azure Identity issues:
```bash
pip install azure-identity==1.14.0
# or
pip install --no-deps azure-identity
pip install msal msal-extensions
```

#### Playwright
For Playwright issues:
```bash
pip install playwright==1.39.0
playwright install chromium
# If browser install fails:
playwright install --with-deps chromium
```

### 5. Quick Verification

After installation, run this to check:

```bash
python test_setup.py
```

### 6. Clean Reinstall

If nothing works, try a clean reinstall:

```bash
# Delete the virtual environment
rmdir /s venv

# Clear pip cache
pip cache purge

# Start fresh
python -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip setuptools wheel
setup_manual.bat
```

### 7. System Requirements

Ensure you have:
- Windows 10/11 (64-bit)
- At least 4GB RAM
- 2GB free disk space
- Internet connection for package downloads
- Administrator privileges (for some packages)

### 8. Firewall/Proxy Issues

If behind a corporate firewall:

```bash
# Set proxy (replace with your proxy details)
set HTTP_PROXY=http://proxy.company.com:8080
set HTTPS_PROXY=http://proxy.company.com:8080

# Install with proxy
pip install --proxy http://proxy.company.com:8080 streamlit
```

### 9. Still Having Issues?

1. Check the specific error message
2. Look for the package name that's failing
3. Try installing just that package separately:
   ```bash
   pip install [problem-package] --verbose
   ```
4. Search for pre-built wheels at: https://www.lfd.uci.edu/~gohlke/pythonlibs/
5. Consider using Google Colab or a cloud environment for testing

### Contact for Help

If you continue to have issues:
1. Note the exact error message
2. Check your Python version: `python --version`
3. Check your pip version: `pip --version`
4. Save the full error log when running setup