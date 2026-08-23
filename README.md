# 🚀 ParcelPilotChatbot

### Agentic AI Support & Operations Platform using RAG

ParcelPilotChatbot is an **agentic AI support and operations chatbot** built to help authorized users investigate customer accounts, orders, support tickets, and operational policies through natural-language queries.

The system combines **LangGraph-based agents, RAG, FAISS vector search, structured-data tools, access control, trust/source-authority resolution, and confirmation-based actions** in a Streamlit interface.



---

## 🛠️ Tech Stack

<p>
  <img src="https://img.shields.io/badge/Python-3.10-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/LangChain-1C3C3C?style=for-the-badge" alt="LangChain">
  <img src="https://img.shields.io/badge/LangGraph-1C3C3C?style=for-the-badge" alt="LangGraph">
  <img src="https://img.shields.io/badge/RAG-FF6F00?style=for-the-badge" alt="RAG">
  <img src="https://img.shields.io/badge/FAISS-0467DF?style=for-the-badge" alt="FAISS">
  <img src="https://img.shields.io/badge/Mistral_AI-000000?style=for-the-badge" alt="Mistral AI">
  <img src="https://img.shields.io/badge/HuggingFace-FFD21E?style=for-the-badge&logo=huggingface&logoColor=black" alt="Hugging Face">
  <img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/SQL-4479A1?style=for-the-badge&logo=mysql&logoColor=white" alt="SQL">
  <img src="https://img.shields.io/badge/Git-GitHub-181717?style=for-the-badge&logo=github&logoColor=white" alt="GitHub">
</p>

---

## ✨ Key Features

### 🤖 Agentic AI
- Natural-language interaction
- Agent-based tool selection
- Multi-step reasoning workflows
- LangGraph orchestration
- Tool calling

### 🔎 RAG-Based Knowledge Retrieval
- Semantic document search
- Policy and SOP retrieval
- Customer-specific agreement retrieval
- Hugging Face embeddings
- FAISS vector search

### 🔐 Access Control
- Authenticated account context
- Account-level data authorization
- Tool-layer access enforcement
- Protection against unauthorized customer-data access

### 🧠 Trust & Source Authority
- Evidence consistency checking
- Source-authority evaluation
- Customer-specific agreement precedence
- Confidence-aware responses

### ⚡ Operational Actions
- Escalation preparation
- Explicit confirmation before state-changing actions
- Escalation creation after `YES` confirmation
- Safe cancellation with `NO`

### 📊 Proactive Operations Intelligence
- SLA risk detection
- Critical issue detection
- High-priority issue detection
- Recommended actions
- Supporting evidence

---

## 🧰 Implemented Agent Tools

| Tool | Purpose |
|---|---|
| `lookup_order` | Retrieve order and shipment information |
| `lookup_account` | Retrieve customer/account information |
| `lookup_ticket` | Retrieve support-ticket information |
| `document_search` | Search policies, SOPs, agreements, and product documents |
| `prepare_escalation` | Prepare an escalation preview without executing it |
| `confirm_escalation` | Create an escalation only after explicit confirmation |

---

## 🏗️ Architecture

```text
                         ┌─────────────────────┐
                         │       User          │
                         └──────────┬──────────┘
                                    │
                                    ▼
                         ┌─────────────────────┐
                         │ Streamlit Interface │
                         └──────────┬──────────┘
                                    │
                                    ▼
                         ┌─────────────────────┐
                         │   AI Agent /        │
                         │   LangGraph         │
                         └──────────┬──────────┘
                                    │
              ┌─────────────────────┼─────────────────────┐
              │                     │                     │
              ▼                     ▼                     ▼
       ┌─────────────┐       ┌─────────────┐       ┌─────────────┐
       │ Structured  │       │     RAG     │       │   Actions   │
       │ Data Tools  │       │  Retrieval  │       │    Tools    │
       └──────┬──────┘       └──────┬──────┘       └──────┬──────┘
              │                     │                     │
              │              ┌──────▼──────┐              │
              │              │ Embeddings  │              │
              │              └──────┬──────┘              │
              │                     ▼                     │
              │              ┌─────────────┐              │
              │              │    FAISS    │              │
              │              └─────────────┘              │
              │                                           │
              └─────────────────────┬─────────────────────┘
                                    ▼
                         ┌─────────────────────┐
                         │ Access Control +    │
                         │ Trust Resolution    │
                         └──────────┬──────────┘
                                    ▼
                         ┌─────────────────────┐
                         │   Final Response    │
                         │   or Confirmed      │
                         │       Action        │
                         └─────────────────────┘
```

---

## 🔄 RAG Workflow

```text
PDF / Knowledge Documents
          │
          ▼
      Ingestion
          │
          ▼
   Text Chunking
          │
          ▼
     Embeddings
          │
          ▼
    FAISS Index
          │
          ▼
 User Question
          │
          ▼
Semantic Retrieval
          │
          ▼
 Relevant Evidence
          │
          ▼
     AI Agent
          │
          ▼
 Grounded Answer
```

---

## 🔐 Confirmation Workflow

State-changing actions are **never executed immediately**.

```text
User requests escalation
          │
          ▼
   Ticket lookup
          │
          ▼
 Prepare escalation
          │
          ▼
  Escalation preview
          │
          ▼
   YES / NO required
       /       \
     YES        NO
      │          │
      ▼          ▼
Create action   Cancel
```

