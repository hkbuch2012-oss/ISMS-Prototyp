<!-- SPDX-FileCopyrightText: 2026 Heiko B. · Alle Rechte vorbehalten. Siehe LICENSE. -->

# Glossar

Dieses Glossar erklärt die wichtigsten Begriffe, die im ISMS-Prototyp und in der Methodik Grundschutz++ vorkommen. Es richtet sich an Leserinnen und Leser ohne Vorwissen. Wo das BSI eine eigene Definition vorgibt, stützt sich die Erklärung auf den Leitfaden zur Methodik Grundschutz++ (Kap. 7, Stand 16.03.2026) und den BSI-Standard 300-1. Die Begriffe sind alphabetisch sortiert.

---

**Anforderung**
Beschreibt, was eine Institution tun muss, um ein bestimmtes Niveau an Informationssicherheit zu erreichen. Anforderungen betreffen organisatorische, personelle, infrastrukturelle und technische Themen. Sie legen das Ziel fest, nicht den Weg dorthin. Wie eine Anforderung konkret erfüllt wird, beschreibt eine → Maßnahme. Jede Anforderung hat eine eindeutige Kennung, zum Beispiel `KONF.8.1`.

**Anforderungspaket**
Die Auswahl der Anforderungen, die für einen bestimmten → Informationsverbund gelten. Das Programm leitet sie nach den Regeln aus Kap. 3.4 des BSI-Standards 300-1 automatisch aus dem → Anwenderkatalog ab. Grundlage sind das gewählte → Sicherheitsniveau und die → Zielobjektkategorien der erfassten Assets.

**Anwenderkatalog**
Die Gesamtheit aller Grundschutz++-Anforderungen in einer Datei. Das BSI veröffentlicht ihn in der → Stand-der-Technik-Bibliothek im Format → OSCAL. Der Katalog vom 19.11.2026 enthält 1.001 Anforderungen in 20 Praktiken.

**Asset**
Nach der Definition des BSI ein Wert, eine Ressource oder eine Komponente, die für die Institution einen Wert besitzt, zur Erreichung ihrer Ziele benötigt wird und deshalb zu schützen ist. Im Programm sind Assets die Bestandteile des Informationsverbunds, etwa ein Gebäude, eine Gruppe von Beschäftigten, eine Anwendung oder ein Dienstleister.

**Aufwand**
Eine Einschätzung des BSI, wie viel Aufwand die Umsetzung einer Anforderung in der Regel verursacht. Die Skala reicht von 0 bis 5. Stufe 0 bedeutet, dass die Anforderung in jedem Fall umzusetzen ist und deshalb nicht bewertet wird. Stufe 1 steht für schnell erreichbare Verbesserungen mit geringem Aufwand, Stufe 5 für aufwendige und komplexe Vorhaben, die oft tiefgehendes Fachwissen erfordern. Der Aufwand hilft bei der Priorisierung von Maßnahmen.

**BSI-Standard 300-1**
Der Standard des Bundesamts für Sicherheit in der Informationstechnik, der das Vorgehen nach Grundschutz++ beschreibt. Er gliedert den Aufbau eines ISMS in fünf Prozessschritte: Erhebung und Planung, Anforderungsanalyse, Realisierung, Überwachung sowie kontinuierliche Verbesserung.

**Elementare Gefährdungen**
Eine vom BSI vorgegebene Liste grundlegender Bedrohungen, zum Beispiel Feuer, Schadprogramme oder Fehlbedienung. Viele Anforderungen verweisen auf die Gefährdungen, gegen die sie schützen. Die Angabe erscheint in der Detailansicht einer Anforderung, etwa als „G 0.18, G 0.28“.

**Geltungsbereich**
Legt fest, wo und für wen das → ISMS gilt. Der Geltungsbereich grenzt klar ab, welche Bereiche durch das ISMS geschützt und gesteuert werden und welche nicht.

**Gestaltungsentscheidung**
→ Parameter.

**Grundschutz++ (GS++)**
Die Weiterentwicklung des IT-Grundschutzes des BSI. Anders als das frühere IT-Grundschutz-Kompendium mit seinen Bausteinen ordnet Grundschutz++ die Anforderungen nach → Praktiken und stellt sie maschinenlesbar im Format → OSCAL bereit. Die Methodik befindet sich derzeit in der Einführungs- und Erprobungsphase.

**Informationssicherheitsbeauftragte (ISB)**
Die Person, die in einer Institution das Informationssicherheitsmanagement koordiniert und die Leitung in Fragen der Informationssicherheit berät.

