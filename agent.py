"""
ReAct Agent Core Engine

This module implements the famous ReAct (Reason + Act) prompting strategy from scratch.
You will see exactly how we parse an LLM's text output and execute functions on our machine
based purely on the strings the LLM generated!
"""

import os
import re

# IMPORT EXPLANATION: google.genai
# We use the raw Google GenAI client rather than LangChain here to explicitly demonstrate 
# string-based prompting and string parsing (ReAct) without any abstraction magic.
from google import genai

# Import our custom python functions
from tools import search_web, read_file, analyze_code, fetch_url

class ReActAgent:
    def __init__(self):
        # We need the API key to talk to the model
        self.api_key = os.environ.get("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("\n🚨 GEMINI_API_KEY not found!\nPlease make sure you copied .env.example to .env and added your API key.")
        
        # Initialize Google GenAI client
        self.client = genai.Client(api_key=self.api_key)
        
        # ==========================================
        # THE MOST IMPORTANT PART: THE SYSTEM PROMPT
        # ==========================================
        # This prompt is what actually "creates" the Agent. We explicitly instruct the LLM 
        # on the exact formatting it MUST use so that our Python code (regex) can reliably parse it.
        # This is the "Zero-Shot ReAct" methodology.
        self.system_prompt = """You are an AI Dev Assistant, built to demonstrate the ReAct (Reason + Act) pattern.
You operate in a continuous loop of Thought, Action, and Observation.

- Use Thought to describe your reasoning about the user's task or previous observations.
- Use Action to execute exactly one of the available tools.
- Use Action Input to provide the exact string parameter for the tool.
The system will run the tool, append the Observation (result), and pass it back to you.

Available Tools:
1. [search_web]: Use this to search the internet for information. Provide a search query.
2. [read_file]: Use this to read the contents of a local file. Provide the file path.
3. [analyze_code]: Use this to analyze a block of python code. Provide the code snippet.
4. [fetch_url]: Use this to read the full text content from any public web page or GitHub URL. Provide the URL.

Strictly format your output EXACTLY as follows:
Thought: I need to search the web for the latest React docs.
Action: search_web
Action Input: latest React documentation

If you have completed the task and want to return the final result to the user, use:
Thought: I have gathered all necessary information.
Action: final_answer
Action Input: <Your full Markdown response combining your findings>
"""

    def execute_tool(self, action_name, action_input):
        """
        A simple manual switch statement that maps the string "Action" printed by the LLM
        to the actual Python function in `tools.py`.
        """
        print(f"\n[Tool Execution] \033[93mRunning '{action_name}' with input: '{action_input}'\033[0m")
        if action_name == "search_web":
            return search_web(action_input)
        elif action_name == "read_file":
            return read_file(action_input)
        elif action_name == "analyze_code":
            return analyze_code(action_input)
        elif action_name == "fetch_url":
            return fetch_url(action_input)
        else:
            return f"Error: Tool '{action_name}' not recognized."
        
    def run(self, task, max_steps=10):
        """
        The central loop. It appends strings to a prompt, asks the LLM to complete it, 
        parses the completion, runs tools, and repeats.
        """
        print(f"\n\033[92m--- Starting ReAct Agent Task ---\033[0m\n{task}\n")
        
        # We bootstrap the prompt with the instructions and the user task!
        prompt = self.system_prompt + "\n\nUser Task: " + task + "\n"
        
        # We loop to allow the agent to make multiple tool calls in sequence.
        for step in range(1, max_steps + 1):
            print(f"\n\033[94m[Step {step}] Agent is thinking...\033[0m")
            
            # Step 1: Call the LLM
            # Notice the `stop_sequences` config. The LLM is predicting the next tokens.
            # We want it to generate "Thought:", point to an "Action:", and give "Action Input:".
            # BUT we MUST stop it BEFORE it hallucinates an "Observation:" on its own! 
            # *We* provide the observation by actually running the python code.
            response = self.client.models.generate_content(
                model='gemini-2.5-pro',
                contents=prompt,
                config={'stop_sequences': ['Observation:']}
            )
            response_text = response.text.strip()
            print(f"\n{response_text}")
            
            # Step 2: Append the agent's generated text to the ongoing string prompt
            prompt += response_text + "\n"
            
            # Step 3: Parse the LLM's text using Regular Expressions (Regex)
            # We look for the literal string "Action:" and capture everything after it.
            action_match = re.search(r"Action:\s*(.*)", response_text, re.IGNORECASE)
            action_input_match = re.search(r"Action Input:\s*([\s\S]*)", response_text, re.IGNORECASE)
            
            if action_match and action_input_match:
                action = action_match.group(1).strip()
                action_input = action_input_match.group(1).strip()
                
                # Check for termination condition: The LLM used the 'final_answer' dummy action.
                if action == "final_answer":
                    print("\n\033[92m[Task Complete!]\033[0m")
                    return action_input
                
                # Step 4: Execute the parsed tool on our computer
                observation = self.execute_tool(action, action_input)
                
                # Truncate very long observations for console display so it doesn't flood the terminal
                display_obs = observation[:300] + "..." if len(observation) > 300 else observation
                print(f"[Observation] \033[90m{display_obs}\033[0m")
                
                # Step 5: Feed our physical observation back into the prompt array for the next loop iteration!
                prompt += f"Observation: {observation}\n"
            else:
                # If the LLM generates a paragraph but forgets to write "Action: xyz", we scold it.
                print("[!] The agent returned an invalid format. Feeding error back.")
                prompt += "Observation: Format error. You must securely provide an 'Action:' and 'Action Input:' exactly on their own lines. Try again.\n"
                
        print("\n\033[91m[Task Failed] Reached maximum steps without a final answer.\033[0m")
        return "Task failed."