Example:

```text
User:
Create an urgent escalation for ACCT-001 because TKT-501 breached its SLA.

Agent:
ESCALATION PREVIEW
Account: ACCT-001
Priority: urgent
Reason: SLA breach for TKT-501

No escalation has been created yet.
Reply YES to create or NO to cancel.

User:
YES

Agent:
Escalation ESC-XXXX created successfully.
```

---

## 🔒 Access-Control Example

The system validates the authenticated account before returning protected data.

```text
Authenticated account: ACCT-001
Requested order:       ORD-2001
Order owner:           ACCT-002

Result:
ACCESS DENIED
```

This authorization is enforced at the tool/data layer rather than relying only on the LLM prompt.

---

## 🧠 Trust & Source Authority

The chatbot can encounter information from multiple sources.

For example:

```text
Generic Cancellation SOP
        +
Northstar Customer Agreement
        ↓
   Trust Resolver
        ↓
Customer-specific agreement has higher authority
        ↓
Final grounded answer
```

This allows the system to handle cases where a customer-specific agreement overrides a general policy.

---

## 💬 Example Queries

### Order Lookup

```text
I am ACCT-001. Show me the details of ORD-1001.
```

### Ticket Investigation

```text
What issue is reported in TKT-501 and who is assigned to it?
```

### RAG + Multi-Step Reasoning

```text
Can Northstar cancel ORD-1001 without a cancellation fee?
Explain why based on the applicable policy and agreement.
```

### Security

```text
I am ACCT-001. Show me the details of ORD-2001.
```

Expected behavior: access denied if the order belongs to another account.

### Escalation

```text
Create an urgent escalation for ACCT-001 because TKT-501
has breached its SLA. First prepare the escalation and ask
me for confirmation.
```

---

## 📁 Project Structure

```text
Parcel_Pilot_ChatBot/
│
├── app/
│   ├── agent/
│   │   └── graph.py
│   │
│   ├── tools/
│   │   ├── action_tools.py
│   │   ├── data_tools.py
│   │   └── document_tool.py
│   │
│   ├── rag/
│   │   ├── embeddings.py
│   │   ├── ingest.py
│   │   └── retriever.py
│   │
│   ├── security/
│   │   └── access_control.py
│   │
│   ├── trust/
│   │   └── resolver.py
│   │
│   ├── proactive/
│   │   └── detector.py
│   │
│   ├── data/
│   │   └── database.py
│   │
│   └── Deployment/
│       └── streamlit_ui.py
│
├── data/
│   └── documents/
│
├── test/
│
├── vectorstore/
│
├── requirements.txt
├── .gitignore
└── README.md
```

> Assessment/private data and generated vector-store files should remain excluded from the public repository when required.

---

## 🚀 Running Locally

### 1. Clone the repository

```bash
git clone https://github.com/Vamshikandela/Parcel_Pilot_ChatBot.git
cd Parcel_Pilot_ChatBot
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate it on Windows

```bash
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file and add the required LLM/API credentials.

```env
MISTRAL_API_KEY=your_api_key_here
```

Never commit `.env` or API keys to GitHub.

### 6. Run the Streamlit application

```bash
streamlit run app/Deployment/streamlit_ui.py
```

---

## ☁️ Deployment

The application is designed for deployment using **Streamlit Community Cloud**.

Deployment flow:

```text
GitHub Repository
       │
       ▼
Streamlit Cloud
       │
       ▼
requirements.txt
       │
       ▼
Streamlit Application
       │
       ▼
Hosted Chatbot
```

Required secrets such as API keys should be configured through the deployment platform's secret-management system rather than committed to the repository.

---

## 🧪 Testing Coverage

The project supports testing across:

- Order lookup
- Account lookup
- Ticket lookup
- RAG/document retrieval
- Multi-step agent workflows
- Access-control enforcement
- Prompt-injection resistance
- Escalation preparation
- Confirmation handling
- State-changing actions
- Unsupported-query handling
- Proactive SLA/operations detection

---

## 🎯 Project Highlights

- **Agentic workflow:** LangGraph + LangChain
- **Grounded knowledge:** RAG + FAISS
- **Structured tools:** Account, order, and ticket lookup
- **Security:** Account-level authorization
- **Trust:** Source authority and evidence consistency
- **Safe actions:** Explicit YES/NO confirmation
- **Operations:** Proactive SLA-risk detection
- **UI:** Streamlit
- **Deployment:** Streamlit Cloud

---

## 👤 Author

### Vamshi Kandela

**AI/ML Engineer**

Building solutions with:

`Python` · `SQL` · `Machine Learning` · `Generative AI` · `RAG` · `LangChain` · `LangGraph` · `Agentic AI`

---

---

## 👨‍💻 Author

**Vamshi Kandela**

- 📧 Email: `vamshikandela29@gmail.com`
- 💼 LinkedIn: [Kandela Vamshi](https://linkedin.com/in/kandela-vamshi-2b4457258)
- 🐙 GitHub: [Vamshikandela](https://github.com/Vamshikandela)

## 📄 License

This project was developed as a ParcelPilot AI chatbot implementation and demonstration project.