**Informationssicherheitseinstufung**
Nach der Definition des BSI die prozessorientierte Zuordnung eines → Schutzbedarfs zu Geschäftsprozessen und den dabei verarbeiteten Informationen. Aus ihr ergibt sich, welches → Sicherheitsniveau anzustreben ist.

**Informationssicherheitsmanagementsystem (ISMS)**
Die Gesamtheit aller Regeln, Verfahren, Zuständigkeiten und Werkzeuge, mit denen eine Institution ihre Informationssicherheit plant, steuert, überprüft und verbessert. Ein ISMS ist kein einmaliges Projekt, sondern ein fortlaufender Kreislauf (→ PDCA-Zyklus).

**Informationsverbund**
Nach der Definition des BSI die Gesamtheit der infrastrukturellen, organisatorischen, personellen und technischen Bestandteile, die der Aufgabenerfüllung in einem bestimmten Bereich dienen. Ein Informationsverbund kann den gesamten Geltungsbereich des ISMS umfassen oder nur einen Teil davon, zum Beispiel ein Amt oder einen Standort. Im Programm ist der Informationsverbund die oberste Ordnungseinheit.

**Methodik-Anforderung**
Eine Anforderung an das ISMS selbst, etwa zur Leitlinie, zu Rollen oder zur Überprüfung des Umsetzungsstands. Methodik-Anforderungen stammen aus den Praktiken GC, STM, UMS, VRB, PERF und RISK und gelten für jeden Informationsverbund. Die übrigen Anforderungen bilden den sogenannten Kernel mit technischen und organisatorischen Inhalten.

**Maßnahme**
Nach der Definition des BSI jede Aktion, die dazu dient, Sicherheitsrisiken zu steuern und ihnen entgegenzuwirken. Eine Maßnahme beschreibt, wie eine Anforderung erfüllt wird, zum Beispiel „Bildschirmsperre per Gruppenrichtlinie auf 15 Minuten einstellen“. Eine Maßnahme kann mehrere Anforderungen abdecken.

**Modalverb**
Das Wort in einer Anforderung, das ihre Verbindlichkeit festlegt. Grundschutz++ verwendet drei Modalverben:

| Modalverb | Bedeutung |
|---|---|
| MUSS | Verpflichtend, keine Abweichung erlaubt. Eine Risikoakzeptanz ist nicht möglich. |
| SOLLTE | In der Regel verpflichtend. Eine Abweichung ist in begründeten Ausnahmefällen möglich, bei dauerhafter Nichterfüllung ist eine → Risikobetrachtung durchzuführen. |
| KANN | Optional, je nach Situation sinnvoll, aber nicht notwendig. |

**Nachweis**
Ein Beleg dafür, dass eine Anforderung erfüllt oder eine Maßnahme umgesetzt ist, zum Beispiel ein Dokument, ein Prüfbericht oder ein Konfigurationsauszug. Im Programm wird der Nachweis als Verweis festgehalten, etwa mit Ablageort oder Ticketnummer.

**Nichterfüllung (temporär oder dauerhaft)**
Bei einer nicht erfüllten Anforderung unterscheidet der Standard zwei Fälle. Temporär bedeutet, dass die Erfüllung geplant ist und in absehbarer Zeit erfolgen soll. Dauerhaft bedeutet, dass die Anforderung auf absehbare Zeit oder endgültig nicht erfüllt wird. Im zweiten Fall ist eine → Risikobetrachtung erforderlich.

**OSCAL**
Open Security Controls Assessment Language, ein vom US-amerikanischen National Institute of Standards and Technology (NIST) entwickeltes, offenes Datenformat für Sicherheitsanforderungen und deren Umsetzung. Das BSI stellt den Grundschutz++-Katalog in OSCAL bereit. Der Prototyp kann Anforderungspaket und Umsetzungsstand ebenfalls in OSCAL ausgeben. Näheres steht in der [Kurzanleitung zum OSCAL-Export](OSCAL-EXPORT.md).

**Parameter**
Ein Platzhalter in einer Anforderung, den die Institution selbst festlegt, zum Beispiel „nach einer Frist“ oder „regelmäßig“. Der BSI-Standard 300-1 spricht in Kap. 3.5 von Gestaltungsentscheidungen. Im Programm werden Parameter im Reiter „3 Parameter“ festgelegt und erscheinen danach im Anforderungstext.

**PDCA-Zyklus**
Plan, Do, Check, Act, also Planen, Umsetzen, Überprüfen und Verbessern. Das Grundmuster eines Managementsystems, nach dem auch die fünf Prozessschritte des BSI-Standards 300-1 aufgebaut sind.

