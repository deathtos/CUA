"""
Computer Use Agent Core Module
Handles the integration between Azure OpenAI's computer-use-preview model and Playwright
"""

import asyncio
import base64
import os
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
import json
from datetime import datetime

from openai import AzureOpenAI
from azure.identity import DefaultAzureCredential, get_bearer_token_provider
from playwright.async_api import async_playwright, TimeoutError, Page, Browser


@dataclass
class AgentConfig:
    """Configuration for the Computer Use Agent"""
    endpoint: str
    api_key: Optional[str] = None
    deployment_name: str = "computer-use-preview"
    use_azure_ad: bool = False
    display_width: int = 1024
    display_height: int = 768
    api_version: str = "preview"
    max_iterations: int = 5
    headless: bool = False
    start_url: str = "https://www.bing.com"


class ComputerUseAgent:
    """Main Computer Use Agent class that interfaces with Azure OpenAI and Playwright"""
    
    # Key mapping for special keys in Playwright
    KEY_MAPPING = {
        "/": "Slash", "\\": "Backslash", "alt": "Alt", "arrowdown": "ArrowDown",
        "arrowleft": "ArrowLeft", "arrowright": "ArrowRight", "arrowup": "ArrowUp",
        "backspace": "Backspace", "ctrl": "Control", "delete": "Delete", 
        "enter": "Enter", "esc": "Escape", "shift": "Shift", "space": " ",
        "tab": "Tab", "win": "Meta", "cmd": "Meta", "super": "Meta", "option": "Alt"
    }
    
    def __init__(self, config: AgentConfig):
        self.config = config
        self.client = self._initialize_client()
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        self.last_successful_screenshot: Optional[str] = None
        self.action_history: List[Dict[str, Any]] = []
        self.is_running = False
        
    def _initialize_client(self) -> AzureOpenAI:
        """Initialize the Azure OpenAI client"""
        if self.config.use_azure_ad:
            token_provider = get_bearer_token_provider(
                DefaultAzureCredential(), "https://cognitiveservices.azure.com/.default"
            )
            return AzureOpenAI(
                base_url=self.config.endpoint,
                azure_ad_token_provider=token_provider,
                api_version=self.config.api_version
            )
        else:
            return AzureOpenAI(
                base_url=self.config.endpoint,
                api_key=self.config.api_key,
                api_version=self.config.api_version
            )
    
    async def initialize_browser(self):
        """Initialize Playwright browser"""
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(
            headless=self.config.headless,
            args=[
                f"--window-size={self.config.display_width},{self.config.display_height}",
                "--disable-extensions"
            ]
        )
        
        context = await self.browser.new_context(
            viewport={
                "width": self.config.display_width,
                "height": self.config.display_height
            },
            accept_downloads=True
        )
        
        self.page = await context.new_page()
        await self.page.goto(self.config.start_url, wait_until="domcontentloaded")
        
    async def cleanup(self):
        """Cleanup browser resources"""
        if self.page:
            await self.page.close()
        if self.browser:
            await self.browser.close()
        if hasattr(self, 'playwright'):
            await self.playwright.stop()
    
    def validate_coordinates(self, x: int, y: int) -> tuple:
        """Ensure coordinates are within display bounds"""
        return (
            max(0, min(x, self.config.display_width)),
            max(0, min(y, self.config.display_height))
        )
    
    async def take_screenshot(self) -> str:
        """Take a screenshot and return base64 encoding"""
        if not self.page:
            raise ValueError("Browser not initialized")
            
        try:
            screenshot_bytes = await self.page.screenshot(full_page=False)
            self.last_successful_screenshot = base64.b64encode(screenshot_bytes).decode("utf-8")
            return self.last_successful_screenshot
        except Exception as e:
            print(f"Screenshot failed: {e}")
            if self.last_successful_screenshot:
                print("Using cached screenshot from previous successful capture")
                return self.last_successful_screenshot
            raise
    
    async def handle_action(self, action: Any) -> Dict[str, Any]:
        """Handle different action types from the model"""
        if not self.page:
            raise ValueError("Browser not initialized")
            
        action_type = action.type
        action_result = {
            "type": action_type,
            "timestamp": datetime.now().isoformat(),
            "success": True,
            "details": {}
        }
        
        try:
            if action_type == "drag":
                action_result["success"] = False
                action_result["details"]["message"] = "Drag action not supported"
                print("Drag action is not supported in this implementation. Skipping.")
                
            elif action_type == "click":
                button = getattr(action, "button", "left")
                x, y = self.validate_coordinates(action.x, action.y)
                
                action_result["details"] = {"x": x, "y": y, "button": button}
                print(f"\tAction: click at ({x}, {y}) with button '{button}'")
                
                if button == "back":
                    await self.page.go_back()
                elif button == "forward":
                    await self.page.go_forward()
                elif button == "wheel":
                    await self.page.mouse.wheel(x, y)
                else:
                    button_type = {"left": "left", "right": "right", "middle": "middle"}.get(button, "left")
                    await self.page.mouse.click(x, y, button=button_type)
                    try:
                        await self.page.wait_for_load_state("domcontentloaded", timeout=3000)
                    except TimeoutError:
                        pass
                    
            elif action_type == "double_click":
                x, y = self.validate_coordinates(action.x, action.y)
                action_result["details"] = {"x": x, "y": y}
                print(f"\tAction: double click at ({x}, {y})")
                await self.page.mouse.dblclick(x, y)
                
            elif action_type == "scroll":
                scroll_x = getattr(action, "scroll_x", 0)
                scroll_y = getattr(action, "scroll_y", 0)
                x, y = self.validate_coordinates(action.x, action.y)
                
                action_result["details"] = {
                    "x": x, "y": y, 
                    "scroll_x": scroll_x, 
                    "scroll_y": scroll_y
                }
                print(f"\tAction: scroll at ({x}, {y}) with offsets ({scroll_x}, {scroll_y})")
                await self.page.mouse.move(x, y)
                await self.page.evaluate(f"window.scrollBy({{left: {scroll_x}, top: {scroll_y}, behavior: 'smooth'}});")
                
            elif action_type == "keypress":
                keys = getattr(action, "keys", [])
                action_result["details"]["keys"] = keys
                print(f"\tAction: keypress {keys}")
                mapped_keys = [self.KEY_MAPPING.get(key.lower(), key) for key in keys]
                
                if len(mapped_keys) > 1:
                    for key in mapped_keys:
                        await self.page.keyboard.down(key)
                    await asyncio.sleep(0.1)
                    for key in reversed(mapped_keys):
                        await self.page.keyboard.up(key)
                else:
                    for key in mapped_keys:
                        await self.page.keyboard.press(key)
                        
            elif action_type == "type":
                text = getattr(action, "text", "")
                action_result["details"]["text"] = text
                print(f"\tAction: type text: {text}")
                await self.page.keyboard.type(text, delay=20)
                
            elif action_type == "wait":
                ms = getattr(action, "ms", 1000)
                action_result["details"]["ms"] = ms
                print(f"\tAction: wait {ms}ms")
                await asyncio.sleep(ms / 1000)
                
            elif action_type == "screenshot":
                print("\tAction: screenshot")
                
            else:
                action_result["success"] = False
                action_result["details"]["message"] = f"Unrecognized action: {action_type}"
                print(f"\tUnrecognized action: {action_type}")
                
        except Exception as e:
            action_result["success"] = False
            action_result["error"] = str(e)
            print(f"Error handling action {action_type}: {e}")
            
        self.action_history.append(action_result)
        return action_result
    
    async def process_model_response(
        self, 
        response: Any, 
        safety_callback=None,
        progress_callback=None
    ) -> Dict[str, Any]:
        """Process the model's response and execute actions"""
        results = {
            "iterations": [],
            "completed": False,
            "final_state": None
        }
        
        for iteration in range(self.config.max_iterations):
            if not self.is_running:
                results["stopped_by_user"] = True
                break
                
            iteration_data = {
                "iteration": iteration + 1,
                "response_id": getattr(response, 'id', 'unknown'),
                "actions": [],
                "reasoning": [],
                "messages": []
            }
            
            if not hasattr(response, 'output') or not response.output:
                print("No output from model.")
                break
            
            response_id = getattr(response, 'id', 'unknown')
            print(f"\nIteration {iteration + 1} - Response ID: {response_id}\n")
            
            if progress_callback:
                await progress_callback(iteration + 1, self.config.max_iterations)
            
            # Process output items
            for item in response.output:
                if hasattr(item, 'type'):
                    if item.type == "text":
                        message = item.text
                        iteration_data["messages"].append(message)
                        print(f"\nModel message: {message}\n")
                        
                    elif item.type == "reasoning":
                        if hasattr(item, 'summary') and item.summary:
                            for summary in item.summary:
                                if isinstance(summary, str) and summary.strip():
                                    iteration_data["reasoning"].append(summary)
                                elif hasattr(summary, 'text') and summary.text.strip():
                                    iteration_data["reasoning"].append(summary.text)
            
            # Extract computer calls
            computer_calls = [
                item for item in response.output 
                if hasattr(item, 'type') and item.type == "computer_call"
            ]
            
            if not computer_calls:
                print("No computer call found in response. Task completed or stopping.")
                results["completed"] = True
                break
            
            computer_call = computer_calls[0]
            if not hasattr(computer_call, 'call_id') or not hasattr(computer_call, 'action'):
                print("Computer call is missing required attributes.")
                break
            
            call_id = computer_call.call_id
            action = computer_call.action
            
            # Handle safety checks
            acknowledged_checks = []
            if hasattr(computer_call, 'pending_safety_checks') and computer_call.pending_safety_checks:
                pending_checks = computer_call.pending_safety_checks
                
                if safety_callback:
                    approved = await safety_callback(pending_checks)
                    if not approved:
                        print("Operation cancelled by user.")
                        break
                else:
                    print("\nSafety checks required:")
                    for check in pending_checks:
                        print(f"- {check.code}: {check.message}")
                    
                    if input("\nDo you want to proceed? (y/n): ").lower() != 'y':
                        print("Operation cancelled by user.")
                        break
                
                acknowledged_checks = pending_checks
            
            # Execute the action
            action_result = await self.handle_action(action)
            iteration_data["actions"].append(action_result)
            
            # Handle new tabs/pages
            if action.type in ["click"]:
                await asyncio.sleep(1.5)
                all_pages = self.page.context.pages
                if len(all_pages) > 1:
                    newest_page = all_pages[-1]
                    if newest_page != self.page and newest_page.url not in ["about:blank", ""]:
                        print(f"\tSwitching to new tab: {newest_page.url}")
                        self.page = newest_page
            elif action.type != "wait":
                await asyncio.sleep(0.5)
            
            # Take screenshot after action
            screenshot_base64 = await self.take_screenshot()
            print("\tNew screenshot taken")
            
            # Prepare input for next request
            input_content = [{
                "type": "computer_call_output",
                "call_id": call_id,
                "output": {
                    "type": "input_image",
                    "image_url": f"data:image/png;base64,{screenshot_base64}"
                }
            }]
            
            # Add acknowledged safety checks if any
            if acknowledged_checks:
                acknowledged_checks_dicts = []
                for check in acknowledged_checks:
                    acknowledged_checks_dicts.append({
                        "id": check.id,
                        "code": check.code,
                        "message": check.message
                    })
                input_content[0]["acknowledged_safety_checks"] = acknowledged_checks_dicts
            
            # Add current URL for context
            try:
                current_url = self.page.url
                if current_url and current_url != "about:blank":
                    input_content[0]["current_url"] = current_url
                    iteration_data["current_url"] = current_url
                    print(f"\tCurrent URL: {current_url}")
            except Exception as e:
                print(f"Error getting URL: {e}")
            
            results["iterations"].append(iteration_data)
            
            # Send screenshot back for next step
            try:
                response = self.client.responses.create(
                    model=self.config.deployment_name,
                    previous_response_id=response_id,
                    tools=[{
                        "type": "computer_use_preview",
                        "display_width": self.config.display_width,
                        "display_height": self.config.display_height,
                        "environment": "browser"
                    }],
                    input=input_content,
                    truncation="auto"
                )
                print("\tModel processing screenshot")
            except Exception as e:
                print(f"Error in API call: {e}")
                import traceback
                traceback.print_exc()
                break
        
        if iteration >= self.config.max_iterations - 1:
            print("Reached maximum number of iterations.")
            
        # Capture final state
        try:
            results["final_state"] = {
                "url": self.page.url if self.page else None,
                "screenshot": await self.take_screenshot() if self.page else None
            }
        except:
            pass
            
        return results
    
    async def execute_task(
        self, 
        task_description: str, 
        safety_callback=None, 
        progress_callback=None
    ) -> Dict[str, Any]:
        """Execute a task described in natural language"""
        self.is_running = True
        self.action_history = []
        
        try:
            # Take initial screenshot
            screenshot_base64 = await self.take_screenshot()
            print("\nTaking initial screenshot")
            
            # Initial request to model
            instructions = (
                "You are an AI agent with the ability to control a browser. "
                "You can control the keyboard and mouse. You take a screenshot after each action "
                "to check if your action was successful. Once you have completed the requested task "
                "you should stop running and pass back control to your human supervisor."
            )
            
            response = self.client.responses.create(
                model=self.config.deployment_name,
                tools=[{
                    "type": "computer_use_preview",
                    "display_width": self.config.display_width,
                    "display_height": self.config.display_height,
                    "environment": "browser"
                }],
                instructions=instructions,
                input=[{
                    "role": "user",
                    "content": [{
                        "type": "input_text",
                        "text": task_description
                    }, {
                        "type": "input_image",
                        "image_url": f"data:image/png;base64,{screenshot_base64}"
                    }]
                }],
                reasoning={"generate_summary": "concise"},
                truncation="auto"
            )
            
            print("\nSending initial screenshot and instructions to model")
            
            # Process model actions
            results = await self.process_model_response(
                response, 
                safety_callback, 
                progress_callback
            )
            
            results["task_description"] = task_description
            results["action_history"] = self.action_history
            
            return results
            
        except Exception as e:
            print(f"Error executing task: {e}")
            import traceback
            traceback.print_exc()
            return {
                "error": str(e),
                "task_description": task_description,
                "action_history": self.action_history
            }
        finally:
            self.is_running = False
    
    def stop(self):
        """Stop the current execution"""
        self.is_running = False