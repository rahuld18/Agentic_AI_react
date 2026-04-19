"""
Sample Code for ReAct Analysis

This module contains dummy code that our ReAct agent will attempt to analyze.
It's just meant to prove that the `analyze_code` tool works.
"""

# A simple recursive function to calculate Fibonacci numbers
def calculate_fibonacci(n):
    # Base cases
    if n <= 0:
        return 0
    elif n == 1:
        return 1
    # Recursive case
    else:
        return calculate_fibonacci(n-1) + calculate_fibonacci(n-2)

# A completely blank dummy class to test if the AST parser finds it
class MathHelpers:
    pass
