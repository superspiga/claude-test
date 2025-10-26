# Multi-Account Calendar Manager

Soluzione completa per gestire calendari da account di posta diversi - Gmail, iCloud, Nextcloud e altri provider compatibili con CalDAV.

## 📋 Caratteristiche

- ✅ Supporto per account **Google Calendar** (Gmail)
- ✅ Supporto per account **CalDAV** (iCloud, Nextcloud, ecc.)
- ✅ Gestione di **multipli account** contemporaneamente
- ✅ Visualizzazione unificata degli eventi da tutti i calendari
- ✅ Creazione, modifica ed eliminazione eventi
- ✅ Ricerca eventi attraverso tutti gli account
- ✅ Interfaccia a riga di comando (CLI) intuitiva
- ✅ Configurazione flessibile via YAML

## 🚀 Installazione

### 1. Clona il repository

```bash
git clone <repository-url>
cd claude-test
```

### 2. Crea ambiente virtuale Python

```bash
python3 -m venv venv
source venv/bin/activate  # Su Linux/Mac
# oppure
venv\Scripts\activate  # Su Windows
```

### 3. Installa le dipendenze

```bash
pip install -r requirements.txt
```

## ⚙️ Configurazione

### 1. Crea il file di configurazione

```bash
cp config.yaml.example config.yaml
```

### 2. Configura account Google Calendar (Gmail)

Per usare account Gmail, devi creare credenziali OAuth 2.0:

