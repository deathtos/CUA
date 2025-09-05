"""
Computer Use Agent - Streamlit UI
A user-friendly interface for testing the Computer Use Agent locally
"""

import streamlit as st
import asyncio
import base64
from PIL import Image
import io
import os
from datetime import datetime
import json
from dotenv import load_dotenv
import threading
from typing import Optional

from agent_core import ComputerUseAgent, AgentConfig

# Load environment variables
load_dotenv()

# Page config
st.set_page_config(
    page_title="Computer Use Agent POC",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .stButton>button {
        width: 100%;
    }
    .action-log {
        font-family: monospace;
        font-size: 0.9em;
        background-color: #f0f0f0;
        padding: 10px;
        border-radius: 5px;
        margin: 5px 0;
    }
    .safety-warning {
        background-color: #fff3cd;
        border: 1px solid #ffc107;
        border-radius: 5px;
        padding: 10px;
        margin: 10px 0;
    }
    .success-message {
        background-color: #d4edda;
        border: 1px solid #28a745;
        border-radius: 5px;
        padding: 10px;
        margin: 10px 0;
    }
    .error-message {
        background-color: #f8d7da;
        border: 1px solid #dc3545;
        border-radius: 5px;
        padding: 10px;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'agent' not in st.session_state:
    st.session_state.agent = None
if 'agent_initialized' not in st.session_state:
    st.session_state.agent_initialized = False
if 'task_history' not in st.session_state:
    st.session_state.task_history = []
if 'current_screenshot' not in st.session_state:
    st.session_state.current_screenshot = None
if 'is_running' not in st.session_state:
    st.session_state.is_running = False
if 'action_log' not in st.session_state:
    st.session_state.action_log = []

def validate_config():
    """Validate the configuration settings"""
    errors = []
    
    endpoint = st.session_state.get('endpoint', '').strip()
    if not endpoint:
        errors.append("Azure OpenAI Endpoint is required")
    elif not endpoint.startswith('https://'):
        errors.append("Endpoint must start with https://")
    
    use_azure_ad = st.session_state.get('use_azure_ad', False)
    if not use_azure_ad:
        api_key = st.session_state.get('api_key', '').strip()
        if not api_key:
            errors.append("API Key is required when not using Azure AD authentication")
    
    deployment_name = st.session_state.get('deployment_name', '').strip()
    if not deployment_name:
        errors.append("Deployment name is required")
    
    return errors

async def initialize_agent():
    """Initialize the Computer Use Agent"""
    config = AgentConfig(
        endpoint=st.session_state.endpoint,
        api_key=st.session_state.api_key if not st.session_state.use_azure_ad else None,
        deployment_name=st.session_state.deployment_name,
        use_azure_ad=st.session_state.use_azure_ad,
        display_width=st.session_state.display_width,
        display_height=st.session_state.display_height,
        api_version=st.session_state.api_version,
        max_iterations=st.session_state.max_iterations,
        headless=st.session_state.headless,
        start_url=st.session_state.start_url
    )
    
    agent = ComputerUseAgent(config)
    await agent.initialize_browser()
    
    # Take initial screenshot
    screenshot = await agent.take_screenshot()
    st.session_state.current_screenshot = screenshot
    
    return agent

async def cleanup_agent():
    """Cleanup the agent resources"""
    if st.session_state.agent:
        await st.session_state.agent.cleanup()
        st.session_state.agent = None
        st.session_state.agent_initialized = False

def display_screenshot(screenshot_b64: str, caption: str = "Current Browser View"):
    """Display a screenshot from base64 string"""
    try:
        img_data = base64.b64decode(screenshot_b64)
        img = Image.open(io.BytesIO(img_data))
        st.image(img, caption=caption, use_column_width=True)
    except Exception as e:
        st.error(f"Failed to display screenshot: {e}")

async def execute_task_wrapper(task_description: str):
    """Wrapper for executing tasks"""
    st.session_state.is_running = True
    st.session_state.action_log = []
    
    # Create placeholders for dynamic updates
    progress_placeholder = st.empty()
    log_placeholder = st.empty()
    screenshot_placeholder = st.empty()
    
    async def progress_callback(current, total):
        progress_placeholder.progress(current / total, f"Iteration {current}/{total}")
    
    async def safety_callback(checks):
        # In a real implementation, you'd want to handle this better
        # For now, we'll auto-approve with a warning
        st.warning("⚠️ Safety checks detected. Auto-approving for POC purposes.")
        return True
    
    try:
        results = await st.session_state.agent.execute_task(
            task_description,
            safety_callback=safety_callback,
            progress_callback=progress_callback
        )
        
        # Update task history
        st.session_state.task_history.append({
            "timestamp": datetime.now().isoformat(),
            "task": task_description,
            "results": results
        })
        
        # Update screenshot
        if results.get("final_state", {}).get("screenshot"):
            st.session_state.current_screenshot = results["final_state"]["screenshot"]
        
        return results
        
    except Exception as e:
        st.error(f"Task execution failed: {e}")
        return {"error": str(e)}
    finally:
        st.session_state.is_running = False

# Main UI
st.title("🤖 Computer Use Agent POC")
st.markdown("### Autonomous Browser Control with AI")

# Sidebar - Configuration
with st.sidebar:
    st.header("⚙️ Configuration")
    
    with st.expander("Azure OpenAI Settings", expanded=True):
        st.text_input(
            "Endpoint",
            value=os.getenv("AZURE_OPENAI_ENDPOINT", ""),
            key="endpoint",
            help="Your Azure OpenAI endpoint URL"
        )
        
        use_azure_ad = st.checkbox(
            "Use Azure AD Authentication",
            value=os.getenv("USE_AZURE_AD", "false").lower() == "true",
            key="use_azure_ad"
        )
        
        if not use_azure_ad:
            st.text_input(
                "API Key",
                value=os.getenv("AZURE_OPENAI_API_KEY", ""),
                type="password",
                key="api_key",
                help="Your Azure OpenAI API key"
            )
        
        st.text_input(
            "Deployment Name",
            value=os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", "computer-use-preview"),
            key="deployment_name",
            help="The name of your computer-use-preview deployment"
        )
        
        st.text_input(
            "API Version",
            value=os.getenv("API_VERSION", "preview"),
            key="api_version",
            help="API version to use"
        )
    
    with st.expander("Browser Settings", expanded=False):
        col1, col2 = st.columns(2)
        with col1:
            st.number_input(
                "Display Width",
                value=int(os.getenv("DISPLAY_WIDTH", 1024)),
                min_value=800,
                max_value=1920,
                key="display_width"
            )
        with col2:
            st.number_input(
                "Display Height",
                value=int(os.getenv("DISPLAY_HEIGHT", 768)),
                min_value=600,
                max_value=1080,
                key="display_height"
            )
        
        st.text_input(
            "Start URL",
            value="https://www.bing.com",
            key="start_url",
            help="Initial URL to load"
        )
        
        st.checkbox(
            "Headless Mode",
            value=False,
            key="headless",
            help="Run browser in headless mode (no UI)"
        )
    
    with st.expander("Agent Settings", expanded=False):
        st.number_input(
            "Max Iterations",
            value=int(os.getenv("MAX_ITERATIONS", 5)),
            min_value=1,
            max_value=20,
            key="max_iterations",
            help="Maximum number of action iterations"
        )
    
    st.divider()
    
    # Initialize/Cleanup buttons
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🚀 Initialize Agent", disabled=st.session_state.agent_initialized):
            errors = validate_config()
            if errors:
                for error in errors:
                    st.error(error)
            else:
                with st.spinner("Initializing browser..."):
                    try:
                        st.session_state.agent = asyncio.run(initialize_agent())
                        st.session_state.agent_initialized = True
                        st.success("✅ Agent initialized successfully!")
                    except Exception as e:
                        st.error(f"Failed to initialize: {e}")
    
    with col2:
        if st.button("🛑 Stop Agent", disabled=not st.session_state.agent_initialized):
            with st.spinner("Stopping agent..."):
                asyncio.run(cleanup_agent())
                st.success("Agent stopped")

# Main content area
if not st.session_state.agent_initialized:
    st.info("👈 Please configure and initialize the agent from the sidebar to begin")
else:
    # Task execution area
    tab1, tab2, tab3, tab4 = st.tabs(["🎯 Task Execution", "📸 Browser View", "📝 Action Log", "📊 Task History"])
    
    with tab1:
        st.subheader("Task Execution")
        
        # Predefined tasks for easy testing
        st.markdown("#### Quick Tasks")
        col1, col2, col3 = st.columns(3)
        
        quick_tasks = {
            "Search for AI news": "Search for the latest artificial intelligence news on Bing",
            "Visit Wikipedia": "Navigate to Wikipedia and search for 'Computer Science'",
            "Check weather": "Search for current weather in New York",
            "Simple calculation": "Search for 'calculator' and calculate 25 * 4",
            "Navigate to GitHub": "Go to github.com and search for 'machine learning'",
            "Fill a form": "Go to google.com and search for 'contact form example', then try to fill out a simple form"
        }
        
        task_description = st.text_area(
            "Task Description",
            placeholder="Describe what you want the agent to do...",
            height=100,
            key="task_input"
        )
        
        for idx, (task_name, task_desc) in enumerate(quick_tasks.items()):
            if idx % 3 == 0:
                col = col1
            elif idx % 3 == 1:
                col = col2
            else:
                col = col3
            
            with col:
                if st.button(task_name, key=f"quick_task_{idx}"):
                    st.session_state.task_input = task_desc
                    st.rerun()
        
        st.divider()
        
        col1, col2 = st.columns([3, 1])
        with col1:
            execute_button = st.button(
                "▶️ Execute Task",
                disabled=st.session_state.is_running or not task_description,
                type="primary"
            )
        with col2:
            if st.button("⏹️ Stop Execution", disabled=not st.session_state.is_running):
                if st.session_state.agent:
                    st.session_state.agent.stop()
        
        if execute_button and task_description:
            with st.spinner("Executing task..."):
                results = asyncio.run(execute_task_wrapper(task_description))
                
                if "error" in results:
                    st.error(f"Task failed: {results['error']}")
                else:
                    st.success("✅ Task execution completed!")
                    
                    # Display summary
                    if results.get("iterations"):
                        st.markdown("#### Execution Summary")
                        total_actions = sum(len(it.get("actions", [])) for it in results["iterations"])
                        st.metric("Total Iterations", len(results["iterations"]))
                        st.metric("Total Actions", total_actions)
                        
                        # Display final URL if available
                        if results.get("final_state", {}).get("url"):
                            st.info(f"Final URL: {results['final_state']['url']}")
    
    with tab2:
        st.subheader("Browser View")
        
        if st.button("🔄 Refresh Screenshot"):
            if st.session_state.agent and st.session_state.agent.page:
                screenshot = asyncio.run(st.session_state.agent.take_screenshot())
                st.session_state.current_screenshot = screenshot
                st.rerun()
        
        if st.session_state.current_screenshot:
            display_screenshot(st.session_state.current_screenshot)
        else:
            st.info("No screenshot available. Execute a task to see the browser view.")
    
    with tab3:
        st.subheader("Action Log")
        
        if st.session_state.agent and st.session_state.agent.action_history:
            for idx, action in enumerate(st.session_state.agent.action_history):
                with st.expander(f"Action {idx + 1}: {action['type']}", expanded=False):
                    st.json(action)
        else:
            st.info("No actions logged yet. Execute a task to see the action log.")
    
    with tab4:
        st.subheader("Task History")
        
        if st.session_state.task_history:
            for task in reversed(st.session_state.task_history):
                with st.expander(f"{task['timestamp']}: {task['task'][:50]}...", expanded=False):
                    st.json(task)
            
            # Export functionality
            if st.button("📥 Export History as JSON"):
                json_str = json.dumps(st.session_state.task_history, indent=2)
                st.download_button(
                    label="Download JSON",
                    data=json_str,
                    file_name=f"cua_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
        else:
            st.info("No task history yet. Execute some tasks to build history.")

# Footer
st.divider()
st.markdown("""
<div style='text-align: center; color: #666;'>
    <p>Computer Use Agent POC | ⚠️ For testing purposes only</p>
    <p>Always run in a controlled environment with no access to sensitive data</p>
</div>
""", unsafe_allow_html=True)