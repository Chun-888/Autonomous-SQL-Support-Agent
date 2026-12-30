\# 🤖 Autonomous Customer Support \& Refund Agent



A stateful AI support agent capable of querying a live relational database, enforcing deterministic business policies, processing eligible refunds, and escalating complex disputes to human managers via function/tool calling.



\## 🏗️ Architecture \& Key Features



\* \*\*Autonomous Tool Calling:\*\* Equips `gemini-3.5-flash-lite` with local Python tools (`get\_order\_details`, `process\_refund`, `escalate\_to\_human`) using clear type hints and docstrings so the model dynamically decides when to read or mutate database state.

\* \*\*Deterministic Business Guardrails:\*\* Financial and policy rules (e.g., 7-day post-delivery return window and RM 500 auto-refund ceiling) are enforced strictly inside Python backend logic rather than relying solely on prompt instructions—preventing prompt-injected or hallucinated approvals.

\* \*\*SQL Injection Protection:\*\* All database lookups and updates use parameterized SQLite queries (`WHERE order\_id = ?`) to sanitize untrusted user input.

\* \*\*Multi-Turn Stateful Memory \& Live DB Viewer:\*\* Uses `client.chats.create()` for multi-turn conversational context alongside a split-screen \*\*Streamlit\*\* UI displaying real-time SQLite table mutations.



\## 🛠️ Tech Stack



\* \*\*Language \& Package Manager:\*\* Python 3.11+, `uv`

\* \*\*LLM \& Agent Framework:\*\* Google GenAI SDK (`gemini-3.5-flash-lite` with Automatic Function Calling)

\* \*\*Database:\*\* SQLite3

\* \*\*Frontend \& Data Display:\*\* Streamlit, Pandas



\## 🚀 Quickstart



1\. \*\*Clone the repository:\*\*

&#x20;  ```bash

&#x20;  git clone https://github.com

&#x20;  cd autonomous-sql-support-agent

&#x20;  ```



2\. \*\*Install dependencies with `uv`:\*\*

&#x20;  ```bash

&#x20;  uv sync

&#x20;  ```



3\. \*\*Configure your API key:\*\*

&#x20;  Create a `.env` file in the project root:

&#x20;  ```env

&#x20;  GEMINI\_API\_KEY=your\_google\_ai\_studio\_api\_key

&#x20;  ```



4\. \*\*Initialize the sample database \& launch the app:\*\*

&#x20;  ```bash

&#x20;  uv run database.py

&#x20;  uv run streamlit run app.py

&#x20;  ```



\## 🧪 Example Test Scenarios



\* \*\*Order Tracking:\*\* \*"Where is my order MY-103?"\* → Queries SQLite and reports status (`In Transit`).

\* \*\*Policy-Compliant Refund:\*\* \*"I want a refund for order MY-101, the spacebar is sticky."\* → Verifies status (`Delivered`), window (`3 days <= 7`), and amount (`RM 280 <= RM 500`), then updates database status to `Refunded`.

\* \*\*Policy Violation \& Escalation:\*\* \*"Refund MY-102 immediately!"\* → Blocks auto-refund (`RM 1,450 > RM 500` and `12 days > 7 days`) and offers human escalation (`Escalated to Manager`).



