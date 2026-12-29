# Persönliches Qualifikations- und Weiterbildungsportfolio

Dieses Verzeichnis enthält die strukturierte Dokumentation persönlicher Qualifikationsnachweise, Kursabschlüsse und Teilnahmebescheinigungen von David Puchalla.

## Archivstruktur

- `informationssicherheit/` – Informationssicherheit, Cybersecurity und digitaler Selbstschutz
- `iso-managementsysteme/` – persönliche Nachweise zu ISO/IEC 27001, ISO/IEC 20000 und Mitarbeiterschulungen
- `osint-recherche/` – OSINT, Recherche, Informationsanalyse und digitale Strafverfolgung
- `marketing-kommunikation/` – ergänzende Kurse zu Suchmaschinenmarketing, Social Media, Kommunikation und Persuasive Design
- `unternehmenspraxis/` – Recht im Vertrieb und betriebliche Themen
- `technologien/` – XR und digitale Zertifikatstechnologien
- `weitere-weiterbildung/` – weitere Teilnahmebestätigungen
- `credly/` – strukturierte Metadaten öffentlich sichtbarer IBM SkillsBuild Credly-Badges

## Veröffentlichungsregeln

1. Unbereinigte Sammel-PDFs oder Lebensläufe mit privaten Zusatzangaben werden nicht veröffentlicht.
2. Vor Veröffentlichung wird jede einzelne Datei auf nicht benötigte personenbezogene Angaben geprüft, insbesondere Geburtsdaten, Anschriften, private Kontaktdaten, Kennnummern, Unterschriften und nicht öffentliche QR-Codes.
3. Originalunterlagen bleiben unverändert. Für eine öffentliche Veröffentlichung wird bei Bedarf eine gesonderte, datensparsame Kopie erstellt.
4. Eine Teilnahme- oder Kursbescheinigung wird nicht als staatlich anerkannter Abschluss, Berufszulassung, Akkreditierung oder Unternehmenszertifizierung bezeichnet.
5. Statusangaben aus dem Originaldokument – beispielsweise eine noch ausstehende Blockchain-Registrierung – werden sichtbar beibehalten.
6. Dateien erhalten aussagekräftige, stabile und URL-freundliche Dateinamen.
7. Verifikationslinks werden nur als direkte Zertifikatsprüfung bezeichnet, wenn sie tatsächlich auf genau diesen Nachweis verweisen.
8. Urheberrechtlich geschützte Kursbücher oder vollständige Lehrmaterialien werden nicht als eigene Nachweise erneut veröffentlicht.

## Katalogumfang

Das Portfolio umfasst derzeit 23 Datensätze:

- 17 Kurse und Teilnahmebestätigungen aus der auswertbaren PDF-Sammlung
- 1 IHK-Prüfungszeugnis: Fachkraft für Lagerlogistik (25.06.2013), öffentlich nur als datensparsame Kopie ohne Geburtsdatum
- 2 persönliche SkillFront-Associate-Nachweise zu ISO/IEC 27001 und ISO/IEC 20000
- 1 QM-Guru-Mitarbeiterschulung zu ISO 27001
- 1 IBM SkillsBuild Digital Badge: Cybersecurity Fundamentals
- 1 externer BCM-Prüfungs-/Zertifikatsnachweis von Science of Apps

Zu jedem Datensatz existiert eine eigene redaktionelle Detailseite unter `/nachweise/qualifikationen/`. Die Detailseiten nennen Aussteller, Datum, Nachweisart und fachliche Einordnung und verlinken externe Verifikationsdienste, soweit vorhanden.

## Originaldateien und Datenschutz

**Status: Öffentliche PDF-Kopien vorbereitet, Der Upload ist abgeschlossen; alle 20 PDF-Dateien wurden im Branch verifiziert.** Das Manifest führt bis zur bestätigten Übertragung `uploaded=true ist für alle 20 veröffentlichten PDF-Dateien gesetzt. Die Originaldateien müssen vor einem Upload einzeln geprüft werden. Unbereinigte Sammel-PDFs werden nicht veröffentlicht.

## IBM SkillsBuild / Credly

Öffentlich sichtbare, IBM-ausgestellte Credly-Badges werden in `credly/ibm-badges.json` als strukturierte Metadaten geführt. Die Übersicht ist für die wöchentliche Synchronisierung über GitHub Actions vorbereitet. Der Job wird nach Merge des Pull Requests auf `main` aktiviert und liest den öffentlichen Credly-Earner-JSON-Endpunkt des Profils `puchadev`. Der Endpunkt ist ein nicht offiziell dokumentierter öffentlicher Credly-Feed und keine offizielle Issuer-API. Es werden nur öffentlich gelistete Einträge übernommen, deren Aussteller eindeutig IBM nennt.

## Datenschutzbezogene Kursinhalte

In den verfügbaren Teilnahmebescheinigungen wurden Datenschutz- und Privatsphäre-Themen unter anderem bei OPEN vhb „Cyber-Kriminalität und digitale Strafverfolgung“, FutureLearnLab „Social Media & Tools“ und „Digitaler Selbstschutz 3“ identifiziert. Ein eigenständiges DSGVO-/GDPR-Zertifikat wurde in den zugänglichen Unterlagen nicht identifiziert. Diese Einträge werden deshalb nicht als DSGVO-Zertifizierung oder Datenschutzbeauftragten-Qualifikation dargestellt.
