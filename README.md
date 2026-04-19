# AI Dev Assistant (ReAct Pattern) 🤖

This project is a from-scratch, educational implementation of a "Tool-Using Smart Agent" built using the **ReAct (Reason + Act)** pattern. It is designed to expose exactly how Large Language Models (LLMs) can be forced to use external tools through a continuous reasoning loop, without hiding the magic behind heavy frameworks like LangChain or LangGraph.

## 🧠 The ReAct Concept

The **ReAct** pattern forces an LLM to follow a strict format before it is allowed to give a final answer. The loop consists of:
1. **Thought:** The LLM explains its reasoning and decides what it needs to do next based on the user's task or previous observations.
2. **Action:** The LLM specifies exactly one tool it wishes to use.
3. **Action Input:** The LLM provides the arguments for that tool (e.g., a URL, a file path, a search query).
   
*(At this point, the Python script intercepts the LLM, executes the requested Python function, and feeds the result back to the LLM)*

4. **Observation:** The real-world output returned by the tool.

This loop repeats continuously until the LLM decides it has enough information to output `Action: final_answer`.

---

## 📂 Project Structure & Flow

### 1. `main.py` (The Entry Point)
**Flow:**
- Loads environment variables (like `GEMINI_API_KEY`).
- Initializes the `ReActAgent`.
- Dynamically prompts the user via the terminal for a GitHub file URL.
- Constructs a complex prompt/task instructing the Agent to fetch the URL, analyze it, make web searches to understand it, and finally generate a `README.md` file.
- Triggers `agent.run(task)` and saves the output to `GENERATED_README.md`.

### 2. `agent.py` (The Brain)
This is the core engine of the project.
**Key Fields & Methods:**
- `self.system_prompt`: A strictly formatted string that literally "teaches" Gemini how to do ReAct. It outlines the loop format and lists the available tools.
- `execute_tool()`: A router function. When the LLM requests an action like `search_web`, this function maps that string to the actual Python function in `tools.py`.
- `run()`: The main `while`/`for` loop. 
  - It maintains a running `prompt` string (the history).
  - It uses `re.search` (Regular Expressions) to parse the `Action:` and `Action Input:` from the LLM's text.
  - It contains a critical `stop_sequences=['Observation:']` configuration. This prevents the LLM from hallucinating fake tool outputs and forces it to pause so our Python code can inject the real `Observation`.

### 3. `tools.py` (The Hands)
This module contains the actual Python functions that give the agent its capabilities to interact with the real world.
**Available Tools:**
- `fetch_url(url)`: Uses the `requests` library to download text from a webpage. It includes smart logic to automatically convert standard github file links into raw raw.githubusercontent.com links so the LLM doesn't have to read messy HTML.
- `search_web(query)`: Uses the `duckduckgo-search` library to scrape web results without needing a Google API key.
- `analyze_code(code_string)`: Uses Python's built-in `ast` (Abstract Syntax Tree) module to safely parse a string of Python code and extract all Class and Function names.
- `read_file(filepath)`: Simple local I/O reader.

---

## 🛠️ Setup & Usage

### Requirements
- Python 3.10+
- An API Key from Google AI Studio (`GEMINI_API_KEY`)

### Installation
1. Create a virtual environment: `python3 -m venv venv`
2. Activate it: `source venv/bin/activate` (Mac/Linux)
3. Install dependencies: `pip install -r requirements.txt`
4. Rename `.env.example` to `.env` and paste your Gemini API Key.

### Running
Simply execute the main script:
```bash
python main.py
```
You will be prompted to paste a GitHub URL. Paste it, hit enter, and watch the Agent's reasoning trace print to your console!

---

## 🐞 Common Pitfalls Addressed
- **Hallucinations:** Without `stop_sequences`, the LLM will try to write the `Observation:` itself instead of actually waiting for the tool to run.
- **Regex Parsing:** LLMs often add hidden newlines or markdown formatting. The regex in `agent.py` and the string stripping in `tools.py` strictly sanitize the inputs to prevent crashes.
- **Tool Rate Limits:** If tools like `duckduckgo_search` return a 403 or 202 Ratelimit error, the script feeds that error back as an `Observation` so the Agent knows it failed.
