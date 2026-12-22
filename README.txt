GROUP GBCZ — základní dashboard
================================

POŽADAVKY
- Windows 11
- Python 3 nainstalovaný (při instalaci zaškrtnout Add Python to PATH)
- Internet je potřeba pouze pro instalaci Flasku při prvním spuštění.

SPUŠTĚNÍ
1. Rozbalte ZIP do vlastní složky.
2. Dvakrát klikněte na START_WINDOWS.bat.
3. Zadejte uživatelské jméno (Enter = admin) a nové silné heslo.
4. V prohlížeči otevřete http://127.0.0.1:5000
5. Přihlaste se.

JAK PŘIDAT ČLENA
1. V dashboardu použijte „Přidat člena“.
2. Zkopírujte vygenerovaný osobní odkaz a pošlete ho danému členovi.
3. Člen otevře odkaz a dobrovolně odešle report.
4. Dashboard označí člena jako ONLINE pouze tehdy, když report odeslal v posledních 5 minutách.

CO SYSTÉM DĚLÁ / NEDĚLÁ
- Ukládá jméno člena, ručně zadaný stav, volitelný název PC, OS a poznámku.
- Členové nemají přístup do admin dashboardu.
- Nesbírá automaticky procesy, obrazovku, klávesy, soubory, polohu ani historii prohlížení.
- Online je odvozeno pouze z času posledního dobrovolného reportu, nikoli z nepřetržitého připojení.

DŮLEŽITÉ K VZDÁLENÉMU PŘÍSTUPU
Tato první verze poslouchá pouze na 127.0.0.1, tedy jen na stejném PC.
NENASTAVUJTE přesměrování portu 5000 na internet a nespouštějte Flask debug režim.
Pro členy vzdálené stovky kilometrů je potřeba nasadit aplikaci na důvěryhodný HTTPS hosting
nebo nastavit zabezpečenou privátní síť/VPN. Samotné otevření portu na routeru není bezpečné.
Před veřejným nasazením je nutné doplnit HTTPS, omezení pokusů o přihlášení, správu/rušení
členských odkazů a bezpečné ukládání tajných klíčů.

DATA
Databáze group_gbcz.sqlite3 vznikne ve složce aplikace. Pravidelně ji zálohujte
a chraňte přístup k počítači. Členské odkazy fungují jako přístupové tajemství.
