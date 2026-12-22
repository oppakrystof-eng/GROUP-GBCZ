GROUP GBCZ — veřejné nasazení na Render
=========================================

Tato verze zachovává lokální spuštění na Windows a pro hosting umí používat PostgreSQL.
Na hostingu se spouští přes Gunicorn; HTTPS a veřejnou adresu zajišťuje Render.

DŮLEŽITÉ K DATŮM
Pro nasazení vytvoř PostgreSQL databázi (např. Neon) a vlož její connection string do
DATABASE_URL. Bez DATABASE_URL aplikace používá SQLite; místní disk bezplatného hostingu
může být dočasný a data se mohou ztratit. Connection string nikdy nezveřejňuj.

NASAZENÍ
1. Rozbal ZIP.
2. Vytvoř soukromý GitHub repozitář a nahraj do něj obsah složky group_gbcz.
3. Vytvoř PostgreSQL databázi u důvěryhodného poskytovatele (např. Neon) a zkopíruj
   connection string. Zacházej s ním jako s heslem.
4. Na Renderu zvol New + → Blueprint a připoj GitHub repozitář s render.yaml.
5. V nastavení služby doplň GBCZ_ADMIN_PASSWORD (silné, jedinečné heslo) a DATABASE_URL
   (connection string databáze). GBCZ_SECRET_KEY Render vygeneruje automaticky.
   Uživatelské jméno administrátora je admin.
6. Spusť deploy. Po dokončení otevři adresu *.onrender.com a přihlas se.

LOKÁLNÍ WINDOWS
Původní START_WINDOWS.bat a SQLite zůstávají. Pro lokální spuštění postupuj podle
původního návodu. Produkční tajemství neukládej do souborů projektu.

BEZPEČNOST
- Členské odkazy jsou tajné přístupové odkazy; posílej je pouze příslušnému členovi.
- Veřejná adresa zpřístupní přihlašovací stránku všem. Administrace je chráněná heslem.
- Členové odesílají reporty dobrovolně. Aplikace nesleduje počítače automaticky.
- Nepoužívej port forwarding a nevypínej ochranu Windows.
- Bezplatný hosting může aplikaci po nečinnosti uspat; první otevření pak může chvíli trvat.
- Bezplatné databáze mají vlastní limity a pravidla uchování dat; ověř je u poskytovatele.
