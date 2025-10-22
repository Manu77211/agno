#!/usr/bin/env python3
"""
Agno Agent Demo - Simple AI Assistant
Hacktoberfest 2025 - Complete Agno Agent Program

A complete Agno agent that demonstrates:
- Agent creation with model integration
- Tool usage for enhanced capabilities
- Memory and conversation state
- FastAPI server for serving the agent
- Interactive chat interface

This is a single-file program showcasing Agno's agentic capabilities.
"""

import os
import sys
from typing import Optional, List, Dict, Any
from datetime import datetime


# Mock Agno classes for demonstration (replace with actual imports when Agno is installed)
class MockAgent:
    """Mock Agent class to demonstrate Agno concepts."""

    def __init__(self, name: str, model: Any = None, tools: List[Any] = None,
                 db: Any = None, add_history_to_context: bool = True, markdown: bool = True):
        self.name = name
        self.model = model or MockClaude()
        self.tools = tools or []
        self.db = db
        self.add_history_to_context = add_history_to_context
        self.markdown = markdown
        self.conversation_history: List[Dict[str, str]] = []
        self.memory: Dict[str, Any] = {}

    def add_memory(self, key: str, value: Any) -> None:
        """Add information to agent memory."""
        self.memory[key] = value

    def get_memory(self, key: str) -> Any:
        """Retrieve information from agent memory."""
        return self.memory.get(key)

    def chat(self, message: str) -> str:
        """Process a chat message and return response."""
        # Add user message to history
        self.conversation_history.append({"role": "user", "content": message})

        # Process with tools if available
        tool_response = ""
        if self.tools:
            for tool in self.tools:
                if hasattr(tool, 'can_handle') and tool.can_handle(message):
                    tool_response = tool.execute(message)
                    break

        # Generate response using model
        response = self.model.generate_response(message, tool_response, self.memory)

        # Add assistant response to history
        self.conversation_history.append({"role": "assistant", "content": response})

        # Store in database if available
        if self.db:
            self.db.save_message("user", message)
            self.db.save_message("assistant", response)

        return response

    def get_conversation_history(self) -> List[Dict[str, str]]:
        """Get the conversation history."""
        return self.conversation_history.copy()


class MockClaude:
    """Mock Claude model for demonstration."""

    def __init__(self, model_id: str = "claude-sonnet-4-5"):
        self.model_id = model_id

    def generate_response(self, message: str, tool_response: str = "", memory: Dict[str, Any] = None) -> str:
        """Generate a mock response."""
        memory = memory or {}

        # Simple response logic
        message_lower = message.lower()

        if "hello" in message_lower or "hi" in message_lower:
            response = "Hello! I'm your Agno AI assistant. How can I help you today?"
        elif "time" in message_lower:
            response = f"The current time is {datetime.now().strftime('%H:%M:%S')}"
        elif "weather" in message_lower:
            response = "I don't have access to weather data right now, but I can help you with other tasks!"
        elif "remember" in message_lower and memory:
            response = f"I remember: {list(memory.keys())}"
        elif tool_response:
            response = f"Based on my tools: {tool_response}"
        else:
            response = f"I understand you said: '{message}'. I'm here to help with any questions you have!"

        return response


class MockDatabase:
    """Mock database for storing conversation history."""

    def __init__(self, db_file: str = "agno_demo.db"):
        self.db_file = db_file
        self.messages: List[Dict[str, str]] = []

    def save_message(self, role: str, content: str) -> None:
        """Save a message to the database."""
        self.messages.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })

    def get_recent_messages(self, limit: int = 10) -> List[Dict[str, str]]:
        """Get recent messages from the database."""
        return self.messages[-limit:] if self.messages else []


class CalculatorTool:
    """A simple calculator tool."""

    def can_handle(self, message: str) -> bool:
        """Check if this tool can handle the message."""
        keywords = ["calculate", "math", "compute", "+", "-", "*", "/", "plus", "minus", "times", "divide"]
        return any(keyword in message.lower() for keyword in keywords)

    def execute(self, message: str) -> str:
        """Execute the calculator operation."""
        try:
            # Simple math evaluation (in real implementation, use safer methods)
            # This is just for demo - in production, use proper expression parsing
            message = message.lower().replace("plus", "+").replace("minus", "-").replace("times", "*").replace("divide", "/")

            # Extract numbers and operators (very basic)
            import re
            numbers = re.findall(r'\d+', message)
            operators = re.findall(r'[+\-*/]', message)

            if len(numbers) >= 2 and operators:
                num1, num2 = int(numbers[0]), int(numbers[1])
                op = operators[0]

                if op == "+":
                    result = num1 + num2
                elif op == "-":
                    result = num1 - num2
                elif op == "*":
                    result = num1 * num2
                elif op == "/":
                    result = num1 / num2 if num2 != 0 else "Division by zero!"

                return f"The result of {num1} {op} {num2} is {result}"
            else:
                return "I couldn't parse the math expression. Try: 'calculate 5 + 3'"
        except Exception as e:
            return f"Error in calculation: {str(e)}"