**Praktik**
Nach der Definition des BSI eine Bündelung von Anforderungen nach Tätigkeiten, deren Zuständigkeit bestimmten Rollen zugeordnet werden kann. Jede Anforderung gehört zu genau einer Praktik. Grundschutz++ unterscheidet ISMS-Praktiken, organisatorische und technische Praktiken. Beispiele sind „BER Berechtigung“, „NOT Notfallplanung“ oder „KONF Konfiguration“. Praktiken sind weiter in Themenbereiche unterteilt, etwa `KONF.8` für Sicherheitsupdates.

**Risikobetrachtung**
Nach der Definition des BSI ein Instrument, um zu ermitteln, welchen Risiken eine Institution ausgesetzt ist, und diese strukturiert zu behandeln. Sie umfasst Risikoidentifikation, Risikobewertung und Risikobehandlung. Die verbleibenden Restrisiken legt die Institution ihrer Leitung zur Freigabe vor. Der Prototyp bildet die Risikobetrachtung noch nicht ab.

**Schutzbedarf**
Beschreibt, wie stark Geschäftsprozesse, Informationen oder Systeme geschützt werden müssen. Er ergibt sich aus den möglichen Auswirkungen auf die → Schutzziele. Grundschutz++ unterscheidet die Kategorien „normal“ und „hoch“.

**Schutzziele**
Die grundlegenden Ziele der Informationssicherheit: Vertraulichkeit (nur Berechtigte erhalten Zugang zu Informationen), Integrität (Informationen sind vollständig und unverändert) und Verfügbarkeit (Informationen und Systeme stehen bei Bedarf zur Verfügung). Häufig kommt die Authentizität hinzu, also die Echtheit einer Information oder ihres Absenders. Im Katalog ist für jede Anforderung angegeben, wie stark sie die einzelnen Schutzziele betrifft, auf einer Skala von 0 bis 2.

**Sicherheitsniveau**
Im Katalog eine Eigenschaft jeder Anforderung mit zwei Stufen. „normal-SdT“ steht für das Standardniveau nach dem Stand der Technik und gilt bei normalem Schutzbedarf. „erhöht“ kennzeichnet zusätzliche Anforderungen für einen höheren Schutzbedarf, die fast alle als KANN formuliert sind. Im Programm wählt man das Sicherheitsniveau für den ganzen Informationsverbund.

**Stand der Technik (SdT)**
Der Entwicklungsstand fortschrittlicher Verfahren und Einrichtungen, der sich in der Praxis bewährt hat und die Erreichung eines Schutzziels gesichert erscheinen lässt. Grundschutz++ beschreibt mit dem Niveau „normal-SdT“, was nach diesem Maßstab mindestens erwartet wird.

**Stand-der-Technik-Bibliothek**
Das öffentliche GitHub-Repository des BSI, in dem der → Anwenderkatalog und weitere Materialien zu Grundschutz++ veröffentlicht werden: https://github.com/BSI-Bund/Stand-der-Technik-Bibliothek

**System Security Plan (SSP)**
Ein Dokumenttyp in → OSCAL, der beschreibt, wie ein System die Anforderungen umsetzt. Der Prototyp exportiert den Umsetzungsstatus aller Anforderungen als SSP.

**Umsetzungsstatus**
Das Ergebnis der Prüfung, ob eine Anforderung erfüllt ist. Nach Kap. 4.1.1 des BSI-Standards 300-1 gibt es die Werte „erfüllt“, „nicht erfüllt“ und „nicht anwendbar“. Das Programm ergänzt den Wert „offen“ für noch nicht geprüfte Anforderungen. „Nicht anwendbar“ ist stets zu begründen.

**Vertiefende Anforderung**
Eine Anforderung, die eine übergeordnete Anforderung genauer ausführt. Ihre Kennung hat eine Stelle mehr, zum Beispiel `KONF.8.1.1` unter `KONF.8.1`. Im Programm ist sie in Listen mit einem Pfeil eingerückt.

**Zielobjektkategorie**
Nach dem BSI eine standardisierte Klasse von Objekten, auf die sich Anforderungen beziehen, zum Beispiel „Serverräume“, „Mobile Endgeräte“ oder „Cloud-Dienste“. Die Kategorien sind hierarchisch geordnet. „Serverräume“ gehört etwa zu „Räume für technische Infrastruktur“, das wiederum zu „Räume“ und „Standorte“ gehört. Ordnet man einem Asset eine Kategorie zu, gelangen alle Anforderungen dieser Kategorie und ihrer übergeordneten Kategorien in das Anforderungspaket. Anforderungen ohne Zielobjektkategorie gelten für den gesamten Informationsverbund.
