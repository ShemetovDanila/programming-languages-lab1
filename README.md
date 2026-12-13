# Веб-чат с AI (Gemini 3.5 Flash-Lite) и поддержкой MCP

Минималистичное веб-приложение для общения с AI через WebSocket и поддержкой локального MCP-сервера для управления `.md` файлами.

![Демонстрация работы](demo.gif)

## Требования
- **Python 3.15** (строго)
- Установленный пакет `fastapi[standard]`

## Установка

### Windows (PowerShell)

```powershell
py -3.15 -m venv venv
.\venv\Scripts\python.exe -m pip install "fastapi[standard]"
```

### Linux / macOS (Bash)

```bash
python3.15 -m venv venv
./venv/bin/python -m pip install "fastapi[standard]"
```

## Настройка окружения

Создайте файл `.env` в корне проекта (файл добавлен в `.gitignore`):

```env
LLM_API_KEY=ваш_api_ключ
LLM_MODEL=gemini-3.5-flash-lite
LLM_API_URL=[https://generativelanguage.googleapis.com/v1beta/openai/chat/completions](https://generativelanguage.googleapis.com/v1beta/openai/chat/completions)
MCP_URL=[http://127.0.0.1:8001](http://127.0.0.1:8001)
```

Сервер автоматически подхватывает переменные из `.env` при старте (если переменная уже задана в окружении системы или терминала, используется системное значение).

## Запуск

Запуск выполняется в двух параллельных терминалах из корня проекта.

### Windows (PowerShell)

Терминал 1 — MCP-сервер (порт `8001`):
```powershell
.\venv\Scripts\python.exe mcp_server.py
```

Терминал 2 — сервер чата (порт `8000`):
```powershell
.\venv\Scripts\python.exe chat_server.py
```

### Linux / macOS (Bash)

Терминал 1 — MCP-сервер (порт `8001`):
```bash
./venv/bin/python mcp_server.py
```

Терминал 2 — сервер чата (порт `8000`):
```bash
./venv/bin/python chat_server.py
```

После запуска обоих серверов откройте в браузере `http://localhost:8000`.

## Поддерживаемые операции MCP
AI автоматически вызывает инструменты MCP-сервера при запросах пользователя:
- `list_md` — список всех `.md` файлов в рабочей директории сервера.
- `read_md` — чтение содержимого указанного `.md` файла.
- `create_md` — создание нового `.md` файла с заданным текстом.