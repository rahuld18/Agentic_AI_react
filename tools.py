"""
ReAct Tools Module

This module explicitly defines Python functions that act as "Tools" for our ReAct agent.
Unlike LangChain, which handles tool binding via decorators like `@tool`, here we write
pure Python functions. Our custom agent loop in `agent.py` will read the string name
(e.g., "search_web") that the LLM generates and manually call the corresponding function.
"""

# IMPORT EXPLANATION: os
# We use this to check file system paths.
import os

# IMPORT EXPLANATION: ast
# Abstract Syntax Trees (AST) let us process Python code natively. We use it to map
# out the structure of untrusted code without having to actually `exec()` or run it.
import ast

# IMPORT EXPLANATION: requests
# A popular third-party library for making HTTP requests (fetching web pages).
import requests

# IMPORT EXPLANATION: duckduckgo_search
# Performs web searches without needing a paid API key.
from duckduckgo_search import DDGS

def search_web(query: str) -> str:
    """
    Uses DuckDuckGo to search the web and returns a formatted text string.
    """
    try:
        # Fetch the top 3 results
        results = DDGS().text(query, max_results=3)
        if not results:
            return "No results found."
        
        # Format the dictionaries into a single string summary that an LLM can easily read.
        formatted_results = "\n".join([f"- {r['title']}: {r['body']}" for r in results])
        return formatted_results
    except Exception as e:
        return f"Search failed: {str(e)}"

def read_file(filepath: str) -> str:
    """
    Reads content from a local file safely.
    It returns a string containing the text. If the file doesn't exist, it returns an error string.
    """
    try:
        # Safety check: don't crash if the LLM guesses a bad path
        if not os.path.exists(filepath):
            return f"Error: File '{filepath}' does not exist."
            
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        return content
    except Exception as e:
        return f"Failed to read file: {str(e)}"

def analyze_code(code_string: str) -> str:
    """
    A mock code analyzer that extracts functions and classes using the AST module.
    Static analysis is great because we don't have to literally run arbitrary/untrusted 
    Python code to know what it does.
    """
    try:
        # Parse the string into a syntax tree
        tree = ast.parse(code_string)
        
        # Traverse the tree looking for function definitions and class definitions
        functions = [node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
        classes = [node.name for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
        
        # Return a summarized string observation
        return f"Code Analysis: Found classes {classes} and functions {functions}."
    except SyntaxError:
         # If the LLM generates broken Python code, we tell it gently!
         return "Code Analysis Error: Invalid Python syntax."
    except Exception as e:
         return f"Code Analysis Error: {str(e)}"

def fetch_url(url: str) -> str:
    """
    Fetches raw text content from a URL dynamically.
    Very useful when the LLM wants to read the source code of a GitHub repository directly.
    """
    try:
        # Sometimes LLMs hallucinate extra text like "url\nNote: this is the url".
        # This cleanup step ensures we only pass the correct URL string.
        url = url.split('\n')[0].strip()
        
        # Educational Trick: GitHub's standard UI blocks simple requests, so we string-replace
        # regular GitHub links with the `raw.githubusercontent.com` equivalent to fetch raw code!
        if "github.com" in url and "/blob/" in url:
             url = url.replace("github.com", "raw.githubusercontent.com").replace("/blob/", "/")
        
        response = requests.get(url, timeout=10)
        # Raise an exception for bad status codes (404, 500)
        response.raise_for_status()
        
        return response.text
    except Exception as e:
        return f"Failed to fetch URL: {str(e)}"
