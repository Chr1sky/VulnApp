# VulnApp – kontrolowane środowisko testowe WAF

Kontrolowane środowisko laboratoryjne do analizy podatności aplikacji webowej oraz oceny skuteczności detekcji i blokowania ataków przez WAF (ModSecurity + OWASP CRS).

## Architektura

Środowisko składa się z dwóch kontenerów Docker:

| Kontener  | Rola                                                  | Port              |
| --------- | ----------------------------------------------------- | ----------------- |
| `vulnapp` | Intencjonalnie podatna aplikacja Flask + SQLite       | 5000 (wewnętrzny) |
| `waf`     | ModSecurity 2.9.15 + OWASP CRS 4.30.0 (reverse proxy) | `127.0.0.1:8082`  |

Ruch do aplikacji przechodzi wyłącznie przez WAF. Aplikacja nie jest bezpośrednio eksponowana na zewnątrz.

## Wymagania

- Docker Engine (Linux/macOS) lub Docker Desktop (Windows)
- Docker Compose v2 (`docker compose`, nie `docker-compose`)
- Python 3.10+ (opcjonalnie, do uruchomienia `attack.py` i `analyze.py` na hoście)
- `requests` (dla `attack.py`) — `pip install requests`

## Uruchomienie

### 1. Sklonuj / skopiuj projekt

```bash
cd /ścieżka/do/inzynierka
```

### 2. Zbuduj i uruchom środowisko

```bash
docker compose up -d --build
```

Sprawdzenie czy kontenery działają

```bash
docker compose ps
```

### 3. Weryfikacja działania

```bash
curl -i http://localhost:8082/
```

odpowiedź HTTP 200 (strona aplikacji przez WAF).

### 4. Uruchomienie symulacji ataków

Na hoście:

```bash
python3 attack.py
```

Wyniki zapisują się w wyniki_atakow.csv

### 5. Analiza wyników

```bash
python3 analyze.py
```

Skrypt czyta wyniki_atakow.csv oraz logi WAF (docker logs waf) i wypisuje macierz pomyłek (TP/TN/FP/FN) oraz wskaźniki DR i FPR.
Uwaga: analyze.py musi być uruchamiany na hoście (korzysta z docker logs waf). W kontenerze vulnapp nie ma klienta Docker.

### 6. Reset środowiska

Aby przywrócić stan początkowy (usunięcie bazy, wolumenu i logów):

```bash
docker compose down --volumes
docker compose up -d --build
```

docker restart nie czyści wolumenu bazy danych - dlatego stosuje się down --volumes.

### 7. Konfiguracja WAF

W docker-compose.yml:

```yaml
- MODSEC_RULE_ENGINE=DetectionOnly # tylko alerty, bez blokowania
#- MODSEC_RULE_ENGINE=On           # aktywne blokowanie (403)
```

Poziomy paranoi

```yaml
- BLOCKING_PARANOIA=3
- DETECTION_PARANOIA=3
```

### 8. Struktura Projektu

VulnApp/

├── docker-compose.yml

├── Dockerfile

├── app.py # aplikacja Flask (VulnApp)

├── models.py # warstwa dostępu do bazy SQLite

├── init_db.py # inicjalizacja bazy danymi seedowymi

├── attack.py # moduł symulacji ataków

├── analyze.py # moduł korelacji i analizy wyników

├── custom-rules.conf # reguły własne ModSecurity

├── requirements.txt

├── wyniki_atakow.csv # wyniki symulacji (generowane)

└── README.md
