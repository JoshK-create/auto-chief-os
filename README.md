# Atlas Link AI

## The High-Velocity IT Operations Agent

Atlas Link AI is an **autonomous, local-first IT operations platform** that transforms natural language intent into production-ready infrastructure. Built on LangGraph and powered by LocalAI/Ollama, it serves as an elite **Scout** for your IT stack—mapping codebases, automating web-based workflows, and generating validated configurations **without your data ever leaving your server**.

[Get Started](#quick-start) • [View Documentation](#api) • [Join Slack](#)

---

## Why Atlas Link?

| Pillar | What you get |
|--------|--------------|
| **Local-First Privacy** | Run state-of-the-art LLMs (Llama 3, Mistral, Phi) locally. Your infrastructure secrets and proprietary code stay inside your firewall. |
| **Intent-Based Execution** | Stop wrestling with syntax. Describe your goal in plain English—*"Deploy a new VLAN 10 and update the firewall rules"*—and watch the Falcon generate the Ansible or Terraform. |
| **Autonomous Intelligence** | Not just a chatbot. LangGraph-powered agents plan, execute, and iterate. If a dry-run fails, the Falcon debugs itself until the config is perfect. |
| **Semantic Awareness** | RAG-enabled codebase chat means the Falcon understands your specific environment, not just general IT knowledge. Like having a senior engineer who has memorized every line of your internal docs. |

**The Wing** – semantic browser that reaches out to the web to gather intel (technical docs, pricing limits).  
**Master Arm** – safety toggle; off = dry-run only. You stay in control.

---

## Core Capabilities

### 1. The Assistant (Multi-Role Expert)

Choose a persona—Network Engineer, SRE, Security Auditor—and interact via Slack, Teams, or Web. The Falcon supports image input for analyzing screenshots and architecture diagrams.

### 2. Autonomous Agentic Workflows

Give the Falcon a high-level mission. Using its Skills Catalog, it can:

- **Browse** – Summarize technical docs or pricing limits using a Semantic Browser
- **Automate** – Perform multi-step web tasks with a Headless Playwright engine
- **Validate** – Restrict execution to `ALLOWED_WORK_DIRS` with built-in sandboxing

### 3. Intent → Config Engine

Instantly generate and execute:

- Ansible Playbooks & Terraform Files
- Switch/Router Configs (Cisco, Juniper, etc.)
- Python Scripts for custom automation

---

## Capabilities (detailed)

- **Intent-based networking (IBN)** – VLANs, Wi-Fi, segmentation, firewalls
- **Software-defined networking (SDN)** – Ansible, Terraform, switch configs, Python scripts
- **Network monitoring** – Interpret metrics, suggest commands, diagnose connectivity
- **System administration** – User management, logs, scripting, patching, backups
- **IT help desk** – User guidance, troubleshooting, ticket-style replies, screenshots
- **Server & infrastructure** – Provision, configure, IaC
- **Wireless IoT** – Wi-Fi, Zigbee, LoRaWAN, BLE, cellular
- **Regular IoT** – Ethernet, PoE, industrial protocols
- **Vision** – Analyze diagrams, rack photos, topology images, error screenshots

## Quick start

### 1. Install LLM backend

**Option A: LocalAI** (default, recommended)

1. Install LocalAI from https://localai.io and run it on port 8080.
2. Use a vision model (e.g. llava) and an embeddings model.
3. Set in `.env`:
   - `LLM_BACKEND=localai`
   - `LOCALAI_BASE_URL=http://localhost:8080`
   - `LOCALAI_CHAT_MODEL=llava`
   - `LOCALAI_CONFIG_MODEL=codellama`
   - `LOCALAI_EMBED_MODEL=embeddings`

**Option B: Ollama**

```powershell
# Install Ollama from https://ollama.ai
ollama pull llama3.2-vision
ollama pull codellama
ollama pull nomic-embed-text
```

Set `LLM_BACKEND=ollama` in `.env`.

### 2. Install app

```powershell
cd "Atlas Link AI"
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Run

```powershell
.\venv\Scripts\python.exe main.py
```

Open **http://localhost:8000** for the web UI, or **http://localhost:8000/docs** for the API docs.

### 4. Test

**Text intent (Llama 3.2):**
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/intent" -Method POST -ContentType "application/json" -Body '{"prompt": "Add guest Wi-Fi on floor 2, isolated from corporate"}'
```

**Config generation (CodeLlama):**  
First get intent from `/api/intent`, then POST the intent to `/api/config` with `output_type` (ansible, terraform, switch_config, python).

## API

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/intent` | POST | Text → intent (Llama 3.2 Vision) |
| `/api/intent/vision` | POST | Text + image → intent (Llama 3.2 Vision) |
| `/api/config` | POST | Intent → Ansible/Terraform/switch config (CodeLlama) |
| `/api/ask` | POST | Ask assistant (25 IT roles) |
| `/api/ask/stream` | POST | Same, streaming (SSE) |
| `/api/ask/vision` | POST | Same with screenshot/diagram (multipart form) |
| `/api/chat-with-codebase` | POST | **Cursor-like:** Chat with your code |
| `/api/chat-with-codebase/stream` | POST | Same, streaming (SSE) |
| `/api/edit-file` | POST | **Cursor-like:** Edit file by instruction |
| `/api/rag/index` | POST | Index files for RAG (large codebases) |
| `/api/rag/chat` | POST | RAG query over indexed codebase |
| `/api/deploy` | POST | Run Ansible/Terraform (dry_run by default) |
| `/api/apps/generate` | POST | Generate app from prompt → get URL |
| `/api/health` | GET | Health check |

## Models

| Model | Role |
|-------|------|
| **Llama 3.2 Vision** | Intent parsing + assistant (all 25 roles) |
| **CodeLlama** | Config generation, codebase chat, edit, app generation |
| **nomic-embed-text** | RAG embeddings (index large codebases) |

## Project structure

```
Atlas Link AI/
├── main.py
├── requirements.txt
├── src/
│   ├── api/routes.py
│   ├── intent/schemas.py
│   ├── llm/                  # Ollama, intent, config, assistant, RAG
│   └── services/             # Deploy, app hosting
├── vscode-extension/         # VS Code extension
└── data/                    # RAG index, generated apps (gitignored)
```

## Environment

Optional `.env`:

```
# NetBox (Source of Truth)
NETBOX_BASE_URL=http://netbox.local
NETBOX_TOKEN=your-api-token

# Prometheus (Telemetry)
PROMETHEUS_BASE_URL=http://prometheus:9090

# Discovery (on-prem subnet scan)
DISCOVERY_ENABLED=false
NMAP_PATH=nmap

# Credentials (production): Prefer Docker secrets or HashiCorp Vault over .env.
# Mount secrets: docker run -e NETBOX_TOKEN=/run/secrets/netbox_token ...
# Or set VAULT_ADDR + VAULT_TOKEN for future Vault integration.

OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_INTENT_MODEL=llama3.2-vision
OLLAMA_CONFIG_MODEL=codellama
OLLAMA_EMBED_MODEL=nomic-embed-text
APP_HOSTING_BASE_URL=http://localhost:8000   # Your public URL for generated app links
DEPLOY_ENABLED=0                             # Set to 1 to allow Ansible/Terraform apply (not just dry-run)
```

## Assistant roles (all-in-one IT AI)

| Category | Role | Use for |
|----------|------|---------|
| **Networking** | network_monitor | Metrics, SNMP, connectivity, switch output, what to monitor |
| **IT infrastructure** | sysadmin | Users, logs, services, scripting, backups, patches |
| **IT support** | helpdesk | End-user support, step-by-step fixes, ticket replies, screenshots |
| **Software dev** | software_engineer | Code, debugging, architecture, Python/Java/etc. |
| | full_stack | Frontend + backend, full-stack architecture |
| | api_developer | REST/GraphQL APIs, OpenAPI, integrations |
| **AI/ML** | ai_engineer | Model choice, RAG, MLOps, LLM workflows |
| | ml_engineer | Training pipelines, deployment, experiment tracking |
| | data_scientist | EDA, stats, model choice, A/B testing |
| **Data & analytics** | data_engineer | SQL, ETL, pipelines, warehousing |
| | data_analyst | Dashboards, KPIs, reporting, BI |
| | dba | Schema design, indexing, backup, performance |
| **Cybersecurity** | security_analyst | Security review, hardening, incident response |
| | pentester | Penetration testing, OWASP, remediation |
| | soc_analyst | SIEM, incident triage, threat hunting |
| **Cloud** | cloud_architect | AWS/Azure/GCP, IaC, cost optimization |
| | devops, devops_engineer | CI/CD, Docker, Kubernetes, automation |
| | sre | SLOs, runbooks, observability, reliability |
| **DevOps** | cicd_engineer | Pipelines, GitHub Actions, Jenkins, Tekton |
| **IT consulting** | solutions_architect | System design, integration, scalability |
| | enterprise_architect | Standards, roadmaps, governance |
| **Blockchain/Web3** | blockchain_developer | Smart contracts, Web3, dApps |
| | smart_contract | Solidity, DeFi, security audits |
| **Emerging** | prompt_engineer | Prompts, RAG, LLM workflows |

## Cloud deployment (app + Llama 3.2 Vision on one host)

Run the app and Ollama (with Llama 3.2 Vision and CodeLlama) together in the cloud.

**Requirements:** VM with **at least 16 GB RAM** (e.g. Hetzner CPX52, AWS t3.xlarge, Azure D4s v3, GCP n1-standard-4 with extra RAM).

### Deploy to Hetzner

1. **Create a Hetzner VM** (e.g. CPX52, 24 GB RAM) in Nuremberg or your region.
2. **SSH into the server:**
   ```bash
   ssh root@YOUR_SERVER_IP
   ```
3. **Install Docker:**
   ```bash
   curl -fsSL https://get.docker.com | sh
   ```
4. **Clone or upload the project** (e.g. via git, scp, or rsync):
   ```bash
   git clone <your-repo> "Atlas Link AI"
   cd "Atlas Link AI"
   ```
5. **Start the stack:**
   ```bash
   docker compose up -d --build
   ```
6. **Pull models** (one-time, ~15 min):
   ```bash
   docker compose exec ollama ollama pull llama3.2-vision
   docker compose exec ollama ollama pull codellama
   docker compose exec ollama ollama pull nomic-embed-text
   ```
7. **Open** `http://YOUR_SERVER_IP:8000` for the web UI.

### Docker Compose (any cloud)

1. On the VM, install Docker and Docker Compose.
2. Clone or copy the project, then:

```bash
cd "Atlas Link AI"
docker compose up -d --build
```

3. Pull the models (one-time):

```bash
docker compose exec ollama ollama pull llama3.2-vision
docker compose exec ollama ollama pull codellama
docker compose exec ollama ollama pull nomic-embed-text
```

4. Open `http://<VM_IP>:8000` for the web UI, or `http://<VM_IP>:8000/docs` for API docs.

### Single VM without Docker

1. Install Ollama on the VM and pull models:  
   `ollama pull llama3.2-vision` and `ollama pull codellama`.
2. Install Python 3.10+, clone the app, create venv, `pip install -r requirements.txt`.
3. Set in `.env`: `OLLAMA_BASE_URL=http://localhost:11434`.
4. Run the app (e.g. `uvicorn main:app --host 0.0.0.0 --port 8000`) and expose port 8000.

---

## Cursor-like features

| Endpoint | Use |
|----------|-----|
| **POST /api/chat-with-codebase** | `{"message": "How does auth work?", "files": [{"path": "src/auth.py", "content": "..."}]}` |
| **POST /api/chat-with-codebase/stream** | Same, streaming (SSE) |
| **POST /api/edit-file** | `{"path": "main.py", "content": "...", "instruction": "Add error handling"}` – returns updated content |

## VS Code extension

In `vscode-extension/`:

```bash
cd vscode-extension
npm install
npm run compile
```

Then install from the generated `.vsix` or run from VS Code (F5). Configure `atlasLinkAi.apiUrl` to point to your API.

## Roadmap

- [x] Prompt → Intent (Llama 3.2 Vision)
- [x] Image → Intent (Llama 3.2 Vision)
- [x] Intent → Config (CodeLlama)
- [x] Assistant: 25 IT roles (network, dev, AI/ML, data, security, cloud, DevOps, consulting, Web3)
- [x] Cursor-like: chat with codebase, edit file by instruction
- [x] **Streaming** responses (SSE)
- [x] **RAG** over large codebases (ChromaDB + nomic-embed-text)
- [x] **VS Code extension**
- [x] **Deploy** Ansible/Terraform (dry-run by default)
- [x] **App hosting** – generate app from prompt, get URL
- [ ] Deployment to simulated/lab network
- [ ] Batfish validation
- [ ] IoT device orchestration
- [ ] Remediation & self-healing
