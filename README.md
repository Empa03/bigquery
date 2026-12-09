# Dag 12 – Bygg en försäljningsdashboard med Python

I den här labben bygger du en liten webbapp som visar **tre nyckeltal, två diagram och en tabell** med försäljningsdata.

**Det här är en guidad labb.** Följ stegen och använd kodexemplen precis som de står. Du behöver **inte kunna pandas eller Streamlit sedan tidigare** och du behöver **inte memorera deras syntax**. Det viktiga är att förstå vad datan används till och varför koden behövs.

**Steg 0–5:** grundlabben, med lokal JSON-fil och utan Google-konto. **Steg 6:** frivillig anslutning till BigQuery. Ingen separat inlämning krävs för labben. Den officiella projektuppgiften styr vad som ska stå i din projektrapport.

---

## Steg 0 – Förbered projektet

**Mål:** Få labbens filer och Pythonpaket på plats.

### 0A. Hämta ditt eget repository

1. Öppna GitHub-länken i Omniway och välj **Use this template → Create a new repository**.
2. Skapa ett eget repository. Klicka sedan på **Code** och kopiera länken under **HTTPS**.
3. Öppna terminalen och klona **ditt eget** repository (byt ut exempeladressen):

   ```bash
   git clone https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
   ```

4. Öppna den klonade mappen i **VS Code**. Öppna en terminal i VS Code och kontrollera att du ser `app.py` och `requirements.txt` i projektmappen.

### 0B. Installera paketen

Du behöver **Python 3.11 eller senare**. Använd kommandona för **din** terminal.

**Windows – Git Bash:**

