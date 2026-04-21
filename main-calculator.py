import os
import json
import re
import math
from openai import OpenAI
from pprint import pprint
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize HuggingFace client (OpenAI-compatible)
client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=os.environ.get("HF_TOKEN"),
)

DEFAULT_MODEL = os.getenv("HF_MODEL", "google/gemma-4-26B-A4B-it:novita")

# ============ CALCULATOR TOOLS ============
def calculate_expression(expression: str):
    """
    Safely evaluate a mathematical expression.
    Supports: +, -, *, /, **, %, sqrt, sin, cos, tan, log, exp, etc.
    """
    try:
        # Sanitize expression - only allow safe characters
        allowed_chars = set("0123456789+-*/.%() ")
        if not all(c in allowed_chars or c in "sqrtsincos tanglogexp" for c in expression.replace(" ", "")):
            return {"error": "Invalid characters in expression"}

        # Create safe namespace with math functions
        safe_dict = {
            "sqrt": math.sqrt,
            "sin": math.sin,
            "cos": math.cos,
            "tan": math.tan,
            "log": math.log,
            "log10": math.log10,
            "exp": math.exp,
            "pi": math.pi,
            "e": math.e,
            "abs": abs,
            "round": round,
        }

        result = eval(expression, {"__builtins__": {}}, safe_dict)
        return {
            "expression": expression,
            "result": result,
            "description": f"{expression} = {result}"
        }
    except ZeroDivisionError:
        return {"error": "Division by zero"}
    except ValueError as e:
        return {"error": f"Value error: {str(e)}"}
    except Exception as e:
        return {"error": f"Calculation error: {str(e)}"}


def solve_quadratic(a: float, b: float, c: float):
    """
    Solve quadratic equation ax² + bx + c = 0
    Returns roots and discriminant.
    """
    try:
        discriminant = b**2 - 4*a*c

        if discriminant < 0:
            return {
                "equation": f"{a}x² + {b}x + {c} = 0",
                "discriminant": discriminant,
                "roots": "Complex roots (discriminant < 0)",
                "error": "No real roots"
            }

        sqrt_discriminant = math.sqrt(discriminant)
        root1 = (-b + sqrt_discriminant) / (2*a)
        root2 = (-b - sqrt_discriminant) / (2*a)

        return {
            "equation": f"{a}x² + {b}x + {c} = 0",
            "discriminant": discriminant,
            "root1": round(root1, 4),
            "root2": round(root2, 4),
            "description": f"Roots: x₁ = {round(root1, 4)}, x₂ = {round(root2, 4)}"
        }
    except Exception as e:
        return {"error": str(e)}


def calculate_percentage(value: float, percentage: float):
    """
    Calculate percentage of a value.
    Example: What is 20% of 500?
    """
    try:
        result = (percentage / 100) * value
        return {
            "value": value,
            "percentage": percentage,
            "result": round(result, 2),
            "description": f"{percentage}% of {value} = {round(result, 2)}"
        }
    except Exception as e:
        return {"error": str(e)}


def calculate_compound_interest(principal: float, rate: float, years: float, compounds_per_year: int = 1):
    """
    Calculate compound interest: A = P(1 + r/n)^(nt)
    principal: initial amount
    rate: annual interest rate (%)
    years: time in years
    compounds_per_year: times interest is compounded per year (default: 1 = annually)
    """
    try:
        r = rate / 100
        n = compounds_per_year
        t = years

        amount = principal * ((1 + r/n) ** (n*t))
        interest = amount - principal

        return {
            "principal": principal,
            "rate": rate,
            "years": years,
            "compounding": compounds_per_year,
            "final_amount": round(amount, 2),
            "interest_earned": round(interest, 2),
            "description": f"Initial: {principal}, Final: {round(amount, 2)}, Interest: {round(interest, 2)}"
        }
    except Exception as e:
        return {"error": str(e)}


