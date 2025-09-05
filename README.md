# Computer Use Agent POC

A proof-of-concept implementation of Azure OpenAI's Computer Use capability with Playwright browser automation, featuring a user-friendly Streamlit interface.

## 🚀 Overview

This POC demonstrates how to build an AI agent that can:
- Control a web browser autonomously
- Execute tasks described in natural language
- Take screenshots and make decisions based on visual feedback
- Perform complex multi-step workflows

## ⚠️ Important Security Notice

**This is experimental software for demonstration purposes only.**

- Run only in a controlled test environment
- Use a low-privilege virtual machine if possible
- Never provide access to sensitive data or accounts
- Do not use on production systems

## 📋 Prerequisites

- Windows 10/11 (can be adapted for other OS)
- Python 3.8 or higher
- Azure OpenAI account with access to `computer-use-preview` model
- Available regions: eastus2, swedencentral, or southindia

## 🛠️ Installation

### Quick Setup (Windows)

1. **Clone or download the project to `D:\CUA`**

2. **Run the setup script:**
   ```cmd
   setup.bat
   ```
   This will:
   - Create a Python virtual environment
   - Install all required packages
   - Install Playwright browsers
   - Create a .env file from template

3. **Configure your credentials:**
   - Edit the `.env` file with your Azure OpenAI credentials:
   ```env
   AZURE_OPENAI_ENDPOINT=https://YOUR-RESOURCE-NAME.openai.azure.com/openai/v1/
   AZURE_OPENAI_API_KEY=your-api-key-here
   AZURE_OPENAI_DEPLOYMENT_NAME=computer-use-preview
   ```

4. **Run the application:**
   ```cmd
   run.bat
   ```
   The app will open in your browser at http://localhost:8501

### Manual Setup

If you prefer manual installation:

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install requirements
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Copy and configure .env
copy .env.template .env
# Edit .env with your credentials

# Run the app
streamlit run app.py
```

## 📱 Using the Application

### 1. Configuration (Sidebar)

**Azure OpenAI Settings:**
- Enter your endpoint URL
- Add your API key (or enable Azure AD auth)
- Specify your deployment name
- Set API version (default: preview)

**Browser Settings:**
- Display dimensions (default: 1024x768)
- Starting URL
- Headless mode option

**Agent Settings:**
- Max iterations (safety limit)

### 2. Initialize the Agent

Click "🚀 Initialize Agent" to start the browser and connect to Azure OpenAI.

### 3. Execute Tasks

**Quick Tasks:** Use predefined tasks for easy testing:
- Search for AI news
- Visit Wikipedia
- Check weather
- Simple calculations
- Navigate websites
- Fill forms

**Custom Tasks:** Enter any natural language instruction:
- "Go to Amazon and search for laptops under $1000"
- "Find the latest stock price for Microsoft"
- "Navigate to GitHub and create a new repository called 'test-repo'"

### 4. Monitor Execution

- **Browser View:** See real-time screenshots
- **Action Log:** Track all actions performed
- **Task History:** Review past executions

## 🏗️ Architecture

```
D:\CUA\
├── agent_core.py       # Core Computer Use Agent logic
├── app.py              # Streamlit UI application
├── requirements.txt    # Python dependencies
├── .env.template       # Configuration template
├── .env               # Your configuration (create from template)
├── setup.bat          # Windows setup script
├── run.bat            # Windows run script
└── README.md          # This file
```

### Key Components

1. **agent_core.py**
   - `ComputerUseAgent`: Main agent class
   - Playwright browser integration
   - Action handling (click, type, scroll, etc.)
   - Screenshot capture and processing
   - Safety check handling

2. **app.py**
   - Streamlit-based UI
   - Configuration management
   - Task execution interface
   - Real-time monitoring
   - History tracking

## 🔧 Configuration Options

### Environment Variables (.env)

```env
# Required
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/openai/v1/
AZURE_OPENAI_API_KEY=your-api-key
AZURE_OPENAI_DEPLOYMENT_NAME=computer-use-preview

# Optional
USE_AZURE_AD=false
DISPLAY_WIDTH=1024
DISPLAY_HEIGHT=768
MAX_ITERATIONS=5
API_VERSION=preview
```

## 🎯 Supported Actions

The agent can perform:
- **Mouse Actions:** Click, double-click, scroll
- **Keyboard Actions:** Type text, key combinations
- **Navigation:** Back, forward, go to URL
- **Waiting:** Pause for page loads
- **Screenshots:** Capture current view

## 🔒 Safety Features

- **Iteration Limits:** Prevents infinite loops
- **Safety Checks:** Warns about potentially risky actions
- **Manual Approval:** Option for human oversight
- **Stop Button:** Immediately halt execution
- **Sandboxed Environment:** Browser runs in isolated context

## 🐛 Troubleshooting

### Common Issues

1. **"Python is not installed"**
   - Install Python 3.8+ from python.org
   - Add Python to system PATH

2. **"Failed to install Playwright browsers"**
   - Run: `playwright install --with-deps chromium`

3. **"API Key error"**
   - Verify your Azure OpenAI credentials
   - Check endpoint format (must include /openai/v1/)
   - Ensure model deployment exists

4. **"Browser doesn't appear"**
   - Check headless mode setting
   - Ensure display settings are appropriate
   - Try running with headless=False

## 📊 Limitations

- Max 5-20 iterations per task (configurable)
- Browser-only interactions (no desktop control)
- Requires active internet connection
- Subject to Azure OpenAI rate limits
- Drag actions not currently supported

## 🚦 API Requirements

- Azure OpenAI resource in supported region
- Access to `computer-use-preview` model (requires approval)
- Sufficient quota for API calls
- Network access to Azure endpoints

## 🤝 Contributing

This is a POC for demonstration purposes. Feel free to extend and modify for your testing needs.

## 📜 License

This POC is provided as-is for educational and testing purposes only.

## 🔗 Resources

- [Azure OpenAI Computer Use Documentation](https://learn.microsoft.com/azure/ai-foundry/openai/how-to/computer-use)
- [Playwright Documentation](https://playwright.dev/python/)
- [Streamlit Documentation](https://docs.streamlit.io/)

## ⚡ Quick Test Commands

After setup, test the agent with these tasks:

1. "Search for 'artificial intelligence' on Wikipedia"
2. "Go to google.com and search for weather"
3. "Navigate to github.com"
4. "Find a calculator online and calculate 42 * 7"

---

**Remember:** Always run in a safe, isolated environment. Never use with production systems or sensitive data.