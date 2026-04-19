"""
ReAct Script Entry Point

This is the main script that kicks off our custom ReAct Agent.
It takes a GitHub URL, and asks the agent to orchestrate the process of fetching the code,
analyzing it, and writing a clean Markdown README for it.
"""

import os

# IMPORT EXPLANATION: dotenv
# Uses python-dotenv to securely pull variables (like GEMINI_API_KEY) from `.env`.
from dotenv import load_dotenv

# Import our custom Agent from our local agent.py file
from agent import ReActAgent

def main():
    """
    The main execution thread.
    """
    # 1. Load the environment keys
    load_dotenv()
    
    # 2. Instantiate our from-scratch ReAct Loop
    try:
        agent = ReActAgent()
    except ValueError as e:
        print(e)
        return

    # 3. Present UI
    print("\n" + "="*50)
    print("🤖 AI Dev Assistant: GitHub README Generator")
    print("="*50)
    print("This program uses a from-scratch ReAct agent to analyze code directly from URLs.")
    
    # 4. Prompt human for input
    github_url = input("\nPlease paste the public GitHub file link you want a README for: ").strip()
    
    if not github_url:
        print("No URL provided. Exiting.")
        return
        
    # 5. Provide strict, sequential instructions
    # We combine the user's url with a strict step-by-step guideline.
    # This guides the LLM through exactly WHICH tools to try in what order.
    task = (
        f"1. Fetch the raw code from the following URL using your fetch_url tool: {github_url}\n"
        "2. Analyze the code using your code analyzer tool to understand its structure.\n"
        "3. Make web searches if you need to understand any specific libraries or concepts in the code.\n"
        "4. Produce a final markdown response that acts as a comprehensive README.md for this specific file. "
        "It should include a description, list its main functions/classes, and explain how it might be used."
    )
    
    # 6. Run the continuous engine loop
    # The agent will parse, execute, and append history repeatedly until it returns 'final_answer'
    result = agent.run(task)
    
    # 7. Print and Save the generated Output!
    print("\n" + "="*50)
    print("FINAL OUTPUT (README.md)")
    print("="*50)
    print(result)
    
    # We save the markdown to disk so the user can easily copy and review it.
    with open("GENERATED_README.md", "w", encoding="utf-8") as f:
        f.write(result)
    print("\n(Saved final output to GENERATED_README.md)")

if __name__ == "__main__":
    main()
