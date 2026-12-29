# Local AI-Powered CRUD API

A FastAPI backend that manages notes, answers questions with a local Llama model through Ollama (no paid API keys), and runs as a systemd service on Linux.

## Features

* Create, read, update and delete notes
* Ask questions to a local AI model
* Question and answer history saved in SQLite
* Runs in the background, restarts after crashes and logs to journalctl

## Tech stack

Python, FastAPI, SQLAlchemy, SQLite, Ollama (`llama3.2:1b`), systemd

## Project structure

|File|Purpose|
|-|-|
|`main.py`|API endpoints|
|`database.py`|Database connection and tables|
|`requirements.txt`|Python libraries|
|`ai-crud-api.service`|systemd service file|

## Setup

Requires Linux (or WSL with systemd enabled), Python 3 and Git.

```bash
sudo apt update
sudo apt install -y python3-venv curl zstd
curl -fsSL https://ollama.com/install.sh | sh
ollama pull llama3.2:1b

git clone https://github.com/Agranaya/ai-crud-api.git
cd ai-crud-api
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Open http://127.0.0.1:8000/docs to try the API.

## Endpoints

|Method|Path|Description|
|-|-|-|
|POST|`/notes`|Create a note|
|GET|`/notes`|List all notes|
|GET|`/notes/{note\_id}`|Get one note|
|PUT|`/notes/{note\_id}`|Update a note|
|DELETE|`/notes/{note\_id}`|Delete a note|
|POST|`/ai/ask`|Ask the AI and save the answer|
|GET|`/ai/history`|List saved questions and answers|

Example request body for `/ai/ask`:

```json
{"question": "What is FastAPI?"}
```

## Run as a service

Stop any running `uvicorn` first. Edit `User`, `WorkingDirectory` and `ExecStart` in `ai-crud-api.service` to match your system, then:

```bash
sudo cp ai-crud-api.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now ai-crud-api
systemctl status ai-crud-api
journalctl -u ai-crud-api -f
```

