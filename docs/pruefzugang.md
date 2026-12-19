# Prüfzugang für die Begutachtung

## Ablauf für Prüfende

Nach Freigabe der separaten Instanz unter https://test.study-navigator.de
„Registrieren“ wählen, einen Anzeigenamen, die eingeladene OTH-Adresse und
ein eigenes Passwort verwenden. Nach Prüfung der Datenschutzinformation
die Einwilligung bestätigen und den per E-Mail zugestellten Code eingeben.
Kein Hochschulpasswort verwenden. Ein gemeinsames Passwort ist nicht vorgesehen.

Die Studienansicht startet mit synthetischen Ergebnissen (91 ECTS,
Studienbeginn WiSe 2024/25). Die Karte „Betriebssysteme“ öffnen und bei
passendem Semesterangebot in den Plan aufnehmen. Die geplante Last steigt
um 5 ECTS, der bestätigte Stand bleibt unverändert. „Zur Administration“
öffnet die Semesterverwaltung. Einen Entwurf anlegen und speichern.
„Zur Studienansicht“ führt zurück. Der Testkatalog ist innerhalb der
Prüfumgebung gemeinsam, Leistungsdaten sind kontogebunden. Nur synthetische
Unterlagen hochladen. Für jeden Prüfenden ein eigenes Browserprofil nutzen.

## Betrieb

1. Einen DNS-Eintrag für test.study-navigator.de auf dem vorgesehenen
   Server einrichten. Die Hauptdomain bleibt unverändert. Die Testinstanz
   benötigt eine eigene HTTPS-Site in Caddy. Der komplette Pfad einschließlich
   /api/ geht an den Test-Frontendport, niemals an den produktiven Backendport.

       test.study-navigator.de {
           reverse_proxy 127.0.0.1:5174
       }

2. In der privaten .env die freigegebenen Adressen unter REVIEW_EMAILS
   kommagetrennt ohne Leerzeichen pflegen. Nur einzelne Adressen mit
   @oth-regensburg.de verwenden. Keine Zugangsdaten in Git speichern.
   Vor Freigabe SMTP, Verantwortlichkeit, Aufbewahrung und Sicherung für
   diese Instanz prüfen. Bei abweichenden Angaben eine separate, geschützte
   Konfiguration per --env-file verwenden. Die Hauptinstanz liest die
   Einladungsliste nicht ein.
3. Im Projektverzeichnis ausschließlich die separate Compose-Datei verwenden.
   Kein Overlay, kein gemeinsam eingebundenes Volume. Der Projektname muss
   sich vom Hauptprojekt unterscheiden.

       docker compose -p navigator-review -f compose.review.yml config --quiet
       docker compose -p navigator-review -f compose.review.yml up -d --build
       docker compose -p navigator-review -f compose.review.yml ps
       curl -fsS http://127.0.0.1:5174/api/health
       curl -fsS https://test.study-navigator.de/api/auth/options

   Die letzte Antwort muss das Feld review mit dem Wert true enthalten.
   Auf der Hauptdomain muss dieses Feld fehlen. Vor einer Einladung beide
   URLs prüfen. Bei einer Änderung der Liste das Test-Backend neu erstellen.
   Ein entfernter Zugang darf danach auch mit bestehender Sitzung nicht mehr
   auf die Testdaten zugreifen.
4. Zum Abschalten die Caddy-Site entfernen und die Konfiguration überprüfen,
   danach nur das Testprojekt stoppen.

       docker compose -p navigator-review -f compose.review.yml down

   Das Volume bleibt dabei erhalten. Löschung des Testbestands nach der
   Begutachtung gesondert vornehmen. Browserdaten der Testdomain separat
   löschen. Keine produktiven Daten in die Prüfumgebung kopieren.

## Technische Trennung

Der separate Einstiegspunkt app.review prüft Origin, Datenbankpfad,
Katalogpfad, Cookie-Konfiguration und Einladungen vor dem Laden der Anwendung.
Der normale Einstiegspunkt app.main aktiviert den Prüfzugang nicht.
Die serverseitige Berechtigung erfordert eine verifizierte, freigegebene
Adresse. Die Umschaltung wechselt nur die Oberfläche. Bei der erstmaligen
Bestätigung erzeugt die Anwendung einen eigenen synthetischen Leistungsstand.
Es werden weder Konten vorab erstellt noch automatisch Einladungen versandt.
Eine Anmeldung auf der Hauptdomain bleibt unabhängig davon.
