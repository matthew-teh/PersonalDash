## How to run locally

**FlexDash V8 Latest**  
Make sure you have these before running commands below.
1. Docker installed, if not [Docker Installation](https://docs.docker.com/get-docker/)
2. UV installed, if not [UV Installlation](https://docs.astral.sh/uv/getting-started/installation/)
3. Python 3.14, Recommended [Python Installation](python.org/downloads/release/python-3140/)
4. It is recommended to running in Linux / WSL 2

Commands:  
1. Clone the repo: `git clone https://github.com/matthew-teh/PersonalDash`
2. Enter the folder: `cd PersonalDash`
3. Initialize and Sync UV: `uv init` `uv sync`
4. Start services ( docker container ): `docker compose -f docker-compose-PROD.yml up -d `
5. Start Reflex App: `uv run reflex run --env prod --frontend-port 3000`
6. Click the link: [FlexDash](http://localhost:3000)