"""
app.py – Gradio web UI for the Debales AI agent.
Usage:  python app.py
Then open http://localhost:7860 in your browser.
"""

from dotenv import load_dotenv
load_dotenv()

import gradio as gr
from agent import chat

def respond(message: str, history: list[list[str]]) -> str:
    if not message.strip():
        return ""
    return chat(message)


demo = gr.ChatInterface(
    fn=respond,
    title="🤖 Debales AI Assistant",
    description=(
        "Ask me anything about **Debales AI** (answered via RAG) "
        "or any general question (answered via live web search)."
    ),
    examples=[
        "What does Debales AI do?",
        "What integrations does Debales AI support?",
        "What is the latest news about OpenAI?",
        "What is the capital of France?",
        "Tell me about Debales AI pricing and also who are their competitors?",
    ],
    theme=gr.themes.Soft(),
)

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860, share=False)