class WeatherTool:
    """A mock weather tool."""

    def can_handle(self, message: str) -> bool:
        """Check if this tool can handle the message."""
        return "weather" in message.lower()

    def execute(self, message: str) -> str:
        """Execute the weather query."""
        # Mock weather data
        cities = {
            "new york": {"temp": 22, "condition": "Sunny"},
            "london": {"temp": 15, "condition": "Cloudy"},
            "tokyo": {"temp": 25, "condition": "Rainy"},
            "mumbai": {"temp": 30, "condition": "Hot and Humid"}
        }

        for city, data in cities.items():
            if city in message.lower():
                return f"Weather in {city.title()}: {data['temp']}°C, {data['condition']}"

        return "Weather data available for: New York, London, Tokyo, Mumbai. Try asking about one of these cities."


class AgnoDemoApp:
    """Complete Agno demo application."""

    def __init__(self):
        self.agent = None
        self.setup_agent()

    def setup_agent(self):
        """Setup the Agno agent with tools and database."""
        # Create database
        db = MockDatabase("agno_demo.db")

        # Create tools
        tools = [CalculatorTool(), WeatherTool()]

        # Create agent
        self.agent = MockAgent(
            name="Agno Demo Assistant",
            model=MockClaude(),
            tools=tools,
            db=db,
            add_history_to_context=True,
            markdown=True
        )

        # Add some initial memory
        self.agent.add_memory("user_name", "Demo User")
        self.agent.add_memory("created_at", datetime.now().isoformat())

    def chat_interface(self):
        """Run the interactive chat interface."""
        print("🤖 Agno Demo Agent")
        print("=" * 50)
        print("I'm your AI assistant powered by Agno!")
        print("I can help with calculations, weather info, and remember things.")
        print("Type 'quit' to exit, 'history' to see conversation history.")
        print("-" * 50)

        while True:
            try:
                user_input = input("\nYou: ").strip()

                if user_input.lower() in ['quit', 'exit', 'bye']:
                    print("👋 Goodbye! Thanks for chatting with me.")
                    break

                elif user_input.lower() == 'history':
                    history = self.agent.get_conversation_history()
                    if history:
                        print("\n📜 Conversation History:")
                        for i, msg in enumerate(history[-10:], 1):  # Show last 10 messages
                            role = msg['role'].title()
                            content = msg['content'][:100] + "..." if len(msg['content']) > 100 else msg['content']
                            print(f"{i}. {role}: {content}")
                    else:
                        print("No conversation history yet.")
                    continue

                elif user_input.lower() == 'memory':
                    memory = self.agent.memory
                    if memory:
                        print("\n🧠 Agent Memory:")
                        for key, value in memory.items():
                            print(f"  {key}: {value}")
                    else:
                        print("No memory stored yet.")
                    continue

                elif user_input.lower() == 'help':
                    print("\n📋 Available Commands:")
                    print("  • Type any message to chat")
                    print("  • 'history' - View conversation history")
                    print("  • 'memory' - View agent memory")
                    print("  • 'help' - Show this help")
                    print("  • 'quit' - Exit the program")
                    print("\n💡 Try asking me:")
                    print("  • 'What time is it?'")
                    print("  • 'Calculate 15 + 27'")
                    print("  • 'What's the weather in London?'")
                    print("  • 'Remember that I like pizza'")
                    continue

                if not user_input:
                    continue

                # Get agent response
                response = self.agent.chat(user_input)
                print(f"\n🤖 Agent: {response}")

            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"\n❌ Error: {e}")
                print("Please try again.")

    def run_server_mode(self, host: str = "localhost", port: int = 8000):
        """Run in server mode with FastAPI (mock implementation)."""
        print(f"🚀 Starting Agno Agent Server on http://{host}:{port}")
        print("Note: This is a mock server. Install real Agno for full FastAPI functionality.")
        print("Press Ctrl+C to stop.")

        try:
            # Mock server loop
            import time
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n🛑 Server stopped.")


def main():
    """Main entry point."""
    print("🎯 Agno Agent Demo Program")
    print("=" * 40)

    if len(sys.argv) > 1 and sys.argv[1] == "--server":
        # Server mode
        app = AgnoDemoApp()
        app.run_server_mode()
    else:
        # Interactive chat mode
        print("Starting interactive chat mode...")
        print("Type 'help' for available commands.\n")

        app = AgnoDemoApp()
        app.chat_interface()


if __name__ == "__main__":
    main()
