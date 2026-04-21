import os
import json
import requests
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

# ============ CURRENCY CONVERSION TOOLS ============
def get_exchange_rate(from_currency: str, to_currency: str):
    """
    Get current exchange rate between two currencies.
    Uses exchangerate-api.com (free tier available)
    """
    try:
        from_currency = from_currency.upper()
        to_currency = to_currency.upper()

        # Using open API (no key required for basic usage)
        url = f"https://api.exchangerate-api.com/v4/latest/{from_currency}"
        response = requests.get(url, timeout=5)

        if response.status_code == 200:
            data = response.json()
            rate = data.get("rates", {}).get(to_currency)
            if rate:
                return {
                    "from": from_currency,
                    "to": to_currency,
                    "rate": rate,
                    "timestamp": data.get("date"),
                    "description": f"1 {from_currency} = {rate} {to_currency}"
                }
            else:
                return {"error": f"Currency {to_currency} not found"}
        else:
            return {"error": f"API error: {response.status_code}"}
    except Exception as e:
        return {"error": str(e)}


def convert_currency(amount: float, from_currency: str, to_currency: str):
    """
    Convert amount from one currency to another.
    """
    try:
        from_currency = from_currency.upper()
        to_currency = to_currency.upper()

        url = f"https://api.exchangerate-api.com/v4/latest/{from_currency}"
        response = requests.get(url, timeout=5)

        if response.status_code == 200:
            data = response.json()
            rate = data.get("rates", {}).get(to_currency)
            if rate:
                converted_amount = amount * rate
                return {
                    "original_amount": amount,
                    "original_currency": from_currency,
                    "converted_amount": round(converted_amount, 2),
                    "target_currency": to_currency,
                    "exchange_rate": rate,
                    "description": f"{amount} {from_currency} = {round(converted_amount, 2)} {to_currency}"
                }
            else:
                return {"error": f"Currency {to_currency} not found"}
        else:
            return {"error": f"API error: {response.status_code}"}
    except Exception as e:
        return {"error": str(e)}


def get_major_rates(base_currency: str = "EUR"):
    """
    Get exchange rates for major currencies against base currency.
    """
    try:
        base_currency = base_currency.upper()
        url = f"https://api.exchangerate-api.com/v4/latest/{base_currency}"
        response = requests.get(url, timeout=5)

        if response.status_code == 200:
            data = response.json()
            major_currencies = ["USD", "GBP", "JPY", "CHF", "CAD", "AUD", "NZD", "CNY", "INR", "CZK", "EUR"]
            rates = {}
            for curr in major_currencies:
                if curr in data.get("rates", {}):
                    rates[curr] = data["rates"][curr]

            return {
                "base": base_currency,
                "rates": rates,
                "timestamp": data.get("date")
            }
        else:
            return {"error": f"API error: {response.status_code}"}
    except Exception as e:
        return {"error": str(e)}


# Define custom tools for OpenAI
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_exchange_rate",
            "description": "Get the current exchange rate between two currencies. Example: EUR to USD",
            "parameters": {
                "type": "object",
                "properties": {
                    "from_currency": {
                        "type": "string",
                        "description": "Source currency code, e.g. 'EUR', 'USD', 'GBP', 'CZK'"
                    },
                    "to_currency": {
                        "type": "string",
                        "description": "Target currency code, e.g. 'USD', 'EUR', 'JPY'"
                    }
                },
                "required": ["from_currency", "to_currency"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "convert_currency",
            "description": "Convert an amount from one currency to another using current exchange rates.",
            "parameters": {
                "type": "object",
                "properties": {
                    "amount": {
                        "type": "number",
                        "description": "Amount to convert, e.g. 100"
                    },
                    "from_currency": {
                        "type": "string",
                        "description": "Source currency code, e.g. 'EUR', 'USD', 'CZK'"
                    },
                    "to_currency": {
                        "type": "string",
                        "description": "Target currency code, e.g. 'USD', 'EUR', 'JPY'"
                    }
                },
                "required": ["amount", "from_currency", "to_currency"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_major_rates",
            "description": "Get exchange rates for major currencies against a base currency.",
            "parameters": {
                "type": "object",
                "properties": {
                    "base_currency": {
                        "type": "string",
                        "description": "Base currency code, default is EUR"
                    }
                },
                "required": []
            }
        }
    }
]

available_functions = {
    "get_exchange_rate": get_exchange_rate,
    "convert_currency": convert_currency,
    "get_major_rates": get_major_rates,
}


def process_currency_query(user_question: str, model: str | None = None):
    """
    Process user question about currency, call LLM with tools, execute tools, and return answer.
    """
    model_name = model or DEFAULT_MODEL

    messages = [
        {"role": "system", "content": "You are a helpful currency conversion assistant. Use the available tools to get current exchange rates and perform conversions. Provide clear answers with specific numbers."},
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

            print(f"  💱 Calling tool: {function_name}({function_args})")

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
    """Interactive currency converter."""
    print("💱 Currency Converter (HuggingFace + OpenAI API)")
    print("=" * 50)
    print("Ask me about currency conversion and exchange rates!")
    print("Examples:")
    print("  - What is 100 EUR in USD?")
    print("  - Convert 500 CZK to EUR")
    print("  - What's the exchange rate EUR to GBP?")
    print("  - Show me major exchange rates for EUR")
    print("\nType 'quit' or 'exit' to quit.\n")

    while True:
        user_input = input("💱 Your question: ").strip()

        if user_input.lower() in ["quit", "exit", "q"]:
            print("Goodbye! 👋")
            break

        if not user_input:
            print("Please ask a question!\n")
            continue

        print("\n⏳ Processing...")
        answer = process_currency_query(user_input)
        print(f"\n📊 Answer: {answer}\n")


if __name__ == "__main__":
    main()