```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

<details>
<summary>Windows – PowerShell (använd dessa kommandon i stället)</summary>

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Om aktiveringen blockeras av PowerShell kan du köra miljöns Python direkt, utan att ändra säkerhetsinställningar:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Använd då `.\.venv\Scripts\python.exe` i stället för `python` i labbens senare kommandon.

</details>

<details>
<summary>macOS – Terminal (använd dessa kommandon i stället)</summary>

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Efter aktiveringen kan du normalt använda `python` i resterande steg.

</details>

**Vad gjorde vi?** `.venv` är projektets egen Pythonmiljö, `pip` installerar paketen i `requirements.txt` och `.env` innehåller inställningen för datakällan.

Öppna `.env` och kontrollera att raden nedan finns:

```dotenv
DATA_SOURCE=local
```

Det betyder att appen använder den lokala JSON-filen. **Du behöver inte konfigurera BigQuery.**

---

## Steg 1 – Se vilken data vi ska använda

**Mål:** Förstå innehållet i filen innan vi skriver kod. **Du ska inte ändra någon kod här.**

1. Öppna [`data/sales_summary.json`](data/sales_summary.json) i VS Code.
2. Titta på första objektet. Det ser ut så här:

   ```json
   {
     "month": "2025-01",
     "category": "Accessories",
     "sale_count": 20,
     "units_sold": 48,
     "revenue": 26852
   }
   ```

3. Läs det så här: **I januari 2025** gjordes **20 transaktioner** inom **Accessories**. De innehöll sammanlagt **48 sålda enheter** och gav **26 852 SEK i omsättning**.

**Viktigt:** Ett objekt är alltså **en sammanfattning av flera transaktioner**, inte en enda beställning.

Filen innehåller **36 sådana sammanfattningar** (12 månader × 3 kategorier). Tillsammans beskriver de **480 transaktioner**. Vi ska använda de 36 raderna för att bygga dashboarden.

<details>
<summary>Fördjupning: Varför är det 36 rader – och vad har det med BigQuery att göra?</summary>

I ett operativt system kan exempelvis MySQL lagra enskilda beställningar. BigQuery kan användas för att analysera försäljningshistorik med SQL, till exempel med `GROUP BY`, `COUNT` och `SUM`.

I vårt exempel har 480 transaktioner sammanställts till 36 rader: **en rad per månad och produktkategori**. Januari har tre kategorirader som tillsammans ger 40 transaktioner och 87 800 SEK i omsättning. SQL-exemplet finns i [`sales_summary.sql`](sales_summary.sql), men du ska inte skriva eller ändra den frågan.

När dashboarden senare visar en enda stapel för januari summerar pandas omsättningen från de tre kategoriraderna.

</details>

---

## Steg 2 – Läs JSON med Python

**Mål:** Göra om JSON-datan till en `DataFrame` (en tabell i pandas). **Ändra bara de två funktionerna nedan.**

### 2A. Skapa tabellen

1. Öppna [`data_source.py`](data_source.py).
2. Sök efter **`def to_sales_frame(`**.
3. Ersätt **hela den funktionen** (inklusive `raise LabStep(...)`) med:

   ```python
   def to_sales_frame(records: list[dict]) -> pd.DataFrame:
       validate_sales_rows(records)

       frame = pd.DataFrame.from_records(
           records,
           columns=COLUMNS,
       )

       return normalize_sales_types(frame)
   ```

**Varför?** `records` är raderna vi läst från filen. Koden kontrollerar att de innehåller rätt fält, gör dem till en tabell och ser till att siffrorna går att räkna på. Hjälpfunktionerna finns redan i projektet.

<details>
<summary>Förstå koden rad för rad</summary>

- `validate_sales_rows(records)` kontrollerar att inga nödvändiga fält saknas.
- `pd.DataFrame.from_records(records, columns=COLUMNS)` bygger tabellen och väljer rätt kolumner. `pd` är projektets kortnamn för pandas.
- `normalize_sales_types(frame)` kontrollerar och anpassar datatyperna, till exempel för omsättning.
- `return` lämnar tillbaka den färdiga tabellen till resten av programmet.

</details>

### 2B. Läs filen

1. Stanna i **`data_source.py`** och sök efter **`def load_local(`**.
2. Ersätt **hela den funktionen** (inklusive `raise LabStep(...)`) med:

   ```python
   def load_local(path: Path = LOCAL_DATA) -> pd.DataFrame:
       records = read_local_records(path)
       return to_sales_frame(records)
   ```

3. **Spara filen**.

**Varför?** `read_local_records(path)` läser JSON-filen. Sedan skickas innehållet till `to_sales_frame()` från steg 2A. På så sätt får appen en tabell som den kan använda.

**Steg 2 är klart.** Gå vidare – du behöver inte köra något extra kontrollkommando nu.

---

## Steg 3 – Beräkna tre nyckeltal

**Mål:** Räkna ut antalet transaktioner, antalet sålda enheter och den totala omsättningen.

1. Öppna [`analytics.py`](analytics.py).
2. Sök efter **`def sales_metrics(`**.
3. Ersätt **hela den funktionen** (inklusive `raise LabStep(...)`) med:

   ```python
   def sales_metrics(frame: pd.DataFrame) -> dict[str, int | float]:
       return {
           "sale_count": int(frame["sale_count"].sum()),
           "units_sold": int(frame["units_sold"].sum()),
           "revenue": float(frame["revenue"].sum()),
       }
   ```

4. **Spara filen**.

**Varför?** Varje rad i tabellen sammanfattar flera transaktioner. Därför använder vi `.sum()` för att lägga ihop värdena i varje kolumn. Resultatet blir **480 transaktioner**, **1 200 enheter** och **1 048 800 SEK**.

**Kontrollera innan du bygger dashboarden:** Kör följande i projektets terminal (med `.venv` aktiverad):

```bash
python -m pytest
```

Du ska få **`6 passed`**. Då fungerar inläsningen och totalsummorna. Om testerna inte går igenom, jämför koden i steg 2–3 innan du fortsätter.

<details>
<summary>Förstå koden lite mer</summary>

`frame["revenue"]` väljer kolumnen för omsättning. `.sum()` summerar den. `int()` ger heltal för antal och `float()` ger ett numeriskt värde för omsättning. `return { ... }` lämnar tillbaka tre värden med namn som appen redan känner igen.

Vi använder inte `len(frame)` för antalet transaktioner: det skulle ge **36**, eftersom tabellen innehåller 36 *sammanställda rader*.

</details>

---

## Steg 4 – Bygg dashboarden

**Mål:** Visa datan i webbläsaren med Streamlit. Vi bygger en del i taget. **Följ kodexemplen – du behöver inte kunna Streamlit-syntaxen utantill.**

1. Öppna [`app.py`](app.py).
2. Sök efter **`def show_dashboard(`**. Det är **den enda funktionen du ändrar** i den här filen.
3. Behåll funktionsrubriken. Ta bort den tillfälliga raden `st.info(...)` när du lägger in koden i steg 4A.

**Var ska koden ligga?** All kod i steg 4 ska ligga **inuti `show_dashboard()`**, före nästa funktion (`main()`). Följ 4A–4D i ordning. Kodblocken har redan rätt indrag. Ändra inget annat i `app.py`.

**Indrag:** Kod direkt inuti funktionen har **fyra mellanslag**. Kod inne i ett `with`-block har **åtta**.

### 4A. Visa tre nyckeltal

Ersätt `st.info(...)` med:

```python
    transactions, units, revenue = st.columns(3)
    transactions.metric("Transaktioner", whole_number(totals["sale_count"]))
    units.metric("Sålda enheter", whole_number(totals["units_sold"]))
    revenue.metric("Omsättning", sek(totals["revenue"]))
```

**Varför?** `st.columns(3)` skapar tre områden på sidan. `.metric()` visar totalsummorna från steg 3. De färdiga hjälpfunktionerna `whole_number()` och `sek()` formaterar siffrorna.

### 4B. Visa omsättning per månad

Lägg till **direkt under** koden från 4A, fortfarande inne i funktionen:

```python
    by_month = frame.groupby("month", as_index=False)["revenue"].sum()
    monthly, categories = st.columns(2)

    with monthly:
        st.subheader("Omsättning per månad")
        st.bar_chart(by_month, x="month", y="revenue", x_label="Månad", y_label="SEK")
```

**Varför?** `groupby("month")` lägger ihop omsättningen för samma månad. Vi får **12 månadsresultat** från de 36 raderna. `st.bar_chart()` visar dem i ett diagram i vänsterkolumnen.

**Så förändras datan i exemplet:**

| Data | Antal rader eller transaktioner |
| --- | ---: |
| Ursprunglig försäljning | 480 transaktioner |
| JSON-filen (månad + kategori) | 36 rader |
| `groupby("month")` | 12 rader – en per månad |
| `groupby("category")` | 3 rader – en per kategori |

Vi använder alltså **samma data på två olika sätt** för att skapa två olika diagram.

### 4C. Visa omsättning per kategori

Lägg till **efter** `with monthly:`-blocket. `by_category` och `with categories:` ska ha **fyra** mellanslags indrag:

```python
    by_category = frame.groupby("category", as_index=False)["revenue"].sum()

    with categories:
        st.subheader("Omsättning per produktkategori")
        st.bar_chart(
            by_category,
            x="category",
            y="revenue",
            x_label="Produktkategori",
            y_label="SEK",
            sort="-revenue",
        )
```

**Varför?** Vi grupperar nu efter **kategori**, i stället för månad. Det ger **tre kategorier** i högerkolumnens diagram. `sort="-revenue"` visar den högsta omsättningen först.

### 4D. Visa tabellen

Lägg till **sist i `show_dashboard()`**, efter `with categories:`-blocket. Dessa rader ska ha **fyra**, inte åtta, mellanslags indrag:

```python
    st.subheader("Månad och kategori")
    st.dataframe(frame.sort_values(["month", "category"]), hide_index=True)
```

**Varför?** Diagrammen visar sammanfattningar. `st.dataframe()` visar även de **36 raderna** bakom dem, sorterade efter månad och kategori.

**Spara `app.py`.** Nu är kodändringarna för grundlabben klara.

<details>
<summary>Kontroll: Visa hela färdiga `show_dashboard()`</summary>

Detta är **samma kod samlad på ett ställe**. Du ska bara jämföra med din funktion, **inte lägga in allt en gång till**.

```python
def show_dashboard(frame: pd.DataFrame, totals: dict[str, int | float]) -> None:
    transactions, units, revenue = st.columns(3)
    transactions.metric("Transaktioner", whole_number(totals["sale_count"]))
    units.metric("Sålda enheter", whole_number(totals["units_sold"]))
    revenue.metric("Omsättning", sek(totals["revenue"]))

    by_month = frame.groupby("month", as_index=False)["revenue"].sum()
    monthly, categories = st.columns(2)

    with monthly:
        st.subheader("Omsättning per månad")
        st.bar_chart(by_month, x="month", y="revenue", x_label="Månad", y_label="SEK")

    by_category = frame.groupby("category", as_index=False)["revenue"].sum()
    with categories:
        st.subheader("Omsättning per produktkategori")
        st.bar_chart(
            by_category,
            x="category",
            y="revenue",
            x_label="Produktkategori",
            y_label="SEK",
            sort="-revenue",
        )

    st.subheader("Månad och kategori")
    st.dataframe(frame.sort_values(["month", "category"]), hide_index=True)
```

</details>

<details>
<summary>Fördjupning: Vad betyder de nya pandas- och Streamlit-anropen?</summary>

- `frame.groupby("month", as_index=False)["revenue"].sum()` skapar en ny tabell med omsättning per månad. `as_index=False` gör att månaden finns kvar som en vanlig kolumn.
- `st.columns(2)` delar diagramområdet i två kolumner. `with monthly:` placerar innehållet i den vänstra, medan `with categories:` använder den högra.
- `x` och `y` väljer vilka värden diagrammet använder på axlarna.
- `sort_values(["month", "category"])` sorterar tabellen, och `hide_index=True` döljer pandas egna radnummer.

</details>

---

## Steg 5 – Starta och kontrollera dashboarden

1. Kontrollera att du har **sparat** `data_source.py`, `analytics.py` och `app.py`.
2. Starta appen från projektmappen (med den virtuella miljön aktiv):

   ```bash
   python -m streamlit run app.py
   ```

3. Öppna **<http://localhost:8501>** om webbläsaren inte startar automatiskt.
4. Jämför med resultatet nedan:

| På sidan | Förväntat resultat |
| --- | --- |
| Datakälla | Lokal JSON |
| Transaktioner | **480** |
| Sålda enheter | **1 200** |
| Omsättning | **1 048 800 SEK** |
| Diagram | **12 månader** och **3 kategorier** |
| Tabell | **36 rader** |

**Vad gör kommandot?** `python -m streamlit run app.py` startar webbappen med Streamlit så att du kan se den i webbläsaren.

**Klart!** Om siffrorna och diagrammen stämmer har du genomfört grundlabben. Du kan fortsätta med ditt individuella projekt.

<details>
<summary>Extra kontroll: Kör de automatiska testerna</summary>

Stoppa Streamlit med **Ctrl+C** eller öppna en andra terminal i samma virtuella miljö. Kör:

```bash
python -m pytest
```

Efter steg 2 och 3 ska det vara **6 passed**. Testerna kontrollerar att data läses och beräknas korrekt; de kontrollerar inte hur webbsidan ser ut.

</details>

---

<details>
<summary><strong>Steg 6 – Frivilligt: Anslut direkt till Google BigQuery</strong></summary>

Den här delen är **helt frivillig**. Grundlabben använder lokal JSON och fungerar utan Google-konto.

I BigQuery-läget hämtar Python samma sorts analysresultat från Googles molntjänst. **Diagrammen och beräkningarna behöver inte ändras.**

### 6A. Få åtkomst

1. Skicka e-postadressen för **det Google-konto du vill använda** i ett **privat meddelande till läraren på Omniway**.
2. Vänta på bekräftelse. Om du frågar först under lektionen är det inte säkert att åtkomsten hinner ordnas.
3. Du behöver **inte** skapa ett eget Google Cloud-projekt. Kursens projekt är `systementor-bigquery-lab`, dess dataset är `course_analytics` och tabellen heter `sales` (region `EU`).

### 6B. Logga in lokalt

Öppna terminalen och kör:

```bash
gcloud --version
gcloud auth application-default login
```

Använd **samma Google-konto som läraren gett åtkomst**. Inloggningen gör att Pythonbiblioteket kan använda ditt konto för att läsa data. Du behöver inte förstå autentiseringens detaljer.

Om `gcloud` saknas, installera det enligt [Googles guide](https://docs.cloud.google.com/sdk/docs/install-sdk) och öppna en ny terminal. Windows-installationen kan ta några minuter; starta inte flera installationer samtidigt.

### 6C. Lägg till hämtningen i Python

1. Öppna [`data_source.py`](data_source.py) och sök efter **`def load_bigquery(`**.
2. Hitta `raise LabStep(...)` **inne i `try`-blocket**.
3. Ersätt **bara den raden** med följande kod. Behåll all annan kod, inklusive `except`-blocken.

   ```python
           with bigquery.Client(project=settings.project, location=LOCATION) as client:
               job = client.query(sql, location=LOCATION, job_config=job_config, timeout=30)
               records = [dict(row.items()) for row in job.result(timeout=60)]
           return to_sales_frame(records)
   ```

**Varför?** Python skickar SQL-frågan till BigQuery, väntar på svaret och omvandlar det till samma typ av tabell som i steg 2. Den färdiga SQL-frågan finns i `sales_summary.sql`.

### 6D. Välj BigQuery som datakälla

Öppna `.env` och ändra raden till:

```dotenv
DATA_SOURCE=bigquery
```

Kontrollera att värdena för `BQ_PROJECT_ID`, `BQ_DATASET` och `BQ_TABLE` fortfarande är kursens. Spara, stoppa appen med **Ctrl+C** och starta om:

```bash
python -m streamlit run app.py
```

Nu ska det stå **Datakälla: Google BigQuery (EU)**, med samma totalsummor som tidigare.

Vill du gå tillbaka? Sätt `DATA_SOURCE=local` och starta om appen.

**Säkerhet:** Ladda aldrig upp `.env` med hemligheter, tokens eller credential-filer till GitHub. Skicka aldrig inloggningsfiler eller lösenord till läraren.

<details>
<summary>Fördjupning: Hur fungerar BigQuery-koden?</summary>

- `bigquery.Client(...)` skapar en klient för Googles BigQuery-tjänst.
- `client.query(...)` startar ett query job. Den färdiga `job_config` begränsar hur mycket data som får bearbetas i en fråga.
- `job.result(...)` väntar på resultatraderna.
- `dict(row.items())` gör om varje rad till en Python-dictionary.
- `to_sales_frame(records)` använder samma kod som vid lokal JSON-inläsning. Därför behöver dashboarden inte känna till vilken datakälla vi har.

</details>

</details>

---

## Vad tar du med dig?

Du har sett hur **Python läser data**, hur **pandas sammanställer siffror** och hur **Streamlit visar dem i webbläsaren**. BigQuery är ett exempel på en plattform som kan göra större analyser med SQL, medan MySQL ofta används för applikationens dagliga transaktioner.

Du behöver **förstå rollerna**, inte memorera pandas- eller Streamlit-syntax.

**Fortsätt nu med ditt individuella projekt.** BigQuery behandlas i projektrapporten enligt **den officiella uppgiftsbeskrivningen**, som styr kraven. Labben inför inga nya rapportkrav.

<details>
<summary>Om något inte fungerar – snabb felsökning</summary>

| Problem | Kontrollera |
| --- | --- |
| `ModuleNotFoundError` | Är `.venv` aktiv? Kör `python -m pip install -r requirements.txt` igen. |
| Appen säger att steg 2 eller 3 saknas | Kontrollera att du har ersatt **hela** de angivna funktionerna och sparat filerna. |
| `IndentationError` | Koden i `show_dashboard()` ska ha fyra mellanslag, inne i `with` åtta. |
| Diagrammen eller tabellen saknas | Jämför din `show_dashboard()` med den färdiga funktionen under steg 4. |
| `NameError: categories` | Kontrollera att du har `monthly, categories = st.columns(2)` från steg 4B. |
| Fel datakälla | Kontrollera `DATA_SOURCE` i `.env` och starta om appen. |
| BigQuery säger att åtkomst saknas | Använd rätt Google-konto och be läraren kontrollera behörigheten. Skicka bara felmeddelandet, aldrig credentials. |

</details>
