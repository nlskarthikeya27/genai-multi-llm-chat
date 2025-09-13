🤖 GenAI Multi-Model Chatbot (Milestone 2)

A multi-model chatbot with a unified Streamlit UI, supporting both cloud-based Gemini API and local Ollama models.
This project demonstrates persistent chat history, multi-chat management, streaming responses, and export capability, making it a flexible and practical GenAI application.

🚀 Features

Persistent chat history across sessions

Multi-chat management (create, rename, delete chats)

Export chats as plain text files

Streaming responses (token-by-token) for a smooth UX

Switch models seamlessly (Gemini API ↔ Ollama)

Customizable dark/light theme

Sidebar with navigation + model selector

🛠️ Technologies Used

Streamlit – UI framework

Google Gemini API (gemini-1.5-flash) – cloud LLM

Ollama – local LLM runner (e.g., llama3.1)

Python (requests, json, io) – backend integration

Plain text export for saving conversations

📂 Project Structure
├── chat_app.py              # Main Streamlit application
├── requirements.txt         # Python dependencies
├── Karthikeya_Milestone2.pdf # Milestone 2 Report
├── screenshots/             # UI screenshots (optional)
│   ├── home_screen.png
│   ├── chat_view.png
│   └── export_example.png
└── README.md

⚙️ Setup & Installation
1. Clone the Repository
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>

2. Create a Virtual Environment (recommended)
python -m venv venv
# Windows PowerShell
.\venv\Scripts\Activate.ps1
# Windows CMD
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

3. Install Dependencies
pip install -r requirements.txt

4. Configure Environment

Create a .env file (not committed to GitHub):

GEMINI_API_KEY=your_api_key_here
OLLAMA_BASE=http://127.0.0.1:11434

5. Run the App
streamlit run chat_app.py


App will be available at: http://localhost:8501
