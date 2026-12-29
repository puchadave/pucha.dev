# Persönliches Qualifikations- und Weiterbildungsportfolio

Dieses Verzeichnis ist für geprüfte, öffentliche Kopien persönlicher Qualifikations-, Weiterbildungs- und Teilnahmebescheinigungen von David Puchalla vorgesehen.

## Archivstruktur

- `informationssicherheit/` – Informationssicherheit, Cybersecurity und digitaler Selbstschutz
- `iso-managementsysteme/` – persönliche Nachweise zu ISO/IEC 27001, ISO/IEC 20000 und Mitarbeiterschulungen
- `osint-recherche/` – OSINT, Recherche, Informationsanalyse und digitale Strafverfolgung
- `marketing-kommunikation/` – ergänzende Kurse zu Suchmaschinenmarketing, Social Media, Kommunikation und Persuasive Design
- `unternehmenspraxis/` – Recht im Vertrieb und betriebliche Themen
- `technologien/` – XR und digitale Zertifikatstechnologien
- `weitere-weiterbildung/` – weitere Teilnahmebestätigungen

## Veröffentlichungsregeln

1. Unbereinigte Sammel-PDFs oder Lebensläufe mit privaten Zusatzangaben werden nicht veröffentlicht.
2. Vor Veröffentlichung wird jede einzelne Datei auf nicht benötigte personenbezogene Angaben geprüft, insbesondere Geburtsdaten, Anschriften, private Kontaktdaten, Kennnummern, Unterschriften und nicht öffentliche QR-Codes.
3. Originalunterlagen bleiben unverändert. Für eine öffentliche Veröffentlichung wird bei Bedarf eine gesonderte, datensparsame Kopie erstellt.
4. Eine Teilnahme- oder Kursbescheinigung wird nicht als staatlich anerkannter Abschluss, Berufszulassung, Akkreditierung oder Unternehmenszertifizierung bezeichnet.
5. Statusangaben aus dem Originaldokument – beispielsweise eine noch ausstehende Blockchain-Registrierung – werden nicht weggelassen.
6. Dateien erhalten aussagekräftige, stabile und URL-freundliche Dateinamen.
7. Verifikationslinks werden nur als direkte Zertifikatsprüfung bezeichnet, wenn sie tatsächlich auf genau diesen Nachweis verweisen. Allgemeine Upload-Prüfseiten werden nicht als individueller Verifikationslink ausgegeben.
8. Urheberrechtlich geschützte Kursbücher oder vollständige Lehrmaterialien werden nicht als eigene Nachweise erneut veröffentlicht.

## Aktueller Stand

Das öffentliche Portfolio listet 17 aus dem zugänglichen PDF-Text identifizierbare Kursabschlüsse und Teilnahmebestätigungen sowie drei weitere ISO-bezogene persönliche Qualifikationsnachweise:
- ISO/IEC 27001:2022 Information Security Associate™ – SkillFront
- ISO/IEC 20000 IT Service Management Associate™ – SkillFront
- ISO 27001 Information Security – Employee Training – QM-Guru

Die SkillFront-Nachweise sind über die jeweiligen Badge-Ziele verlinkt. Die Original-PDF-Dateien dieser Zertifikate sind in diesem Repository noch nicht gespeichert. Das Manifest kennzeichnet deshalb `uploaded=false`.

## IBM SkillsBuild / Credly

Öffentlich sichtbare, IBM-ausgestellte Credly-Badges werden im Ordner `credly/` als strukturierte Metadaten geführt. Die Übersicht ist für die wöchentliche Synchronisierung über GitHub Actions vorbereitet. Der Job wird nach Merge des Pull Requests auf `main` aktiviert und liest den öffentlich zugänglichen Credly-Earner-JSON-Endpunkt `puchadev`. Die Synchronisierung ist issuer-gefiltert und übernimmt nur öffentlich gelistete Einträge, deren Aussteller eindeutig IBM nennt. Der JSON-Endpunkt ist ein nicht offiziell dokumentierter öffentlicher Credly-Feed, keine offizielle Issuer-API. Die individuelle Badge-Prüfung bleibt bei Credly.

## Datenschutz / DSGVO-bezogene Kursinhalte

Die zugänglichen Teilnahmebescheinigungen dokumentieren Inhalte zu Datenschutz und Privatsphäre, unter anderem:
- OPEN vhb: Cyber-Kriminalität und digitale Strafverfolgung – Strafverfahrensrecht, Datenschutz und Digitalisierung
- FutureLearnLab: Social Media & Tools – Datenschutz und Privatsphäre in sozialen Netzwerken
- FutureLearnLab: Digitaler Selbstschutz 3 – Umgang mit Daten und Geräten, Backups, Updates und Verschlüsselung

In den zugänglichen Unterlagen wurde kein eigenständiger DSGVO-/GDPR-Zertifikatskurs identifiziert. Diese Einträge werden daher als Kursinhalte ausgewiesen und nicht als separates DSGVO-Zertifikat oder Datenschutzbeauftragten-Qualifikation dargestellt.

Die redaktionelle Katalogisierung basiert auf einer lesbaren PDF-Kopie aus der ChatGPT-Dateibibliothek. Die ursprüngliche lokale Dateiquelle war in der Bearbeitungsumgebung nicht eingebunden. Nicht zuverlässig lesbare Seiten wurden nicht als zusätzliche Qualifikationen interpretiert.