# Define custom tools for OpenAI
tools = [
    {
        "type": "function",
        "function": {
            "name": "calculate_expression",
            "description": "Calculate a mathematical expression. Supports: +, -, *, /, **, sqrt, sin, cos, tan, log, exp, pi, e",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "Mathematical expression, e.g. '2 + 3 * 4' or 'sqrt(16)' or '2**10'"
                    }
                },
                "required": ["expression"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "solve_quadratic",
            "description": "Solve a quadratic equation of form ax² + bx + c = 0",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {
                        "type": "number",
                        "description": "Coefficient of x²"
                    },
                    "b": {
                        "type": "number",
                        "description": "Coefficient of x"
                    },
                    "c": {
                        "type": "number",
                        "description": "Constant term"
                    }
                },
                "required": ["a", "b", "c"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_percentage",
            "description": "Calculate what percentage of a value is. E.g., what is 20% of 500?",
            "parameters": {
                "type": "object",
                "properties": {
                    "value": {
                        "type": "number",
                        "description": "The base value"
                    },
                    "percentage": {
                        "type": "number",
                        "description": "The percentage to calculate"
                    }
                },
                "required": ["value", "percentage"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_compound_interest",
            "description": "Calculate compound interest on an investment",
            "parameters": {
                "type": "object",
                "properties": {
                    "principal": {
                        "type": "number",
                        "description": "Initial investment amount"
                    },
                    "rate": {
                        "type": "number",
                        "description": "Annual interest rate in percent, e.g. 5 for 5%"
                    },
                    "years": {
                        "type": "number",
                        "description": "Time period in years"
                    },
                    "compounds_per_year": {
                        "type": "integer",
                        "description": "How often interest is compounded: 1=yearly, 2=semi-annual, 4=quarterly, 12=monthly"
                    }
                },
                "required": ["principal", "rate", "years"]
            }
        }
    }
]

available_functions = {
    "calculate_expression": calculate_expression,
    "solve_quadratic": solve_quadratic,
    "calculate_percentage": calculate_percentage,
    "calculate_compound_interest": calculate_compound_interest,
}


# def process_calculator_query(user_question: str, model: str = "meta-llama/Llama-3.2-3B-Instruct"):
def process_calculator_query(user_question: str, model: str | None = None):
    """
    Process user question about calculations, call LLM with tools, execute tools, and return answer.
    """
    model_name = model or DEFAULT_MODEL

    messages = [
        {"role": "system", "content": "You are a helpful math and calculator assistant. Use the available tools to solve mathematical problems. Provide clear step-by-step explanations and specific numerical answers."},
        {"role": "user", "content": user_question}
    ]

    # First API call
    response = client.chat.completions.create(
        model=model_name,
        messages=messages,
        tools=tools,
        tool_choice="auto",
        temperature=0.3,
    )

    response_message = response.choices[0].message
    print(f"\n🤖 Assistant (thinking): {response_message.content if response_message.content else 'Calling tools...'}")

    # Process tool calls if any
    if response_message.tool_calls:
        # Append assistant message with tool calls
        messages.append({
            "role": "assistant",
            "content": response_message.content or "",
            "tool_calls": [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments,
                    }
                }
                for tc in response_message.tool_calls
            ]
        })

        # Execute each tool call
        for tool_call in response_message.tool_calls:
            function_name = tool_call.function.name
            function_args = json.loads(tool_call.function.arguments)

            print(f"  🔧 Calling tool: {function_name}({function_args})")

            function_to_call = available_functions[function_name]
            function_result = function_to_call(**function_args)

            print(f"  ✅ Tool result: {function_result}")

            # Append tool result
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": function_name,
                "content": json.dumps(function_result)
            })

        # Second API call - get final response
        final_response = client.chat.completions.create(
            model=model_name,
            messages=messages,
            temperature=0.3,
        )

        final_answer = final_response.choices[0].message.content
        return final_answer
    else:
        return response_message.content


def main():
    """Interactive calculator assistant."""
    print("🧮 Math Calculator (HuggingFace + OpenAI API)")
    print("=" * 50)
    print("Ask me mathematical and financial questions!")
    print("Examples:")
    print("  - Calculate 2 + 3 * 4")
    print("  - What is sqrt(144)?")
    print("  - Solve x² + 5x + 6 = 0")
    print("  - What is 25% of 800?")
    print("  - How much will 1000 EUR grow in 5 years at 3% interest compounded yearly?")
    print("\nType 'quit' or 'exit' to quit.\n")

    while True:
        user_input = input("🧮 Your question: ").strip()

        if user_input.lower() in ["quit", "exit", "q"]:
            print("Goodbye! 👋")
            break

        if not user_input:
            print("Please ask a question!\n")
            continue

        print("\n⏳ Processing...")
        answer = process_calculator_query(user_input)
        print(f"\n📊 Answer: {answer}\n")


if __name__ == "__main__":
    main()