1. Vai su [Google Cloud Console](https://console.cloud.google.com/)
2. Crea un nuovo progetto (o seleziona uno esistente)
3. Abilita la **Google Calendar API**:
   - Vai su "APIs & Services" > "Library"
   - Cerca "Google Calendar API"
   - Clicca "Enable"
4. Crea credenziali OAuth 2.0:
   - Vai su "APIs & Services" > "Credentials"
   - Clicca "Create Credentials" > "OAuth client ID"
   - Seleziona "Desktop app" come tipo di applicazione
   - Scarica il file JSON delle credenziali
5. Salva il file come `credentials/gmail_personal.json` (o il nome specificato in config.yaml)

Modifica `config.yaml`:

```yaml
accounts:
  - name: "Gmail Personal"
    type: "google"
    enabled: true
    credentials_file: "credentials/gmail_personal.json"
    token_file: "credentials/gmail_personal_token.json"
```

### 3. Configura account CalDAV (iCloud, Nextcloud, ecc.)

#### Per iCloud:

1. Genera una password specifica per l'app:
   - Vai su [appleid.apple.com](https://appleid.apple.com/)
   - Nella sezione "Sicurezza", genera una password specifica per l'app
2. Imposta la variabile d'ambiente con la password:
   ```bash
   export ICLOUD_PASSWORD="xxxx-xxxx-xxxx-xxxx"
   ```

3. Modifica `config.yaml`:
   ```yaml
   - name: "iCloud Calendar"
     type: "caldav"
     enabled: true
     url: "https://caldav.icloud.com"
     username: "tuo.email@icloud.com"
     password_env: "ICLOUD_PASSWORD"
   ```

#### Per Nextcloud:

1. Ottieni l'URL CalDAV (solitamente `https://your-nextcloud.com/remote.php/dav`)
2. Crea una password specifica per l'app nelle impostazioni di sicurezza
3. Imposta la variabile d'ambiente:
   ```bash
   export NEXTCLOUD_PASSWORD="your-app-password"
   ```
4. Modifica `config.yaml` come sopra con i tuoi dati

### 4. Crea la directory per le credenziali

```bash
mkdir -p credentials
```

## 📖 Utilizzo

### Comandi principali

#### Visualizza account configurati

```bash
python calendar_cli.py accounts
```

#### Visualizza tutti i calendari

```bash
python calendar_cli.py calendars
```

#### Lista eventi

```bash
# Eventi dei prossimi 7 giorni
python calendar_cli.py list

# Eventi dei prossimi 30 giorni
python calendar_cli.py list --days 30

# Eventi passati e futuri
python calendar_cli.py list --past 7 --future 14

# Eventi di un account specifico
python calendar_cli.py list --account "Gmail Personal"
```

#### Eventi di oggi

```bash
python calendar_cli.py today
```

#### Eventi della settimana

```bash
python calendar_cli.py week
```

#### Cerca eventi

```bash
# Cerca in tutti gli account
python calendar_cli.py search "riunione"

# Cerca negli ultimi 60 giorni
python calendar_cli.py search "compleanno" --days 60
```

#### Crea un nuovo evento

```bash
python calendar_cli.py create \
  --account "Gmail Personal" \
  --summary "Riunione importante" \
  --start "2024-12-20 14:00" \
  --end "2024-12-20 15:30" \
  --description "Discussione progetto" \
  --location "Sala conferenze"
```

### Esempi pratici

#### Scenario 1: Visualizza tutti gli eventi di oggi

```bash
python calendar_cli.py today
```

Output:
```
Today's Events (3):

09:00 - 10:00  Standup meeting
  Account: Gmail Work

14:00 - 15:00  Dentista
  Account: iCloud Calendar
  Location: Via Roma 123

18:00 - 19:00  Palestra
  Account: Gmail Personal
```

#### Scenario 2: Cerca tutti gli eventi "meeting"

```bash
python calendar_cli.py search "meeting"
```

#### Scenario 3: Aggiungi evento al calendario iCloud

```bash
python calendar_cli.py create \
  --account "iCloud Calendar" \
  --summary "Cena con amici" \
  --start "2024-12-25 20:00" \
  --end "2024-12-25 23:00" \
  --location "Ristorante Da Mario"
```

## 🏗️ Struttura del progetto

```
claude-test/
├── calendar_manager/           # Package principale
│   ├── __init__.py
│   ├── manager.py             # Manager unificato
│   ├── providers/             # Provider per diversi servizi
│   │   ├── __init__.py
│   │   ├── base_provider.py  # Classe base
│   │   ├── google_provider.py # Google Calendar
│   │   └── caldav_provider.py # CalDAV
│   └── utils/
│       ├── __init__.py
│       └── config_manager.py  # Gestione configurazione
├── credentials/               # Credenziali (non in git)
├── calendar_cli.py           # CLI principale
├── config.yaml               # Configurazione utente
├── config.yaml.example       # Template configurazione
├── requirements.txt          # Dipendenze Python
└── README.md                # Questa documentazione
```

## 🔧 Uso programmatico (Python)

Puoi anche usare il calendar manager direttamente nel tuo codice Python:

```python
from calendar_manager.manager import MultiAccountCalendarManager
from datetime import datetime, timedelta
import pytz

# Inizializza il manager
manager = MultiAccountCalendarManager('config.yaml')

# Ottieni tutti gli eventi dei prossimi 7 giorni
events = manager.get_all_events(days_future=7)

for event in events:
    print(f"{event.start}: {event.summary} ({event.account_name})")

# Crea un nuovo evento
tz = pytz.timezone('Europe/Rome')
start = tz.localize(datetime(2024, 12, 25, 14, 0))
end = tz.localize(datetime(2024, 12, 25, 15, 0))

new_event = manager.create_event(
    account_name="Gmail Personal",
    summary="Riunione importante",
    start=start,
    end=end,
    description="Discussione del progetto",
    location="Ufficio"
)

# Cerca eventi
results = manager.search_events("meeting")
```

## 🔐 Sicurezza

- ⚠️ Non committare mai il file `config.yaml` con credenziali reali
- ⚠️ Non committare mai file di credenziali (`.json`, token, ecc.)
- ✅ Usa variabili d'ambiente per le password (come `ICLOUD_PASSWORD`)
- ✅ Il file `.gitignore` è configurato per escludere file sensibili

## 🐛 Troubleshooting

### Errore: "credentials_file not found"

Assicurati di aver scaricato le credenziali OAuth da Google Cloud Console e salvato il file nel percorso corretto.

### Errore: "Environment variable not set"

Imposta la variabile d'ambiente con la password:
```bash
export NOME_VARIABILE="password"
```

Per renderla permanente, aggiungi al tuo `.bashrc` o `.zshrc`:
```bash
echo 'export ICLOUD_PASSWORD="xxx"' >> ~/.bashrc
source ~/.bashrc
```

### Problemi di autenticazione Google

1. Verifica che la Google Calendar API sia abilitata
2. Assicurati che le credenziali OAuth siano per "Desktop app"
3. Elimina il file token (`credentials/*_token.json`) e riautentica

### CalDAV non si connette

1. Verifica l'URL CalDAV (varia per provider)
2. Controlla username e password
3. Per iCloud, assicurati di usare una password specifica per l'app

## 📝 TODO / Funzionalità future

- [ ] Interfaccia web/GUI
- [ ] Sincronizzazione bidirezionale
- [ ] Supporto per reminder/notifiche
- [ ] Esportazione eventi in formati diversi (iCal, CSV)
- [ ] Gestione di eventi ricorrenti
- [ ] Supporto per Microsoft 365/Outlook

## 📄 Licenza

MIT License

## 👤 Autore

Calendar Manager - Sistema multi-account per gestione calendari

---

**Nota**: Questo è un progetto per uso personale. Assicurati di rispettare i termini di servizio dei provider di calendario che utilizzi.
