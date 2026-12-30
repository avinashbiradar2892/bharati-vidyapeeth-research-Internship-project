# bharati-vidyapeeth-research-Internship-project
AI Smart City Assistant using Python, ChromaDB RAG, Pandas, and Gemini API with live search fallback — Bharati Vidyapeeth Research Internship.
AI Smart City Information Assistant

An intelligent Smart City Information Assistant developed during my research internship at Bharati Vidyapeeth. The system uses a hybrid Dataset-First + Retrieval-Augmented Generation (RAG) + Live LLM Fallback architecture to answer urban infrastructure queries accurately while minimizing API token usage.

Key Features

• Hybrid Query Routing: Evaluates incoming questions against local structured datasets (Hospitals, AQI, Traffic, ICT) first before invoking vector search or external LLM calls.
• Vector Database (RAG): Embeds and indexes cleaned urban datasets in ChromaDB for semantic similarity retrieval.
• Gemini API & Live Search Fallback: Uses Google's gemini-2.5-flash (with automatic fallback models and retry logic) to answer general, comparative, or real-time travel/route queries outside local datasets.
• Automated Evaluation Pipeline: Includes custom accuracy testing scripts that benchmark keyword recall across both dataset-grounded and general LLM responses.

Tech Stack

• Language: Python
• AI / LLM: Google GenAI SDK (gemini-2.5-flash), ChromaDB
• Data Processing: Pandas, Regex
• UI / Visualization: Streamlit (Command Center & Live Maps)

Project Structure

• clean_data.py — Cleans and standardizes raw Hospital, AQI, Bangalore Traffic, and ICT CSV datasets.
• build_vector_db.py — Converts CSV records into documents and stores embeddings in a persistent ChromaDB collection (vector_db).
• final_assistant.py — Core CLI assistant handling CSV lookup, ChromaDB RAG, and Gemini API fallback with live search.
• accuracy_test.py — Evaluates response accuracy across dataset and general knowledge benchmarks, exporting results to CSV.

Setup & Installation

1. Clone the repository:bash
git clone https://github.com<your-username>/<your-repo-name>.git
cd <your-repo-name>
Use code with caution.
2. Install dependencies:bash
pip install pandas chromadb google-genai certifi httpx streamlit
Use code with caution.
3. Configure environment variables:
Create a file named api.env in the root folder and add your Gemini API key:env
GEMINI_API_KEY="your_api_key_here"
GEMINI_MODEL="gemini-2.5-flash"
GEMINI_FALLBACK_MODELS="gemini-2.5-flash,gemini-2.0-flash,gemini-1.5-flash"
GEMINI_LIVE_SEARCH="true"
Use code with caution.
4. Run the pipeline:bash
python clean_data.py
python build_vector_db.py
python final_assistant.py
Use code with caution.
