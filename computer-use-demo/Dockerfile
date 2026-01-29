FROM ghcr.io/anthropics/anthropic-quickstarts:computer-use-demo-latest

# 1. Instalacja zależności
COPY requirements.txt .
RUN pip install -r requirements.txt

# 2. Kopiowanie kodu
# Kopiujemy całą zawartość folderu computer_use_demo do kontenera
COPY ./computer_use_demo /home/computeruse/computer_use_demo

# 3. Środowisko
# Ustawiamy katalog roboczy tam, gdzie jest kod
WORKDIR /home/computeruse/computer_use_demo
ENV PYTHONPATH=/home/computeruse/computer_use_demo

# 4. Komenda startowa
# Zmieniamy api.main:api na api.main:app (bo app = FastAPI())
#CMD ["bash", "-c", "./image/entrypoint.sh; uvicorn api.main:app --host 0.0.0.0 --port 8080 --reload"]
CMD ["echo", "Use docker-compose"]