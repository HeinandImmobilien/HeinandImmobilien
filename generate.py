#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import re
import os
from components import (
    ROOT, head, header, footer, cta_banner, hero_video_html, icon, feature_icon, contact_icon, path_icon,
    mark_svg, mark_img, PHONE, PHONE_TEL, EMAIL, SERVICES_VERWALTUNG, SERVICES_VERKAUF,
    LOCATIONS, location_map_html, LEAFLET_CDN, DOMAIN, canonical_path, faq_jsonld, location_search_widget,
    painpoints_section, service_jsonld, article_jsonld, person_jsonld, LISTINGS,
)

_HREF_RE = re.compile(r'href="([^"]*)"')

def _clean_href(m):
    """Interne Links ohne .html-Endung ausgeben (Vercel cleanUrls), z. B. kontakt.html -> kontakt,
    blog/index.html?kategorie=x -> blog?kategorie=x, ../index.html -> ../"""
    url = m.group(1)
    if re.match(r'^(https?:|mailto:|tel:|#|//|data:|javascript:)', url):
        return m.group(0)
    cut = len(url)
    for ch in "?#":
        i = url.find(ch)
        if i != -1:
            cut = min(cut, i)
    path, rest = url[:cut], url[cut:]
    if not path.endswith(".html"):
        return m.group(0)
    path = path[:-5]
    if path == "index" or path.endswith("/index"):
        path = path[:-5]
        if path == "":
            path = "./"
        elif not re.fullmatch(r'(\.\./)+', path):
            path = path.rstrip("/")
    return f'href="{path}{rest}"'

def write(relpath, content):
    if relpath.endswith(".html"):
        content = _HREF_RE.sub(_clean_href, content)
    full = os.path.join(ROOT, relpath)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote", relpath)

def page(title, description, prefix, active, body, relpath="index.html", noindex=False, extra_css="", og_image=None, og_type="website", published_time=None):
    return head(title, description, prefix, relpath, noindex, extra_css, og_image, og_type, published_time) + "<body>\n" + header(prefix, active) + body + footer(prefix)

ALL_SERVICES = SERVICES_VERWALTUNG + SERVICES_VERKAUF  # (name, href, desc)

SERVICE_ICONS = {
    "leistungen/mietverwaltung.html": "key",
    "leistungen/weg-verwaltung.html": "apartments",
    "leistungen/se-verwaltung.html": "apartment-unit",
    "leistungen/werterhalt-instandhaltung.html": "gear",
    "leistungen/immobilienverkauf.html": "tag",
    "leistungen/immobilienbewertung.html": "doc-trend",
}

TIER1_LOCATIONS = [l for l in LOCATIONS if l.get("tier") == 1]
TIER2_LOCATIONS = [l for l in LOCATIONS if l.get("tier") != 1]

def locations_section(prefix, heading="Verwaltung, Werterhalt und Verkauf in Mainz und im gesamten 20-km-Umkreis.",
                       intro="Wir sind dort für Sie da, wo wir uns auskennen: mit Miet-, WEG- und Sondereigentumsverwaltung, Werterhalt sowie Immobilienverkauf und -bewertung in Mainz und einem Radius von rund 20 Kilometern, von Wiesbaden über Rheinhessen bis ins Rhein-Main-Gebiet. Kurze Wege bedeuten schnelle Objektbegehungen, kurzfristige Übergaben und ein Handwerkernetzwerk, das wirklich vor Ort ist.",
                       show_cta=True, standorte_prefix=None, map_id="einsatzgebiet-karte"):
    """Standorte-Sektion mit echter Leaflet-Radius-Karte + vollständiger Ortsliste.
    standorte_prefix: Pfad-Präfix zu /standorte/ (Default: prefix + 'standorte/')."""
    sp = standorte_prefix if standorte_prefix is not None else f"{prefix}standorte/"
    tier1_links = "".join(
        f'<a href="{sp}{l["slug"]}.html"><span class="dot"></span>Hausverwaltung {l["name"]}</a>'
        for l in TIER1_LOCATIONS
    )
    tier2_text = ", ".join(l["name"] for l in TIER2_LOCATIONS)
    cta_html = f'<a href="{prefix}region.html" class="btn btn-outline-navy" style="margin-top:8px;">Alle Standorte im Überblick</a>' if show_cta else ""
    return f'''<section class="section-cream">
  <div class="container">
    <div class="section-head center">
      <span class="eyebrow">Unsere Region</span>
      <h2>{heading}</h2>
      <p style="margin-top:16px;color:#5b6472;">{intro}</p>
    </div>
    <div class="locations-grid">
      <div class="map-card">{location_map_html(map_id)}</div>
      <div>
        <p class="eyebrow" style="display:block;margin-bottom:10px;">Standorte mit eigener Betreuung vor Ort</p>
        <div class="locations-tier1">{tier1_links}</div>
        <p class="locations-tier2-list"><strong>Weitere Orte im Einzugsgebiet:</strong> {tier2_text} und Umgebung.</p>
        {cta_html}
      </div>
    </div>
  </div>
</section>'''

# ==========================================================================
# HOME
# ==========================================================================

def build_home():
    prefix = ""
    home_faq = [
        ("In welchen Regionen sind Sie tätig?", "Unser Schwerpunkt liegt in Mainz und einem Radius von rund 20 km: darunter Wiesbaden, Ingelheim, Rüsselsheim und Nieder-Olm. Kurze Wege sind Teil unseres Qualitätsversprechens, egal ob es um Verwaltung oder Verkauf geht."),
        ("Muss ich als Eigentümer vor Ort in Mainz sein?", "Nein. Gerade für Eigentümer, die nicht in der Region wohnen, arbeiten wir digital: Anliegen, Unterlagen und Reporting laufen online oder telefonisch, Termine vor Ort übernehmen wir für Sie, egal ob es um die laufende Verwaltung oder einen Verkauf geht."),
        ("Wie kann ich ein kostenloses Erstgespräch vereinbaren?", "Am schnellsten über unser Kontaktformular oder direkt über unseren Buchungskalender, dort sehen Sie sofort freie Termine, telefonisch oder per Video. Alternativ erreichen Sie uns telefonisch oder per E-Mail. Einen persönlichen Termin vor Ort sprechen wir bei Bedarf individuell ab."),
        ("Was passiert mit meinen Daten, wenn ich ein Formular ausfülle?", "Ihre Angaben werden ausschließlich zur Bearbeitung Ihrer Anfrage verwendet und uns per E-Mail zugestellt. Eine gesonderte Datenbank betreiben wir nicht. Details dazu finden Sie in unserer Datenschutzerklärung."),
        ("Was unterscheidet HEINAND von anderen Anbietern?", "Vor allem die digitale Vorgangsverwaltung und die kurzen Wege: Anliegen werden erfasst, priorisiert und schnell geklärt, statt in Papierstapeln zu verschwinden. Dazu kommt die regionale Marktkenntnis aus 7 Jahren Immobilienerfahrung in Mainz und dem Rhein-Main-Gebiet."),
        ("Bieten Sie auch eine Kombination aus Verwaltung und Verkauf an?", "Ja. Manche Eigentümer lassen ihre Immobilie zunächst laufend verwalten und entscheiden sich später für einen Verkauf, oder umgekehrt. Beide Themen laufen bei uns aus einer Hand, mit einem festen Ansprechpartner."),
    ]
    body = f'''
<section class="hero hero--video">
  {hero_video_html(prefix)}
  <div class="container hero-inner">
    <span class="eyebrow">Mainz · Wiesbaden · Rhein-Main</span>
    <h1>Hausverwaltung und Immobilienverkauf: digital, transparent, persönlich.</h1>
    <p class="hero-lead">Ob laufende Betreuung Ihrer Immobilie oder der Verkauf: Wir sind in Mainz und dem Rhein-Main-Gebiet für Sie da. Zwei unterschiedliche Themen, zwei klare Wege: wählen Sie unten den Bereich, der zu Ihrem Anliegen passt.</p>
    <div class="hero-cta">
      <a href="{prefix}kontakt.html" class="btn btn-primary">Kostenloses Erstgespräch <span aria-hidden="true">&#8594;</span></a>
      <a href="#bereich-waehlen" class="btn btn-outline">Bereich wählen</a>
    </div>
    <div class="hero-stats">
      <span>100&nbsp;% digitale Vorgangsverwaltung</span>
      <span>7 Jahre Erfahrung in der Immobilienbranche</span>
      <span>Schnelle, klare Kommunikation</span>
    </div>
  </div>
</section>

<section class="section-cream" id="bereich-waehlen">
  <div class="container">
    <div class="section-head center">
      <span class="eyebrow">Wie können wir Ihnen helfen?</span>
      <h2>Wählen Sie Ihren Bereich: Hausverwaltung oder Verkauf.</h2>
      <p style="margin-top:16px;color:#5b6472;">Damit Sie direkt die Informationen sehen, die für Sie relevant sind, statt sich durch alles zu klicken.</p>
    </div>
    <div class="path-chooser">
      <div class="path-card">
        {path_icon("apartments")}
        <h3>Hausverwaltung</h3>
        <p>Miet-, WEG- und Sondereigentumsverwaltung sowie Werterhalt: laufende, digitale Betreuung Ihrer Immobilie.</p>
        <ul class="path-card-list">
          <li>{icon("check")}<span>Mietverwaltung, WEG-Verwaltung, Sondereigentumsverwaltung</span></li>
          <li>{icon("check")}<span>Werterhalt &amp; Instandhaltung mit regionalem Handwerkernetzwerk</span></li>
          <li>{icon("check")}<span>Digitale Vorgangsverwaltung und schnelle Kommunikation</span></li>
        </ul>
        <a href="{prefix}hausverwaltung.html" class="btn btn-navy">Zur Hausverwaltung <span aria-hidden="true">&#8594;</span></a>
      </div>
      <div class="path-card">
        {path_icon("tag")}
        <h3>Immobilie verkaufen</h3>
        <p>Verkauf und Bewertung: von der realistischen Werteinschätzung bis zum Notartermin.</p>
        <ul class="path-card-list">
          <li>{icon("check")}<span>Kostenlose Immobilienbewertung</span></li>
          <li>{icon("check")}<span>Exposé, Vermarktung und Besichtigungsmanagement</span></li>
          <li>{icon("check")}<span>Begleitung von der Preisfindung bis zum Notartermin</span></li>
        </ul>
        <a href="{prefix}verkauf.html" class="btn btn-navy">Zum Verkauf <span aria-hidden="true">&#8594;</span></a>
      </div>
    </div>
  </div>
</section>

<section class="section-white">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow">Warum HEINAND</span>
      <h2>Vertrauen entsteht durch klare Prozesse.</h2>
      <p style="margin-top:16px;color:#5b6472;">Ob laufende Verwaltung oder Verkauf: Viele Eigentümer kennen lange Wartezeiten, fehlende Rückmeldungen und wenig Transparenz. Wir arbeiten anders: mit regionalem Marktverständnis, digitaler Struktur und Kommunikation, auf die Sie sich verlassen können.</p>
      <a href="{prefix}ueber-uns.html" class="btn btn-outline-navy" style="margin-top:20px;">Lernen Sie uns kennen</a>
    </div>
    <div class="feature-grid">
      {feature("bolt", "Effizienz", "Wir nehmen Ihnen den Koordinationsaufwand ab: ob bei der laufenden Betreuung oder beim Verkaufsprozess, alles läuft über uns.")}
      {feature("trend", "Werterhalt", "Regelmäßige Objektbetreuung und schnelle Reaktion verhindern, dass kleine Schäden groß werden.")}
      {feature("chart", "Transparenz", "Digitale Vorgangsverwaltung und nachvollziehbares Reporting: Sie sehen jederzeit, was passiert.")}
      {feature("shield", "Verlässlichkeit", "Digitale Prozesse statt Zettelwirtschaft: Jedes Anliegen wird erfasst, priorisiert und verbindlich geklärt, nichts bleibt liegen.")}
    </div>
  </div>
</section>

<section class="section-cream" style="padding-bottom:0;">
  <div class="container">
    {location_search_widget()}
  </div>
</section>

{locations_section(prefix)}

<section class="section-white">
  <div class="container">
    <div class="section-head center">
      <span class="eyebrow">Häufige Fragen</span>
      <h2>Allgemeines rund um HEINAND Immobilien.</h2>
    </div>
    <div class="faq">
      {"".join(faq_item(q, a) for q, a in home_faq)}
    </div>
    <p style="text-align:center;margin-top:28px;display:flex;gap:16px;justify-content:center;flex-wrap:wrap;">
      <a href="{prefix}hausverwaltung.html#faq" class="btn btn-outline-navy">Fragen zur Hausverwaltung <span aria-hidden="true">&rarr;</span></a>
      <a href="{prefix}verkauf.html#faq" class="btn btn-outline-navy">Fragen zum Verkauf <span aria-hidden="true">&rarr;</span></a>
    </p>
  </div>
</section>

{cta_banner(prefix, "Ganz gleich ob Verwaltung oder Verkauf: Sprechen wir unverbindlich darüber.", "Im kostenlosen Erstgespräch lernen wir uns kennen und besprechen Ihre Situation: ohne Kleingedrucktes und ohne Verkaufsdruck.")}
'''
    write("index.html", page(
        "Hausverwaltung & Immobilienverkauf Mainz | HEINAND",
        "Hausverwaltung und Immobilienverkauf in Mainz & Rhein-Main: digital, transparent, persönlich. Wählen Sie Ihren Bereich, kostenloses Erstgespräch.",
        prefix, "home", body, relpath="index.html", extra_css=faq_jsonld(home_faq) + LEAFLET_CDN
    ))

def service_card(prefix, name, href, desc, ic):
    return f'''<div class="card">
  {icon(ic)}
  <h3>{name}</h3>
  <p>{desc}</p>
  <a href="{prefix}{href}" class="card-link">Mehr erfahren <span aria-hidden="true">&#8594;</span></a>
</div>'''

def feature(ic, name, desc):
    return f'''<div class="feature-item">{feature_icon(ic)}<h4>{name}</h4><p>{desc}</p></div>'''

def step(num, title, desc):
    return f'''<div class="step"><div class="step-num">{num}</div><h3>{title}</h3><p>{desc}</p></div>'''

def faq_item(q, a):
    return f'''<div class="faq-item">
  <button type="button" class="faq-q"><span>{q}</span><span class="icon" aria-hidden="true">+</span></button>
  <div class="faq-a"><p>{a}</p></div>
</div>'''

# ==========================================================================
# HAUSVERWALTUNG (Hub-Seite)
# ==========================================================================

def build_hausverwaltung_hub():
    prefix = ""
    faq = [
        ("Was kostet eine Hausverwaltung bei HEINAND?", "Das hängt von Objektgröße, Einheitenzahl und Leistungsumfang ab. Im kostenlosen Erstgespräch lernen wir uns erst kennen und besprechen Ihre Situation. Passt es für beide Seiten, folgt eine Objektbegehung und ein transparentes Festangebot: ohne versteckte Zusatzkosten."),
        ("Wie läuft der Wechsel von unserer bisherigen Verwaltung ab?", "Strukturiert: Wir kümmern uns um die Übernahme aller Unterlagen, Konten und laufenden Vorgänge von Ihrer Vorverwaltung. Für Eigentümer und Mieter läuft der Wechsel ohne Bruch: Sie merken nur, dass es besser funktioniert."),
        ("Wie schnell reagieren Sie bei Schäden?", "Jede Schadensmeldung wird priorisiert: Akute Gefahren behandeln wir sofort, dringende Reparaturen zeitnah, reguläre Anliegen strukturiert und nachvollziehbar. Über unser Online-Formular ist Ihr Anliegen in zwei Minuten gemeldet."),
        ("Verwalten Sie auch einzelne Eigentumswohnungen?", "Ja: mit der Sondereigentumsverwaltung betreuen wir Ihre vermietete Wohnung komplett, inklusive Mieterkontakt und Schnittstelle zur WEG-Verwaltung. Ideal für Kapitalanleger, die nicht vor Ort sind."),
        ("Was ist der Unterschied zwischen WEG-Verwaltung und Mietverwaltung?", "Die WEG-Verwaltung betreut das gemeinschaftliche Eigentum einer Eigentümergemeinschaft, also Dach, Fassade, Treppenhaus und Heizungsanlage. Die Mietverwaltung kümmert sich dagegen um ein einzelnes vermietetes Objekt: Mieterkorrespondenz, Nebenkostenabrechnung, Zahlungseingänge. Wer eine vermietete Eigentumswohnung besitzt, braucht meist beides, dafür gibt es die Sondereigentumsverwaltung als Schnittstelle."),
        ("Wie lange dauert ein Verwalterwechsel bei einer WEG?", "Seit der WEG-Reform reicht für die Neubestellung eines Verwalters die einfache Mehrheit der abgegebenen Stimmen in der Eigentümerversammlung, ein wichtiger Grund ist nicht mehr nötig. Vom Erstgespräch bis zur laufenden Betreuung planen wir meist sechs bis zehn Wochen ein: Angebot, Beschlussfassung, Übergabe von der Vorverwaltung."),
        ("Was ist in der Mietverwaltung konkret enthalten?", "Dazu gehören die komplette Mieterkorrespondenz, die Abwicklung von Zahlungseingängen, eine fristgerechte Nebenkostenabrechnung, die Koordination von Handwerkern bei Reparaturen sowie regelmäßiges Reporting, damit Sie jederzeit wissen, was mit Ihrem Objekt passiert."),
        ("Bis wann muss die Nebenkostenabrechnung beim Mieter sein?", "Die Abrechnung muss dem Mieter spätestens zwölf Monate nach Ende des Abrechnungszeitraums zugehen, sonst können Nachforderungen in der Regel nicht mehr geltend gemacht werden. Als Mietverwaltung achten wir konsequent auf diese Frist und auf einen rechtssicheren Umlageschlüssel."),
        ("Führen Sie auch die Eigentümerversammlung durch?", "Ja, wir übernehmen die ordnungsgemäße Einberufung, Durchführung und Protokollierung der Eigentümerversammlung, auf Wunsch auch als hybride Versammlung mit Online-Teilnahme. Beschlüsse werden rechtssicher dokumentiert und in der Beschlusssammlung geführt."),
    ]
    body = f'''
<section class="hero hero-page">
  <div class="container hero-inner">
    <span class="eyebrow">Hausverwaltung &middot; Mainz &amp; Rhein-Main</span>
    <h1>Hausverwaltung, die digital arbeitet: schnell, transparent, immer aktuell.</h1>
    <p class="hero-lead">Miet-, WEG- und Sondereigentumsverwaltung sowie Werterhalt in Mainz und dem Rhein-Main-Gebiet. Wir sind bei jedem Objekt auf dem aktuellen Stand und klären Anliegen, bevor sie zu Problemen werden: damit Eigentum kein zweiter Job ist.</p>
    <div class="hero-cta">
      <a href="{prefix}kontakt.html" class="btn btn-primary">Kostenloses Erstgespräch <span aria-hidden="true">&#8594;</span></a>
      <a href="{PHONE_TEL}" class="btn btn-outline">{PHONE}</a>
    </div>
  </div>
</section>

<section class="section-cream">
  <div class="container">
    <div class="section-head center">
      <span class="eyebrow">Unsere Leistungen</span>
      <h2>Laufende Betreuung Ihrer Immobilie: aus einer Hand.</h2>
    </div>
    <div class="cards-grid">
      {"".join(service_card(prefix, n, h, d, ic) for (n, h, d), ic in zip(SERVICES_VERWALTUNG, ["key", "apartments", "apartment-unit", "gear"]))}
    </div>
  </div>
</section>

<section class="section-white">
  <div class="container">
    <div class="section-head center">
      <span class="eyebrow">So starten wir</span>
      <h2>In fünf Schritten zu einer Verwaltung, die funktioniert.</h2>
    </div>
    <div class="steps-grid steps-grid-5">
      {step("01", "Kennenlernen", "Telefonisch oder per Video sprechen wir über Ihre Situation, Ihre Ziele und Ihr Anliegen: unverbindlich und ohne Verkaufsdruck.")}
      {step("02", "Objektbegehung & Angebot", "Passt es für beide Seiten, schauen wir uns Ihr Objekt an und Sie erhalten ein transparentes, klar kalkuliertes Angebot: ohne versteckte Kosten.")}
      {step("03", "Beschlussfassung", "Bei WEGs begleiten wir die Beschlussfassung zur Verwalterbestellung; bei Miet- und Sondereigentum reicht Ihre Zusage zur Beauftragung.")}
      {step("04", "Kommunikation mit dem Vorverwalter", "Wir übernehmen die Abstimmung mit Ihrer bisherigen Verwaltung und die vollständige Dokumentenübergabe: Sie müssen sich um nichts kümmern.")}
      {step("05", "Laufende Betreuung", "Ab Tag eins laufen alle Vorgänge digital: Anliegen werden online gemeldet und schnell geklärt, und Sie haben wieder Zeit für das Wesentliche.")}
    </div>
    <p style="text-align:center;margin-top:28px;">
      <a href="{prefix}leistungen/verwalterwechsel.html" class="btn btn-outline-navy">Verwalterwechsel bei einer WEG im Detail <span aria-hidden="true">&rarr;</span></a>
    </p>
  </div>
</section>

<section class="section-mist">
  <div class="container two-col">
    <div>
      <span class="eyebrow">Digital &amp; erreichbar</span>
      <h2 style="margin-top:10px;">Schaden melden in zwei Minuten: mit klarer Priorisierung.</h2>
      <p style="margin-top:16px;color:#5b6472;">Mieter und Eigentümer melden Anliegen über unser strukturiertes Online-Formular. Jede Meldung wird eingestuft (regulär, dringend oder akut) und entsprechend schnell bearbeitet. Nichts geht verloren, alles ist dokumentiert.</p>
      <ul class="process-list">
        <li>{icon("bolt")}<span><b>Akute Gefahren:</b> sofortige Reaktion</span></li>
        <li>{icon("chart")}<span><b>Digitale Vorgangsverwaltung</b> mit Statusverfolgung</span></li>
        <li>{icon("gear")}<span><b>Regionales Handwerkernetzwerk</b> mit kurzen Wegen</span></li>
      </ul>
      <a href="{prefix}schadensmeldung.html" class="btn btn-primary" style="margin-top:28px;">Zum Schadensformular <span aria-hidden="true">&#8594;</span></a>
    </div>
    <div>
      <div class="card" style="margin-bottom:16px;"><strong style="color:var(--navy-deep);">Sofort-Einsatz koordiniert</strong><br><span style="font-size:13px;color:#b3441f;">Dringend · Heizungsausfall</span></div>
      <div class="card" style="margin-bottom:16px;"><strong style="color:var(--navy-deep);">Handwerker beauftragt</strong><br><span style="font-size:13px;color:var(--gold);">Regulär · Klemmendes Fenster</span></div>
      <div class="card"><strong style="color:var(--navy-deep);">Termin in Planung</strong></div>
    </div>
  </div>
</section>

<section class="section-cream" id="faq">
  <div class="container">
    <div class="section-head center">
      <span class="eyebrow">Häufige Fragen</span>
      <h2>Was Eigentümer uns zur Hausverwaltung am häufigsten fragen.</h2>
    </div>
    <div class="faq">
      {"".join(faq_item(q, a) for q, a in faq)}
    </div>
  </div>
</section>

{cta_banner(prefix)}
'''
    write("hausverwaltung.html", page(
        "Hausverwaltung Mainz & Rhein-Main | HEINAND",
        "Hausverwaltung in Mainz, Wiesbaden & 20 km Umkreis: Miet-, WEG- & SE-Verwaltung, Werterhalt. 100 % digital. Jetzt kostenlos anfragen.",
        prefix, "", body, relpath="hausverwaltung.html", extra_css=faq_jsonld(faq)
    ))

# ==========================================================================
# VERKAUF (Hub-Seite)
# ==========================================================================

def build_verkauf_hub():
    prefix = ""
    faq = [
        ("Wie läuft ein Immobilienverkauf mit HEINAND ab?", "Wir begleiten Sie von der realistischen Werteinschätzung über die Erstellung des Exposés und die Käuferauswahl bis zum Notartermin. Weil wir viele der Objekte in der Region bereits verwalten, kennen wir die tatsächlichen Marktpreise, nicht nur Online-Schätzungen."),
        ("Ist die Immobilienbewertung wirklich kostenlos?", "Ja. Sagen Sie uns die Eckdaten Ihrer Immobilie, wir melden uns schnell mit einer ersten, fundierten Einschätzung auf Basis regionaler Marktdaten und Objektzustand, ganz ohne Verpflichtung."),
        ("Wie lange dauert ein Immobilienverkauf in der Regel?", "Das hängt von Objektart, Lage und Marktlage ab. Exposé und Vermarktungsstart stehen meist innerhalb weniger Wochen, die Phase mit Besichtigungen und Verhandlung dauert oft mehrere Wochen bis Monate. Bis zum Notartermin planen Eigentümer realistisch mit zwei bis vier Monaten, in gefragten Lagen kann es schneller gehen."),
        ("Was kostet mich der Verkauf über HEINAND?", "Unsere Vergütung ist erfolgsbasiert: Sie fällt nur bei einem erfolgreichen Verkauf an und wird vorab transparent vereinbart, ohne Kleingedrucktes. Die genauen Konditionen besprechen wir im kostenlosen Erstgespräch, abgestimmt auf Ihre Immobilie."),
        ("Muss ich vor dem Verkauf renovieren?", "Nicht zwangsläufig. Große Investitionen kurz vor dem Verkauf lohnen sich selten, kleine optische Verbesserungen dagegen oft schon. Im Rahmen der Werteinschätzung sagen wir Ihnen ehrlich, was sich auszahlt und was Sie sich sparen können."),
        ("Kann ich diskret verkaufen, ohne dass Nachbarn oder Mieter davon erfahren?", "Ja, ein diskreter Verkauf ohne öffentliche Vermarktung ist über unser regionales Netzwerk aus Kapitalanlegern und Käufern möglich. Das eignet sich besonders, wenn Sie Wert auf Zurückhaltung legen oder das Mietverhältnis unbeeinflusst weiterlaufen soll."),
        ("Was passiert, wenn die Immobilie noch vermietet ist?", "Vermietete Immobilien lassen sich verkaufen: Der Grundsatz „Kauf bricht nicht Miete“ schützt bestehende Mietverhältnisse auch nach dem Eigentümerwechsel. Wir sprechen offen an, wie sich das auf Preis und Käuferkreis auswirkt, viele Kapitalanleger suchen gezielt vermietete Objekte."),
        ("Verkaufen Sie auch Immobilien aus einer Erbengemeinschaft?", "Ja, auch bei mehreren Erben begleiten wir den Verkauf: von der fundierten Werteinschätzung für den Nachlass über die Abstimmung zwischen den Beteiligten bis zum gemeinsamen Notartermin, sachlich und mit dem nötigen Fingerspitzengefühl."),
    ]
    body = f'''
<section class="hero hero-page">
  <div class="container hero-inner">
    <span class="eyebrow">Verkauf &amp; Bewertung &middot; Mainz &amp; Rhein-Main</span>
    <h1>Verkaufen Sie nicht irgendwie: verkaufen Sie richtig.</h1>
    <p class="hero-lead">Von der realistischen Werteinschätzung über Exposé und Besichtigungen bis zum Notartermin: Wir begleiten Ihren Immobilienverkauf in Mainz und dem Rhein-Main-Gebiet mit der Marktkenntnis von 7 Jahren Immobilienerfahrung in der Region.</p>
    <div class="hero-cta">
      <a href="{prefix}kontakt.html" class="btn btn-primary">Kostenlose Werteinschätzung <span aria-hidden="true">&#8594;</span></a>
      <a href="{PHONE_TEL}" class="btn btn-outline">{PHONE}</a>
    </div>
  </div>
</section>

<section class="section-white">
  <div class="container" style="max-width:820px;">
    <div class="disclaimer-box">
      <strong>Kooperationshinweis:</strong> Für die Vermarktung eines Teils unserer Verkaufsangebote arbeiten wir mit der Weltmann GmbH zusammen. Die Zusammenarbeit beruht auf einem Handelsvertretervertrag. Weitere Informationen zur Weltmann GmbH finden Sie unter <a href="https://www.weltmann.de" target="_blank" rel="noopener">www.weltmann.de</a>.
    </div>
  </div>
</section>

<section class="section-cream">
  <div class="container">
    <div class="section-head center">
      <span class="eyebrow">Unsere Leistungen</span>
      <h2>Verkauf und Bewertung: aus einer Hand.</h2>
    </div>
    <div class="cards-grid">
      {"".join(service_card(prefix, n, h, d, ic) for (n, h, d), ic in zip(SERVICES_VERKAUF, ["tag", "doc-trend"]))}
    </div>
    <p style="text-align:center;margin-top:28px;">
      <a href="{prefix}leistungen/aktuelle-angebote.html" class="btn btn-outline-navy">Aktuelle Angebote ansehen <span aria-hidden="true">&rarr;</span></a>
    </p>
  </div>
</section>

<section class="section-white">
  <div class="container">
    <div class="section-head center">
      <span class="eyebrow">So läuft der Verkauf</span>
      <h2>In vier Schritten zum erfolgreichen Verkaufsabschluss.</h2>
    </div>
    <div class="steps-grid steps-grid-4">
      {step("01", "Kennenlernen & Werteinschätzung", "Telefonisch oder per Video besprechen wir Ihre Situation und Ihre Pläne. Sie erhalten eine realistische, marktgerechte Werteinschätzung, kostenlos und unverbindlich.")}
      {step("02", "Exposé & Vermarktung", "Professionelle Aufbereitung mit Fotos und Platzierung auf den relevanten Kanälen, auf Wunsch auch diskret ohne öffentliche Vermarktung.")}
      {step("03", "Besichtigungen & Verhandlung", "Wir übernehmen vorqualifizierte Besichtigungen, prüfen Finanzierungsbestätigungen und verhandeln in Ihrem Interesse.")}
      {step("04", "Notartermin & Übergabe", "Kaufvertragsabstimmung, Notartermin und Übergabeprotokoll: wir begleiten Sie bis zum letzten Schritt.")}
    </div>
  </div>
</section>

<section class="section-cream" id="faq">
  <div class="container">
    <div class="section-head center">
      <span class="eyebrow">Häufige Fragen</span>
      <h2>Was Eigentümer uns zum Verkauf am häufigsten fragen.</h2>
    </div>
    <div class="faq">
      {"".join(faq_item(q, a) for q, a in faq)}
    </div>
  </div>
</section>

{cta_banner(prefix, "Was ist Ihre Immobilie wert? Lassen Sie es uns unverbindlich besprechen.", "Im kostenlosen Erstgespräch lernen wir uns kennen und besprechen Ihre Situation und Ihre Pläne: ohne Verkaufsdruck und ohne Kleingedrucktes.")}
'''
    write("verkauf.html", page(
        "Immobilienverkauf & Bewertung Mainz | HEINAND",
        "Immobilie verkaufen in Mainz & Rhein-Main: kostenlose Werteinschätzung, Exposé bis Notartermin. Regionale Marktkenntnis, diskret möglich.",
        prefix, "", body, relpath="verkauf.html", extra_css=faq_jsonld(faq)
    ))

# ==========================================================================
# AKTUELLE ANGEBOTE (Verkaufsinserate)
# ==========================================================================

def listing_card(prefix, l):
    status = l.get("status", "aktiv")
    status_labels = {"aktiv": "Verfügbar", "reserviert": "Reserviert", "verkauft": "Verkauft"}
    status_label = status_labels.get(status, "Verfügbar")
    price_html = f'<div class="listing-price">{l["price"]}</div>' if l.get("price") else ""
    facts_html = f'<p class="listing-facts">{l["facts"]}</p>' if l.get("facts") else ""
    type_html = f'<span class="listing-type">{l["type"]}</span>' if l.get("type") else ""
    if l.get("image"):
        img_src = l["image"] if l["image"].startswith("http") else f'{prefix}{l["image"]}'
        media_html = f'<img src="{img_src}" alt="{l["title"]}" loading="lazy">'
    else:
        media_html = f'<div class="listing-media-fallback">{ICONS_HOME}</div>'
    expose_html = ""
    if l.get("expose_pdf"):
        expose_src = l["expose_pdf"] if l["expose_pdf"].startswith("http") else f'{prefix}{l["expose_pdf"]}'
        expose_html = f'''<a href="{expose_src}" class="btn btn-outline-navy" target="_blank" rel="noopener">Exposé (PDF) <span class="btn-ic">{ICONS_DOWNLOAD}</span></a>'''
    return f'''<div class="listing-card">
  <div class="listing-card-media">{media_html}<span class="listing-badge listing-badge-{status}">{status_label}</span></div>
  <div class="listing-card-body">
    <div class="listing-card-top">{type_html}<span class="listing-portal">{l["portal"]}</span></div>
    <h3>{l["title"]}</h3>
    <p class="listing-location">{l["location"]}</p>
    {facts_html}
    {price_html}
    <div class="listing-card-actions">
      <a href="{l["url"]}" class="btn btn-navy" target="_blank" rel="noopener">Zum Inserat <span class="btn-ic">{ICONS_EXTERNAL}</span></a>
      {expose_html}
    </div>
  </div>
</div>'''

ICONS_EXTERNAL = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 4h6v6"/><path d="M20 4L10 14"/><path d="M18 13v6a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h6"/></svg>'
ICONS_DOWNLOAD = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12"/><path d="M7 10l5 5 5-5"/><path d="M5 19h14"/></svg>'
ICONS_HOME = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M4 11l8-7 8 7"/><path d="M6 10v10h12V10"/></svg>'

def build_aktuelle_angebote():
    prefix = "../"
    if LISTINGS:
        grid_html = f'<div class="listings-grid">{"".join(listing_card(prefix, l) for l in LISTINGS)}</div>'
        import json as _json
        item_list = {
            "@context": "https://schema.org",
            "@type": "ItemList",
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "name": l["title"], "url": l["url"]}
                for i, l in enumerate(LISTINGS)
            ],
        }
        listings_jsonld = f'<script type="application/ld+json">\n{_json.dumps(item_list, ensure_ascii=False, indent=2)}\n</script>'
    else:
        grid_html = f'''<div class="listings-empty">
  {ICONS_HOME}
  <h3>Aktuell keine Angebote gelistet</h3>
  <p>Sobald wir eine Immobilie zum Verkauf anbieten, erscheint sie hier mit Link zum Inserat. Sie möchten verkaufen? Wir freuen uns über Ihre Anfrage.</p>
  <a href="immobilienverkauf.html" class="btn btn-navy">Kostenlose Werteinschätzung anfragen <span aria-hidden="true">&#8594;</span></a>
</div>'''
        listings_jsonld = ""
    body = f'''
<section class="hero hero-page">
  <div class="container hero-inner">
    <span class="eyebrow">Verkauf &amp; Bewertung &middot; Mainz &amp; Rhein-Main</span>
    <h1>Aktuelle Angebote.</h1>
    <p class="hero-lead">Diese Immobilien bieten wir aktuell zum Verkauf an. Für Details und Besichtigungstermine gelangen Sie über den jeweiligen Link direkt zum Inserat.</p>
  </div>
</section>

<section class="section-white">
  <div class="container" style="max-width:820px;">
    <div class="disclaimer-box">
      <strong>Kooperationshinweis:</strong> Ein Teil der hier gezeigten Angebote wird in Zusammenarbeit mit der Weltmann GmbH vermarktet. Die Zusammenarbeit beruht auf einem Handelsvertretervertrag. Weitere Informationen zur Weltmann GmbH finden Sie unter <a href="https://www.weltmann.de" target="_blank" rel="noopener">www.weltmann.de</a>.
    </div>
  </div>
</section>

<section class="section-cream">
  <div class="container">
    {grid_html}
  </div>
</section>

{cta_banner(prefix, "Was ist Ihre Immobilie wert? Lassen Sie es uns unverbindlich besprechen.", "Im kostenlosen Erstgespräch lernen wir uns kennen und besprechen Ihre Situation und Ihre Pläne: ohne Verkaufsdruck und ohne Kleingedrucktes.")}
'''
    write("leistungen/aktuelle-angebote.html", page(
        "Aktuelle Angebote: Immobilien zum Verkauf | HEINAND",
        "Aktuelle Immobilienangebote von HEINAND in Mainz & Rhein-Main. Direkt zum Inserat auf ImmoScout24, Immowelt & Co, inklusive Exposé.",
        prefix, "", body, relpath="leistungen/aktuelle-angebote.html", extra_css=listings_jsonld
    ))

# ==========================================================================
# LEISTUNGEN: Übersicht
# ==========================================================================

def build_leistungen_index():
    prefix = "../"
    verwaltung_icons = ["key", "apartments", "apartment-unit", "gear"]
    verkauf_icons = ["tag", "doc-trend"]
    body = f'''
<section class="hero hero-page">
  <div class="container hero-inner">
    <span class="eyebrow">Leistungen</span>
    <h1>Alles, was Ihre Immobilie braucht: aus einer Hand.</h1>
    <p class="hero-lead">Von der laufenden Verwaltung über den Werterhalt bis zum Verkauf: Wir betreuen Eigentümer, Kapitalanleger und Eigentümergemeinschaften in Mainz und dem Rhein-Main-Gebiet. Wählen Sie unten den Bereich, der zu Ihrem Anliegen passt.</p>
  </div>
</section>
<section class="section-cream">
  <div class="container">
    <div class="path-chooser">
      <div class="path-card">
        {path_icon("apartments")}
        <h3>Hausverwaltung</h3>
        <p>Miet-, WEG- und Sondereigentumsverwaltung sowie Werterhalt: laufende, digitale Betreuung Ihrer Immobilie.</p>
        <a href="{prefix}hausverwaltung.html" class="btn btn-navy">Zur Hausverwaltung <span aria-hidden="true">&#8594;</span></a>
      </div>
      <div class="path-card">
        {path_icon("tag")}
        <h3>Immobilie verkaufen</h3>
        <p>Verkauf und Bewertung: von der realistischen Werteinschätzung bis zum Notartermin.</p>
        <a href="{prefix}verkauf.html" class="btn btn-navy">Zum Verkauf <span aria-hidden="true">&#8594;</span></a>
      </div>
    </div>
  </div>
</section>
<section class="section-white">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow">Verwaltung</span>
      <h2>Laufende Betreuung Ihrer Immobilie</h2>
    </div>
    <div class="cards-grid">
      {"".join(service_card(prefix, n, h, d, ic) for (n, h, d), ic in zip(SERVICES_VERWALTUNG, verwaltung_icons))}
    </div>
  </div>
</section>
<section class="section-cream">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow">Verkauf &amp; Bewertung</span>
      <h2>Wenn sich Ihre Pläne ändern</h2>
    </div>
    <div class="cards-grid">
      {"".join(service_card(prefix, n, h, d, ic) for (n, h, d), ic in zip(SERVICES_VERKAUF, verkauf_icons))}
    </div>
  </div>
</section>
{cta_banner(prefix)}
'''
    write("leistungen/index.html", page(
        "Leistungen: Hausverwaltung & Verkauf in Mainz | HEINAND",
        "Alle Leistungen von HEINAND Immobilien in Mainz & Rhein-Main: Miet-, WEG- & SE-Verwaltung, Werterhalt, Bewertung und Verkauf.",
        prefix, "leistungen", body, relpath="leistungen/index.html"
    ))

# ==========================================================================
# LEISTUNGEN: Detailseiten (generisches Template)
# ==========================================================================

def select_field(label, options, required=True):
    opts = "".join(f'<option>{o}</option>' for o in options)
    star = " *" if required else ""
    req_attr = " required" if required else ""
    return f'''<div class="form-field">
  <label>{label}{star}</label>
  <select{req_attr}><option value="" disabled selected>Bitte wählen…</option>{opts}</select>
</div>'''

def text_field(label, placeholder="", required=True, full=False):
    star = " *" if required else ""
    cls = " full" if full else ""
    req_attr = " required" if required else ""
    label_lower = label.lower()
    if "e-mail" in label_lower or "email" in label_lower:
        input_type = "email"
    elif "telefon" in label_lower:
        input_type = "tel"
    else:
        input_type = "text"
    return f'''<div class="form-field{cls}">
  <label>{label}{star}</label>
  <input type="{input_type}" placeholder="{placeholder}"{req_attr}>
</div>'''

def service_detail_page(slug, name, eyebrow_extra, h1, lead, features, advantages, form_heading, form_intro, form_fields_html, submit_label, form_title="Angebot anfragen", pain_points=None, detail_link=None, faq=None):
    prefix = "../"
    own_href = f"leistungen/{slug}.html"
    is_verwaltung = own_href in [s[1] for s in SERVICES_VERWALTUNG]
    same_category = SERVICES_VERWALTUNG if is_verwaltung else SERVICES_VERKAUF
    others = [s for s in same_category if s[1] != own_href][:3]
    hub_href, hub_label = ("hausverwaltung.html", "Zur Hausverwaltungs-Übersicht") if is_verwaltung else ("verkauf.html", "Zum Verkaufsbereich")
    adv_html = "".join(f'<li>{icon("check")}<span>{a}</span></li>' for a in advantages)
    others_html = "".join(service_card(prefix, n, h, d, SERVICE_ICONS.get(h, "check")) for n, h, d in others)
    cta_kwargs = {} if is_verwaltung else {
        "heading": "Was ist Ihre Immobilie wert? Lassen Sie es uns unverbindlich besprechen.",
        "text": "Im kostenlosen Erstgespräch lernen wir uns kennen und besprechen Ihre Situation und Ihre Pläne: ohne Verkaufsdruck und ohne Kleingedrucktes.",
    }
    detail_link_html = ""
    if detail_link:
        dl_href, dl_label = detail_link
        detail_link_html = f'<a href="{dl_href}" class="btn btn-outline-navy" style="margin-top:18px;">{dl_label}</a>'
    pain_html = ""
    if pain_points:
        pain_html = painpoints_section(
            "Kennen Sie das?",
            "Sätze, die jeder Eigentümer ständig hört und satt hat.",
            pain_points,
            "Das liegt selten am einzelnen Objekt. Es liegt an einer Verwaltung, die reagiert, statt zu führen.",
            "Genau da setzen wir an.",
        )
    faq_html = ""
    if faq:
        faq_html = f'''<section class="section-white">
  <div class="container">
    <div class="section-head center">
      <span class="eyebrow">Häufige Fragen</span>
      <h2>Fragen zur {name}.</h2>
    </div>
    <div class="faq">
      {"".join(faq_item(q, a) for q, a in faq)}
    </div>
  </div>
</section>'''

    body = f'''
<section class="hero hero-page">
  <div class="container hero-inner">
    <span class="eyebrow">{name}&nbsp;· Mainz &amp; Rhein-Main</span>
    <h1>{h1}</h1>
    <p class="hero-lead">{lead}</p>
    <div class="hero-cta">
      <a href="#anfrage" class="btn btn-primary">Jetzt kostenlos anfragen</a>
      <a href="{PHONE_TEL}" class="btn btn-outline">{PHONE}</a>
    </div>
  </div>
</section>

{pain_html}

<section class="section-cream">
  <div class="container">
    <div class="section-head center">
      <h2>Das übernehmen wir für Sie.</h2>
    </div>
    <div class="cards-grid">
      {"".join(f'<div class="card">{icon(ic)}<h3>{t}</h3><p>{d}</p></div>' for t, d, ic in features)}
    </div>
  </div>
</section>

<section class="section-white">
  <div class="container two-col">
    <div>
      <span class="eyebrow">Ihr Vorteil</span>
      <h2 style="margin-top:10px;">{form_heading}</h2>
      <ul class="process-list" style="margin-top:24px;">
        {adv_html}
      </ul>
      {detail_link_html}
    </div>
    <div id="anfrage" class="form-card">
      <span class="eyebrow">In 2 Minuten angefragt</span>
      <h3 style="margin-top:10px;margin-bottom:6px;">{form_title}</h3>
      <p style="color:#5b6472;font-size:14px;margin-bottom:6px;">{form_intro}</p>
      <form data-contact-form data-form-name="{name}: Angebotsanfrage">
        <input type="text" name="_gotcha" class="hp" tabindex="-1" autocomplete="off">
        <div class="form-step-label">1. Eckdaten zu Ihrem Anliegen</div>
        <div class="form-grid">
          {form_fields_html}
        </div>
        <div class="form-step-label">2. Wie erreichen wir Sie?</div>
        <div class="form-grid">
          {text_field("Vorname", "", True)}
          {text_field("Nachname", "", True)}
        </div>
        <div class="form-grid">
          {text_field("Telefonnummer", "", True)}
          {text_field("E-Mail", "", True)}
        </div>
        <div class="form-grid">
          {text_field("Anmerkung (optional)", "", False, full=True)}
        </div>
        <button type="submit" class="btn btn-primary form-submit">{submit_label}</button>
        <p class="form-note">Kostenlos und unverbindlich. Mit dem Absenden erklären Sie sich mit der Verarbeitung Ihrer Daten zur Bearbeitung der Anfrage einverstanden (<a href="{prefix}datenschutz.html">Datenschutz</a>).</p>
      </form>
    </div>
  </div>
</section>

{faq_html}

<section class="section-cream">
  <div class="container">
    <div class="section-head">
      <h2 style="font-size:26px;">Weitere Leistungen</h2>
      <a href="{prefix}{hub_href}" class="btn btn-outline-navy" style="margin-top:14px;">{hub_label} <span aria-hidden="true">&rarr;</span></a>
    </div>
    <div class="cards-grid">{others_html}</div>
  </div>
</section>

{cta_banner(prefix, **cta_kwargs)}
'''
    own_url = DOMAIN + canonical_path(own_href)
    extra = service_jsonld(name, lead[:250], own_url) + (faq_jsonld(faq) if faq else "")
    write(f"leistungen/{slug}.html", page(
        f"{name} Mainz: {eyebrow_extra} | HEINAND",
        lead[:155],
        prefix, "leistungen", body, relpath=f"leistungen/{slug}.html", extra_css=extra
    ))

def build_services():
    service_detail_page(
        "mietverwaltung", "Mietverwaltung", "für Mietobjekte",
        "Ihre Mietobjekte in guten Händen: ohne dass Sie sich um alles kümmern müssen.",
        "Mieterkorrespondenz, Zahlungseingänge, Nebenkostenabrechnung, Handwerkerkoordination: Ein vermietetes Objekt bedeutet laufende Arbeit. Wir übernehmen die komplette kaufmännische und technische Betreuung Ihrer Mietimmobilie: digital, strukturiert und dokumentiert, damit jedes Anliegen schnell geklärt ist.",
        [
            ("Mieterkorrespondenz", "Wir sind erste Anlaufstelle für Ihre Mieter: verbindlich, schnell und dokumentiert.", "mail"),
            ("Mietinkasso & Mahnwesen", "Überwachung der Zahlungseingänge, konsequentes Mahnwesen, Anpassung der Mieten im rechtlichen Rahmen.", "cash"),
            ("Nebenkostenabrechnung", "Fristgerechte, nachvollziehbare Betriebskostenabrechnung: die häufigste Fehlerquelle in Eigenregie.", "invoice"),
            ("Reparaturkoordination", "Schäden werden priorisiert (regulär, dringend, akut) und über unser regionales Handwerkernetzwerk gelöst.", "wrench"),
            ("Neuvermietung", "Von der Vermarktung über Besichtigungen und Bonitätsprüfung bis zur Übergabe.", "search"),
            ("Reporting", "Sie sehen jederzeit, was mit Ihrer Immobilie passiert: transparent und strukturiert.", "chart"),
        ],
        ["Anliegen werden digital erfasst, priorisiert und schnell geklärt", "Regionales Handwerkernetzwerk mit fairen Konditionen", "Fristgerechte Abrechnungen ohne Formfehler", "Volle Transparenz durch digitale Vorgangsverwaltung"],
        "Lassen Sie uns über Ihr Mietobjekt sprechen: kostenlos und unverbindlich.",
        "Ein paar Angaben zu Ihrem Objekt genügen: wir machen Ihnen ein transparentes Festangebot für die komplette Betreuung.",
        select_field("Objektart", ["Einzelne Wohnung(en)", "Mehrfamilienhaus", "Mehrere Objekte / Portfolio", "Gewerbeeinheit(en)"]) +
        select_field("Anzahl Mieteinheiten", ["1-2", "3-10", "11-30", "Über 30"]) +
        text_field("Objekt-Standort", "", True) +
        select_field("Aktuell verwaltet durch", ["Eigenregie", "Andere Verwaltung (Wechsel)", "Neukauf / noch offen"]),
        "Angebot anfragen",
        form_title="Angebot für Ihre Mietverwaltung anfragen",
        pain_points=[
            ("mail", "„Der Mieter meldet sich - und keiner ruft zurück.“", "Anliegen bleiben liegen, weil niemand klar zuständig ist."),
            ("invoice", "„Die Nebenkostenabrechnung dauert Monate.“", "Oder sie stimmt am Ende einfach nicht: Streit ist vorprogrammiert."),
            ("cash", "„Ich weiß nie, ob die Miete pünktlich kommt.“", "Ohne System verliert man schnell den Überblick über Zahlungseingänge."),
            ("wrench", "„Ein Rohrbruch - und keiner weiß, wer kommt.“", "Ohne Handwerkernetzwerk wird jeder Schaden zur Odyssee."),
        ],
        faq=[
            ("Übernehmen Sie auch die Neuvermietung bei einem Mieterwechsel?", "Ja, das gehört zur Mietverwaltung dazu: von der Vermarktung über Besichtigungen und Bonitätsprüfung bis zur Übergabe an die neuen Mieter."),
            ("Wie oft bekomme ich als Eigentümer eine Abrechnung?", "Sie erhalten die jährliche Nebenkostenabrechnung fristgerecht und haben über die digitale Vorgangsverwaltung jederzeit Einblick, was mit Ihrem Objekt passiert."),
            ("Was passiert, wenn ein Mieter die Miete nicht zahlt?", "Wir überwachen die Zahlungseingänge und leiten bei Zahlungsverzug konsequent das Mahnwesen ein, rechtssicher und nachvollziehbar dokumentiert."),
            ("Verwalten Sie auch nur eine einzelne vermietete Wohnung?", "Ja, die Mietverwaltung eignet sich für einzelne Wohnungen genauso wie für ein ganzes Mehrfamilienhaus oder ein Portfolio aus mehreren Objekten."),
            ("Übernehmen Sie auch Gewerbeeinheiten in der Mietverwaltung?", "Ja, neben Wohnraum betreuen wir auch vermietete Gewerbeeinheiten kaufmännisch und technisch."),
        ]
    )

    service_detail_page(
        "weg-verwaltung", "WEG-Verwaltung", "für Ihre WEG",
        "WEG-Verwaltung, die Beschlüsse umsetzt: nicht nur verwaltet.",
        "Viele Eigentümergemeinschaften kennen das: Versammlungen ohne Ergebnis, Beschlüsse, die liegen bleiben, Abrechnungen, die niemand nachvollziehen kann. Wir führen Ihre WEG mit klaren Prozessen, sauberer Buchhaltung und verbindlicher Kommunikation: damit Verwaltung wieder Vertrauenssache ist.",
        [
            ("Eigentümerversammlungen", "Ordnungsgemäße Einberufung, Durchführung und Protokollierung: auch hybrid.", "users"),
            ("Wirtschaftsplan & Jahresabrechnung", "Nachvollziehbare Hausgeldabrechnung und vorausschauende Wirtschaftsplanung.", "invoice"),
            ("Beschlussumsetzung", "Beschlüsse werden dokumentiert, terminiert und konsequent umgesetzt.", "check"),
            ("Instandhaltungsmanagement", "Regelmäßige Objektbegehungen, Wartungsverträge, Erhaltungsrücklage im Blick.", "wrench"),
            ("Rechtssicherheit", "Verwaltung nach aktuellem WEG-Recht, sauber dokumentiert.", "shield"),
            ("Kommunikation", "Verbindliche, schnelle Kommunikation mit Beirat und Eigentümern: digital dokumentiert, jederzeit nachvollziehbar.", "mail"),
        ],
        ["Verbindliche Umsetzung statt Verwaltung auf Sicht", "Transparente Abrechnungen, die Eigentümer verstehen", "Strukturierte Übernahme von der Vorverwaltung", "Regionale Präsenz: kurze Wege zu Ihren Objekten"],
        "Unzufrieden mit Ihrer aktuellen Verwaltung? Wir übernehmen strukturiert.",
        "Nennen Sie uns die Eckdaten Ihrer Gemeinschaft: Sie erhalten ein transparentes Angebot mit Leistungskatalog, ohne Kleingedrucktes.",
        select_field("Anzahl Einheiten", ["Bis 10", "11-20", "21-50", "Über 50"]) +
        text_field("Objekt-Standort", "", True) +
        select_field("Ihre Rolle", ["Beiratsvorsitz", "Verwaltungsbeirat", "Eigentümer:in", "Bauträger"]) +
        select_field("Aktuelle Situation", ["Verwalterwechsel geplant", "Unzufrieden, erst informieren", "Aktuell ohne Verwaltung", "Neubau / Erstbestellung"]),
        "WEG-Angebot anfragen",
        form_title="Angebot für Ihre WEG anfragen",
        pain_points=[
            ("check", "„Die Beschlüsse von der letzten Versammlung? Liegen noch.“", "Ohne konsequente Umsetzung bleibt jede Versammlung wirkungslos."),
            ("phone", "„Der Verwalter ist gerade nicht erreichbar.“", "Für Beirat und Eigentümer heißt das: warten, ohne Antwort."),
            ("invoice", "„Die Jahresabrechnung verstehe ich nicht.“", "Unklare Hausgeldabrechnungen sorgen jedes Jahr für Ärger."),
            ("mail", "„Anfragen an den Beirat verschwinden im Nichts.“", "Ohne dokumentierte Prozesse geht viel einfach unter."),
        ],
        detail_link=("verwalterwechsel.html", "So läuft ein Verwalterwechsel ab: Schritt für Schritt"),
        faq=[
            ("Wie oft findet die Eigentümerversammlung statt?", "Mindestens einmal jährlich, ordnungsgemäß einberufen, durchgeführt und protokolliert. Auf Wunsch auch hybrid mit Online-Teilnahme."),
            ("Was ist der Unterschied zwischen Wirtschaftsplan und Jahresabrechnung?", "Der Wirtschaftsplan ist die Vorschau auf die erwarteten Kosten des kommenden Jahres, die Jahresabrechnung der nachvollziehbare Rückblick auf die tatsächlichen Ausgaben und Einnahmen."),
            ("Kann eine WEG die Verwaltung jederzeit abberufen?", "Seit der WEG-Reform ja: Die Eigentümerversammlung kann den Verwalter mit einfacher Mehrheit jederzeit abberufen, ein wichtiger Grund ist nicht mehr nötig."),
            ("Betreuen Sie auch kleine WEGs mit wenigen Einheiten?", "Ja, wir betreuen Gemeinschaften unterschiedlicher Größe: von kleinen WEGs mit wenigen Einheiten bis zu größeren Objekten."),
            ("Wer haftet, wenn bei der Verwaltung ein Fehler passiert?", "Wir sind im Rahmen unserer Erlaubnis nach § 34c GewO berufshaftpflichtversichert. Details dazu finden Sie in unserem Impressum."),
        ]
    )

    service_detail_page(
        "se-verwaltung", "Sondereigentumsverwaltung", "für Anleger",
        "Ihre Eigentumswohnung rentiert: wir kümmern uns um den Rest.",
        "Die WEG-Verwaltung kümmert sich ums Gemeinschaftseigentum: aber wer betreut Ihre vermietete Wohnung? Als Sondereigentumsverwaltung übernehmen wir alles, was Ihre Wohnung betrifft: vom Mieterkontakt über die Abrechnung bis zur Abstimmung mit der Hausverwaltung. Ideal für Kapitalanleger, die nicht vor Ort sind.",
        [
            ("Mieterbetreuung", "Kommunikation, Anliegen und Übergaben: wir sind vor Ort, Sie müssen es nicht sein.", "users"),
            ("Miet- und Nebenkostenabrechnung", "Korrekte Abrechnung inklusive Umlage der Hausgeldpositionen.", "invoice"),
            ("Schnittstelle zur WEG", "Wir vertreten Ihre Interessen gegenüber der Gemeinschafts-Verwaltung.", "handshake"),
            ("Instandhaltung im Sondereigentum", "Koordination von Reparaturen in der Wohnung über unser Netzwerk.", "wrench"),
            ("Neuvermietung", "Marktgerechte Wiedervermietung bei Mieterwechsel: inklusive Bonitätsprüfung.", "search"),
            ("Eigentümerversammlung", "Auf Wunsch nehmen wir mit Vollmacht an Versammlungen teil.", "doc"),
        ],
        ["Perfekt für Anleger, die nicht in Mainz wohnen", "Alles digital geregelt: von der Meldung bis zur Abrechnung", "Ihre Interessen werden in der WEG aktiv vertreten", "Digitale Dokumentation aller Vorgänge"],
        "Kapitalanlage ohne Aufwand: sprechen Sie mit uns.",
        "Ideal für Kapitalanleger: Sagen Sie uns kurz, um welche Wohnung(en) es geht, wir übernehmen den Rest.",
        select_field("Anzahl Wohnungen", ["1", "2-5", "Mehr als 5"]) +
        text_field("Objekt-Standort", "", True) +
        select_field("Vermietungsstand", ["Vermietet", "Aktuell leer / Neuvermietung nötig", "Teilweise vermietet"]) +
        select_field("Ihr Wohnort", ["In der Region Rhein-Main", "Außerhalb der Region", "Im Ausland"]),
        "SE-Verwaltung anfragen",
        form_title="SE-Verwaltung anfragen",
        pain_points=[
            ("pin", "„Ich wohne weit weg und weiß nicht, was in meiner Wohnung passiert.“", "Ohne jemanden vor Ort bleibt vieles im Dunkeln."),
            ("apartment-unit", "„Die WEG-Verwaltung kümmert sich nicht um mein Sondereigentum.“", "Für Ihre eigene Wohnung ist meist niemand konkret zuständig."),
            ("users", "„Mieterwechsel? Ich erfahre es zu spät.“", "Ohne feste Ansprechperson vor Ort verpasst man wichtige Momente."),
            ("doc", "„Keiner vertritt meine Interessen in der Eigentümerversammlung.“", "Als Kapitalanleger sitzen Sie sonst nicht mit am Tisch."),
        ],
        faq=[
            ("Was ist der Unterschied zwischen Sondereigentumsverwaltung und Mietverwaltung?", "Die Sondereigentumsverwaltung ist die Schnittstelle innerhalb einer WEG: Sie kombiniert die Mieterbetreuung Ihrer einzelnen Wohnung mit der Abstimmung gegenüber der WEG-Verwaltung des gesamten Hauses."),
            ("Brauche ich eine Sondereigentumsverwaltung, wenn die WEG bereits verwaltet wird?", "Ja, wenn sich sonst niemand konkret um Ihre einzelne vermietete Wohnung kümmert. Die WEG-Verwaltung ist für das Gemeinschaftseigentum zuständig, nicht für Ihr Mietverhältnis."),
            ("Vertreten Sie mich auch bei der Eigentümerversammlung?", "Ja, auf Wunsch nehmen wir mit Vollmacht an der Eigentümerversammlung teil und vertreten dort Ihre Interessen."),
            ("Für wen lohnt sich die Sondereigentumsverwaltung besonders?", "Vor allem für Kapitalanleger, die nicht in der Region wohnen und niemanden vor Ort haben, der sich um Mieterkontakt und Abrechnung ihrer Wohnung kümmert."),
        ]
    )

    service_detail_page(
        "immobilienverkauf", "Immobilienverkauf", "Makler mit Know-how",
        "Verkaufen Sie nicht irgendwie: verkaufen Sie richtig.",
        "Ein Immobilienverkauf ist für die meisten Eigentümer eine Entscheidung, die sie nur wenige Male im Leben treffen. Wir begleiten Sie vom ersten Gespräch über die realistische Preisfindung bis zum Notartermin: mit der Marktkenntnis von 7 Jahren Verwaltung im Rhein-Main-Gebiet.",
        [
            ("Werteinschätzung", "Realistische Preisfindung auf Basis regionaler Marktdaten: keine Lockangebote.", "gauge"),
            ("Exposé & Vermarktung", "Professionelle Aufbereitung, Fotos und Platzierung auf den relevanten Kanälen.", "doc"),
            ("Besichtigungsmanagement", "Vorqualifizierte Interessenten, koordinierte Termine, keine Besichtigungstouristen.", "search"),
            ("Bonitätsprüfung", "Wir prüfen Finanzierungsbestätigungen, bevor es ernst wird.", "shield"),
            ("Verhandlung", "Wir verhandeln in Ihrem Interesse: sachlich und mit klarem Ziel.", "handshake"),
            ("Begleitung bis zum Notar", "Kaufvertragsabstimmung, Notartermin, Übergabeprotokoll: alles aus einer Hand.", "check"),
        ],
        ["Verwalter-Perspektive: Wir kennen Objekte von innen", "Regionales Netzwerk aus Käufern und Kapitalanlegern", "Diskreter Verkauf ohne öffentliche Vermarktung möglich", "Klare Kommunikation über jeden Schritt"],
        "Was ist Ihre Immobilie wert? Fragen Sie uns: kostenlos.",
        "Ein paar Eckdaten genügen: wir melden uns schnell mit einer ersten Einschätzung und besprechen das weitere Vorgehen.",
        select_field("Objektart", ["Eigentumswohnung", "Einfamilienhaus", "Mehrfamilienhaus", "Grundstück", "Gewerbe"]) +
        text_field("Ort / Stadtteil", "", True) +
        text_field("Wohnfläche (ca. m²)", "", False) +
        text_field("Baujahr (ca.)", "", False) +
        select_field("Aktueller Zustand", ["Frei / selbst genutzt", "Vermietet", "Teilweise vermietet"]) +
        select_field("Zeithorizont", ["So bald wie möglich", "In 3-6 Monaten", "Ich orientiere mich erst"]),
        "Verkaufsberatung anfragen",
        form_title="Kostenlose Verkaufsberatung anfragen",
        faq=[
            ("Wie ermitteln Sie den realistischen Verkaufspreis?", "Auf Basis regionaler Marktdaten, Objektzustand und Lagequalität, meist über das Vergleichswertverfahren. Keine Lockangebote, sondern eine Zahl, die am Markt auch wirklich erzielbar ist."),
            ("Wie viele Besichtigungen sind für einen Verkauf üblich?", "Das hängt stark von Objekt und Lage ab. Durch vorqualifizierte Interessenten reduzieren wir Besichtigungstourismus und konzentrieren uns auf ernsthafte Käufer."),
            ("Prüfen Sie die Bonität von Kaufinteressenten?", "Ja, wir prüfen Finanzierungsbestätigungen, bevor Verhandlungen ernsthaft werden, damit Sie keine Zeit mit unrealistischen Angeboten verlieren."),
            ("Begleiten Sie auch den Notartermin?", "Ja, von der Kaufvertragsabstimmung über den Notartermin bis zum Übergabeprotokoll begleiten wir Sie bis zum letzten Schritt."),
        ],
        detail_link=("aktuelle-angebote.html", "Aktuelle Angebote ansehen")
    )

    service_detail_page(
        "immobilienbewertung", "Immobilienbewertung", "Werteinschätzung",
        "Zahlen statt Bauchgefühl: was Ihre Immobilie wirklich wert ist.",
        "Ob Verkauf, Neuvermietung, Erbschaft oder einfach ein aktueller Überblick: Eine fundierte Bewertung ist die Grundlage jeder guten Entscheidung. Wir bewerten Ihre Immobilie auf Basis regionaler Marktdaten, Objektzustand und Lagequalität: ehrlich, auch wenn die Zahl mal nicht schmeichelt.",
        [
            ("Marktwertermittlung", "Vergleichswert-, Ertragswert- oder Sachwertverfahren: je nach Objekttyp.", "gauge"),
            ("Mietwertanalyse", "Welche Miete ist marktgerecht und rechtlich durchsetzbar?", "chart"),
            ("Lage- und Objektanalyse", "Mikrolage, Zustand, Entwicklungspotenzial: dokumentiert und nachvollziehbar.", "pin"),
            ("Verkaufs- oder Halten-Empfehlung", "Wir sagen Ihnen auch, wenn Halten die bessere Option ist.", "target"),
        ],
        ["Echte regionale Marktdaten statt Online-Rechner", "Ehrliche Einschätzung ohne Verkaufsdruck", "Grundlage für Verkauf, Finanzierung oder Nachlass", "Kostenlos im Rahmen eines Erstgesprächs"],
        "Kostenlose Werteinschätzung anfragen: schnell und unverbindlich im Erstgespräch.",
        "Sagen Sie uns, worum es geht: Sie erhalten eine fundierte Einschätzung auf Basis echter regionaler Marktdaten, keine Online-Rechner-Zahl.",
        select_field("Objektart", ["Eigentumswohnung", "Einfamilienhaus", "Mehrfamilienhaus", "Grundstück", "Gewerbe"]) +
        text_field("Ort / Stadtteil", "", True) +
        text_field("Wohnfläche (ca. m²)", "", False) +
        text_field("Baujahr (ca.)", "", False) +
        select_field("Anlass der Bewertung", ["Verkauf geplant", "Erbschaft / Nachlass", "Kaufpreis prüfen", "Vermögensübersicht", "Sonstiges"]),
        "Werteinschätzung anfragen",
        form_title="Kostenlose Werteinschätzung anfragen",
        faq=[
            ("Welche Bewertungsverfahren nutzen Sie?", "Je nach Objekttyp das Vergleichswert-, Ertragswert- oder Sachwertverfahren, so wie es für Ihre Immobilie fachlich passt."),
            ("Für welche Anlässe eignet sich eine Immobilienbewertung?", "Für einen geplanten Verkauf, eine Erbschaft, die Prüfung eines Kaufpreises oder einfach für eine aktuelle Vermögensübersicht."),
            ("Ist die Bewertung auch ohne Verkaufsabsicht möglich?", "Ja, Sie erhalten eine fundierte Werteinschätzung auch ganz ohne Verpflichtung oder konkrete Verkaufspläne."),
            ("Wie schnell erhalte ich das Ergebnis der Bewertung?", "Wir besprechen die erste Einschätzung zeitnah im kostenlosen Erstgespräch, abhängig davon, wie schnell uns die nötigen Eckdaten zu Ihrer Immobilie vorliegen."),
        ]
    )

    service_detail_page(
        "werterhalt-instandhaltung", "Werterhalt & Instandhaltung", "Objektpflege",
        "Kleine Schäden bleiben klein: wenn jemand hinschaut.",
        "Der Wert einer Immobilie entsteht nicht beim Kauf, sondern im Betrieb. Aufgeschobene Wartung und verschleppte Reparaturen kosten am Ende ein Vielfaches. Wir sorgen mit regelmäßigen Begehungen, klarer Priorisierung und einem eingespielten Handwerkernetzwerk dafür, dass Ihr Objekt in Schuss bleibt.",
        [
            ("Objektbegehungen", "Regelmäßige Kontrolle von Gebäude, Technik und Außenanlagen.", "search"),
            ("Priorisierte Schadensabwicklung", "Regulär, dringend oder akut: jede Meldung wird eingestuft und entsprechend schnell gelöst.", "bolt"),
            ("Wartungsmanagement", "Heizung, Aufzug, Brandschutz: Wartungsverträge und Prüffristen im Blick.", "clock"),
            ("Handwerkerkoordination", "Regionale Betriebe, geprüfte Qualität, faire Preise.", "wrench"),
            ("Instandhaltungsplanung", "Vorausschauende Maßnahmenplanung statt teurer Überraschungen.", "chart"),
            ("Digitale Dokumentation", "Jeder Vorgang nachvollziehbar: vom Eingang bis zur Abnahme.", "doc"),
        ],
        ["Akute Gefahren werden sofort behandelt", "Werterhalt durch Prävention statt Reparaturstau", "Regionale Handwerker mit kurzen Wegen", "Volle Kostentransparenz je Maßnahme"],
        "Schluss mit Reparaturstau: wir strukturieren die Instandhaltung.",
        "Beschreiben Sie kurz Ihr Objekt: wir schauen es uns an und zeigen Ihnen, wo Handlungsbedarf besteht und was warten kann.",
        select_field("Objektart", ["Eigentumswohnung", "Einfamilienhaus", "Mehrfamilienhaus", "Gewerbe"]) +
        text_field("Objekt-Standort", "", True) +
        select_field("Worum geht es?", ["Reparaturstau aufarbeiten", "Laufende Wartung organisieren", "Objektbegehung gewünscht", "Konkreter Schaden"]),
        "Check anfragen",
        form_title="Instandhaltungs-Check anfragen",
        pain_points=[
            ("bolt", "„Der kleine Schaden wurde erst teuer, als niemand hinschaute.“", "Ohne regelmäßige Kontrolle wird aus wenig schnell viel."),
            ("clock", "„Wartungstermine? Nie im Blick.“", "Verpasste Prüffristen bei Heizung oder Aufzug werden schnell zum Risiko."),
            ("wrench", "„Der Handwerker kommt, wenn er Zeit hat.“", "Ohne festes Netzwerk warten Sie, statt dass gehandelt wird."),
            ("doc", "„Niemand dokumentiert, was wann gemacht wurde.“", "Ohne Nachweise fehlt am Ende jede Übersicht über den Zustand."),
        ],
        faq=[
            ("Wie oft führen Sie Objektbegehungen durch?", "Regelmäßig und in einem Intervall, das zu Alter und Zustand Ihres Objekts passt. Auffälligkeiten werden dabei direkt priorisiert und weiterverfolgt."),
            ("Übernehmen Sie auch die Wartung von Heizung und Aufzug?", "Ja, wir behalten Wartungsverträge und gesetzliche Prüffristen für technische Anlagen wie Heizung, Aufzug oder Brandschutz im Blick."),
            ("Wie wählen Sie die Handwerker aus?", "Über unser regionales Netzwerk aus geprüften Betrieben mit fairen Konditionen und kurzen Wegen zu Ihrem Objekt."),
            ("Was passiert bei einem akuten Notfall wie einem Wasserschaden?", "Akute Gefahren werden sofort priorisiert und behandelt. Über unser Online-Formular ist der Schaden in zwei Minuten gemeldet und direkt eingestuft."),
        ]
    )

def wechsel_step(num, badges, title, desc, dauer=None):
    badge_html = "".join(f'<span class="badge {b[0]}">{b[1]}</span>' for b in badges)
    dauer_html = f'<span class="wechsel-dauer">{dauer}</span>' if dauer else ""
    return f'''<div class="wechsel-step">
      <div class="wechsel-step-num">{num}</div>
      <div>
        <div class="wechsel-badges">{badge_html}{dauer_html}</div>
        <h3>{title}</h3>
        <p>{desc}</p>
      </div>
    </div>'''

def build_verwalterwechsel():
    prefix = "../"
    B_HEINAND = ("badge-heinand", "HEINAND")
    B_VORVERWALTUNG = ("badge-vorverwaltung", "Vorverwaltung")
    B_EIGENTUEMER = ("badge-eigentuemer", "Eigentümer / Beirat")

    steps_html = "".join([
        wechsel_step("1", [B_EIGENTUEMER, B_HEINAND],
            "Kontaktaufnahme & Erstgespräch",
            "Sie oder Ihr Verwaltungsbeirat nehmen Kontakt zu uns auf: telefonisch oder per Formular. Im unverbindlichen Erstgespräch lernen wir uns kennen und klären Ihre aktuelle Situation, die Größe der Gemeinschaft und den Grund für den geplanten Wechsel.",
            "ca. 30-45 Min."),
        wechsel_step("2", [B_HEINAND],
            "Objektbegehung & Bestandsaufnahme",
            "Wir besichtigen das Gemeinschaftseigentum, sichten vorhandene Unterlagen (soweit verfügbar) und verschaffen uns ein Bild vom Zustand des Objekts, offenen Instandhaltungsthemen und der wirtschaftlichen Lage der Gemeinschaft.",
            "ca. 1 Woche"),
        wechsel_step("3", [B_HEINAND],
            "Erstellung eines unverbindlichen Angebots",
            "Auf Basis der Begehung erstellen wir ein transparentes Angebot mit Leistungskatalog und Vergütung: ohne versteckte Kosten. Sie oder der Beirat erhalten es zur Prüfung und können es mit weiteren Angeboten vergleichen.",
            "ca. 3-5 Werktage"),
        wechsel_step("4", [B_EIGENTUEMER, B_HEINAND],
            "Antrag zur Aufnahme des Tagesordnungspunkts",
            "Damit über den Wechsel überhaupt abgestimmt werden kann, muss der Punkt „Abberufung der Verwaltung und Neubestellung“ auf die Tagesordnung der nächsten Eigentümerversammlung. Eigentümer, die mindestens ein Viertel der Stimmen vertreten, können dies gemäß § 24 Abs. 2 WEG von der aktuellen Verwaltung verlangen. Wir unterstützen Sie bei der Formulierung des Antrags (Musterschreiben weiter unten).",
            "ca. 1 Woche Vorlauf"),
        wechsel_step("5", [B_VORVERWALTUNG],
            "Einberufung der Eigentümerversammlung",
            "Solange sie noch amtiert, ist die aktuelle Verwaltung verpflichtet, form- und fristgerecht (in der Regel mit mindestens drei Wochen Vorlauf) zur Versammlung einzuladen und den beantragten Tagesordnungspunkt aufzunehmen.",
            "gesetzl. Frist"),
        wechsel_step("6", [B_EIGENTUEMER],
            "Beschlussfassung in der Eigentümerversammlung",
            "Die Gemeinschaft stimmt über die Abberufung der bisherigen und die Neubestellung der neuen Verwaltung ab. Seit der WEG-Reform reicht dafür die einfache Mehrheit der abgegebenen Stimmen: eine Begründung ist nicht mehr erforderlich. Eine Musterformulierung für den Beschluss finden Sie weiter unten.",
            "1 Versammlung, ca. 1-2 Std."),
        wechsel_step("7", [B_HEINAND],
            "Kommunikation mit der Vorverwaltung",
            "Nach dem Beschluss übernehmen wir die gesamte Abstimmung mit der bisherigen Verwaltung: von der Bestätigung des Beschlusses bis zur Klärung des Übergabetermins. Sie müssen selbst nicht mehr mit der Vorverwaltung sprechen.",
            "ca. 1-2 Wochen"),
        wechsel_step("8", [B_VORVERWALTUNG, B_HEINAND],
            "Dokumenten- und Kontenübergabe",
            "Die Vorverwaltung ist gesetzlich verpflichtet, sämtliche Unterlagen herauszugeben: Beschlusssammlung, Protokolle, Verträge, Versicherungsunterlagen, technische Dokumentation sowie das Verwaltungsvermögen inklusive Erhaltungsrücklage. Wir prüfen die Vollständigkeit anhand einer Übergabe-Checkliste und fordern fehlende Unterlagen aktiv nach.",
            "ca. 2-4 Wochen"),
        wechsel_step("9", [B_HEINAND],
            "Ummeldung von Konten, Verträgen & Versicherungen",
            "Wir melden die Gemeinschaft bei Banken, Versicherern und Dienstleistern um, richten die laufenden Konten auf unseren Namen als Verwaltung um und übernehmen bestehende Wartungs- und Dienstleistungsverträge oder kündigen sie bei Bedarf neu.",
            "ca. 1-2 Wochen"),
        wechsel_step("10", [B_HEINAND],
            "Laufende Betreuung startet",
            "Ab dem vereinbarten Übernahmestichtag laufen alle Vorgänge über HEINAND: Mieteranliegen, Instandhaltung, Buchhaltung und Kommunikation mit dem Beirat, strukturiert, digital dokumentiert und jederzeit nachvollziehbar.",
            "ab Stichtag"),
    ])

    body = f'''
<section class="hero hero-page">
  <div class="container hero-inner">
    <span class="eyebrow">WEG-Verwaltung &middot; Verwalterwechsel</span>
    <h1>Der Verwalterwechsel: Schritt für Schritt erklärt.</h1>
    <p class="hero-lead">Ein Wechsel der WEG-Verwaltung klingt aufwendig, ist es für Sie als Eigentümer aber kaum: Der überwiegende Teil der Arbeit liegt bei uns und bei der bisherigen Verwaltung. Hier sehen Sie den kompletten Ablauf: von der ersten Kontaktaufnahme bis zur laufenden Betreuung.</p>
  </div>
</section>

<section class="section-cream">
  <div class="container">
    <div class="section-head center">
      <span class="eyebrow">Wer macht was?</span>
      <h2>Ihr Aufwand als Eigentümer bleibt minimal.</h2>
      <p style="max-width:640px;margin:14px auto 0;color:#5b6472;">Die eigentliche Arbeit (Angebot, Übergabe, Ummeldungen) übernehmen wir und, im Rahmen ihrer gesetzlichen Pflichten, die bisherige Verwaltung. Von Ihnen braucht es im Regelfall nur einen Antrag und Ihre Stimme in der Versammlung.</p>
    </div>
    <div class="task-split">
      <div class="col heinand">
        <h3>HEINAND</h3>
        <ul>
          <li>Erstgespräch, Begehung und Angebot</li>
          <li>Unterstützung beim TOP-Antrag und der Beschlussformulierung</li>
          <li>Komplette Kommunikation mit der Vorverwaltung</li>
          <li>Prüfung der Übergabe-Checkliste, Nachforderung fehlender Unterlagen</li>
          <li>Ummeldung von Konten, Versicherungen und Dienstleisterverträgen</li>
          <li>Start der laufenden Betreuung</li>
        </ul>
      </div>
      <div class="col vorverwaltung">
        <h3>Vorverwaltung</h3>
        <ul>
          <li>Fristgerechte Einberufung der Versammlung</li>
          <li>Aufnahme des beantragten Tagesordnungspunkts</li>
          <li>Protokollierung des Beschlusses</li>
          <li>Vollständige Herausgabe aller Unterlagen und Konten</li>
          <li>Übertrag der Erhaltungsrücklage</li>
        </ul>
      </div>
      <div class="col eigentuemer">
        <h3>Eigentümer / Beirat</h3>
        <ul>
          <li>Antrag auf Aufnahme des Tagesordnungspunkts stellen</li>
          <li>Teilnahme an der Eigentümerversammlung</li>
          <li>Abstimmung über den Beschluss</li>
          <li>Das war's: den Rest übernehmen wir</li>
        </ul>
      </div>
    </div>
  </div>
</section>

<section class="section-white">
  <div class="container" style="max-width:900px;">
    <div class="section-head center">
      <span class="eyebrow">Der Ablauf im Detail</span>
      <h2>10 Schritte von der Kontaktaufnahme bis zur laufenden Betreuung.</h2>
    </div>
    <div class="wechsel-steps">
      {steps_html}
    </div>
  </div>
</section>

<section class="section-cream">
  <div class="container" style="max-width:820px;">
    <div class="section-head center">
      <span class="eyebrow">Musterformulierungen</span>
      <h2>Vorschläge für Antrag und Beschluss.</h2>
      <p style="margin-top:14px;color:#5b6472;">Die folgenden Formulierungen dienen als Orientierung und können an Ihre konkrete Gemeinschaftsordnung und Situation angepasst werden.</p>
    </div>

    <div class="sample-doc" style="margin-top:32px;">
      <span class="doc-label">Muster · Antrag zur Aufnahme eines Tagesordnungspunkts</span>
      <p>An die Verwaltung<br>[Name der bisherigen Hausverwaltung]<br>[Anschrift]</p>
      <p>[Ort, Datum]</p>
      <p><strong>Antrag auf Ergänzung der Tagesordnung der nächsten Eigentümerversammlung gemäß § 24 Abs. 2 WEG</strong></p>
      <p>Sehr geehrte Damen und Herren,</p>
      <p>hiermit beantrage(n) der/die unterzeichnende(n) Wohnungseigentümer, die gemäß beigefügter Unterschriftenliste mindestens ein Viertel der Miteigentumsanteile der Wohnungseigentümergemeinschaft [Bezeichnung der WEG, Anschrift] vertreten, die Aufnahme des folgenden Tagesordnungspunkts in die nächste ordentliche Eigentümerversammlung:</p>
      <p>„Abberufung der bestellten Verwaltung [Name Vorverwaltung] und Neubestellung der HEINAND Immobilien, Inhaber Philipp Hartung, als neue Verwaltung der Gemeinschaft ab dem [gewünschtes Datum], sowie Beschlussfassung über den Abschluss des entsprechenden Verwaltervertrags.“</p>
      <p>Wir bitten um form- und fristgerechte Einladung gemäß § 24 Abs. 4 WEG unter Berücksichtigung des beantragten Tagesordnungspunkts sowie um Übersendung der Einladung an alle Wohnungseigentümer.</p>
      <p>Mit freundlichen Grüßen<br>[Name(n), Unterschrift(en) der antragstellenden Eigentümer]</p>
    </div>

    <div class="sample-doc" style="margin-top:24px;">
      <span class="doc-label">Muster · Beschlussformulierung in der Versammlung</span>
      <p><strong>TOP [Nummer]: Abberufung der Verwaltung und Neubestellung</strong></p>
      <p>„Die Wohnungseigentümergemeinschaft [Bezeichnung, Anschrift] beschließt:</p>
      <p>1. Die [Name Vorverwaltung] wird mit Wirkung zum [Datum] als Verwaltung der Gemeinschaft abberufen. Der bestehende Verwaltervertrag wird zu diesem Zeitpunkt ordentlich gekündigt bzw. einvernehmlich aufgehoben.</p>
      <p>2. Die HEINAND Immobilien, Inhaber Philipp Hartung, Menimaneweg 4, 55130 Mainz, wird mit Wirkung zum [Datum] zur neuen Verwaltung der Gemeinschaft im Sinne des § 26 WEG bestellt. Die Bestellung erfolgt für die Dauer von [z. B. drei Jahren / bis zum TT.MM.JJJJ] gemäß § 26 Abs. 2 WEG.</p>
      <p>3. Der Verwaltungsbeirat bzw. die/der Vorsitzende wird ermächtigt, den Verwaltervertrag mit der HEINAND Immobilien zu den im Angebot vom [Datum] genannten Konditionen im Namen der Gemeinschaft zu unterzeichnen.“</p>
      <p><em>Abstimmungsergebnis: Ja-Stimmen [ ] · Nein-Stimmen [ ] · Enthaltungen [ ], Beschluss angenommen mit einfacher Mehrheit gemäß § 25 Abs. 1 WEG.</em></p>
    </div>

    <div class="disclaimer-box">
      <strong>Wichtiger Hinweis:</strong> Die vorstehenden Formulierungen sind unverbindliche Muster zur Orientierung und stellen keine Rechtsberatung dar. Ob und in welcher Form ein Antrag oder Beschluss in Ihrer konkreten Gemeinschaft rechtssicher ist, hängt von der individuellen Gemeinschaftsordnung, der Beschlusssammlung und dem Einzelfall ab. Wir empfehlen, Anträge und Beschlussvorlagen vor der Versammlung von einem Fachanwalt für WEG-Recht oder einer vergleichbar qualifizierten Stelle prüfen zu lassen. HEINAND Immobilien ist keine Rechtsanwaltskanzlei und übernimmt keine Haftung für die rechtliche Wirksamkeit der Muster.
    </div>
  </div>
</section>

<section class="section-white">
  <div class="container" style="max-width:820px;">
    <span class="eyebrow">Nächster Schritt</span>
    <h2 style="margin-top:10px;">Sprechen wir über Ihre Gemeinschaft.</h2>
    <p style="color:#5b6472;margin-top:12px;">Ob Sie schon einen Beschluss geplant haben oder ganz am Anfang stehen: Wir begleiten Sie durch den kompletten Wechsel.</p>
    <div class="hero-cta" style="margin-top:20px;">
      <a href="weg-verwaltung.html#anfrage" class="btn btn-primary">WEG-Angebot anfragen</a>
      <a href="{PHONE_TEL}" class="btn btn-outline-navy">{PHONE}</a>
    </div>
  </div>
</section>

{cta_banner(prefix)}
'''
    write("leistungen/verwalterwechsel.html", page(
        "Verwalterwechsel WEG Schritt für Schritt | HEINAND",
        "So läuft ein Verwalterwechsel bei einer WEG ab: TOP-Antrag, Beschluss, Übergabe. Mit Musterformulierungen und klarer Aufgabenteilung.",
        prefix, "leistungen", body, relpath="leistungen/verwalterwechsel.html"
    ))

build_hausverwaltung_hub()
build_verkauf_hub()
build_aktuelle_angebote()
build_leistungen_index()
build_services()
build_verwalterwechsel()
print("leistungen done")

# ==========================================================================
# REGION
# ==========================================================================

def build_region():
    prefix = ""
    body = f'''
<section class="hero hero-page">
  <div class="container hero-inner">
    <span class="eyebrow">Unsere Region</span>
    <h1>Mainz, Wiesbaden und Rheinhessen: wir verwalten, wo wir zuhause sind.</h1>
    <p class="hero-lead">Unser Einzugsgebiet umfasst Mainz und einen Radius von rund 20 Kilometern. Diese bewusste Begrenzung ist ein Qualitätsversprechen: kurze Wege, schnelle Vor-Ort-Termine und echte Ortskenntnis.</p>
  </div>
</section>

<section class="section-cream">
  <div class="container">
    {location_search_widget()}
  </div>
</section>

<section class="section-white">
  <div class="container region-grid">
    <div class="card">{icon("pin")}<h3>Mainz</h3><p>Unser Zuhause und Schwerpunkt: von der Altstadt über die Neustadt bis Gonsenheim, Bretzenheim, Laubenheim und Weisenau.</p></div>
    <div class="card">{icon("pin")}<h3>Wiesbaden</h3><p>Direkt über den Rhein: Wir betreuen Objekte in der hessischen Landeshauptstadt mit derselben Präsenz wie in Mainz.</p></div>
    <div class="card">{icon("pin")}<h3>Rheinhessen</h3><p>Ingelheim, Bodenheim, Nieder-Olm und das Umland: gewachsene Wohnlagen mit stabiler Nachfrage.</p></div>
  </div>
</section>

<section class="section-cream">
  <div class="container">
    <div class="section-head center">
      <span class="eyebrow">Orte im Überblick</span>
      <h2>Vom Herzen von Mainz bis an den Rand des Rhein-Main-Gebiets.</h2>
    </div>
    <div class="chip-row" style="justify-content:center;">
      {"".join(f'<span class="chip">{c}</span>' for c in ["Mainz-Altstadt","Mainz-Gonsenheim","Wiesbaden","Mainz-Kastel","Ingelheim am Rhein","Nieder-Olm","Nierstein","Oppenheim","Gau-Algesheim","Bodenheim","Wörrstadt","Rüsselsheim am Main","Eltville am Rhein","Taunusstein"])}
    </div>
    <p style="text-align:center;margin-top:24px;color:#5b6472;">Ihr Ort ist hier nicht aufgeführt? Nutzen Sie die Ortssuche oben, oder <a href="{prefix}kontakt.html" style="color:var(--navy);text-decoration:underline;">sprechen Sie uns direkt an</a>.</p>
  </div>
</section>

{locations_section(prefix, heading="Alle Orte im 20-km-Einzugsgebiet auf einen Blick.", intro="Unten sehen Sie unser Einzugsgebiet auf der Karte: Mainz im Zentrum, ca. 20 km Radius. Für die größten Städte im Umkreis bieten wir eine eigene, lokale Betreuung mit entsprechender Marktkenntnis.", show_cta=False, map_id="einsatzgebiet-karte-region")}

<section class="section-white">
  <div class="container">
    <div class="section-head center">
      <h2>Warum ein regionaler Verwalter den Unterschied macht.</h2>
    </div>
    <div class="feature-grid" style="grid-template-columns:repeat(3,1fr);">
      {feature("bolt", "Schnell vor Ort", "Bei akuten Schäden oder Übergaben sind wir in Minuten am Objekt: nicht am Telefon in einer anderen Stadt.")}
      {feature("handshake", "Regionales Netzwerk", "Handwerker, Dienstleister und Behördenkontakte, die wir seit Jahren kennen und deren Qualität wir einschätzen können.")}
      {feature("chart", "Marktkenntnis", "Wir wissen, welche Miete in Gonsenheim realistisch ist und was ein Käufer in Weisenau zahlt: aus eigener Verwaltungspraxis.")}
    </div>
    <div style="text-align:center;margin-top:36px;">
      <a href="{prefix}leistungen/index.html" class="btn btn-outline-navy">Alle Leistungen ansehen</a>
    </div>
  </div>
</section>

{cta_banner(prefix)}
'''
    write("region.html", page(
        "Einzugsgebiet Mainz, Wiesbaden & Rhein-Main | HEINAND",
        "Unser Einzugsgebiet: Mainz und 20 km Umkreis, Wiesbaden, Ingelheim, Rüsselsheim, Nieder-Olm u.v.m. Karte & alle Standorte im Überblick.",
        prefix, "region", body, relpath="region.html", extra_css=LEAFLET_CDN
    ))

build_region()
print("region done")

# ==========================================================================
# STANDORTE: lokale Landingpages (SEO: "Hausverwaltung <Ort>")
# ==========================================================================

def build_standort(loc):
    prefix = "../"
    name = loc["name"]
    slug = loc["slug"]
    dist = loc["distance"]
    blurb = loc["blurb"]
    others = [l for l in TIER1_LOCATIONS if l["slug"] != slug][:3]
    others_html = "".join(f'''<a href="{o['slug']}.html" class="card">
  {icon("pin")}
  <h3>Hausverwaltung {o['name']}</h3>
  <p>{o['blurb']}</p>
  <span class="card-link">Mehr erfahren <span aria-hidden="true">&#8594;</span></span>
</a>''' for o in others)
    services_html = "".join(
        f'<div class="card">{icon(SERVICE_ICONS.get(href, "check"))}<h3>{sname}</h3><p>{sdesc}</p><a href="{prefix}{href}" class="card-link">Mehr erfahren <span aria-hidden="true">&#8594;</span></a></div>'
        for sname, href, sdesc in ALL_SERVICES
    )
    standort_faq = [
        (f"Verwaltet HEINAND Immobilien auch in {name}?", f"Ja: {name} liegt ca. {dist} km von unserem Sitz in Mainz entfernt und gehört zu unserem festen Einzugsgebiet. Wir betreuen dort Mietobjekte, Eigentumswohnungen und Eigentümergemeinschaften mit derselben digitalen Struktur wie in Mainz."),
        ("Wie schnell sind Sie bei einem Schaden vor Ort?", f"Akute Schäden behandeln wir sofort, bei dringenden Anliegen sind wir sehr zeitnah zur Stelle. Durch unser regionales Handwerkernetzwerk sind wir auch in {name} schnell handlungsfähig."),
        (f"Was kostet eine Hausverwaltung in {name}?", "Das hängt von Objektgröße und Leistungsumfang ab. Im kostenlosen Erstgespräch lernen wir uns erst kennen und besprechen Ihre Situation, danach machen wir ein transparentes Festangebot: ohne versteckte Zusatzkosten."),
        (f"Übernehmen Sie auch die WEG-Verwaltung in {name}?", f"Ja, wir führen Eigentümerversammlungen für Gemeinschaften in {name} durch, ordnungsgemäß einberufen, protokolliert und mit rechtssicherer Beschlussfassung, auf Wunsch auch hybrid mit Online-Teilnahme."),
        (f"Betreuen Sie auch einzelne vermietete Eigentumswohnungen in {name}?", f"Ja, über die Sondereigentumsverwaltung übernehmen wir für Eigentümer in {name} den kompletten Mieterkontakt sowie die Schnittstelle zur jeweiligen WEG-Verwaltung, ideal für Kapitalanleger, die nicht selbst vor Ort sind."),
        (f"Wie schnell kann ich in {name} einen Verwalter wechseln?", f"Für Eigentümergemeinschaften in {name} genügt seit der WEG-Reform ein Mehrheitsbeschluss der Eigentümerversammlung. Die eigentliche Übergabe, Unterlagen, Konten und laufende Vorgänge, organisieren wir. Von der ersten Anfrage bis zur laufenden Betreuung dauert das in der Regel sechs bis zehn Wochen."),
        (f"Kann ich in {name} auch nur eine kostenlose Immobilienbewertung anfragen?", f"Ja, auch ohne laufenden Verwaltungsvertrag. Nennen Sie uns die Eckdaten Ihrer Immobilie in {name}, Sie erhalten eine fundierte Einschätzung auf Basis echter regionaler Marktdaten."),
    ]
    body = f'''
<section class="hero hero-page">
  <div class="container hero-inner">
    <span class="eyebrow">Hausverwaltung {name}&nbsp;· ca. {dist}&nbsp;km von Mainz</span>
    <h1>Hausverwaltung in {name}: digital, transparent, persönlich vor Ort.</h1>
    <p class="hero-lead">{blurb} Als Hausverwaltung aus Mainz betreuen wir Eigentümer, Kapitalanleger und Eigentümergemeinschaften in {name} mit derselben digitalen Struktur und kurzen Reaktionszeiten wie in unserer Heimatstadt.</p>
    <div class="hero-cta">
      <a href="{prefix}kontakt.html" class="btn btn-primary">Kostenloses Erstgespräch <span aria-hidden="true">&#8594;</span></a>
      <a href="{PHONE_TEL}" class="btn btn-outline">{PHONE}</a>
    </div>
    <div class="hero-stats">
      <span>ca. {dist} km von Mainz entfernt</span>
      <span>Regionales Handwerkernetzwerk</span>
      <span>100&nbsp;% digitale Vorgangsverwaltung</span>
    </div>
  </div>
</section>

<section class="section-cream">
  <div class="container">
    <div class="section-head center">
      <span class="eyebrow">Leistungen in {name}</span>
      <h2>Verwaltung, Werterhalt und Verkauf: auch in {name}.</h2>
      <p style="margin-top:16px;color:#5b6472;">Alle HEINAND-Leistungen stehen Eigentümern in {name} in vollem Umfang zur Verfügung: von der laufenden Mietverwaltung bis zum Immobilienverkauf.</p>
    </div>
    <div class="cards-grid">{services_html}</div>
  </div>
</section>

<section class="section-white">
  <div class="container two-col">
    <div>
      <span class="eyebrow">Warum HEINAND in {name}</span>
      <h2 style="margin-top:10px;">Regionale Nähe trifft digitale Struktur.</h2>
      <ul class="process-list" style="margin-top:24px;">
        <li>{icon("pin")}<span><b>Kurze Wege:</b> ca. {dist} km von unserem Sitz in Mainz: schnelle Vor-Ort-Termine und Objektbegehungen in {name}.</span></li>
        <li>{icon("bolt")}<span><b>Schnelle Reaktion:</b> Schadensmeldungen aus {name} werden priorisiert und zeitnah über unser Handwerkernetzwerk gelöst.</span></li>
        <li>{icon("chart")}<span><b>Digitale Vorgangsverwaltung:</b> Sie sehen jederzeit, was mit Ihrer Immobilie in {name} passiert.</span></li>
        <li>{icon("handshake")}<span><b>Persönlicher Kontakt:</b> Ein fester Ansprechpartner, kein anonymes Callcenter.</span></li>
      </ul>
    </div>
    <div class="form-card">
      <span class="eyebrow">Kostenlos &amp; unverbindlich</span>
      <h3 style="margin-top:10px;margin-bottom:6px;">Erstgespräch für Ihre Immobilie in {name}</h3>
      <p style="color:#5b6472;font-size:14px;margin-bottom:6px;">Kurze Objektbeschreibung genügt: wir melden uns schnell mit einer ersten Einschätzung.</p>
      <form data-contact-form data-form-name="Erstgespräch {name}">
        <input type="text" name="_gotcha" class="hp" tabindex="-1" autocomplete="off">
        <div class="form-grid">
          {select_field("Objektart", ["Einzelne Wohnung(en)", "Mehrfamilienhaus", "WEG / Eigentümergemeinschaft", "Sonstiges"])}
          {text_field("Adresse / Stadtteil in " + name, "", True)}
        </div>
        <div class="form-grid">
          {text_field("Vorname", "", True)}
          {text_field("Nachname", "", True)}
        </div>
        <div class="form-grid">
          {text_field("Telefonnummer", "", True)}
          {text_field("E-Mail", "", True)}
        </div>
        <button type="submit" class="btn btn-primary form-submit">Erstgespräch anfragen</button>
        <p class="form-note">Kostenlos und unverbindlich. Mit dem Absenden erklären Sie sich mit der Verarbeitung Ihrer Daten einverstanden (<a href="{prefix}datenschutz.html">Datenschutz</a>).</p>
      </form>
    </div>
  </div>
</section>

<section class="section-cream">
  <div class="container">
    <div class="section-head center">
      <span class="eyebrow">Häufige Fragen</span>
      <h2>Hausverwaltung {name}: kurz erklärt.</h2>
    </div>
    <div class="faq">
      {"".join(faq_item(q, a) for q, a in standort_faq)}
    </div>
  </div>
</section>

<section class="section-white">
  <div class="container">
    <div class="section-head">
      <h2 style="font-size:26px;">Weitere Standorte</h2>
    </div>
    <div class="cards-grid">{others_html}</div>
  </div>
</section>

{cta_banner(prefix, f"Eigentum in {name} sollte kein zweiter Job sein.", f"Im kostenlosen Erstgespräch lernen wir uns kennen und besprechen Ihre Situation in {name}, danach zeigen wir Ihnen, wie eine strukturierte Verwaltung aussieht.")}
'''
    write(f"standorte/{slug}.html", page(
        f"Hausverwaltung {name} | HEINAND Immobilien",
        f"Hausverwaltung in {name} (ca. {dist} km von Mainz): Miet- & WEG-Verwaltung, Verkauf. Digital, schnell, persönlich. Jetzt kostenlos anfragen.",
        prefix, "region", body, relpath=f"standorte/{slug}.html", extra_css=faq_jsonld(standort_faq)
    ))

def build_standorte():
    for loc in TIER1_LOCATIONS:
        build_standort(loc)

build_standorte()
print("standorte done")

# ==========================================================================
# ÜBER UNS
# ==========================================================================

def build_ueber_uns():
    prefix = ""
    body = f'''
<section class="hero hero-page">
  <div class="container hero-inner">
    <span class="eyebrow">Über HEINAND Immobilien</span>
    <h1>Eigentum sollte kein zweiter Job sein: dafür arbeiten wir.</h1>
    <p class="hero-lead">Seit 7 Jahren verwalten wir Immobilien in Mainz und dem Rhein-Main-Gebiet. Was uns antreibt: Verwaltung, bei der Eigentümer wissen, was passiert, und sich um nichts kümmern müssen.</p>
  </div>
</section>

<section class="section-white">
  <div class="container founder-grid">
    <div class="founder-photo">
      <img src="{prefix}assets/team/philipp-hartung.jpg" alt="Philipp Hartung, Geschäftsführer von HEINAND Immobilien" width="843" height="1264" loading="lazy">
      <div class="founder-photo-caption">
        <strong>Philipp Hartung</strong>
        <span>Geschäftsführer</span>
      </div>
    </div>
    <div class="founder-text">
      <span class="eyebrow">Warum ich HEINAND gegründet habe</span>
      <h2>Ein Ansprechpartner, der erreichbar ist und hält, was er verspricht.</h2>
      <p>Ich bin Philipp Hartung, gebürtiger Mainzer und seit sieben Jahren in der Immobilienverwaltung. Ich halte die Erlaubnis nach § 34c als Verwalter und als Makler und bilde mich laufend weiter, um fachlich auf dem aktuellen Stand zu bleiben.</p>
      <p>Den Anstoß zur Gründung gab meine eigene Erfahrung. Ich besitze selbst Immobilien und habe erlebt, wie schwer Hausverwaltungen oft zu erreichen sind. Viele arbeiten noch mit alteingesessenen Systemen, die heute vor allem eins kosten: Zeit und Aufwand, den längst eine Automatisierung übernehmen kann. Genau da setze ich an. Erreichbarkeit und schnelle Bearbeitung sind für mich kein Extra, sondern der Service, den Eigentümer für ihr Honorar erwarten dürfen. Ich möchte der verlässlich erreichbare Dienstleister sein, der hält, was er verspricht.</p>
      <p>Hausverwaltung neu denken heißt für mich, Prozesse an die heutige Zeit anzupassen. Der Markt verändert sich ständig, und eine Verwaltung muss sich mitverändern. Digital, wo es den meisten Eigentümern längst vertraut ist, und weiterhin klassisch per Post für alle, die das lieber mögen. So biete ich einen Service aus einer Hand: Verwaltung, Werterhalt und im Bedarfsfall den Verkauf, mit einem festen Ansprechpartner.</p>
      <p>Der Name HEINAND ist kein Zufall. Er entstand aus den Vornamen meiner beiden Großväter, Heinz und Ferdinand, die zugleich mein zweiter und dritter Vorname sind. Beide standen für Verlässlichkeit und Handschlagmentalität, ein Mann, ein Wort. Was sie angefangen haben, haben sie zu Ende gebracht. Diese Haltung trägt mein Unternehmen im Namen und in allem, was ich tue.</p>
    </div>
  </div>
</section>

<section class="section-cream">
  <div class="container">
    <div class="stats-grid" style="margin:0;">
      <div class="stat"><div class="num">7+</div><div class="label">Jahre Verwaltungserfahrung</div></div>
      <div class="stat"><div class="num">35&nbsp;km</div><div class="label">Radius rund um Mainz</div></div>
      <div class="stat"><div class="num">3</div><div class="label">Prioritätsstufen je Schadensfall</div></div>
      <div class="stat"><div class="num">100&nbsp;%</div><div class="label">digitale Vorgangsverwaltung</div></div>
    </div>
  </div>
</section>

<section class="section-white">
  <div class="container">
    <div class="section-head center">
      <span class="eyebrow">Unsere Philosophie</span>
      <h2>Immobilienverwaltung mit Verantwortung, Nähe und Weitblick.</h2>
    </div>
    <div class="prose-block">
      <p>Eine Immobilie ist weit mehr als nur ein Gebäude. Sie ist ein Zuhause, eine Altersvorsorge, eine Investition und häufig das Ergebnis jahrelanger Arbeit. Genau deshalb verdient sie eine Verwaltung, die nicht nur Zahlen, Verträge und Fristen im Blick behält, sondern auch die Menschen dahinter versteht.</p>
      <p>Bei HEINAND Immobilien verbinden wir persönliche Betreuung mit modernen, digitalen Strukturen. Unser Anspruch ist es, Immobilienverwaltung transparent, zuverlässig und zeitgemäß zu gestalten: ohne anonyme Abläufe, unnötige Bürokratie oder das Gefühl, als Eigentümer nicht gehört zu werden.</p>
      <p>Wir wissen aus eigener Erfahrung, welche Verantwortung mit Immobilieneigentum verbunden ist. Als Eigentümer von Immobilien kennen wir die Fragen, Sorgen und Entscheidungen, die im Alltag entstehen: Sind die Kosten nachvollziehbar? Wird der Wert der Immobilie langfristig erhalten? Werden Probleme rechtzeitig erkannt? Ist im entscheidenden Moment ein verlässlicher Ansprechpartner erreichbar? Diese Perspektive prägt unsere tägliche Arbeit.</p>
      <p>Wir betrachten jede Immobilie so, als wäre sie unsere eigene. Das bedeutet für uns, verantwortungsvoll mit Geldern umzugehen, Entscheidungen wirtschaftlich abzuwägen und gleichzeitig den langfristigen Zustand sowie die Entwicklung der Immobilie im Blick zu behalten.</p>

      <h3>Persönlich erreichbar. Digital organisiert.</h3>
      <p>Moderne Immobilienverwaltung muss heute effizient, transparent und flexibel sein. Deshalb setzen wir auf digitale Prozesse, aktuelle Arbeitsweisen und klare Kommunikation. Dokumente, Vorgänge und wichtige Informationen werden strukturiert bearbeitet, sodass Entscheidungen nachvollziehbar bleiben und Anliegen nicht verloren gehen.</p>
      <p>Digitalisierung bedeutet für uns jedoch nicht, den persönlichen Kontakt zu ersetzen. Im Gegenteil: Moderne Systeme schaffen die nötige Zeit, um sich intensiver um die Immobilie und die Anliegen unserer Kunden kümmern zu können.</p>
      <p>Bei uns gibt es keine Verwaltung nach Schema F. Jede Immobilie, jede Eigentümergemeinschaft und jeder Eigentümer bringt individuelle Anforderungen mit. Wir hören zu, analysieren die Situation und entwickeln Lösungen, die zum Objekt und zu den Menschen passen.</p>

      <h3>Vertrauen entsteht durch Transparenz.</h3>
      <p>Eine gute Zusammenarbeit beginnt mit offener Kommunikation. Deshalb legen wir großen Wert auf verständliche Abrechnungen, nachvollziehbare Entscheidungen und klare Aussagen. Probleme werden nicht verschoben oder beschönigt, sondern frühzeitig angesprochen und lösungsorientiert bearbeitet.</p>
      <p>Unser Ziel ist eine Zusammenarbeit, bei der Eigentümer jederzeit wissen, dass ihre Immobilie fachlich kompetent, wirtschaftlich sinnvoll und mit persönlichem Engagement betreut wird.</p>
      <p>Wir möchten nicht nur verwalten. Wir möchten entlasten, Werte erhalten und gemeinsam mit unseren Kunden die Zukunft ihrer Immobilien gestalten.</p>
      <p class="prose-lead-out"><strong>HEINAND Immobilien steht für eine moderne Immobilienverwaltung, die digital denkt, persönlich handelt und Verantwortung übernimmt.</strong></p>
    </div>
  </div>
</section>

<section class="section-cream">
  <div class="container">
    <div class="section-head center">
      <span class="eyebrow">Unsere Haltung</span>
      <h2>Vertrauen entsteht durch klare Prozesse, nicht durch Versprechen.</h2>
    </div>
    <div style="max-width:820px;margin-bottom:20px;">
      <p style="color:#5b6472;margin-bottom:16px;">Viele Eigentümer haben Verwaltung als Blackbox erlebt: Anrufe, die ins Leere laufen. Abrechnungen, die niemand versteht. Reparaturen, die Monate dauern. Genau deshalb gibt es HEINAND.</p>
      <p style="color:#5b6472;margin-bottom:16px;">Wir haben Verwaltung von Grund auf strukturiert aufgebaut: Jede Meldung wird erfasst und priorisiert, jeder Vorgang dokumentiert, jede Abrechnung nachvollziehbar aufbereitet. Dazu ein regionales Netzwerk aus Handwerkern und Dienstleistern, mit denen wir seit Jahren arbeiten.</p>
      <p style="color:#5b6472;">Das Ergebnis: Eigentümer, die ihre Immobilie wieder als Vermögenswert erleben, und nicht als zweiten Job.</p>
    </div>
    <div class="feature-grid" style="margin-top:48px;">
      {feature("bolt", "Digital", "Wir arbeiten vollständig digital: Anliegen kommen online rein, Vorgänge laufen im System. So sind wir bei jedem Objekt auf dem aktuellen Stand, und klären schnell statt zu suchen.")}
      {feature("check", "Strukturiert", "Jeder Vorgang folgt einem klaren Prozess: aufgenommen, priorisiert, erledigt, dokumentiert. Nichts bleibt liegen, nichts geht verloren.")}
      {feature("chart", "Transparent", "Digitale Vorgangsverwaltung und regelmäßiges Reporting: Sie wissen jederzeit, was mit Ihrer Immobilie passiert und was es kostet.")}
      {feature("pin", "Regional", "Wir verwalten nur, wo wir schnell vor Ort sind: in Mainz und Umgebung. Das ist keine Einschränkung, sondern unser Qualitätsversprechen.")}
    </div>
  </div>
</section>

<section class="section-cream">
  <div class="container">
    <div class="section-head center">
      <span class="eyebrow">Warum wir mehr kosten als der Durchschnitt</span>
      <h2>Unsere Vergütung liegt über dem Marktdurchschnitt: aus gutem Grund.</h2>
    </div>
    <div class="prose-block">
      <p>Die Verwaltergebühr für WEG-Verwaltung bewegt sich 2026 typischerweise zwischen 22 und 45 € netto je Einheit und Monat, kleine Objekte und Ballungsräume liegen deutlich darüber. Wer am unteren Rand dieser Spanne anbietet, muss die Kalkulation über die Menge retten: mehr Einheiten je Mitarbeiter, weniger Zeit je Vorgang. Die Folge ist kein Charakterfehler der Branche, sondern schlichte Arithmetik: Die Erreichbarkeit leidet, Abrechnungen verspäten sich, und aus kleinen Schäden werden große, weil niemand rechtzeitig hinschaut. Der Preis, den eine Gemeinschaft am Anfang spart, taucht später an anderer Stelle wieder auf, nur größer.</p>

      <h3>Unser Ansatz: erst automatisieren, dann Menschen dort einsetzen, wo sie zählen</h3>
      <p>Rechnungseingang und Belegerfassung, Zahlungsverkehr und Bankabgleich, Dokumentenablage, Beschlusssammlung, Versammlungsorganisation und Fristenüberwachung sind bei uns durchgängig digitalisiert und weitgehend automatisiert. Diese Arbeiten erzeugen keinen Wert für Sie, sie müssen nur korrekt und pünktlich passieren, und genau dafür ist Software besser geeignet als ein Mensch. Der Effekt ist nicht, dass wir weniger arbeiten, sondern dass unsere Arbeitszeit dort ankommt, wo sie zählt: bei Ihrem Objekt, bei Ihren Handwerkern, bei Ihrem Anruf.</p>
      <p>Dazu betreuen wir bewusst weniger Einheiten je Mitarbeiter, als es der Markt zulässt, und wachsen nur so schnell, wie wir Kapazität aufbauen. Ein Mandat, das wir nicht in zugesagter Qualität betreuen könnten, nehmen wir nicht an. Unsere Buchhaltung ist zudem zu jedem Zeitpunkt auf dem aktuellen Stand: Wir können jederzeit belastbar Auskunft über die Liquidität Ihrer Gemeinschaft geben, und die Jahresabrechnung ist kein Kraftakt, sondern ein Abschluss. Und weil Handwerkerleistungen kosten, was sie kosten, kalkulieren wir Hausgeld und Erhaltungsrücklage realistisch statt beschlussfreundlich und bezahlen marktgerecht, damit unsere Handwerker auch wirklich kommen.</p>

      <h3>Was wir daraus verbindlich zusagen</h3>
      <div class="standard-table-wrap">
        <table class="standard-table">
          <thead>
            <tr><th>Leistung</th><th>Unser Standard</th><th>Marktüblich</th></tr>
          </thead>
          <tbody>
            <tr><td>Jahresabrechnung</td><td>Spätestens 6 Monate nach Ende des Wirtschaftsjahres</td><td>Häufig 9 bis 18 Monate. Das WEG-Gesetz nennt keine ausdrückliche Frist, nur eine „angemessene".</td></tr>
            <tr><td>Eigentümerversammlung</td><td>Einberufung zeitnah nach Fertigstellung der Jahresabrechnung</td><td>Gesetzlich nur „mindestens einmal im Jahr" (§ 24 Abs. 1 WEG)</td></tr>
            <tr><td>Buchhaltung</td><td>Tagesaktuell gebucht: wir sind jederzeit auskunftsfähig</td><td>Stapelverarbeitung, belastbare Zahlen oft erst zum Jahresabschluss</td></tr>
            <tr><td>Telefonische Erreichbarkeit</td><td>Mo-Do 9-16 Uhr, Fr 9-12 Uhr, persönlich mit festem Ansprechpartner</td><td>Enge Sprechzeiten, Anrufbeantworter, Rückruf ungewiss</td></tr>
            <tr><td>Schriftliche Anfragen</td><td>Schnelle, persönliche Rückmeldung statt automatisierter Warteschleife</td><td>Unverbindlich</td></tr>
            <tr><td>Schadensmeldung</td><td>Online-Meldung in 2 Minuten, Aufnahme am selben Werktag, Priorisierung in akut, dringend oder regulär</td><td>Bearbeitung nach freier Kapazität</td></tr>
            <tr><td>Objektbegehung</td><td>Einmal jährlich dokumentiert mit Maßnahmen- und Budgetplan, zusätzlich anlassbezogen</td><td>Meist nur anlassbezogen, also erst nach dem Schaden</td></tr>
          </tbody>
        </table>
      </div>

      <h3>Die Rechnung, die selten aufgemacht wird</h3>
      <p>Die Verwaltergebühr ist der am leichtesten vergleichbare und zugleich kleinste Kostenblock einer Eigentümergemeinschaft. Verglichen wird sie trotzdem am härtesten. Ein Beispiel, was auf der anderen Seite steht:</p>
      <div class="value-stats">
        <div class="value-stat"><div class="num">+144 €</div><div class="label">Mehrpreis je Einheit und Jahr gegenüber einem Billiganbieter (Annahme: 12 € netto je Einheit/Monat)</div></div>
        <div class="value-stat"><div class="num">+2.880 €</div><div class="label">Bei einer Gemeinschaft mit 20 Einheiten pro Jahr</div></div>
        <div class="value-stat highlight"><div class="num">15.000 €+</div><div class="label">Kosten eines einzigen zu spät erkannten Wasserschadens im Dachbereich</div></div>
        <div class="value-stat highlight"><div class="num">oft fünfstellig</div><div class="label">Sonderumlage wegen zu niedrig kalkulierter Rücklage</div></div>
      </div>
      <p style="margin-top:24px;">Die Verwaltergebühr ist der kleinste Posten, und der mit dem größten Hebel. Unsere Vergütung liegt, abhängig von Objektgröße, Lage, Einheitenzahl und Aufwand, zwischen 27 und 55 € netto je Einheit und Monat. Wir kalkulieren jedes Objekt einzeln, weil pauschale Preise entweder den kleinen Gemeinschaften schaden oder uns. Was Sie nicht bekommen, ist ein Kampfpreis, der später über Sondervergütungen wieder eingesammelt wird.</p>

      <h3>Für Kapitalanleger und Vermieter</h3>
      <p>In der Sondereigentumsverwaltung wirkt dasselbe Prinzip direkt auf Ihre Rendite. Tagesaktuelle Mietbuchhaltung heißt: Ein Zahlungsrückstand fällt in Tagen auf, nicht in Monaten, und das Mahnwesen läuft, bevor daraus ein Räumungsverfahren wird. Betriebskostenabrechnungen erstellen wir innerhalb der zwölfmonatigen Ausschlussfrist des § 556 Abs. 3 BGB, wer sie reißt, kann Nachforderungen endgültig nicht mehr geltend machen.</p>

      <p class="prose-lead-out"><strong>Qualität in der Verwaltung ist kein Versprechen, sondern eine Kalkulationsfrage.</strong> Wer eine Verwaltung nach dem niedrigsten Preis auswählt, kauft eine Kalkulation, die Erreichbarkeit, Pünktlichkeit und Vorausschau nicht enthalten kann. Wir haben uns bewusst anders aufgestellt: automatisierte Administration, begrenzte Auslastung, tagesaktuelle Zahlen, marktgerechte Preise.</p>
      <p style="text-align:center;margin-top:8px;">
        <a href="{prefix}assets/downloads/whitepaper-hausverwaltung.pdf" class="btn btn-outline-navy" target="_blank" rel="noopener">Positionspapier als PDF herunterladen <span aria-hidden="true">&#8595;</span></a>
      </p>
    </div>
  </div>
</section>

{cta_banner(prefix, "Lernen Sie uns kennen: im kostenlosen Erstgespräch.", "Im kostenlosen Erstgespräch zeigen wir Ihnen konkret, wie die Betreuung Ihres Objekts bei uns aussehen würde: mit Prozessen, digitaler Vorgangsverwaltung und transparenter Kostenstruktur.")}
'''
    person_schema = person_jsonld(
        "Philipp Hartung", "Geschäftsführer",
        "Geschäftsführer von HEINAND Immobilien in Mainz, Erlaubnisinhaber nach § 34c GewO als Immobilienmakler und Wohnimmobilienverwalter.",
        f"{DOMAIN}/assets/team/philipp-hartung.jpg",
        credential="Erlaubnis nach § 34c GewO (Immobilienmakler und Wohnimmobilienverwalter)",
    )
    write("ueber-uns.html", page(
        "Über uns: Hausverwaltung Mainz & Rhein-Main | HEINAND",
        "7 Jahre Erfahrung in der Immobilienverwaltung in Mainz, Wiesbaden und im 20-km-Umkreis. Digitale Prozesse, schnelle Klärung, volle Transparenz.",
        prefix, "ueber-uns", body, relpath="ueber-uns.html", extra_css=person_schema
    ))

build_ueber_uns()
print("ueber-uns done")

# ==========================================================================
# KONTAKT
# ==========================================================================

def build_kontakt():
    prefix = ""
    body = f'''
<section class="hero hero-page">
  <div class="container hero-inner">
    <span class="eyebrow">Kontakt</span>
    <h1>Lassen Sie uns über Ihre Immobilie sprechen: kostenlos und unverbindlich.</h1>
    <p class="hero-lead">Schreiben Sie uns eine Nachricht oder buchen Sie direkt einen Termin für Ihr kostenloses Erstgespräch: telefonisch oder per Video.</p>
    <div class="heini-inline-cta">
      <p><strong style="color:#fff;">Schnelle Frage vorab?</strong> Heini, unser digitaler Assistent, beantwortet sie sofort und zeigt Ihnen die passende Leistung.</p>
      <a href="#" class="btn btn-outline" data-open-heini>Frag den Heini <span aria-hidden="true">&#8594;</span></a>
    </div>
    <div class="topic-switch" role="group" aria-label="Thema wählen">
      <button type="button" class="topic-btn" data-topic="verwaltung">Hausverwaltung</button>
      <button type="button" class="topic-btn" data-topic="verkauf">Verkauf &amp; Bewertung</button>
    </div>
    <p class="topic-intro" data-topic-intro="verwaltung" hidden>Sie möchten Ihre Immobilie in professionelle Verwaltung geben oder die Verwaltung wechseln? Wählen Sie unten „Mietverwaltung“, „WEG-Verwaltung“ oder „Sondereigentumsverwaltung“ als Anliegen, dann landet Ihre Anfrage direkt bei der richtigen Ansprechperson.</p>
    <p class="topic-intro" data-topic-intro="verkauf" hidden>Sie denken über einen Verkauf nach oder möchten den Wert Ihrer Immobilie kennen? Wählen Sie unten „Immobilie verkaufen“ oder „Immobilie bewerten lassen“ als Anliegen, dann besprechen wir im Erstgespräch gezielt Ihre Verkaufspläne.</p>
  </div>
</section>

<section class="section-white">
  <div class="container two-col">
    <div id="termin" class="form-card contact-tabs">
      <div class="tab-switch" role="tablist">
        <button type="button" class="tab-btn active" data-tab="booking" role="tab" aria-selected="true">
          {contact_icon("clock")}
          <span class="tab-btn-label"><strong>Termin buchen</strong><span>Freien Slot direkt wählen</span></span>
        </button>
        <button type="button" class="tab-btn" data-tab="message" role="tab" aria-selected="false">
          {contact_icon("mail")}
          <span class="tab-btn-label"><strong>Nachricht senden</strong><span>Wir melden uns bei Ihnen</span></span>
        </button>
      </div>

      <div class="tab-panel active" data-tab-panel="booking">
        <p style="color:#5b6472;font-size:14px;margin-bottom:16px;">Buchen Sie direkt einen passenden Termin für Ihr kostenloses Erstgespräch. Im Kalender wählen Sie zwischen einem Telefontermin oder einem Videocall und sehen sofort, welche Zeiten frei sind. Die Buchung wird umgehend bestätigt. Einen persönlichen Termin vor Ort sprechen wir bei Bedarf individuell ab.</p>
        <div id="cal-heinand-inline" class="cal-embed"></div>
      </div>

      <div class="tab-panel" data-tab-panel="message">
        <form data-contact-form data-form-name="Kontaktformular">
          <input type="text" name="_gotcha" class="hp" tabindex="-1" autocomplete="off">
          <div class="form-grid">
            {text_field("Vorname", "", True)}
            {text_field("Nachname", "", True)}
          </div>
          <div class="form-grid">
            {text_field("Telefonnummer", "", True)}
            {text_field("E-Mail", "", True)}
          </div>
          <div class="form-grid">
            {select_field("Ihr Anliegen", ["Mietverwaltung anfragen", "WEG-Verwaltung anfragen", "Sondereigentumsverwaltung", "Immobilie verkaufen", "Immobilie bewerten lassen", "Sonstiges Anliegen"])}
          </div>
          <div class="form-field full">
            <label>Ihre Nachricht *</label>
            <textarea rows="5" required></textarea>
          </div>
          <button type="submit" class="btn btn-primary form-submit">Nachricht senden</button>
          <p class="form-note">Mit dem Absenden erklären Sie sich mit der Verarbeitung Ihrer Daten zur Bearbeitung der Anfrage einverstanden. Details in der <a href="{prefix}datenschutz.html">Datenschutzerklärung</a>.</p>
        </form>
      </div>
    </div>
    <div>
      <span class="eyebrow">Direkt erreichen</span>
      <div class="contact-info-list" style="margin-top:20px;">
        <div class="contact-info-item">{contact_icon("phone")}<div><strong>{PHONE}</strong><span>Mo-Do 9-16 Uhr, Fr 9-12 Uhr</span></div></div>
        <div class="contact-info-item">{contact_icon("mail")}<div><strong>{EMAIL}</strong><span>Schnelle Antwort</span></div></div>
        <div class="contact-info-item">{contact_icon("pin")}<div><strong>Menimaneweg 4, 55130 Mainz</strong></div></div>
      </div>
      <span class="eyebrow">So läuft das Erstgespräch</span>
      <ol class="process-list" style="margin-top:16px;list-style:none;padding:0;">
        <li><span class="step-num" style="font-size:20px;margin-right:8px;">1.</span><span><b>Kennenlernen:</b> Telefonisch oder per Video sprechen wir über Ihre Ziele, Ihr Anliegen und Ihre aktuelle Situation.</span></li>
        <li><span class="step-num" style="font-size:20px;margin-right:8px;">2.</span><span><b>Gemeinsame Einschätzung:</b> Passt es für beide Seiten, besprechen wir die nächsten Schritte, zum Beispiel eine Objektbegehung.</span></li>
        <li><span class="step-num" style="font-size:20px;margin-right:8px;">3.</span><span><b>Transparentes Angebot:</b> Sie erhalten im Anschluss einen konkreten Vorschlag: ohne Verpflichtung.</span></li>
      </ol>
    </div>
  </div>
</section>

<script type="text/javascript">
  (function (C, A, L) {{
    let p = function (a, ar) {{ a.q.push(ar); }};
    let d = C.document;
    C.Cal = C.Cal || function () {{
      let cal = C.Cal;
      let ar = arguments;
      if (!cal.loaded) {{
        cal.ns = {{}};
        cal.q = cal.q || [];
        d.head.appendChild(d.createElement("script")).src = A;
        cal.loaded = true;
      }}
      if (ar[0] === L) {{
        const api = function () {{ p(api, arguments); }};
        const namespace = ar[1];
        api.q = api.q || [];
        if (typeof namespace === "string") {{
          cal.ns[namespace] = cal.ns[namespace] || api;
          p(cal.ns[namespace], ar);
          p(cal, ["initNamespace", namespace]);
        }} else p(cal, ar);
        return;
      }}
      p(cal, ar);
    }};
  }})(window, "https://app.cal.com/embed/embed.js", "init");

  Cal("init", "heinand-termin", {{origin: "https://cal.com"}});

  Cal.ns["heinand-termin"]("inline", {{
    elementOrSelector: "#cal-heinand-inline",
    calLink: "heinand-immobilien",
    layout: "month_view",
  }});

  Cal.ns["heinand-termin"]("ui", {{
    theme: "light",
    hideEventTypeDetails: false,
    layout: "month_view",
    styles: {{ branding: {{ brandColor: "#0f3063" }} }},
  }});
</script>
'''
    write("kontakt.html", page(
        "Kontakt: Erstgespräch vereinbaren | HEINAND",
        "Kontaktieren Sie HEINAND Immobilien in Mainz: kostenloses Erstgespräch zu Verwaltung oder Verkauf. Wir melden uns schnell zurück.",
        prefix, "kontakt", body, relpath="kontakt.html"
    ))

build_kontakt()
print("kontakt done")

# ==========================================================================
# SCHADENSMELDUNG
# ==========================================================================

def build_schadensmeldung():
    prefix = ""
    body = f'''
<section class="hero hero-page">
  <div class="container hero-inner">
    <span class="eyebrow">Schadensmeldung</span>
    <h1>Schaden melden: in zwei Minuten erledigt.</h1>
    <p class="hero-lead">Damit wir schnell und richtig reagieren können: Wählen Sie die passende Schadensart, wir stufen die Dringlichkeit automatisch ein, den Rest übernehmen wir.</p>
    <div class="heini-inline-cta">
      <p><strong style="color:#fff;">Unsicher, was jetzt zu tun ist?</strong> Heini, unser digitaler Assistent, gibt Ihnen erste Tipps und hilft beim Ausfüllen.</p>
      <a href="kontakt.html" class="btn btn-primary" data-open-heini data-heini-ask="Ich habe einen Schaden und möchte wissen, was ich jetzt tun soll.">Frag den Heini <span aria-hidden="true">&#8594;</span></a>
    </div>
  </div>
</section>

<section class="section-white">
  <div class="container" style="max-width:780px;">
    <form class="form-card" data-contact-form data-form-name="Schadensmeldung">
      <input type="text" name="_gotcha" class="hp" tabindex="-1" autocomplete="off">
      <div class="form-step-label" style="margin-top:0;">1. Um welche Art von Schaden handelt es sich?</div>

      <div class="form-field">
        <label>Schadensart *</label>
        <select id="schadensart" name="schadensart" required>
          <option value="" disabled selected>Bitte wählen …</option>
          <optgroup label="Akute Gefahr">
            <option data-priority="akut">Wasserschaden / Rohrbruch</option>
            <option data-priority="akut">Stromausfall (gesamte Wohnung/Gebäude)</option>
            <option data-priority="akut">Gasgeruch / Gasleck</option>
            <option data-priority="akut">Tür lässt sich nicht mehr verschließen / Einbruch</option>
            <option data-priority="akut">Brand- oder Rauchschaden</option>
            <option data-priority="akut">Sturmschaden mit akuter Gefährdung</option>
          </optgroup>
          <optgroup label="Dringend">
            <option data-priority="dringend">Heizungsausfall</option>
            <option data-priority="dringend">Undichtes Fenster</option>
            <option data-priority="dringend">Ausfall Warmwasser</option>
            <option data-priority="dringend">Feuchtigkeitsschaden / Wasserfleck an Decke oder Wand</option>
            <option data-priority="dringend">Verstopfter Abfluss mit Rückstau</option>
            <option data-priority="dringend">Defekte Wohnungs- oder Haustür (Schließmechanismus)</option>
            <option data-priority="dringend">Schädlingsbefall</option>
          </optgroup>
          <optgroup label="Regulär">
            <option data-priority="regulaer">Klemmende Tür</option>
            <option data-priority="regulaer">Tropfender Wasserhahn</option>
            <option data-priority="regulaer">Fenster schließt schwer</option>
            <option data-priority="regulaer">Defekter Lichtschalter oder Steckdose</option>
            <option data-priority="regulaer">Rollladen defekt</option>
            <option data-priority="regulaer">Klingel- oder Gegensprechanlage defekt</option>
            <option data-priority="regulaer">Kosmetischer Mangel (Wand, Boden, Anstrich)</option>
          </optgroup>
          <option value="sonstige" data-priority="unbekannt">Sonstiges (bitte unten beschreiben)</option>
        </select>
      </div>

      <div class="priority-indicator" id="priorityIndicator" hidden>
        <strong id="priorityTitle"></strong>
        <span class="desc" id="priorityDesc"></span>
        <span class="impact" id="priorityImpact"></span>
      </div>

      <div class="form-step-label">2. Wer meldet und wo?</div>
      <div class="form-grid">
        <div class="form-field">
          <label>Vorname *</label>
          <input type="text" placeholder="Max" required>
        </div>
        <div class="form-field">
          <label>Nachname *</label>
          <input type="text" placeholder="Mustermann" required>
        </div>
      </div>
      <div class="form-grid">
        <div class="form-field">
          <label>Telefonnummer *</label>
          <input type="tel" placeholder="Für Rückfragen" required>
        </div>
        <div class="form-field">
          <label>E-Mail *</label>
          <input type="email" placeholder="Für die Bestätigung" required>
        </div>
      </div>
      <div class="form-grid">
        <div class="form-field">
          <label>Objektadresse *</label>
          <input type="text" placeholder="Straße, Hausnummer, PLZ, Ort" required>
        </div>
        <div class="form-field">
          <label>Wohneinheit *</label>
          <input type="text" placeholder="z. B. 2. OG rechts, WE 4" required>
        </div>
      </div>

      <div class="form-step-label">3. Was ist passiert?</div>
      <div class="form-field">
        <label class="sr-only">Schadensbeschreibung</label>
        <textarea rows="5" placeholder="Beschreiben Sie den Schaden so konkret wie möglich: Was, wo, seit wann? Ist bereits etwas unternommen worden?" required></textarea>
      </div>

      <div class="form-step-label">4. Fotos hinzufügen (optional)</div>
      <div class="form-field">
        <label for="schadenFotos">Fotos vom Schaden</label>
        <input type="file" id="schadenFotos" accept="image/*" multiple>
        <span class="form-hint">Bis zu 5 Fotos (JPG/PNG): hilft uns, den Schaden vorab besser einzuschätzen.</span>
      </div>

      <button type="submit" class="btn btn-primary form-submit">Schaden melden</button>
    </form>
  </div>
</section>
'''
    write("schadensmeldung.html", page(
        "Schaden melden: Online-Schadensmeldung | HEINAND",
        "Schaden online melden bei HEINAND Immobilien: Schadensart auswählen, Dringlichkeit wird automatisch erkannt, schnelle, priorisierte Bearbeitung.",
        prefix, "", body, relpath="schadensmeldung.html"
    ))

build_schadensmeldung()
print("schadensmeldung done")

# ==========================================================================
# IMPRESSUM / DATENSCHUTZ
# ==========================================================================

def build_impressum():
    prefix = ""
    body = f'''
<section class="hero hero-page" style="padding-bottom:60px;">
  <div class="container hero-inner"><h1 style="font-size:38px;">Impressum</h1></div>
</section>
<section class="section-white">
  <div class="container legal">
    <h2>Angaben gemäß § 5 DDG</h2>
    <p>HEINAND Immobilien<br>Inhaber: Philipp Hartung (Einzelunternehmen)<br>Menimaneweg 4<br>55130 Mainz</p>

    <h2>Kontakt</h2>
    <p>Telefon: {PHONE}<br>E-Mail: {EMAIL}</p>

    <h2>Erlaubnis nach § 34c GewO</h2>
    <p>Gewerbeerlaubnis gemäß § 34c Gewerbeordnung (GewO) für folgende Tätigkeiten:</p>
    <ul>
      <li>Vermittlung des Abschlusses von Verträgen über Grundstücke, grundstücksgleiche Rechte, gewerbliche Räume und Wohnräume sowie Nachweis der Gelegenheit zu solchen Vertragsabschlüssen (§ 34c Abs. 1 Satz 1 Nr. 1 GewO, Immobilienmakler)</li>
      <li>Verwaltung des gemeinschaftlichen Eigentums von Wohnungseigentümern sowie von Mietverhältnissen über Wohnräume für Dritte (§ 34c Abs. 1 Satz 1 Nr. 4 GewO, Wohnimmobilienverwalter)</li>
    </ul>
    <p>Zuständige Erlaubnis- und Aufsichtsbehörde: Landeshauptstadt Mainz, Standes-, Rechts- und Ordnungsamt, Abteilung Öffentliche Sicherheit und Ordnung, Kaiserstraße 3-5, 55116 Mainz.</p>

    <h2>Berufshaftpflichtversicherung</h2>
    <p>Markel Insurance SE<br>Sophienstr. 26<br>80333 München<br>Räumlicher Geltungsbereich: Europäische Union</p>

    <h2>Umsatzsteuer-ID</h2>
    <p>USt-IdNr. gemäß § 27a Umsatzsteuergesetz: DE368674893</p>

    <h2>Verbraucherstreitbeilegung</h2>
    <p>Wir sind nicht bereit und nicht verpflichtet, an Streitbeilegungsverfahren vor einer Verbraucherschlichtungsstelle teilzunehmen.</p>
  </div>
</section>
'''
    write("impressum.html", page("Impressum | HEINAND Immobilien",
        "Impressum von HEINAND Immobilien: Miet-, WEG- und Sondereigentumsverwaltung sowie Immobilienverkauf in Mainz und dem Rhein-Main-Gebiet.",
        prefix, "", body, relpath="impressum.html", noindex=True))

def build_datenschutz():
    prefix = ""
    body = f'''
<section class="hero hero-page" style="padding-bottom:60px;">
  <div class="container hero-inner"><h1 style="font-size:38px;">Datenschutzerklärung</h1></div>
</section>
<section class="section-white">
  <div class="container legal">
    <h2>Verantwortlicher</h2>
    <p>HEINAND Immobilien<br>Geschäftsführer: Philipp Hartung<br>Menimaneweg 4<br>55130 Mainz</p>
    <p>E-Mail: <a href="mailto:{EMAIL}">{EMAIL}</a> · Telefon: {PHONE}</p>
    <p>Verantwortlich im Sinne der Datenschutz-Grundverordnung (DSGVO) ist die oben genannte Stelle. Diese Datenschutzerklärung informiert Sie darüber, welche personenbezogenen Daten bei der Nutzung von heinand.de verarbeitet werden, zu welchem Zweck dies geschieht und welche Rechte Ihnen dabei zustehen.</p>

    <h2>Ihre Rechte auf einen Blick</h2>
    <p>Ihnen stehen nach Art. 15 bis 21 DSGVO folgende Rechte zu, die Sie jederzeit formlos gegenüber der oben genannten verantwortlichen Stelle geltend machen können:</p>
    <ul>
      <li><strong>Auskunft</strong> (Art. 15 DSGVO) über die von uns zu Ihrer Person verarbeiteten Daten.</li>
      <li><strong>Berichtigung</strong> (Art. 16 DSGVO) unrichtiger oder unvollständiger Daten.</li>
      <li><strong>Löschung</strong> (Art. 17 DSGVO), soweit keine gesetzlichen Aufbewahrungspflichten entgegenstehen.</li>
      <li><strong>Einschränkung der Verarbeitung</strong> (Art. 18 DSGVO).</li>
      <li><strong>Datenübertragbarkeit</strong> (Art. 20 DSGVO) für Daten, die Sie uns bereitgestellt haben.</li>
      <li><strong>Widerspruch</strong> (Art. 21 DSGVO) gegen eine auf berechtigtem Interesse (Art. 6 Abs. 1 lit. f DSGVO) beruhende Verarbeitung.</li>
      <li><strong>Widerruf einer Einwilligung</strong> mit Wirkung für die Zukunft, sofern eine Verarbeitung auf einer Einwilligung beruht.</li>
      <li><strong>Beschwerde bei einer Aufsichtsbehörde</strong>: zuständig ist insbesondere die Landesbeauftragte für den Datenschutz und die Informationsfreiheit Rheinland-Pfalz (<a href="https://www.datenschutz.rlp.de/" target="_blank" rel="noopener">www.datenschutz.rlp.de</a>) oder die Behörde an Ihrem Wohnort.</li>
    </ul>

    <h2>Hosting und Server-Logfiles</h2>
    <p>Diese Website wird bei Vercel Inc., 340 S Lemon Ave #4133, Walnut, CA 91789, USA, gehostet. Beim Aufruf der Website verarbeitet Vercel automatisch technische Zugriffsdaten (u. a. IP-Adresse, Datum und Uhrzeit des Zugriffs, aufgerufene Seite, Browsertyp, Referrer-URL), um die Website auszuliefern, den Betrieb abzusichern und Missbrauch (z. B. Überlastungsangriffe) zu erkennen. Eine Zusammenführung mit anderen Datenquellen findet nicht statt.</p>
    <p>Rechtsgrundlage ist unser berechtigtes Interesse an einem sicheren und funktionsfähigen Betrieb der Website (Art. 6 Abs. 1 lit. f DSGVO). Da Vercel Inc. mit Sitz in den USA verarbeitet, erfolgt die Übermittlung auf Grundlage des EU-US Data Privacy Framework (DPF) bzw. hilfsweise auf Grundlage von EU-Standardvertragsklauseln.</p>

    <h2>Kontaktaufnahme über unsere Formulare</h2>
    <p>Auf mehreren Seiten (u. a. bei den Leistungen, den Standortseiten und im Kontaktformular) können Sie uns über ein Formular erreichen. Dabei verarbeiten wir die von Ihnen eingegebenen Angaben: in der Regel Vorname, Nachname, Telefonnummer, E-Mail-Adresse sowie objektbezogene Angaben (z. B. Objektart, Adresse, Anliegen) und Ihre Nachricht. Die mit „*" gekennzeichneten Felder sind Pflichtangaben; ohne sie können wir Ihre Anfrage nicht bearbeiten.</p>
    <p>Ihre Angaben werden über eine Server-Funktion technisch verarbeitet und uns per E-Mail über den Dienstleister Resend, Inc., 2261 Market Street #5039, San Francisco, CA 94114, USA, zugestellt. Ihre E-Mail-Adresse wird dabei als Antwortadresse (Reply-To) hinterlegt, damit wir Ihnen direkt antworten können. Eine dauerhafte Speicherung in einer separaten Datenbank erfolgt durch uns nicht: Ihre Anfrage liegt als E-Mail in unserem Postfach vor und unterliegt dessen üblicher Aufbewahrung.</p>
    <p>Rechtsgrundlage ist die Erfüllung vorvertraglicher Maßnahmen auf Ihre Anfrage hin (Art. 6 Abs. 1 lit. b DSGVO) sowie unser berechtigtes Interesse an einer effizienten Bearbeitung Ihrer Anfrage (Art. 6 Abs. 1 lit. f DSGVO). Da Resend, Inc. mit Sitz in den USA verarbeitet, erfolgt die Übermittlung auf Grundlage des EU-US Data Privacy Framework (DPF) bzw. hilfsweise auf Grundlage von EU-Standardvertragsklauseln.</p>

    <h2>Schadensmeldung mit Fotoupload</h2>
    <p>Im Formular zur Schadensmeldung erheben wir zusätzlich zu den oben genannten Kontaktangaben die Objektadresse, die Wohneinheit, die Art des gemeldeten Schadens sowie eine Beschreibung. Optional können Sie bis zu fünf Fotos hochladen; diese werden bereits in Ihrem Browser verkleinert und ausschließlich als Anhang der Benachrichtigungs-E-Mail übermittelt: eine gesonderte Foto-Datenbank betreiben wir nicht. Verarbeitung und Übermittlung erfolgen wie im Abschnitt „Kontaktaufnahme über unsere Formulare" beschrieben, ebenso über Resend, Inc.</p>
    <p>Rechtsgrundlage ist die Erfüllung vorvertraglicher bzw. vertraglicher Maßnahmen im Rahmen der Hausverwaltung (Art. 6 Abs. 1 lit. b DSGVO) sowie unser berechtigtes Interesse an einer schnellen, korrekt priorisierten Schadensbearbeitung (Art. 6 Abs. 1 lit. f DSGVO).</p>

    <h2>Terminbuchung über Cal.com</h2>
    <p>Auf unserer Kontaktseite bieten wir die Möglichkeit, direkt online einen Termin zu buchen. Hierfür binden wir den Buchungsdienst des Anbieters Cal.com, Inc., 4 Union Square, 4th Floor, New York, NY 10003, USA, ein. Bei Nutzung dieser Funktion werden Ihre Eingaben (u. a. Name, E-Mail-Adresse, gewählter Termin) sowie technische Daten Ihres Endgeräts an Cal.com übertragen und dort verarbeitet, um die Terminbuchung zu ermöglichen und zu bestätigen.</p>
    <p>Rechtsgrundlage ist die Erfüllung vorvertraglicher Maßnahmen auf Ihre Anfrage hin (Art. 6 Abs. 1 lit. b DSGVO). Weitere Informationen finden Sie in der Datenschutzerklärung von Cal.com: <a href="https://cal.com/privacy" target="_blank" rel="noopener">cal.com/privacy</a>. Die Übermittlung in die USA erfolgt auf Grundlage von EU-Standardvertragsklauseln bzw. des EU-US Data Privacy Framework, sofern Cal.com hierfür zertifiziert ist.</p>

    <h2>Kartendarstellung und Ortssuche</h2>
    <p>Auf mehreren Seiten (u. a. Startseite, Region, Standortseiten) zeigen wir eine interaktive Karte unseres Einzugsgebiets. Diese basiert auf der Bibliothek Leaflet, die über das Content Delivery Network von Cloudflare, Inc. (cdnjs.cloudflare.com) geladen wird, sowie auf Kartenkacheln von OpenStreetMap (tile.openstreetmap.org, OpenStreetMap Foundation, Vereinigtes Königreich). Beim Laden der Karte wird Ihre IP-Adresse technisch bedingt an diese Anbieter übertragen, damit die Kartenkacheln bzw. Skriptdateien an Ihren Browser ausgeliefert werden können.</p>
    <p>Die Ortssuche („Sind wir auch in Ihrem Ort tätig?") funktioniert für Orte außerhalb unserer festen Ortsliste anders: Ihre Eingabe wird nicht direkt an einen Drittanbieter gesendet, sondern zunächst an unsere eigene Server-Funktion übermittelt. Diese fragt die Entfernung serverseitig bei der Geokodierungs-API von OpenStreetMap (Nominatim, betrieben von der OpenStreetMap Foundation) ab. Ihre IP-Adresse wird dabei nicht an OpenStreetMap übertragen: sichtbar ist dort nur die Server-Adresse unseres Hosting-Anbieters.</p>
    <p>Rechtsgrundlage für die Kartendarstellung und die Ortssuche ist unser berechtigtes Interesse an einer verständlichen, nutzerfreundlichen Darstellung unseres Einzugsgebiets (Art. 6 Abs. 1 lit. f DSGVO).</p>

    <h2>Google Fonts</h2>
    <p>Zur einheitlichen Darstellung von Schriftarten binden wir Google Fonts ein, einen Dienst der Google Ireland Limited, Gordon House, Barrow Street, Dublin 4, Irland. Beim Aufruf unserer Website wird dazu eine Verbindung zu Servern von Google aufgebaut, wodurch Ihre IP-Adresse an Google übertragen wird. Weitere Informationen finden Sie in der Datenschutzerklärung von Google: <a href="https://policies.google.com/privacy" target="_blank" rel="noopener">policies.google.com/privacy</a>.</p>
    <p>Rechtsgrundlage ist unser berechtigtes Interesse an einer einheitlichen und performanten Darstellung der Website (Art. 6 Abs. 1 lit. f DSGVO).</p>

    <h2 id="heini">Chat-Assistent „Heini“ (KI)</h2>
    <p>Auf unserer Website können Sie freiwillig mit „Heini“ chatten, einem KI-gestützten Assistenten, der Fragen zu unseren Leistungen beantwortet und bei Schadensmeldungen erste Hinweise gibt. Heini ist ausdrücklich als KI gekennzeichnet; seine Antworten sind unverbindlich und können Fehler enthalten.</p>
    <p>Wenn Sie den Chat nutzen, werden Ihre Chat-Nachrichten samt bisherigem Gesprächsverlauf an unsere Server-Funktion bei Vercel Inc. übermittelt und von dort über das Vercel AI Gateway an einen KI-Anbieter weitergeleitet, der die Antwort erzeugt. Je nach eingesetztem Modell ist das Anthropic, PBC (548 Market Street, PMB 90375, San Francisco, CA 94104, USA) oder Google LLC (1600 Amphitheatre Parkway, Mountain View, CA 94043, USA). Technisch bedingt verarbeitet Vercel dabei auch Ihre IP-Adresse (u. a. zur Begrenzung missbräuchlicher Nutzung). Wir selbst speichern die Chat-Inhalte nicht dauerhaft; der Gesprächsverlauf wird nur im Sitzungsspeicher (Session Storage) Ihres Browsers abgelegt und beim Schließen des Tabs gelöscht. Die Anbieter verarbeiten die Inhalte nach ihren jeweiligen Bedingungen für geschäftliche API-Nutzung.</p>
    <p>Bitte geben Sie im Chat keine sensiblen Daten ein (z. B. Bank- oder Gesundheitsdaten). Für konkrete Anliegen nutzen Sie bitte unsere Formulare oder rufen Sie uns an.</p>
    <p>Rechtsgrundlage ist unser berechtigtes Interesse an einer schnellen, niedrigschwelligen Beantwortung von Anfragen (Art. 6 Abs. 1 lit. f DSGVO) sowie, soweit Ihre Anfrage auf einen Vertrag gerichtet ist, Art. 6 Abs. 1 lit. b DSGVO. Die Übermittlung in die USA erfolgt auf Grundlage des EU-US Data Privacy Framework bzw. hilfsweise auf Grundlage von EU-Standardvertragsklauseln. Die Nutzung des Chats ist freiwillig.</p>

    <h2>Cookies und lokale Speicherung</h2>
    <p>Wir verwenden ausschließlich technisch notwendige Cookies bzw. vergleichbare Speichertechnologien (Local Storage), etwa um Ihre Cookie-Entscheidung zu speichern. Ein Tracking zu Werbe- oder Analysezwecken durch Drittanbieter findet auf dieser Website nicht statt. Sollte sich dies zukünftig ändern, passen wir diese Datenschutzerklärung entsprechend an und holen, soweit erforderlich, vorab Ihre Einwilligung ein.</p>

    <h2>Empfänger und Auftragsverarbeiter im Überblick</h2>
    <ul>
      <li><strong>Vercel Inc.</strong> (USA): Hosting der Website und der serverseitigen Funktionen.</li>
      <li><strong>Resend, Inc.</strong> (USA): Versand der Formular-Benachrichtigungen per E-Mail.</li>
      <li><strong>Cal.com, Inc.</strong> (USA): Online-Terminbuchung, sofern genutzt.</li>
      <li><strong>Google Ireland Limited</strong> (Irland): Bereitstellung von Google Fonts.</li>
      <li><strong>Cloudflare, Inc.</strong> (USA): Auslieferung der Kartenbibliothek über CDN.</li>
      <li><strong>OpenStreetMap Foundation</strong>: Bereitstellung der Kartenkacheln.</li>
      <li><strong>OpenStreetMap Foundation</strong>: Geokodierung für die Ortssuche (serverseitig angebunden, siehe oben).</li>
      <li><strong>Anthropic, PBC bzw. Google LLC</strong> (USA): KI-Modell für den Chat-Assistenten „Heini“ (je nach eingesetztem Modell), angebunden über das Vercel AI Gateway (Vercel Inc.), sofern der Chat genutzt wird.</li>
    </ul>
    <p>Mit als Auftragsverarbeiter tätigen Dienstleistern schließen wir, soweit erforderlich, Verträge zur Auftragsverarbeitung nach Art. 28 DSGVO ab. Eine Weitergabe Ihrer Daten zu Werbezwecken oder ein Verkauf Ihrer Daten an Dritte findet nicht statt.</p>

    <h2>Internationale Datenübermittlungen</h2>
    <p>Ein Teil der oben genannten Dienstleister verarbeitet Daten in den USA. Für Übermittlungen in die USA stützen wir uns, soweit die jeweiligen Anbieter entsprechend zertifiziert sind, auf das EU-US Data Privacy Framework (Angemessenheitsbeschluss der EU-Kommission vom 10.07.2023). Ist ein Anbieter nicht zertifiziert, erfolgt die Übermittlung auf Grundlage von EU-Standardvertragsklauseln. Weitere Informationen zum Data Privacy Framework finden Sie unter <a href="https://www.dataprivacyframework.gov/" target="_blank" rel="noopener">dataprivacyframework.gov</a>.</p>

    <h2>Speicherdauer</h2>
    <p>Wir speichern personenbezogene Daten nur so lange, wie es für die jeweiligen Zwecke erforderlich ist oder gesetzliche Aufbewahrungsfristen (z. B. aus dem Handels- oder Steuerrecht) dies verlangen. Anfragen über unsere Formulare verbleiben als E-Mail in unserem Postfach, bis sie für die Bearbeitung nicht mehr benötigt werden. Server-Logfiles unseres Hosting-Anbieters werden im dort üblichen, technisch bedingten Umfang vorgehalten.</p>

    <h2>Automatisierte Entscheidungsfindung</h2>
    <p>Eine automatisierte Entscheidungsfindung einschließlich Profiling im Sinne von Art. 22 DSGVO findet nicht statt. Die automatische Einordnung der Dringlichkeit im Schadensmeldungsformular ist eine einfache, transparente Zuordnung anhand der von Ihnen gewählten Schadensart und dient ausschließlich Ihrer Information: sie führt zu keiner Sie betreffenden rechtlichen oder ähnlich erheblichen Entscheidung.</p>

    <h2>Änderungen dieser Datenschutzerklärung</h2>
    <p>Wir passen diese Datenschutzerklärung an, sobald Änderungen an der Website oder den eingesetzten Diensten dies erforderlich machen. Es gilt jeweils die zum Zeitpunkt Ihres Besuchs aktuelle Fassung.</p>
    <p style="color:#8a92a3;font-size:13px;margin-top:24px;">Stand: 7. Dezember 2026</p>
  </div>
</section>
'''
    write("datenschutz.html", page("Datenschutzerklärung | HEINAND Immobilien",
        "Datenschutzerklärung von HEINAND Immobilien: Miet-, WEG- und Sondereigentumsverwaltung sowie Immobilienverkauf in Mainz und dem Rhein-Main-Gebiet.",
        prefix, "", body, relpath="datenschutz.html", noindex=True))

def _removed_old_datenschutz_placeholder():
    unused = '''
    <p>Mit der folgenden Datenschutzerklärung möchten wir Sie darüber aufklären, welche Arten Ihrer personenbezogenen Daten (nachfolgend auch kurz als "Daten" bezeichnet) wir zu welchen Zwecken und in welchem Umfang verarbeiten. Die Datenschutzerklärung gilt für alle von uns durchgeführten Verarbeitungen personenbezogener Daten, sowohl im Rahmen der Erbringung unserer Leistungen als auch insbesondere auf unseren Webseiten, in mobilen Applikationen sowie innerhalb externer Onlinepräsenzen, wie z. B. unserer Social-Media-Profile (nachfolgend zusammenfassend bezeichnet als "Onlineangebot").</p>
    <p>Die verwendeten Begriffe sind nicht geschlechtsspezifisch.</p>
    <p>Stand: 21. Juli 2026</p>
    <h2>Inhaltsübersicht</h2>
    <ul class="index"><li><a class="index-link" href="#m716">Präambel</a></li><li><a class="index-link" href="#m3">Verantwortlicher</a></li><li><a class="index-link" href="#mOverview">Übersicht der Verarbeitungen</a></li><li><a class="index-link" href="#m2427">Maßgebliche Rechtsgrundlagen</a></li><li><a class="index-link" href="#m27">Sicherheitsmaßnahmen</a></li><li><a class="index-link" href="#m25">Übermittlung von personenbezogenen Daten</a></li><li><a class="index-link" href="#m24">Internationale Datentransfers</a></li><li><a class="index-link" href="#m12">Allgemeine Informationen zur Datenspeicherung und Löschung</a></li><li><a class="index-link" href="#m10">Rechte der betroffenen Personen</a></li><li><a class="index-link" href="#m225">Bereitstellung des Onlineangebots und Webhosting</a></li><li><a class="index-link" href="#m134">Einsatz von Cookies</a></li><li><a class="index-link" href="#m104">Blogs und Publikationsmedien</a></li><li><a class="index-link" href="#m182">Kontakt- und Anfrageverwaltung</a></li><li><a class="index-link" href="#m17">Newsletter und elektronische Benachrichtigungen</a></li><li><a class="index-link" href="#m638">Werbliche Kommunikation via E-Mail, Post, Fax oder Telefon</a></li><li><a class="index-link" href="#m136">Präsenzen in sozialen Netzwerken (Social Media)</a></li><li><a class="index-link" href="#m328">Plug-ins und eingebettete Funktionen sowie Inhalte</a></li><li><a class="index-link" href="#m15">Änderung und Aktualisierung</a></li><li><a class="index-link" href="#m42">Begriffsdefinitionen</a></li></ul>
    <h2 id="m3">Verantwortlicher</h2>
    <p>HEINAND Immobilien, Inhaber Philipp Hartung<br>Menimaneweg 4<br>55130 Mainz, Deutschland</p>
    <p>E-Mail-Adresse: <a href="mailto:{EMAIL}">{EMAIL}</a></p>
    <h2 id="mOverview">Übersicht der Verarbeitungen</h2>
    <p>Die nachfolgende Übersicht fasst die Arten der verarbeiteten Daten und die Zwecke ihrer Verarbeitung zusammen und verweist auf die betroffenen Personen.</p>
    <h3>Arten der verarbeiteten Daten</h3>
    <ul><li>Bestandsdaten.</li><li>Beschäftigtendaten.</li><li>Kontaktdaten.</li><li>Inhaltsdaten.</li><li>Nutzungsdaten.</li><li>Meta-, Kommunikations- und Verfahrensdaten.</li><li>Protokolldaten.</li></ul>
    <h3>Kategorien betroffener Personen</h3>
    <ul><li>Leistungsempfänger und Auftraggeber.</li><li>Beschäftigte.</li><li>Kommunikationspartner.</li><li>Nutzer.</li><li>Dritte Personen.</li><li>Hinweisgeber.</li></ul>
    <h3>Zwecke der Verarbeitung</h3>
    <ul><li>Kommunikation.</li><li>Sicherheitsmaßnahmen.</li><li>Direktmarketing.</li><li>Organisations- und Verwaltungsverfahren.</li><li>Feedback.</li><li>Marketing.</li><li>Bereitstellung unseres Onlineangebotes und Nutzerfreundlichkeit.</li><li>Informationstechnische Infrastruktur.</li><li>Hinweisgeberschutz.</li><li>Öffentlichkeitsarbeit.</li><li>Absatzförderung.</li></ul>
    <h2 id="m2427">Maßgebliche Rechtsgrundlagen</h2>
    <p><strong>Maßgebliche Rechtsgrundlagen nach der DSGVO: </strong>Im Folgenden erhalten Sie eine Übersicht der Rechtsgrundlagen der DSGVO, auf deren Basis wir personenbezogene Daten verarbeiten. Bitte nehmen Sie zur Kenntnis, dass neben den Regelungen der DSGVO nationale Datenschutzvorgaben in Ihrem bzw. unserem Wohn- oder Sitzland gelten können. Sollten ferner im Einzelfall speziellere Rechtsgrundlagen maßgeblich sein, teilen wir Ihnen diese in der Datenschutzerklärung mit.</p>
    <ul><li><strong>Einwilligung (Art. 6 Abs. 1 S. 1 lit. a) DSGVO)</strong> - Die betroffene Person hat ihre Einwilligung in die Verarbeitung der sie betreffenden personenbezogenen Daten für einen spezifischen Zweck oder mehrere bestimmte Zwecke gegeben.</li><li><strong>Vertragserfüllung und vorvertragliche Anfragen (Art. 6 Abs. 1 S. 1 lit. b) DSGVO)</strong> - Die Verarbeitung ist für die Erfüllung eines Vertrags, dessen Vertragspartei die betroffene Person ist, oder zur Durchführung vorvertraglicher Maßnahmen erforderlich, die auf Anfrage der betroffenen Person erfolgen.</li><li><strong>Rechtliche Verpflichtung (Art. 6 Abs. 1 S. 1 lit. c) DSGVO)</strong> - Die Verarbeitung ist zur Erfüllung einer rechtlichen Verpflichtung erforderlich, der der Verantwortliche unterliegt.</li><li><strong>Berechtigte Interessen (Art. 6 Abs. 1 S. 1 lit. f) DSGVO)</strong> - die Verarbeitung ist zur Wahrung der berechtigten Interessen des Verantwortlichen oder eines Dritten notwendig, vorausgesetzt, dass die Interessen, Grundrechte und Grundfreiheiten der betroffenen Person, die den Schutz personenbezogener Daten verlangen, nicht überwiegen.</li></ul>
    <p><strong>Nationale Datenschutzregelungen in Deutschland: </strong>Zusätzlich zu den Datenschutzregelungen der DSGVO gelten nationale Regelungen zum Datenschutz in Deutschland. Hierzu gehört insbesondere das Gesetz zum Schutz vor Missbrauch personenbezogener Daten bei der Datenverarbeitung (Bundesdatenschutzgesetz - BDSG). Das BDSG enthält insbesondere Spezialregelungen zum Recht auf Auskunft, zum Recht auf Löschung, zum Widerspruchsrecht, zur Verarbeitung besonderer Kategorien personenbezogener Daten, zur Verarbeitung für andere Zwecke und zur Übermittlung sowie automatisierten Entscheidungsfindung im Einzelfall einschließlich Profiling. Ferner können Landesdatenschutzgesetze der einzelnen Bundesländer zur Anwendung gelangen.</p>
    <p><strong>Hinweis auf Geltung DSGVO und Schweizer DSG: </strong>Diese Datenschutzhinweise dienen sowohl der Informationserteilung nach dem Schweizer DSG als auch nach der Datenschutzgrundverordnung (DSGVO). Aus diesem Grund bitten wir Sie zu beachten, dass aufgrund der breiteren räumlichen Anwendung und Verständlichkeit die Begriffe der DSGVO verwendet werden. Insbesondere statt der im Schweizer DSG verwendeten Begriffe „Bearbeitung" von „Personendaten", "überwiegendes Interesse" und "besonders schützenswerte Personendaten" werden die in der DSGVO verwendeten Begriffe „Verarbeitung" von „personenbezogenen Daten" sowie "berechtigtes Interesse" und "besondere Kategorien von Daten" verwendet. Die gesetzliche Bedeutung der Begriffe wird jedoch im Rahmen der Geltung des Schweizer DSG weiterhin nach dem Schweizer DSG bestimmt.</p>
    <p><strong>Geltung der Datenschutzvorgaben im Sitzland: </strong>In dem Land, in dem der Verantwortliche seinen Sitz hat, gelten neben der Datenschutz-Grundverordnung (DSGVO) auch nationale Datenschutzvorschriften.</p>
    <h2 id="m27">Sicherheitsmaßnahmen</h2>
    <p>Wir treffen nach Maßgabe der gesetzlichen Vorgaben unter Berücksichtigung des Stands der Technik, der Implementierungskosten und der Art, des Umfangs, der Umstände und der Zwecke der Verarbeitung sowie der unterschiedlichen Eintrittswahrscheinlichkeiten und des Ausmaßes der Bedrohung der Rechte und Freiheiten natürlicher Personen geeignete technische und organisatorische Maßnahmen, um ein dem Risiko angemessenes Schutzniveau zu gewährleisten.</p>
    <p>Zu den Maßnahmen gehören insbesondere die Sicherung der Vertraulichkeit, Integrität und Verfügbarkeit von Daten durch Kontrolle des physischen und elektronischen Zugangs zu den Daten als auch des sie betreffenden Zugriffs, der Eingabe, der Weitergabe, der Sicherung der Verfügbarkeit und ihrer Trennung. Des Weiteren haben wir Verfahren eingerichtet, die eine Wahrnehmung von Betroffenenrechten, die Löschung von Daten und Reaktionen auf die Gefährdung der Daten gewährleisten. Ferner berücksichtigen wir den Schutz personenbezogener Daten bereits bei der Entwicklung bzw. Auswahl von Hardware, Software sowie Verfahren entsprechend dem Prinzip des Datenschutzes, durch Technikgestaltung und durch datenschutzfreundliche Voreinstellungen.</p>
    <p>Sicherung von Online-Verbindungen durch TLS-/SSL-Verschlüsselungstechnologie (HTTPS): Um die Daten der Nutzer, die über unsere Online-Dienste übertragen werden, vor unerlaubten Zugriffen zu schützen, setzen wir auf die TLS-/SSL-Verschlüsselungstechnologie. Secure Sockets Layer (SSL) und Transport Layer Security (TLS) sind die Eckpfeiler der sicheren Datenübertragung im Internet. Diese Technologien verschlüsseln die Informationen, die zwischen der Website oder App und dem Browser des Nutzers (oder zwischen zwei Servern) übertragen werden, wodurch die Daten vor unbefugtem Zugriff geschützt sind. TLS, als die weiterentwickelte und sicherere Version von SSL, gewährleistet, dass alle Datenübertragungen den höchsten Sicherheitsstandards entsprechen. Wenn eine Website durch ein SSL-/TLS-Zertifikat gesichert ist, wird dies durch die Anzeige von HTTPS in der URL signalisiert. Dies dient als ein Indikator für die Nutzer, dass ihre Daten sicher und verschlüsselt übertragen werden.</p>
    <h2 id="m25">Übermittlung von personenbezogenen Daten</h2>
    <p>Im Rahmen unserer Verarbeitung von personenbezogenen Daten kommt es vor, dass diese an andere Stellen, Unternehmen, rechtlich selbstständige Organisationseinheiten oder Personen übermittelt beziehungsweise ihnen gegenüber offengelegt werden. Zu den Empfängern dieser Daten können z. B. mit IT-Aufgaben beauftragte Dienstleister gehören oder Anbieter von Diensten und Inhalten, die in eine Website eingebunden sind. In solchen Fällen beachten wir die gesetzlichen Vorgaben und schließen insbesondere entsprechende Verträge bzw. Vereinbarungen, die dem Schutz Ihrer Daten dienen, mit den Empfängern Ihrer Daten ab.</p>
    <h2 id="m24">Internationale Datentransfers</h2>
    <p>Datenverarbeitung in Drittländern: Sofern wir Daten in ein Drittland (d. h. außerhalb der Europäischen Union (EU) oder des Europäischen Wirtschaftsraums (EWR)) übermitteln oder dies im Rahmen der Nutzung von Diensten Dritter oder der Offenlegung bzw. Übermittlung von Daten an andere Personen, Stellen oder Unternehmen geschieht (was erkennbar wird anhand der Postadresse des jeweiligen Anbieters oder wenn in der Datenschutzerklärung ausdrücklich auf den Datentransfer in Drittländer hingewiesen wird), erfolgt dies stets im Einklang mit den gesetzlichen Vorgaben.</p>
    <p>Für Datenübermittlungen in die USA stützen wir uns vorrangig auf das Data Privacy Framework (DPF), welches durch einen Angemessenheitsbeschluss der EU-Kommission vom 10.07.2023 als sicherer Rechtsrahmen anerkannt wurde. Zusätzlich haben wir mit den jeweiligen Anbietern Standardvertragsklauseln abgeschlossen, die den Vorgaben der EU-Kommission entsprechen und vertragliche Verpflichtungen zum Schutz Ihrer Daten festlegen.</p>
    <p>Diese zweifache Absicherung gewährleistet einen umfassenden Schutz Ihrer Daten: Das DPF bildet die primäre Schutzebene, während die Standardvertragsklauseln als zusätzliche Sicherheit dienen. Sollten sich Änderungen im Rahmen des DPF ergeben, greifen die Standardvertragsklauseln als zuverlässige Rückfalloption ein. So stellen wir sicher, dass Ihre Daten auch bei etwaigen politischen oder rechtlichen Veränderungen stets angemessen geschützt bleiben.</p>
    <p>Bei den einzelnen Diensteanbietern informieren wir Sie darüber, ob sie nach dem DPF zertifiziert sind und ob Standardvertragsklauseln vorliegen. Weitere Informationen zum DPF und eine Liste der zertifizierten Unternehmen finden Sie auf der Website des US-Handelsministeriums unter <a href="https://www.dataprivacyframework.gov/" target="_blank">https://www.dataprivacyframework.gov/</a> (in englischer Sprache).</p>
    <p>Für Datenübermittlungen in andere Drittländer gelten entsprechende Sicherheitsmaßnahmen, insbesondere Standardvertragsklauseln, ausdrückliche Einwilligungen oder gesetzlich erforderliche Übermittlungen. Informationen zu Drittlandtransfers und geltenden Angemessenheitsbeschlüssen können Sie dem Informationsangebot der EU-Kommission entnehmen: <a href="https://commission.europa.eu/law/law-topic/data-protection/international-dimension-data-protection_en?prefLang=de" target="_blank">https://commission.europa.eu/law/law-topic/data-protection/international-dimension-data-protection_en?prefLang=de.</a></p>
    <h2 id="m12">Allgemeine Informationen zur Datenspeicherung und Löschung</h2>
    <p>Wir löschen personenbezogene Daten, die wir verarbeiten, gemäß den gesetzlichen Bestimmungen, sobald die zugrundeliegenden Einwilligungen widerrufen werden oder keine weiteren rechtlichen Grundlagen für die Verarbeitung bestehen. Dies betrifft Fälle, in denen der ursprüngliche Verarbeitungszweck entfällt oder die Daten nicht mehr benötigt werden. Ausnahmen von dieser Regelung bestehen, wenn gesetzliche Pflichten oder besondere Interessen eine längere Aufbewahrung oder Archivierung der Daten erfordern.</p>
    <p>Insbesondere müssen Daten, die aus handels- oder steuerrechtlichen Gründen aufbewahrt werden müssen oder deren Speicherung notwendig ist zur Rechtsverfolgung oder zum Schutz der Rechte anderer natürlicher oder juristischer Personen, entsprechend archiviert werden.</p>
    <p>Unsere Datenschutzhinweise enthalten zusätzliche Informationen zur Aufbewahrung und Löschung von Daten, die speziell für bestimmte Verarbeitungsprozesse gelten.</p>
    <p>Bei mehreren Angaben zur Aufbewahrungsdauer oder Löschungsfristen eines Datums, ist stets die längste Frist maßgeblich. Daten, die nicht mehr für den ursprünglich vorgesehenen Zweck, sondern aufgrund gesetzlicher Vorgaben oder anderer Gründe aufbewahrt werden, verarbeiten wir ausschließlich zu den Gründen, die ihre Aufbewahrung rechtfertigen.</p>
    <p>Fristbeginn mit Ablauf des Jahres: Beginnt eine Frist nicht ausdrücklich zu einem bestimmten Datum und beträgt sie mindestens ein Jahr, so startet sie automatisch am Ende des Kalenderjahres, in dem das fristauslösende Ereignis eingetreten ist. Im Fall laufender Vertragsverhältnisse, in deren Rahmen Daten gespeichert werden, ist das fristauslösende Ereignis der Zeitpunkt des Wirksamwerdens der Kündigung oder sonstige Beendigung des Rechtsverhältnisses.</p>
    <h2 id="m10">Rechte der betroffenen Personen</h2>
    <p>Rechte der betroffenen Personen aus der DSGVO: Ihnen stehen als Betroffene nach der DSGVO verschiedene Rechte zu, die sich insbesondere aus Art. 15 bis 21 DSGVO ergeben:</p>
    <ul><li><strong>Widerspruchsrecht: Sie haben das Recht, aus Gründen, die sich aus Ihrer besonderen Situation ergeben, jederzeit gegen die Verarbeitung der Sie betreffenden personenbezogenen Daten, die aufgrund von Art. 6 Abs. 1 lit. e oder f DSGVO erfolgt, Widerspruch einzulegen; dies gilt auch für ein auf diese Bestimmungen gestütztes Profiling. Werden die Sie betreffenden personenbezogenen Daten verarbeitet, um Direktwerbung zu betreiben, haben Sie das Recht, jederzeit Widerspruch gegen die Verarbeitung der Sie betreffenden personenbezogenen Daten zum Zwecke derartiger Werbung einzulegen; dies gilt auch für das Profiling, soweit es mit solcher Direktwerbung in Verbindung steht.</strong></li><li><strong>Widerrufsrecht bei Einwilligungen:</strong> Sie haben das Recht, erteilte Einwilligungen jederzeit zu widerrufen.</li><li><strong>Auskunftsrecht:</strong> Sie haben das Recht, eine Bestätigung darüber zu verlangen, ob betreffende Daten verarbeitet werden und auf Auskunft über diese Daten sowie auf weitere Informationen und Kopie der Daten entsprechend den gesetzlichen Vorgaben.</li><li><strong>Recht auf Berichtigung:</strong> Sie haben entsprechend den gesetzlichen Vorgaben das Recht, die Vervollständigung der Sie betreffenden Daten oder die Berichtigung der Sie betreffenden unrichtigen Daten zu verlangen.</li><li><strong>Recht auf Löschung und Einschränkung der Verarbeitung:</strong> Sie haben nach Maßgabe der gesetzlichen Vorgaben das Recht, zu verlangen, dass Sie betreffende Daten unverzüglich gelöscht werden, bzw. alternativ nach Maßgabe der gesetzlichen Vorgaben eine Einschränkung der Verarbeitung der Daten zu verlangen.</li><li><strong>Recht auf Datenübertragbarkeit:</strong> Sie haben das Recht, Sie betreffende Daten, die Sie uns bereitgestellt haben, nach Maßgabe der gesetzlichen Vorgaben in einem strukturierten, gängigen und maschinenlesbaren Format zu erhalten oder deren Übermittlung an einen anderen Verantwortlichen zu fordern.</li><li><strong>Beschwerde bei Aufsichtsbehörde:</strong> Sie haben unbeschadet eines anderweitigen verwaltungsrechtlichen oder gerichtlichen Rechtsbehelfs das Recht auf Beschwerde bei einer Aufsichtsbehörde, insbesondere in dem Mitgliedstaat ihres gewöhnlichen Aufenthaltsorts, ihres Arbeitsplatzes oder des Orts des mutmaßlichen Verstoßes, wenn Sie der Ansicht sind, dass die Verarbeitung der Sie betreffenden personenbezogenen Daten gegen die Vorgaben der DSGVO verstößt.</li></ul>
    <h2 id="m225">Bereitstellung des Onlineangebots und Webhosting</h2>
    <p>Wir verarbeiten die Daten der Nutzer, um ihnen unsere Online-Dienste zur Verfügung stellen zu können. Zu diesem Zweck verarbeiten wir die IP-Adresse des Nutzers, die notwendig ist, um die Inhalte und Funktionen unserer Online-Dienste an den Browser oder das Endgerät der Nutzer zu übermitteln.</p>
    <ul class="m-elements"><li><strong>Verarbeitete Datenarten:</strong> Nutzungsdaten (z. B. Seitenaufrufe und Verweildauer, Klickpfade, Nutzungsintensität und -frequenz, verwendete Gerätetypen und Betriebssysteme, Interaktionen mit Inhalten und Funktionen); Meta-, Kommunikations- und Verfahrensdaten (z. B. IP-Adressen, Zeitangaben, Identifikationsnummern, beteiligte Personen). Protokolldaten (z. B. Logfiles betreffend Logins oder den Abruf von Daten oder Zugriffszeiten.).</li><li><strong>Betroffene Personen:</strong> Nutzer (z. B. Webseitenbesucher, Nutzer von Onlinediensten).</li><li><strong>Zwecke der Verarbeitung und berechtigte Interessen:</strong> Bereitstellung unseres Onlineangebotes und Nutzerfreundlichkeit; Informationstechnische Infrastruktur (Betrieb und Bereitstellung von Informationssystemen und technischen Geräten (Computer, Server etc.)). Sicherheitsmaßnahmen.</li><li><strong>Aufbewahrung und Löschung:</strong> Löschung entsprechend Angaben im Abschnitt "Allgemeine Informationen zur Datenspeicherung und Löschung".</li><li><strong>Rechtsgrundlagen:</strong> Berechtigte Interessen (Art. 6 Abs. 1 S. 1 lit. f) DSGVO).</li></ul>
    <p><strong>Weitere Hinweise zu Verarbeitungsprozessen, Verfahren und Diensten:</strong></p>
    <ul class="m-elements"><li><strong>Bereitstellung Onlineangebot auf gemietetem Speicherplatz: </strong>Für die Bereitstellung unseres Onlineangebotes nutzen wir Speicherplatz, Rechenkapazität und Software, die wir von einem entsprechenden Serveranbieter (auch "Webhoster" genannt) mieten oder anderweitig beziehen; <strong>Rechtsgrundlagen:</strong> Berechtigte Interessen (Art. 6 Abs. 1 S. 1 lit. f) DSGVO).</li><li><strong>Erhebung von Zugriffsdaten und Logfiles: </strong>Der Zugriff auf unser Onlineangebot wird in Form von sogenannten "Server-Logfiles" protokolliert. Zu den Serverlogfiles können die Adresse und der Name der abgerufenen Webseiten und Dateien, Datum und Uhrzeit des Abrufs, übertragene Datenmengen, Meldung über erfolgreichen Abruf, Browsertyp nebst Version, das Betriebssystem des Nutzers, Referrer URL (die zuvor besuchte Seite) und im Regelfall IP-Adressen und der anfragende Provider gehören. Die Serverlogfiles können zum einen zu Sicherheitszwecken eingesetzt werden, z. B. um eine Überlastung der Server zu vermeiden (insbesondere im Fall von missbräuchlichen Angriffen, sogenannten DDoS-Attacken), und zum anderen, um die Auslastung der Server und ihre Stabilität sicherzustellen; <strong>Rechtsgrundlagen:</strong> Berechtigte Interessen (Art. 6 Abs. 1 S. 1 lit. f) DSGVO). <strong>Löschung von Daten:</strong> Logfile-Informationen werden für die Dauer von maximal 30 Tagen gespeichert und danach gelöscht oder anonymisiert. Daten, deren weitere Aufbewahrung zu Beweiszwecken erforderlich ist, sind bis zur endgültigen Klärung des jeweiligen Vorfalls von der Löschung ausgenommen.</li></ul>
    <h2 id="m134">Einsatz von Cookies</h2>
    <p>Unter dem Begriff „Cookies" werden Funktionen, die Informationen auf Endgeräten der Nutzer speichern und aus ihnen auslesen, verstanden. Cookies können ferner in Bezug auf unterschiedliche Anliegen Einsatz finden, etwa zu Zwecken der Funktionsfähigkeit, der Sicherheit und des Komforts von Onlineangeboten sowie der Erstellung von Analysen der Besucherströme. Wir verwenden Cookies gemäß den gesetzlichen Vorschriften. Dazu holen wir, wenn erforderlich, vorab die Zustimmung der Nutzer ein. Ist eine Zustimmung nicht notwendig, setzen wir auf unsere berechtigten Interessen. Dies gilt, wenn das Speichern und Auslesen von Informationen unerlässlich ist, um ausdrücklich angeforderte Inhalte und Funktionen bereitstellen zu können. Dazu zählen etwa die Speicherung von Einstellungen sowie die Sicherstellung der Funktionalität und Sicherheit unseres Onlineangebots. Die Einwilligung kann jederzeit widerrufen werden. Wir informieren klar über deren Umfang und welche Cookies genutzt werden.</p>
    <p><strong>Hinweise zu datenschutzrechtlichen Rechtsgrundlagen: </strong>Ob wir personenbezogene Daten mithilfe von Cookies verarbeiten, hängt von einer Einwilligung ab. Liegt eine Einwilligung vor, dient sie als Rechtsgrundlage. Ohne Einwilligung stützen wir uns auf unsere berechtigten Interessen, die vorstehend in diesem Abschnitt und im Kontext der jeweiligen Dienste und Verfahren erläutert sind.</p>
    <p><strong>Speicherdauer: </strong>Im Hinblick auf die Speicherdauer werden die folgenden Arten von Cookies unterschieden:</p>
    <ul><li><strong>Temporäre Cookies (auch: Session- oder Sitzungscookies):</strong> Temporäre Cookies werden spätestens gelöscht, nachdem ein Nutzer ein Onlineangebot verlassen und sein Endgerät (z. B. Browser oder mobile Applikation) geschlossen hat.</li><li><strong>Permanente Cookies:</strong> Permanente Cookies bleiben auch nach dem Schließen des Endgeräts gespeichert. So können beispielsweise der Log-in-Status gespeichert und bevorzugte Inhalte direkt angezeigt werden, wenn der Nutzer eine Website erneut besucht. Ebenso können die mithilfe von Cookies erhobenen Nutzerdaten zur Reichweitenmessung Verwendung finden. Sofern wir Nutzern keine expliziten Angaben zur Art und Speicherdauer von Cookies mitteilen (z. B. im Rahmen der Einholung der Einwilligung), sollten sie davon ausgehen, dass diese permanent sind und die Speicherdauer bis zu zwei Jahre betragen kann.</li></ul>
    <p><strong>Allgemeine Hinweise zum Widerruf und Widerspruch (Opt-out): </strong>Nutzer können die von ihnen abgegebenen Einwilligungen jederzeit widerrufen und zudem einen Widerspruch gegen die Verarbeitung entsprechend den gesetzlichen Vorgaben, auch mittels der Privatsphäre-Einstellungen ihres Browsers, erklären.</p>
    <ul class="m-elements"><li><strong>Verarbeitete Datenarten:</strong> Meta-, Kommunikations- und Verfahrensdaten (z. B. IP-Adressen, Zeitangaben, Identifikationsnummern, beteiligte Personen).</li><li><strong>Betroffene Personen:</strong> Nutzer (z. B. Webseitenbesucher, Nutzer von Onlinediensten).</li><li><strong>Rechtsgrundlagen:</strong> Berechtigte Interessen (Art. 6 Abs. 1 S. 1 lit. f) DSGVO). Einwilligung (Art. 6 Abs. 1 S. 1 lit. a) DSGVO).</li></ul>
    <p><strong>Weitere Hinweise zu Verarbeitungsprozessen, Verfahren und Diensten:</strong></p>
    <ul class="m-elements"><li><strong>Verarbeitung von Cookie-Daten auf Grundlage einer Einwilligung: </strong>Wir setzen eine Einwilligungs-Management-Lösung ein, bei der die Einwilligung der Nutzer zur Verwendung von Cookies oder zu den im Rahmen der Einwilligungs-Management-Lösung genannten Verfahren und Anbietern eingeholt wird. Dieses Verfahren dient der Einholung, Protokollierung, Verwaltung und dem Widerruf von Einwilligungen, insbesondere bezogen auf den Einsatz von Cookies und vergleichbaren Technologien, die zur Speicherung, zum Auslesen und zur Verarbeitung von Informationen auf den Endgeräten der Nutzer eingesetzt werden. Im Rahmen dieses Verfahrens werden die Einwilligungen der Nutzer für die Nutzung von Cookies und die damit verbundenen Verarbeitungen von Informationen, einschließlich der im Einwilligungs-Management-Verfahren genannten spezifischen Verarbeitungen und Anbieter, eingeholt. Die Nutzer haben zudem die Möglichkeit, ihre Einwilligungen zu verwalten und zu widerrufen. Die Einwilligungserklärungen werden gespeichert, um eine erneute Abfrage zu vermeiden und den Nachweis der Einwilligung gemäß der gesetzlichen Anforderungen führen zu können. Die Speicherung erfolgt serverseitig und/oder in einem Cookie (sogenanntes Opt-In-Cookie) oder mittels vergleichbarer Technologien, um die Einwilligung einem spezifischen Nutzer oder dessen Gerät zuordnen zu können. Sofern keine spezifischen Angaben zu den Anbietern von Einwilligungs-Management-Diensten vorliegen, gelten folgende allgemeine Hinweise: Die Dauer der Speicherung der Einwilligung beträgt bis zu zwei Jahre. Dabei wird ein pseudonymer Nutzer-Identifikator erstellt, der zusammen mit dem Zeitpunkt der Einwilligung, den Angaben zum Umfang der Einwilligung (z. B. betreffende Kategorien von Cookies und/oder Diensteanbieter) sowie Informationen über den Browser, das System und das verwendete Endgerät gespeichert wird; <strong>Rechtsgrundlagen:</strong> Einwilligung (Art. 6 Abs. 1 S. 1 lit. a) DSGVO).</li></ul>
    <h2 id="m104">Blogs und Publikationsmedien</h2>
    <p>Wir nutzen Blogs oder vergleichbare Mittel der Onlinekommunikation und Publikation (nachfolgend "Publikationsmedium"). Die Daten der Leser werden für die Zwecke des Publikationsmediums nur insoweit verarbeitet, als es für dessen Darstellung und die Kommunikation zwischen Autoren und Lesern oder aus Gründen der Sicherheit erforderlich ist. Im Übrigen verweisen wir auf die Informationen zur Verarbeitung der Besucher unseres Publikationsmediums im Rahmen dieser Datenschutzhinweise.</p>
    <ul class="m-elements"><li><strong>Verarbeitete Datenarten:</strong> Bestandsdaten (z. B. der vollständige Name, Wohnadresse, Kontaktinformationen, Kundennummer, etc.); Kontaktdaten (z. B. Post- und E-Mail-Adressen oder Telefonnummern); Inhaltsdaten (z. B. textliche oder bildliche Nachrichten und Beiträge sowie die sie betreffenden Informationen, wie z. B. Angaben zur Autorenschaft oder Zeitpunkt der Erstellung); Nutzungsdaten (z. B. Seitenaufrufe und Verweildauer, Klickpfade, Nutzungsintensität und -frequenz, verwendete Gerätetypen und Betriebssysteme, Interaktionen mit Inhalten und Funktionen). Meta-, Kommunikations- und Verfahrensdaten (z. B. IP-Adressen, Zeitangaben, Identifikationsnummern, beteiligte Personen).</li><li><strong>Betroffene Personen:</strong> Nutzer (z. B. Webseitenbesucher, Nutzer von Onlinediensten).</li><li><strong>Zwecke der Verarbeitung und berechtigte Interessen:</strong> Feedback (z. B. Sammeln von Feedback via Online-Formular); Bereitstellung unseres Onlineangebotes und Nutzerfreundlichkeit; Sicherheitsmaßnahmen. Organisations- und Verwaltungsverfahren.</li><li><strong>Aufbewahrung und Löschung:</strong> Löschung entsprechend Angaben im Abschnitt "Allgemeine Informationen zur Datenspeicherung und Löschung".</li><li><strong>Rechtsgrundlagen:</strong> Berechtigte Interessen (Art. 6 Abs. 1 S. 1 lit. f) DSGVO).</li></ul>
    <p><strong>Weitere Hinweise zu Verarbeitungsprozessen, Verfahren und Diensten:</strong></p>
    <ul class="m-elements"><li><strong>Kommentare und Beiträge: </strong>Wenn Nutzer Kommentare oder sonstige Beiträge hinterlassen, können ihre IP-Adressen auf Grundlage unserer berechtigten Interessen gespeichert werden. Das erfolgt zu unserer Sicherheit, falls jemand in Kommentaren und Beiträgen widerrechtliche Inhalte hinterlässt (Beleidigungen, verbotene politische Propaganda etc.). In diesem Fall können wir selbst für den Kommentar oder Beitrag belangt werden und sind daher an der Identität des Verfassers interessiert.<br><br>Des Weiteren behalten wir uns vor, auf Grundlage unserer berechtigten Interessen die Angaben der Nutzer zwecks Spamerkennung zu verarbeiten.<br><br>Auf derselben Rechtsgrundlage behalten wir uns vor, im Fall von Umfragen die IP-Adressen der Nutzer für deren Dauer zu speichern und Cookies zu verwenden, um Mehrfachabstimmungen zu vermeiden.<br><br>Die im Rahmen der Kommentare und Beiträge mitgeteilten Informationen zur Person, etwaige Kontakt- sowie Webseiteninformationen als auch die inhaltlichen Angaben werden von uns bis zum Widerspruch der Nutzer dauerhaft gespeichert; <strong>Rechtsgrundlagen:</strong> Berechtigte Interessen (Art. 6 Abs. 1 S. 1 lit. f) DSGVO).</li></ul>
    <h2 id="m182">Kontakt- und Anfrageverwaltung</h2>
    <p>Bei der Kontaktaufnahme mit uns (z. B. per Post, Kontaktformular, E-Mail, Telefon oder via soziale Medien) sowie im Rahmen bestehender Nutzer- und Geschäftsbeziehungen werden die Angaben der anfragenden Personen verarbeitet, soweit dies zur Beantwortung der Kontaktanfragen und etwaiger angefragter Maßnahmen erforderlich ist.</p>
    <ul class="m-elements"><li><strong>Verarbeitete Datenarten:</strong> Kontaktdaten (z. B. Post- und E-Mail-Adressen oder Telefonnummern); Inhaltsdaten (z. B. textliche oder bildliche Nachrichten und Beiträge sowie die sie betreffenden Informationen, wie z. B. Angaben zur Autorenschaft oder Zeitpunkt der Erstellung). Meta-, Kommunikations- und Verfahrensdaten (z. B. IP-Adressen, Zeitangaben, Identifikationsnummern, beteiligte Personen).</li><li><strong>Betroffene Personen:</strong> Kommunikationspartner.</li><li><strong>Zwecke der Verarbeitung und berechtigte Interessen:</strong> Kommunikation; Organisations- und Verwaltungsverfahren; Feedback (z. B. Sammeln von Feedback via Online-Formular). Bereitstellung unseres Onlineangebotes und Nutzerfreundlichkeit.</li><li><strong>Aufbewahrung und Löschung:</strong> Löschung entsprechend Angaben im Abschnitt "Allgemeine Informationen zur Datenspeicherung und Löschung".</li><li><strong>Rechtsgrundlagen:</strong> Berechtigte Interessen (Art. 6 Abs. 1 S. 1 lit. f) DSGVO). Vertragserfüllung und vorvertragliche Anfragen (Art. 6 Abs. 1 S. 1 lit. b) DSGVO).</li></ul>
    <p><strong>Weitere Hinweise zu Verarbeitungsprozessen, Verfahren und Diensten:</strong></p>
    <ul class="m-elements"><li><strong>Kontaktformular: </strong>Bei Kontaktaufnahme über unser Kontaktformular, per E-Mail oder anderen Kommunikationswegen, verarbeiten wir die uns übermittelten personenbezogenen Daten zur Beantwortung und Bearbeitung des jeweiligen Anliegens. Dies umfasst in der Regel Angaben wie Name, Kontaktinformationen und gegebenenfalls weitere Informationen, die uns mitgeteilt werden und zur angemessenen Bearbeitung erforderlich sind. Wir nutzen diese Daten ausschließlich für den angegebenen Zweck der Kontaktaufnahme und Kommunikation; <strong>Rechtsgrundlagen:</strong> Vertragserfüllung und vorvertragliche Anfragen (Art. 6 Abs. 1 S. 1 lit. b) DSGVO), Berechtigte Interessen (Art. 6 Abs. 1 S. 1 lit. f) DSGVO).</li></ul>
    <h2 id="m17">Newsletter und elektronische Benachrichtigungen</h2>
    <p>Wir versenden Newsletter, E-Mails und weitere elektronische Benachrichtigungen (nachfolgend „Newsletter") ausschließlich mit der Einwilligung der Empfänger oder aufgrund einer gesetzlichen Grundlage. Sofern im Rahmen einer Anmeldung zum Newsletter dessen Inhalte genannt werden, sind diese Inhalte für die Einwilligung der Nutzer maßgeblich. Für die Anmeldung zu unserem Newsletter ist normalerweise die Angabe Ihrer E-Mail-Adresse ausreichend. Um Ihnen jedoch einen personalisierten Service bieten zu können, bitten wir gegebenenfalls um die Angabe Ihres Namens für eine persönliche Ansprache im Newsletter oder um weitere Informationen, falls diese für den Zweck des Newsletters notwendig sind.</p>
    <p>Löschung und Einschränkung der Verarbeitung: Wir können die ausgetragenen E-Mail-Adressen bis zu drei Jahren auf Grundlage unserer berechtigten Interessen speichern, bevor wir sie löschen, um eine ehemals gegebene Einwilligung nachweisen zu können. Die Verarbeitung dieser Daten wird auf den Zweck einer potenziellen Abwehr von Ansprüchen beschränkt. Ein individueller Löschungsantrag ist jederzeit möglich, sofern zugleich das ehemalige Bestehen einer Einwilligung bestätigt wird. Im Fall von Pflichten zur dauerhaften Beachtung von Widersprüchen behalten wir uns die Speicherung der E-Mail-Adresse alleine zu diesem Zweck in einer Sperrliste (sogenannte „Blocklist") vor.</p>
    <p>Die Protokollierung des Anmeldeverfahrens erfolgt auf Grundlage unserer berechtigten Interessen zum Zweck des Nachweises seines ordnungsgemäßen Ablaufs. Soweit wir einen Dienstleister mit dem Versand von E-Mails beauftragen, erfolgt dies auf Grundlage unserer berechtigten Interessen an einem effizienten und sicheren Versandsystem.</p>
    <p><strong>Inhalte:</strong> Informationen zu uns, unseren Leistungen, Aktionen und Angeboten.</p>
    <ul class="m-elements"><li><strong>Verarbeitete Datenarten:</strong> Bestandsdaten (z. B. der vollständige Name, Wohnadresse, Kontaktinformationen, Kundennummer, etc.); Kontaktdaten (z. B. Post- und E-Mail-Adressen oder Telefonnummern); Meta-, Kommunikations- und Verfahrensdaten (z. B. IP-Adressen, Zeitangaben, Identifikationsnummern, beteiligte Personen). Nutzungsdaten (z. B. Seitenaufrufe und Verweildauer, Klickpfade, Nutzungsintensität und -frequenz, verwendete Gerätetypen und Betriebssysteme, Interaktionen mit Inhalten und Funktionen).</li><li><strong>Betroffene Personen:</strong> Kommunikationspartner.</li><li><strong>Zwecke der Verarbeitung und berechtigte Interessen:</strong> Direktmarketing (z. B. per E-Mail oder postalisch).</li><li><strong>Rechtsgrundlagen:</strong> Einwilligung (Art. 6 Abs. 1 S. 1 lit. a) DSGVO).</li><li><strong>Widerspruchsmöglichkeit (Opt-Out): </strong>Sie können den Empfang unseres Newsletters jederzeit kündigen, d. h. Ihre Einwilligungen widerrufen, bzw. dem weiteren Empfang widersprechen. Einen Link zur Kündigung des Newsletters finden Sie entweder am Ende eines jeden Newsletters oder können sonst eine der oben angegebenen Kontaktmöglichkeiten, vorzugswürdig E-Mail, hierzu nutzen.</li></ul>
    <p><strong>Weitere Hinweise zu Verarbeitungsprozessen, Verfahren und Diensten:</strong></p>
    <ul class="m-elements"><li><strong>Messung von Öffnungs- und Klickraten: </strong>Die Newsletter enthalten einen sogenannten „Web Beacons", d. h. eine pixelgroße Datei, die beim Öffnen des Newsletters von unserem bzw. dessen Server, sofern wir einen Versanddienstleister einsetzen, abgerufen wird. Im Rahmen dieses Abrufs werden zunächst sowohl technische Informationen, wie beispielsweise Angaben zum Browser und Ihrem System, als auch Ihre IP-Adresse und der Zeitpunkt des Abrufs erhoben. Diese Informationen werden zur technischen Verbesserung unseres Newsletters anhand der technischen Daten oder der Zielgruppen und ihres Leseverhaltens auf Basis ihrer Abruforte ausgewertet; <strong>Rechtsgrundlagen:</strong> Einwilligung (Art. 6 Abs. 1 S. 1 lit. a) DSGVO).</li></ul>
    <h2 id="m638">Werbliche Kommunikation via E-Mail, Post, Fax oder Telefon</h2>
    <p>Wir verarbeiten personenbezogene Daten zu Zwecken der werblichen Kommunikation, die über diverse Kanäle, wie z. B. E-Mail, Telefon, Post oder Fax, entsprechend den gesetzlichen Vorgaben erfolgen kann.</p>
    <p>Die Empfänger haben das Recht, erteilte Einwilligungen jederzeit zu widerrufen oder der werblichen Kommunikation jederzeit kostenlos über die oben genannten Kontaktmöglichkeit zu widersprechen.</p>
    <p>Nach Widerruf oder Widerspruch speichern wir die zum Nachweis der bisherigen Berechtigung erforderlichen Daten zur Kontaktaufnahme oder Zusendung bis zu drei Jahre nach Ablauf des Jahres des Widerrufs oder Widerspruchs auf der Grundlage unserer berechtigten Interessen. Die Verarbeitung dieser Daten ist auf den Zweck einer möglichen Abwehr von Ansprüchen beschränkt. Auf der Grundlage des berechtigten Interesses, den Widerruf bzw. Widerspruch der Nutzer dauerhaft zu beachten, speichern wir ferner die zur Vermeidung einer erneuten Kontaktaufnahme erforderlichen Daten (z. B. je nach Kommunikationskanal die E-Mail-Adresse, Telefonnummer, Name).</p>
    <ul class="m-elements"><li><strong>Verarbeitete Datenarten:</strong> Bestandsdaten (z. B. der vollständige Name, Wohnadresse, Kontaktinformationen, Kundennummer, etc.); Kontaktdaten (z. B. Post- und E-Mail-Adressen oder Telefonnummern). Inhaltsdaten (z. B. textliche oder bildliche Nachrichten und Beiträge sowie die sie betreffenden Informationen, wie z. B. Angaben zur Autorenschaft oder Zeitpunkt der Erstellung).</li><li><strong>Betroffene Personen:</strong> Kommunikationspartner.</li><li><strong>Zwecke der Verarbeitung und berechtigte Interessen:</strong> Direktmarketing (z. B. per E-Mail oder postalisch); Marketing. Absatzförderung.</li><li><strong>Aufbewahrung und Löschung:</strong> Löschung entsprechend Angaben im Abschnitt "Allgemeine Informationen zur Datenspeicherung und Löschung".</li><li><strong>Rechtsgrundlagen:</strong> Einwilligung (Art. 6 Abs. 1 S. 1 lit. a) DSGVO). Berechtigte Interessen (Art. 6 Abs. 1 S. 1 lit. f) DSGVO).</li></ul>
    <h2 id="m136">Präsenzen in sozialen Netzwerken (Social Media)</h2>
    <p>Wir unterhalten Onlinepräsenzen innerhalb sozialer Netzwerke und verarbeiten in diesem Rahmen Nutzerdaten, um mit den dort aktiven Nutzern zu kommunizieren oder Informationen über uns anzubieten.</p>
    <p>Wir weisen darauf hin, dass dabei Nutzerdaten außerhalb des Raumes der Europäischen Union verarbeitet werden können. Hierdurch können sich für die Nutzer Risiken ergeben, weil so zum Beispiel die Durchsetzung der Nutzerrechte erschwert werden könnte.</p>
    <p>Ferner werden die Daten der Nutzer innerhalb sozialer Netzwerke im Regelfall für Marktforschungs- und Werbezwecke verarbeitet. So können beispielsweise anhand des Nutzungsverhaltens und sich daraus ergebender Interessen der Nutzer Nutzungsprofile erstellt werden. Letztere finden möglicherweise wiederum Verwendung, um etwa Werbeanzeigen innerhalb und außerhalb der Netzwerke zu schalten, die mutmaßlich den Interessen der Nutzer entsprechen. Daher werden im Regelfall Cookies auf den Rechnern der Nutzer gespeichert, in denen das Nutzungsverhalten und die Interessen der Nutzer gespeichert werden. Zudem können in den Nutzungsprofilen auch Daten unabhängig der von den Nutzern verwendeten Geräten gespeichert werden (insbesondere, wenn sie Mitglieder der jeweiligen Plattformen und dort eingeloggt sind).</p>
    <p>Für eine detaillierte Darstellung der jeweiligen Verarbeitungsformen und der Widerspruchsmöglichkeiten (Opt-out) verweisen wir auf die Datenschutzerklärungen und Angaben der Betreiber der jeweiligen Netzwerke.</p>
    <p>Auch im Fall von Auskunftsanfragen und der Geltendmachung von Betroffenenrechten weisen wir darauf hin, dass diese am effektivsten bei den Anbietern geltend gemacht werden können. Nur Letztere haben jeweils Zugriff auf die Nutzerdaten und können direkt entsprechende Maßnahmen ergreifen und Auskünfte geben. Sollten Sie dennoch Hilfe benötigen, dann können Sie sich an uns wenden.</p>
    <ul class="m-elements"><li><strong>Verarbeitete Datenarten:</strong> Kontaktdaten (z. B. Post- und E-Mail-Adressen oder Telefonnummern); Inhaltsdaten (z. B. textliche oder bildliche Nachrichten und Beiträge sowie die sie betreffenden Informationen, wie z. B. Angaben zur Autorenschaft oder Zeitpunkt der Erstellung). Nutzungsdaten (z. B. Seitenaufrufe und Verweildauer, Klickpfade, Nutzungsintensität und -frequenz, verwendete Gerätetypen und Betriebssysteme, Interaktionen mit Inhalten und Funktionen).</li><li><strong>Betroffene Personen:</strong> Nutzer (z. B. Webseitenbesucher, Nutzer von Onlinediensten).</li><li><strong>Zwecke der Verarbeitung und berechtigte Interessen:</strong> Kommunikation; Feedback (z. B. Sammeln von Feedback via Online-Formular). Öffentlichkeitsarbeit.</li><li><strong>Aufbewahrung und Löschung:</strong> Löschung entsprechend Angaben im Abschnitt "Allgemeine Informationen zur Datenspeicherung und Löschung".</li><li><strong>Rechtsgrundlagen:</strong> Berechtigte Interessen (Art. 6 Abs. 1 S. 1 lit. f) DSGVO).</li></ul>
    <p><strong>Weitere Hinweise zu Verarbeitungsprozessen, Verfahren und Diensten:</strong></p>
    <ul class="m-elements"><li><strong>Instagram: </strong>Soziales Netzwerk, ermöglicht das Teilen von Fotos und Videos, das Kommentieren und Favorisieren von Beiträgen, Nachrichtenversand, Abonnieren von Profilen und Seiten; <strong>Dienstanbieter:</strong> Meta Platforms Ireland Limited, Merrion Road, Dublin 4, D04 X2K5, Irland; <strong>Rechtsgrundlagen:</strong> Berechtigte Interessen (Art. 6 Abs. 1 S. 1 lit. f) DSGVO); <strong>Website:</strong> <a href="https://www.instagram.com" target="_blank">https://www.instagram.com</a>; <strong>Datenschutzerklärung:</strong> <a href="https://privacycenter.instagram.com/policy/" target="_blank">https://privacycenter.instagram.com/policy/</a>. <strong>Grundlage Drittlandtransfers:</strong> Data Privacy Framework (DPF).</li><li><strong>Facebook-Seiten: </strong>Profile innerhalb des sozialen Netzwerks Facebook - Der Verantwortliche ist gemeinsam mit Meta Platforms Ireland Limited für die Erhebung und Übermittlung von Daten der Besucher unserer Facebook-Seite („Fanpage") verantwortlich. Dazu gehören insbesondere Informationen über das Nutzerverhalten (z. B. angesehene oder interagierte Inhalte, durchgeführte Handlungen) sowie Geräteinformationen (z. B. IP-Adresse, Betriebssystem, Browsertyp, Spracheinstellungen, Cookie-Daten). Näheres hierzu findet sich in der Facebook-Datenrichtlinie: <a href="https://www.facebook.com/privacy/policy/" target="_blank">https://www.facebook.com/privacy/policy/.</a> Facebook verwendet diese Daten auch, um uns über den Dienst „Seiten-Insights" statistische Auswertungen bereitzustellen, die Aufschluss darüber geben, wie Personen mit unserer Seite und deren Inhalten interagieren. Grundlage hierfür ist eine Vereinbarung mit Facebook („Informationen zu Seiten-Insights": <a href="https://www.facebook.com/legal/terms/page_controller_addendum" target="_blank">https://www.facebook.com/legal/terms/page_controller_addendum</a>), in der unter anderem Sicherheitsmaßnahmen sowie die Wahrnehmung der Betroffenenrechte geregelt sind. Weitere Hinweise finden sich hier: <a href="https://www.facebook.com/legal/terms/information_about_page_insights_data" target="_blank">https://www.facebook.com/legal/terms/information_about_page_insights_data.</a> Nutzer können Auskunfts- oder Löschungsanfragen daher direkt an Facebook richten. Die Rechte der Nutzer (insbesondere Auskunft, Löschung, Widerspruch, Beschwerde bei einer Aufsichtsbehörde) bleiben hiervon unberührt. Die gemeinsame Verantwortlichkeit beschränkt sich ausschließlich auf die Erhebung der Daten durch Meta Platforms Ireland Limited (EU). Für die weitere Verarbeitung, einschließlich einer möglichen Übermittlung an Meta Platforms Inc. in den USA, ist allein Meta Platforms Ireland Limited verantwortlich; <strong>Dienstanbieter:</strong> Meta Platforms Ireland Limited, Merrion Road, Dublin 4, D04 X2K5, Irland; <strong>Rechtsgrundlagen:</strong> Berechtigte Interessen (Art. 6 Abs. 1 S. 1 lit. f) DSGVO); <strong>Website:</strong> <a href="https://www.facebook.com" target="_blank">https://www.facebook.com</a>; <strong>Datenschutzerklärung:</strong> <a href="https://www.facebook.com/privacy/policy/" target="_blank">https://www.facebook.com/privacy/policy/</a>. <strong>Grundlage Drittlandtransfers:</strong> Data Privacy Framework (DPF), Standardvertragsklauseln (<a href="https://www.facebook.com/legal/EU_data_transfer_addendum" target="_blank">https://www.facebook.com/legal/EU_data_transfer_addendum</a>).</li><li><strong>LinkedIn: </strong>Soziales Netzwerk - Wir sind gemeinsam mit LinkedIn Irland Unlimited Company für die Erhebung (jedoch nicht die weitere Verarbeitung) von Daten der Besucher verantwortlich, die zur Erstellung der „Page-Insights" (Statistiken) unserer LinkedIn-Profile genutzt werden. Zu diesen Daten gehören Informationen über die Arten von Inhalten, die Nutzer sich ansehen oder mit denen sie interagieren, sowie die von ihnen vorgenommenen Handlungen. Außerdem werden Details über die genutzten Geräte erfasst, wie z. B. IP-Adressen, Betriebssystem, Browsertyp, Spracheinstellungen und Cookie-Daten, sowie Angaben aus den Nutzerprofilen, wie Berufsfunktion, Land, Branche, Hierarchieebene, Unternehmensgröße und Beschäftigungsstatus. Datenschutzinformationen zur Verarbeitung von Nutzerdaten durch LinkedIn können den Datenschutzhinweisen von LinkedIn entnommen werden: <a href="https://www.linkedin.com/legal/privacy-policy" target="_blank">https://www.linkedin.com/legal/privacy-policy.</a><br>Wir haben mit LinkedIn Irland eine spezielle Vereinbarung geschlossen („Page Insights Joint Controller Addendum", <a href="https://legal.linkedin.com/pages-joint-controller-addendum" target="_blank">https://legal.linkedin.com/pages-joint-controller-addendum</a>), in der insbesondere geregelt wird, welche Sicherheitsmaßnahmen LinkedIn beachten muss und in der LinkedIn sich bereit erklärt hat, die Rechte der Betroffenen zu erfüllen (d. h. Nutzer können z. B. Auskunfts- oder Löschungsanfragen direkt an LinkedIn richten). Die Rechte der Nutzer (insbesondere das Recht auf Auskunft, Löschung, Widerspruch und Beschwerde bei der zuständigen Aufsichtsbehörde) werden durch die Vereinbarungen mit LinkedIn nicht eingeschränkt. Die gemeinsame Verantwortlichkeit beschränkt sich auf die Erhebung und Übermittlung der Daten an LinkedIn Irland Unlimited Company, ein Unternehmen mit Sitz in der EU. Die weitere Verarbeitung der Daten obliegt ausschließlich LinkedIn Irland Unlimited Company, insbesondere was die Übermittlung der Daten an die Muttergesellschaft LinkedIn Corporation in den USA betrifft; <strong>Dienstanbieter:</strong> LinkedIn Ireland Unlimited Company, Wilton Plaza, Dublin 2, Irland; <strong>Rechtsgrundlagen:</strong> Berechtigte Interessen (Art. 6 Abs. 1 S. 1 lit. f) DSGVO); <strong>Website:</strong> <a href="https://www.linkedin.com" target="_blank">https://www.linkedin.com</a>; <strong>Datenschutzerklärung:</strong> <a href="https://www.linkedin.com/legal/privacy-policy" target="_blank">https://www.linkedin.com/legal/privacy-policy</a>; <strong>Grundlage Drittlandtransfers:</strong> Data Privacy Framework (DPF), Standardvertragsklauseln (<a href="https://www.linkedin.com/legal/privacy-policy" target="_blank">https://www.linkedin.com/legal/privacy-policy</a>). <strong>Widerspruchsmöglichkeit (Opt-Out):</strong> <a href="https://www.linkedin.com/psettings/guest-controls/retargeting-opt-out" target="_blank">https://www.linkedin.com/psettings/guest-controls/retargeting-opt-out</a>.</li></ul>
    <h2 id="m328">Plug-ins und eingebettete Funktionen sowie Inhalte</h2>
    <p>Wir binden Funktions- und Inhaltselemente in unser Onlineangebot ein, die von den Servern ihrer jeweiligen Anbieter (nachfolgend als „Drittanbieter" bezeichnet) bezogen werden. Dabei kann es sich zum Beispiel um Grafiken, Videos oder Stadtpläne handeln (nachfolgend einheitlich als „Inhalte" bezeichnet).</p>
    <p>Die Einbindung setzt immer voraus, dass die Drittanbieter dieser Inhalte die IP-Adresse der Nutzer verarbeiten, da sie ohne IP-Adresse die Inhalte nicht an deren Browser senden könnten. Die IP-Adresse ist damit für die Darstellung dieser Inhalte oder Funktionen erforderlich. Wir bemühen uns, nur solche Inhalte zu verwenden, deren jeweilige Anbieter die IP-Adresse lediglich zur Auslieferung der Inhalte anzuwenden. Drittanbieter können ferner sogenannte Pixel-Tags (unsichtbare Grafiken, auch als „Web Beacons" bezeichnet) für statistische oder Marketingzwecke einsetzen. Durch die „Pixel-Tags" können Informationen, wie etwa der Besucherverkehr auf den Seiten dieser Website, ausgewertet werden. Die pseudonymen Informationen können darüber hinaus in Cookies auf dem Gerät der Nutzer gespeichert werden und unter anderem technische Auskünfte zum Browser und zum Betriebssystem, zu verweisenden Websites, zur Besuchszeit sowie weitere Angaben zur Nutzung unseres Onlineangebots enthalten, aber auch mit solchen Informationen aus anderen Quellen verbunden werden.</p>
    <p><strong>Hinweise zu Rechtsgrundlagen:</strong> Sofern wir die Nutzer um ihre Einwilligung in den Einsatz der Drittanbieter bitten, stellt die Rechtsgrundlage der Datenverarbeitung die Erlaubnis dar. Ansonsten werden die Nutzerdaten auf Grundlage unserer berechtigten Interessen (d. h. Interesse an effizienten, wirtschaftlichen und empfängerfreundlichen Leistungen) verarbeitet. In diesem Zusammenhang möchten wir Sie auch auf die Informationen zur Verwendung von Cookies in dieser Datenschutzerklärung hinweisen.</p>
    <ul class="m-elements"><li><strong>Verarbeitete Datenarten:</strong> Nutzungsdaten (z. B. Seitenaufrufe und Verweildauer, Klickpfade, Nutzungsintensität und -frequenz, verwendete Gerätetypen und Betriebssysteme, Interaktionen mit Inhalten und Funktionen). Meta-, Kommunikations- und Verfahrensdaten (z. B. IP-Adressen, Zeitangaben, Identifikationsnummern, beteiligte Personen).</li><li><strong>Betroffene Personen:</strong> Nutzer (z. B. Webseitenbesucher, Nutzer von Onlinediensten).</li><li><strong>Zwecke der Verarbeitung und berechtigte Interessen:</strong> Bereitstellung unseres Onlineangebotes und Nutzerfreundlichkeit.</li><li><strong>Aufbewahrung und Löschung:</strong> Löschung entsprechend Angaben im Abschnitt "Allgemeine Informationen zur Datenspeicherung und Löschung". Speicherung von Cookies von bis zu 2 Jahren (Sofern nicht anders angegeben, können Cookies und ähnliche Speichermethoden für einen Zeitraum von zwei Jahren auf den Geräten der Nutzer gespeichert werden.).</li><li><strong>Rechtsgrundlagen:</strong> Einwilligung (Art. 6 Abs. 1 S. 1 lit. a) DSGVO). Berechtigte Interessen (Art. 6 Abs. 1 S. 1 lit. f) DSGVO).</li></ul>
    <h2 id="m15">Änderung und Aktualisierung</h2>
    <p>Wir bitten Sie, sich regelmäßig über den Inhalt unserer Datenschutzerklärung zu informieren. Wir passen die Datenschutzerklärung an, sobald die Änderungen der von uns durchgeführten Datenverarbeitungen dies erforderlich machen. Wir informieren Sie, sobald durch die Änderungen eine Mitwirkungshandlung Ihrerseits (z. B. Einwilligung) oder eine sonstige individuelle Benachrichtigung erforderlich wird.</p>
    <p>Sofern wir in dieser Datenschutzerklärung Adressen und Kontaktinformationen von Unternehmen und Organisationen angeben, bitten wir zu beachten, dass die Adressen sich über die Zeit ändern können und bitten die Angaben vor Kontaktaufnahme zu prüfen.</p>
    <h2 id="m42">Begriffsdefinitionen</h2>
    <p>In diesem Abschnitt erhalten Sie eine Übersicht über die in dieser Datenschutzerklärung verwendeten Begrifflichkeiten. Soweit die Begrifflichkeiten gesetzlich definiert sind, gelten deren gesetzliche Definitionen. Die nachfolgenden Erläuterungen sollen dagegen vor allem dem Verständnis dienen.</p>
    <ul class="glossary"><li><strong>Beschäftigte:</strong> Als Beschäftigte werden Personen bezeichnet, die in einem Beschäftigungsverhältnis stehen, sei es als Mitarbeiter, Angestellte oder in ähnlichen Positionen. Ein Beschäftigungsverhältnis ist eine rechtliche Beziehung zwischen einem Arbeitgeber und einem Arbeitnehmer, die durch einen Arbeitsvertrag oder eine Vereinbarung festgelegt wird. Es beinhaltet die Verpflichtung des Arbeitgebers, dem Arbeitnehmer eine Vergütung zu zahlen, während der Arbeitnehmer seine Arbeitsleistung erbringt. Das Beschäftigungsverhältnis umfasst verschiedene Phasen, darunter die Begründung, in der der Arbeitsvertrag geschlossen wird, die Durchführung, in der der Arbeitnehmer seine Arbeitstätigkeit ausübt, und die Beendigung, wenn das Beschäftigungsverhältnis endet, sei es durch Kündigung, Aufhebungsvertrag oder anderweitig. Beschäftigtendaten sind alle Informationen, die sich auf diese Personen beziehen und im Kontext ihrer Beschäftigung stehen. Dies umfasst Aspekte wie persönliche Identifikationsdaten, Identifikationsnummern, Gehalts- und Bankdaten, Arbeitszeiten, Urlaubsansprüche, Gesundheitsdaten und Leistungsbeurteilungen.</li><li><strong>Bestandsdaten:</strong> Bestandsdaten umfassen wesentliche Informationen, die für die Identifikation und Verwaltung von Vertragspartnern, Benutzerkonten, Profilen und ähnlichen Zuordnungen notwendig sind. Diese Daten können u.a. persönliche und demografische Angaben wie Namen, Kontaktinformationen (Adressen, Telefonnummern, E-Mail-Adressen), Geburtsdaten und spezifische Identifikatoren (Benutzer-IDs) beinhalten. Bestandsdaten bilden die Grundlage für jegliche formelle Interaktion zwischen Personen und Diensten, Einrichtungen oder Systemen, indem sie eine eindeutige Zuordnung und Kommunikation ermöglichen.</li><li><strong>Inhaltsdaten:</strong> Inhaltsdaten umfassen Informationen, die im Zuge der Erstellung, Bearbeitung und Veröffentlichung von Inhalten aller Art generiert werden. Diese Kategorie von Daten kann Texte, Bilder, Videos, Audiodateien und andere multimediale Inhalte einschließen, die auf verschiedenen Plattformen und Medien veröffentlicht werden. Inhaltsdaten sind nicht nur auf den eigentlichen Inhalt beschränkt, sondern beinhalten auch Metadaten, die Informationen über den Inhalt selbst liefern, wie Tags, Beschreibungen, Autoreninformationen und Veröffentlichungsdaten.</li><li><strong>Kontaktdaten:</strong> Kontaktdaten sind essentielle Informationen, die die Kommunikation mit Personen oder Organisationen ermöglichen. Sie umfassen u.a. Telefonnummern, postalische Adressen und E-Mail-Adressen, sowie Kommunikationsmittel wie soziale Medien-Handles und Instant-Messaging-Identifikatoren.</li><li><strong>Meta-, Kommunikations- und Verfahrensdaten:</strong> Meta-, Kommunikations- und Verfahrensdaten sind Kategorien, die Informationen über die Art und Weise enthalten, wie Daten verarbeitet, übermittelt und verwaltet werden. Meta-Daten, auch bekannt als Daten über Daten, umfassen Informationen, die den Kontext, die Herkunft und die Struktur anderer Daten beschreiben. Sie können Angaben zur Dateigröße, dem Erstellungsdatum, dem Autor eines Dokuments und den Änderungshistorien beinhalten. Kommunikationsdaten erfassen den Austausch von Informationen zwischen Nutzern über verschiedene Kanäle, wie E-Mail-Verkehr, Anrufprotokolle, Nachrichten in sozialen Netzwerken und Chat-Verläufe, inklusive der beteiligten Personen, Zeitstempel und Übertragungswege. Verfahrensdaten beschreiben die Prozesse und Abläufe innerhalb von Systemen oder Organisationen, einschließlich Workflow-Dokumentationen, Protokolle von Transaktionen und Aktivitäten, sowie Audit-Logs, die zur Nachverfolgung und Überprüfung von Vorgängen verwendet werden.</li><li><strong>Nutzungsdaten:</strong> Nutzungsdaten beziehen sich auf Informationen, die erfassen, wie Nutzer mit digitalen Produkten, Dienstleistungen oder Plattformen interagieren. Diese Daten umfassen eine breite Palette von Informationen, die aufzeigen, wie Nutzer Anwendungen nutzen, welche Funktionen sie bevorzugen, wie lange sie auf bestimmten Seiten verweilen und über welche Pfade sie durch eine Anwendung navigieren. Nutzungsdaten können auch die Häufigkeit der Nutzung, Zeitstempel von Aktivitäten, IP-Adressen, Geräteinformationen und Standortdaten einschließen. Sie sind besonders wertvoll für die Analyse des Nutzerverhaltens, die Optimierung von Benutzererfahrungen, das Personalisieren von Inhalten und das Verbessern von Produkten oder Dienstleistungen. Darüber hinaus spielen Nutzungsdaten eine entscheidende Rolle beim Erkennen von Trends, Vorlieben und möglichen Problembereichen innerhalb digitaler Angebote.</li><li><strong>Personenbezogene Daten:</strong> "Personenbezogene Daten" sind alle Informationen, die sich auf eine identifizierte oder identifizierbare natürliche Person (im Folgenden "betroffene Person") beziehen; als identifizierbar wird eine natürliche Person angesehen, die direkt oder indirekt, insbesondere mittels Zuordnung zu einer Kennung wie einem Namen, zu einer Kennnummer, zu Standortdaten, zu einer Online-Kennung (z. B. Cookie) oder zu einem oder mehreren besonderen Merkmalen identifiziert werden kann, die Ausdruck der physischen, physiologischen, genetischen, psychischen, wirtschaftlichen, kulturellen oder sozialen Identität dieser natürlichen Person sind.</li><li><strong>Protokolldaten:</strong> Protokolldaten sind Informationen über Ereignisse oder Aktivitäten, die in einem System oder Netzwerk protokolliert wurden. Diese Daten enthalten typischerweise Informationen wie Zeitstempel, IP-Adressen, Benutzeraktionen, Fehlermeldungen und andere Details über die Nutzung oder den Betrieb eines Systems. Protokolldaten werden oft zur Analyse von Systemproblemen, zur Sicherheitsüberwachung oder zur Erstellung von Leistungsberichten verwendet.</li><li><strong>Verantwortlicher:</strong> Als "Verantwortlicher" wird die natürliche oder juristische Person, Behörde, Einrichtung oder andere Stelle, die allein oder gemeinsam mit anderen über die Zwecke und Mittel der Verarbeitung von personenbezogenen Daten entscheidet, bezeichnet.</li><li><strong>Verarbeitung:</strong> "Verarbeitung" ist jeder mit oder ohne Hilfe automatisierter Verfahren ausgeführte Vorgang oder jede solche Vorgangsreihe im Zusammenhang mit personenbezogenen Daten. Der Begriff reicht weit und umfasst praktisch jeden Umgang mit Daten, sei es das Erheben, das Auswerten, das Speichern, das Übermitteln oder das Löschen.</li></ul>
    <p class="seal"><a href="https://datenschutz-generator.de/" title="Rechtstext von Dr. Schwenke - für weitere Informationen bitte anklicken." target="_blank" rel="noopener noreferrer nofollow">Erstellt mit kostenlosem Datenschutz-Generator.de von Dr. Thomas Schwenke</a></p>
  </div>
</section>
'''
    return unused

build_impressum()
build_datenschutz()
print("legal done")

# ==========================================================================
# BLOG
# ==========================================================================

ARTICLES = [
    dict(slug="heizkostenverteiler-fernablesbar-2026", tag="Energie & Gebäude", date="7. Dezember 2026", read="4 Min.",
         cats=["mietverwaltung", "weg"],
         title="Fernablesbare Heizkostenverteiler: Was Vermieter und WEGs bis 31.12.2026 erledigen müssen",
         seo_title="Fernablesbare Heizkostenverteiler: Frist 31.12.",
         teaser="Bis 31.12.2026 müssen Heizkostenverteiler und Wärmezähler fernablesbar sein. Was Vermieter und WEGs in Mainz jetzt tun sollten, um 3 % Kürzung zu vermeiden.",
         related_service=("WEG-Verwaltung", "leistungen/weg-verwaltung.html", "Wir behalten Fristen wie die Heizkostenverordnung für Ihre Gemeinschaft im Blick und setzen sie rechtzeitig um."),
         faq=[
            ("Müssen Heizkostenverteiler bis Ende 2026 ausgetauscht werden?",
             "Nicht zwingend ausgetauscht, aber fernablesbar gemacht: Nicht fernablesbare Heizkostenverteiler, Wärme- und Warmwasserzähler müssen bis 31.12.2026 nachgerüstet oder ersetzt werden (§ 5 Abs. 3 HeizkostenV). Ausnahmen gelten bei technischer Unmöglichkeit oder unangemessenem Aufwand."),
            ("Dürfen Mieter die Heizkosten kürzen, wenn die Zähler nicht fernablesbar sind?",
             "Ja. Hat der Vermieter keine fernablesbare Ausstattung installiert, obwohl er dazu verpflichtet ist, darf der Mieter seinen Anteil an den Heiz- und Warmwasserkosten um 3 Prozent kürzen (§ 12 Abs. 1 HeizkostenV). Dasselbe gilt, wenn die vorgeschriebenen Verbrauchsinformationen fehlen."),
            ("Was bedeutet fernablesbar bei Heizkostenverteilern?",
             "Die Werte können ausgelesen werden, ohne dass jemand die Wohnung betreten muss, meist per Funk. Auch Walk-by- oder Drive-by-Systeme, bei denen der Ableser vor dem Haus steht, erfüllen die Vorgabe."),
         ],
         html='''
<p>Zum 31. Dezember 2026 endet eine Übergangsfrist der Heizkostenverordnung: Alle Heizkostenverteiler sowie Wärme- und Warmwasserzähler in Gebäuden mit zentraler Heizung oder Warmwasserversorgung müssen dann fernablesbar sein. Betroffen sind Vermieter von Mehrfamilienhäusern und Wohnungseigentümergemeinschaften. Wer die Frist verpasst, muss ab 2027 mit Kürzungen in der Heizkostenabrechnung rechnen.</p>

<h2>Was die Heizkostenverordnung verlangt</h2>
<p>Seit der Novelle von Dezember 2021 dürfen nur noch fernablesbare Erfassungsgeräte neu eingebaut werden. „Fernablesbar“ heißt: Die Werte lassen sich auslesen, ohne dass jemand die Wohnung betritt, meist per Funk. Auch Walk-by- oder Drive-by-Systeme reichen aus. Geräte, die nach dem 1. Dezember 2022 eingebaut werden, müssen zusätzlich an ein Smart-Meter-Gateway anbindbar und mit Systemen anderer Hersteller kompatibel sein.</p>
<p>Für ältere Geräte gilt die Übergangsfrist, die jetzt abläuft: Nicht fernablesbare Heizkostenverteiler (etwa die klassischen Röhrchen mit Verdunstungsflüssigkeit) sowie Wärme- und Warmwasserzähler ohne Funkmodul müssen bis 31.12.2026 nachgerüstet oder ersetzt werden (§ 5 Abs. 3 HeizkostenV). Eine Ausnahme gibt es nur, wenn das im Einzelfall technisch nicht möglich ist oder einen unangemessenen Aufwand bzw. eine unbillige Härte bedeuten würde. Nicht erfasst sind z. B. Kaltwasserzähler und Wohnungen mit eigener Gasetagenheizung.</p>

<h2>Was droht, wenn die Frist verpasst wird?</h2>
<p>Hat der Vermieter keine fernablesbare Ausstattung installiert, obwohl er dazu verpflichtet ist, darf der Mieter seinen Anteil an den Heiz- und Warmwasserkosten um 3 Prozent kürzen (§ 12 Abs. 1 HeizkostenV). Dasselbe Kürzungsrecht gilt, wenn die vorgeschriebenen Verbrauchsinformationen fehlen: Sobald fernablesbare Geräte verbaut sind, müssen Mieter seit 2022 monatlich über ihren Verbrauch informiert werden (§ 6a HeizkostenV).</p>
<p>Für Wohnungseigentümer ist ein Detail wichtig: Das Kürzungsrecht gilt zwischen Mieter und Vermieter, nicht zwischen einem Eigentümer und der Gemeinschaft. Über die Geräte entscheidet aber in der Regel die WEG. Vermietende Eigentümer tragen also das Risiko, sind bei der Umsetzung aber auf ihre Gemeinschaft angewiesen.</p>
<p>Wie viel noch zu tun ist, zeigt eine Umfrage des Verwalterverbands VDIV: Anfang 2025 waren erst 58 Prozent der Wohnungseigentümergemeinschaften und 61 Prozent der Mietobjekte vollständig umgerüstet. Messdienstleister sind zum Jahresende entsprechend ausgelastet.</p>

<h2>Was Sie jetzt konkret tun sollten</h2>
<p><strong>Vermieter</strong> sollten beim Messdienst schriftlich bestätigen lassen, dass alle Geräte fernablesbar sind, und offene Termine zur Nachrüstung jetzt festmachen. Sollen Geräte gemietet statt gekauft werden, müssen die Mieter vorher unter Angabe der Kosten informiert werden; widerspricht die Mehrheit innerhalb eines Monats, ist die Anmietung unzulässig (§ 4 Abs. 2 HeizkostenV).</p>
<p><strong>Wohnungseigentümer</strong> sollten bei ihrer Verwaltung nachfragen, ob die Umrüstung beauftragt ist. Fehlt ein Beschluss, sollte die Verwaltung zügig handeln, im Zweifel mit einem Umlaufbeschluss oder einer außerordentlichen Versammlung.</p>

<div class="article-box">
  <h3>Das Wichtigste in Kürze</h3>
  <ul>
    <li>Frist: Bis 31.12.2026 müssen alle Heizkostenverteiler, Wärme- und Warmwasserzähler fernablesbar sein.</li>
    <li>Ab 2027 dürfen Mieter bei fehlender Fernablesbarkeit ihren Heizkostenanteil um 3 % kürzen.</li>
    <li>Fernablesbare Geräte bedeuten zugleich: monatliche Verbrauchsinformation an die Mieter.</li>
    <li>In der WEG entscheidet die Gemeinschaft, das Risiko trägt der vermietende Eigentümer.</li>
  </ul>
</div>

<div class="article-box article-box-gold">
  <h3>Unser Praxistipp</h3>
  <p>Lassen Sie sich vom Messdienstleister eine Geräteliste je Wohnung mit dem Vermerk „fernablesbar ja/nein“ geben, und gleichen Sie sie mit der letzten Heizkostenabrechnung ab. So sehen Sie in fünf Minuten, ob Handlungsbedarf besteht. Prüfen Sie dabei auch, ob die monatlichen Verbrauchsinformationen tatsächlich bei Ihren Mietern ankommen, etwa über ein Portal oder per E-Mail.</p>
</div>

<h2>Häufige Fragen</h2>
<h3>Müssen Heizkostenverteiler bis Ende 2026 ausgetauscht werden?</h3>
<p>Nicht zwingend ausgetauscht, aber fernablesbar gemacht: Nicht fernablesbare Geräte müssen bis 31.12.2026 nachgerüstet oder ersetzt werden. Ausnahmen gelten bei technischer Unmöglichkeit oder unangemessenem Aufwand.</p>
<h3>Dürfen Mieter die Heizkosten kürzen, wenn die Zähler nicht fernablesbar sind?</h3>
<p>Ja, um 3 Prozent ihres Anteils an den Heiz- und Warmwasserkosten. Dasselbe gilt, wenn die vorgeschriebenen Verbrauchsinformationen fehlen.</p>
<h3>Was bedeutet fernablesbar?</h3>
<p>Die Werte können ausgelesen werden, ohne dass jemand die Wohnung betritt. Auch Walk-by- oder Drive-by-Systeme genügen.</p>

<p>Sie suchen eine Verwaltung für Ihre WEG oder Ihr Mehrfamilienhaus in Mainz und Umgebung, die solche Fristen frühzeitig umsetzt? <a href="../../kontakt.html">Sprechen Sie uns an</a>. Mehr zur <a href="../../leistungen/weg-verwaltung.html">WEG-Verwaltung</a> und zur <a href="../../leistungen/mietverwaltung.html">Mietverwaltung</a>, oder lesen Sie, welche <a href="nebenkostenabrechnung-fehler.html">Fehler in der Nebenkostenabrechnung</a> Vermieter am häufigsten machen.</p>

<div class="article-sources">
  <h3>Quellen</h3>
  <ul>
    <li><a href="https://www.gesetze-im-internet.de/heizkostenv/__5.html" target="_blank" rel="noopener">§ 5 Heizkostenverordnung (Ausstattung, Fernablesbarkeit, Frist)</a>, gesetze-im-internet.de, abgerufen 7.12.2026</li>
    <li><a href="https://www.gesetze-im-internet.de/heizkostenv/__12.html" target="_blank" rel="noopener">§ 12 Heizkostenverordnung (Kürzungsrecht)</a>, abgerufen 7.12.2026</li>
    <li><a href="https://www.gesetze-im-internet.de/heizkostenv/__6a.html" target="_blank" rel="noopener">§ 6a Heizkostenverordnung (Verbrauchsinformationen)</a>, abgerufen 7.12.2026</li>
    <li><a href="https://www.gesetze-im-internet.de/heizkostenv/__4.html" target="_blank" rel="noopener">§ 4 Heizkostenverordnung (Anmietung der Ausstattung)</a>, abgerufen 7.12.2026</li>
    <li><a href="https://vdiv.de/presse/details/frist-laeuft-ab-umruestung-auf-fernauslesbare-messgeraete-in-wohngebaeuden-bis-jahresende-2026-verpflichtend" target="_blank" rel="noopener">VDIV Deutschland: Frist läuft ab – Umrüstung auf fernauslesbare Messgeräte</a>, abgerufen 7.12.2026</li>
  </ul>
  <p class="article-disclaimer">Dieser Beitrag dient der allgemeinen Information und ersetzt keine Rechts- oder Steuerberatung. Stand: 7. Dezember 2026.</p>
</div>
'''),
    dict(slug="balkonkraftwerk-mieter-bgh-urteil", tag="Mietrecht", date="30. November 2026", read="4 Min.",
         cats=["mietverwaltung", "weg"],
         title="Balkonkraftwerk: BGH stärkt Mieter – was Vermieter und WEGs jetzt wissen müssen",
         seo_title="Balkonkraftwerk Mieter: BGH-Urteil 2026",
         teaser="Der BGH hat am 25.11.2026 entschieden: Optik allein reicht nicht, um ein Balkonkraftwerk zu verbieten. Was das für Vermieter und Eigentümergemeinschaften in Mainz bedeutet.",
         related_service=("Mietverwaltung", "leistungen/mietverwaltung.html", "Wir prüfen Anträge Ihrer Mieter, holen nötige Beschlüsse der WEG ein und dokumentieren die Auflagen sauber."),
         faq=[
            ("Darf der Vermieter ein Balkonkraftwerk verbieten?",
             "Nur in Ausnahmefällen. Mieter haben nach § 554 BGB einen Anspruch auf Erlaubnis für ein Steckersolargerät, es sei denn, die Anbringung ist dem Vermieter im Einzelfall unzumutbar. Eine rein optische Veränderung genügt dafür nach dem BGH-Urteil vom 25.11.2026 nicht."),
            ("Muss der Mieter ein ohne Erlaubnis montiertes Balkonkraftwerk entfernen?",
             "Nicht unbedingt. Hätte der Mieter einen Anspruch auf die Erlaubnis gehabt, kann der Vermieter die Beseitigung nach Treu und Glauben in der Regel nicht verlangen (BGH, VIII ZR 248/25)."),
            ("Was gilt in einer Eigentümergemeinschaft?",
             "Wohnungseigentümer können von der Gemeinschaft verlangen, dass ihnen ein Steckersolargerät gestattet wird (§ 20 Abs. 2 WEG). Über das Wie, etwa Art und Ort der Montage, entscheidet die Gemeinschaft per Beschluss."),
         ],
         html='''
<p>Am 25. November 2026 hat der Bundesgerichtshof ein Grundsatzurteil zu Balkonkraftwerken in Mietwohnungen gesprochen (VIII ZR 248/25). Die Kernaussage: Ein Vermieter kann ein Steckersolargerät nicht allein deshalb ablehnen, weil es die Optik des Hauses verändert. Das betrifft private Vermieter ebenso wie Eigentümer vermieteter Wohnungen in einer WEG.</p>

<h2>Worum ging es?</h2>
<p>Eine Wohnungsgenossenschaft hatte einem Mieter ein Balkonkraftwerk erlaubt, allerdings nur unterhalb der Brüstung und ohne optische Beeinträchtigung. Der Mieter montierte die Module trotzdem außen am Balkon. Die Genossenschaft verlangte den Rückbau und unterlag in Landgericht und BGH.</p>
<p>Der BGH stellt klar: Die Anlage war zwar ohne wirksame Erlaubnis angebracht. Der Mieter hatte aber nach § 554 BGB einen Anspruch darauf, sie anbringen zu dürfen. Wer etwas verlangt, das er sofort wieder gestatten müsste, handelt treuwidrig. Ob die Anbringung dem Vermieter unzumutbar ist, entscheidet eine Abwägung im Einzelfall. Die Befürchtung eines „Flickenteppichs“ an der Fassade oder eine nur abstrakte Blendgefahr reichen dafür nicht. Auch ein Beschluss der Genossenschaftsgremien, der Außenmontage generell verbietet, half der Vermieterin nicht.</p>

<h2>Was bedeutet das für Sie als Vermieter?</h2>
<p>Pauschale Verbote, etwa im Mietvertrag oder in einer Hausordnung, sind nicht mehr haltbar: Vereinbarungen zum Nachteil des Mieters sind nach § 554 Abs. 2 BGB unwirksam. Sie dürfen aber Bedingungen stellen, die sachlich begründet sind, zum Beispiel eine fachgerechte, sturmsichere Befestigung, den Nachweis einer Haftpflichtversicherung oder die Anmeldung im Marktstammdatenregister. Wenn Sie ablehnen wollen, brauchen Sie konkrete Gründe, etwa eine nachweisbare Gefährdung oder eine echte Beeinträchtigung Dritter, und Sie müssen diese im Streitfall belegen.</p>

<h2>Und in der Eigentümergemeinschaft?</h2>
<p>Hier gibt es eine zweite Ebene: Seit Oktober 2024 gehören Steckersolargeräte zu den privilegierten baulichen Veränderungen. Jeder Wohnungseigentümer kann von der Gemeinschaft verlangen, dass ihm die Anbringung gestattet wird (§ 20 Abs. 2 WEG). Die Gemeinschaft entscheidet aber über die Art der Durchführung, etwa über Farbe, Montageort oder Befestigung. Für vermietende Eigentümer heißt das: Bevor Sie Ihrem Mieter zusagen, sollte die Gestattung der WEG vorliegen, sonst geraten Sie zwischen Mieter und Gemeinschaft.</p>

<div class="article-box">
  <h3>Das Wichtigste in Kürze</h3>
  <ul>
    <li>BGH, 25.11.2026 (VIII ZR 248/25): Optische Gründe allein reichen nicht, um ein Balkonkraftwerk zu verbieten.</li>
    <li>Mieter haben nach § 554 BGB grundsätzlich einen Anspruch auf Erlaubnis.</li>
    <li>Ein Rückbau kann treuwidrig sein, wenn der Anspruch auf Erlaubnis bestanden hätte.</li>
    <li>In der WEG: Anspruch auf Gestattung (§ 20 Abs. 2 WEG), die Gemeinschaft regelt das Wie.</li>
  </ul>
</div>

<div class="article-box article-box-gold">
  <h3>Unser Praxistipp</h3>
  <p>Legen Sie für Ihr Haus oder Ihre WEG eine einheitliche Regel fest: bevorzugter Montageort, zulässige Befestigung, Farbe der Module, Versicherungsnachweis. In der WEG am besten als Beschluss für alle künftigen Anträge. So entscheiden Sie schnell, gleich und nachvollziehbar, statt jeden Antrag einzeln zu verhandeln.</p>
</div>

<h2>Häufige Fragen</h2>
<h3>Darf der Vermieter ein Balkonkraftwerk verbieten?</h3>
<p>Nur in Ausnahmefällen, wenn die Anbringung im Einzelfall unzumutbar ist. Eine rein optische Veränderung genügt nicht.</p>
<h3>Muss der Mieter ein ohne Erlaubnis montiertes Gerät entfernen?</h3>
<p>Nicht unbedingt: Hätte er Anspruch auf die Erlaubnis gehabt, ist ein Rückbauverlangen in der Regel treuwidrig.</p>
<h3>Was gilt in einer Eigentümergemeinschaft?</h3>
<p>Eigentümer haben Anspruch auf Gestattung, über Art und Ort der Montage beschließt die Gemeinschaft.</p>

<p>Sie suchen eine Verwaltung in Mainz und Umgebung, die Anträge wie diese rechtssicher und zügig bearbeitet? <a href="../../kontakt.html">Sprechen Sie uns an</a>. Mehr zur <a href="../../leistungen/mietverwaltung.html">Mietverwaltung</a> und zur <a href="../../leistungen/weg-verwaltung.html">WEG-Verwaltung</a>.</p>

<div class="article-sources">
  <h3>Quellen</h3>
  <ul>
    <li><a href="https://www.bundesgerichtshof.de/SharedDocs/Pressemitteilungen/DE/2026/2026226.html" target="_blank" rel="noopener">BGH, Pressemitteilung Nr. 226/2026 zum Urteil vom 25.11.2026, VIII ZR 248/25</a>, abgerufen 30.11.2026</li>
    <li><a href="https://www.gesetze-im-internet.de/bgb/__554.html" target="_blank" rel="noopener">§ 554 BGB (Barrierereduzierung, E-Mobilität, Einbruchschutz, Steckersolargeräte)</a>, abgerufen 30.11.2026</li>
    <li><a href="https://www.gesetze-im-internet.de/woeigg/__20.html" target="_blank" rel="noopener">§ 20 WEG (Bauliche Veränderungen)</a>, abgerufen 30.11.2026</li>
  </ul>
  <p class="article-disclaimer">Dieser Beitrag dient der allgemeinen Information und ersetzt keine Rechts- oder Steuerberatung. Stand: 30. November 2026.</p>
</div>
'''),
    dict(slug="mietrecht-reform-indexmiete-2026", tag="Mietrecht", date="26. Oktober 2026", read="5 Min.",
         cats=["mietverwaltung", "kapitalanleger"],
         title="Mietrechtsreform 2026: Was der geplante Deckel für Indexmieten für Vermieter bedeutet",
         seo_title="Mietrechtsreform 2026: Indexmiete & Co.",
         teaser="Indexmiete, Möblierungszuschlag, Kurzzeitmiete, Schonfrist: Der Bundestag berät die Mietrechtsreform. Was geplant ist, was davon gilt und was Vermieter in Mainz jetzt tun können.",
         related_service=("Sondereigentumsverwaltung", "leistungen/se-verwaltung.html", "Wir behalten Gesetzesänderungen für Ihre vermietete Wohnung im Blick und passen Verträge und Mieterhöhungen rechtzeitig an."),
         faq=[
            ("Wird die Indexmiete abgeschafft?",
             "Nein. Der Regierungsentwurf sieht vor, dass in Gebieten mit angespanntem Wohnungsmarkt der Teil einer jährlichen Indexsteigerung über 3 Prozent nur noch zur Hälfte an die Miete weitergegeben werden darf. Beschlossen ist das noch nicht (Stand 26.10.2026)."),
            ("Gilt die Mietrechtsreform schon?",
             "Nein. Der Gesetzentwurf (BT-Drucksache 21/6807) wurde am 9. Juli 2026 im Bundestag beraten, am 14. Oktober 2026 hörte der Rechtsausschuss Sachverständige an. Zweite und dritte Lesung stehen aus; bis dahin gilt das bisherige Recht."),
            ("Gilt in Mainz die Mietpreisbremse?",
             "Ja. Nach der Landesverordnung Rheinland-Pfalz vom 16. September 2025 gehört Mainz zu den Gebieten mit Mietpreisbremse."),
         ],
         html='''
<p>Am 14. Oktober 2026 hat der Rechtsausschuss des Bundestags Sachverständige zur geplanten Mietrechtsreform angehört. Der Gesetzentwurf der Bundesregierung (BT-Drucksache 21/6807) würde vor allem Vermieter mit Indexmietverträgen und möblierten Wohnungen treffen. Wichtig vorab: Beschlossen ist noch nichts. Es gilt weiter das bisherige Recht.</p>

<h2>Was ist geplant?</h2>
<p><strong>Indexmiete:</strong> Heute folgt eine Indexmiete vollständig dem Verbraucherpreisindex. Künftig soll in Gebieten mit angespanntem Wohnungsmarkt der Anteil einer jährlichen Indexsteigerung, der über 3 Prozent liegt, nur zur Hälfte berücksichtigt werden. Beispiel: Steigt der Index in einem Jahr um 5 Prozent, dürfte die Miete nur um 4 Prozent steigen.</p>
<p><strong>Möblierungszuschlag:</strong> Im Bereich der Mietpreisbremse soll der Zuschlag für Möbel gesetzlich geregelt werden. Er soll sich am Zeitwert der Einrichtung orientieren und dem Mieter vor Vertragsschluss offengelegt werden müssen. Bei vollmöblierten Wohnungen soll ein Zuschlag von bis zu 10 Prozent der Miete als angemessen gelten.</p>
<p><strong>Kurzzeitvermietung:</strong> Die Ausnahme vom Mieterschutz für Wohnraum zum „vorübergehenden Gebrauch“ soll grundsätzlich nur noch für bis zu sechs Monate gelten.</p>
<p><strong>Schonfrist:</strong> Zahlt ein Mieter seine Rückstände vollständig nach, soll künftig – einmal im Mietverhältnis – auch eine ordentliche Kündigung wegen Zahlungsverzugs unwirksam werden, nicht nur die fristlose.</p>
<p><strong>Modernisierung:</strong> Die Grenze für das vereinfachte Verfahren bei Modernisierungsmieterhöhungen soll von 10.000 auf 20.000 Euro je Wohnung steigen.</p>

<h2>Wie wurde der Entwurf bewertet?</h2>
<p>Die Anhörung zeigte die erwartete Spaltung: Haus &amp; Grund lehnt den Entwurf ab, weil er vor allem private Kleinvermieter einschränke. Der Deutsche Mieterbund begrüßt ihn grundsätzlich, fordert aber weitergehende Regeln. Wie der Entwurf am Ende aussieht, entscheidet sich in den Ausschussberatungen.</p>

<h2>Was bedeutet das für Vermieter in Mainz?</h2>
<p>Mainz gehört nach der rheinland-pfälzischen Landesverordnung vom September 2025 zu den Gebieten mit Mietpreisbremse. Ob und wo der Indexdeckel greift, hängt von der späteren Gebietsbestimmung ab. Wer in Mainz eine Indexmiete vereinbart hat oder plant, sollte aber damit rechnen. Für die Rendite einer Kapitalanlage bedeutet das: In Jahren mit hoher Inflation würde ein Teil der Steigerung nicht mehr ankommen. Bei möblierten Wohnungen wird die saubere Dokumentation des Möblierungszuschlags wichtiger.</p>

<div class="article-box">
  <h3>Das Wichtigste in Kürze</h3>
  <ul>
    <li>Status: Regierungsentwurf, Anhörung am 14.10.2026, noch nicht beschlossen.</li>
    <li>Indexmiete: Steigerung über 3 % pro Jahr soll nur zur Hälfte zählen (angespannte Märkte).</li>
    <li>Möblierungszuschlag: Offenlegung vor Vertragsschluss, Orientierung am Zeitwert.</li>
    <li>Kurzzeitmiete max. 6 Monate; Schonfrist auch bei ordentlicher Kündigung (einmalig).</li>
  </ul>
</div>

<div class="article-box article-box-gold">
  <h3>Unser Praxistipp</h3>
  <p>Ändern Sie bestehende Verträge jetzt nicht überstürzt. Nutzen Sie die Zeit, um Ihre Unterlagen zu ordnen: Liste der Möbel mit Anschaffungsdatum und -preis, Berechnung des Möblierungszuschlags, Übersicht aller Indexmietverträge mit dem Datum der letzten Anpassung. Dann sind Sie startklar, egal wie das Gesetz am Ende aussieht.</p>
</div>

<h2>Häufige Fragen</h2>
<h3>Wird die Indexmiete abgeschafft?</h3>
<p>Nein. Geplant ist eine Dämpfung jährlicher Steigerungen über 3 Prozent in angespannten Märkten.</p>
<h3>Gilt die Mietrechtsreform schon?</h3>
<p>Nein. Zweite und dritte Lesung im Bundestag stehen aus; bis dahin gilt das bisherige Recht.</p>
<h3>Gilt in Mainz die Mietpreisbremse?</h3>
<p>Ja, nach der Landesverordnung Rheinland-Pfalz vom 16. September 2025.</p>

<p>Sie vermieten in Mainz und möchten, dass jemand Gesetzesänderungen für Sie im Blick behält? <a href="../../kontakt.html">Sprechen Sie uns an</a>. Mehr zur <a href="../../leistungen/se-verwaltung.html">Sondereigentumsverwaltung</a> und zur <a href="../../leistungen/mietverwaltung.html">Mietverwaltung</a>.</p>

<div class="article-sources">
  <h3>Quellen</h3>
  <ul>
    <li><a href="https://www.bundestag.de/ausschuesse/recht-verbraucherschutz/sitzungen/1216992-1216992" target="_blank" rel="noopener">Deutscher Bundestag: Anhörung zu Änderungen des Rechts der Wohn- und Geschäftsraummiete, 14.10.2026</a>, abgerufen 26.10.2026</li>
    <li>Deutscher Bundestag, Drucksache 21/6807 (Gesetzentwurf der Bundesregierung, 01.07.2026)</li>
    <li><a href="https://umwelt-online.de/recht/bau/laender/rp/mietschv.htm" target="_blank" rel="noopener">Landesverordnung Rheinland-Pfalz über Gebiete mit Mietpreisbegrenzung vom 16.09.2025</a>, abgerufen 26.10.2026</li>
  </ul>
  <p class="article-disclaimer">Dieser Beitrag dient der allgemeinen Information und ersetzt keine Rechts- oder Steuerberatung. Stand: 26. Oktober 2026.</p>
</div>
'''),
    dict(slug="immobilie-verkaufen-alte-heizung", tag="Verkauf", date="28. September 2026", read="4 Min.",
         cats=["verkauf"],
         title="Immobilie mit Gas- oder Ölheizung verkaufen: Was das neue Heizungsgesetz für Käufer und Verkäufer ändert",
         seo_title="Haus mit Gasheizung verkaufen: Was gilt?",
         teaser="Seit 29. Juli 2026 gilt das Gebäudemodernisierungsgesetz. Was Verkäufer und Käufer von Häusern mit Gas- oder Ölheizung jetzt wissen müssen, mit Blick auf Mainz.",
         related_service=("Immobilienbewertung", "leistungen/immobilienbewertung.html", "Wir ordnen Heizung, Energieausweis und Sanierungsbedarf realistisch in den Wert Ihrer Immobilie ein."),
         faq=[
            ("Muss der Käufer die alte Gasheizung austauschen?",
             "Nein. Die frühere Austauschpflicht für alte Heizkessel ist mit dem Gebäudemodernisierungsgesetz entfallen. Eine funktionierende Heizung darf weiterbetrieben und repariert werden."),
            ("Welche Pflichten hat der Käufer eines Hauses?",
             "Bei Ein- und Zweifamilienhäusern muss der neue Eigentümer innerhalb von zwei Jahren nach dem Eigentumsübergang eine ungedämmte oberste Geschossdecke (oder das Dach) und ungedämmte, zugängliche Heizungs- und Warmwasserleitungen in unbeheizten Räumen dämmen (§§ 35, 69 GModG)."),
            ("Wann muss der Energieausweis vorliegen?",
             "Der Verkäufer muss ihn spätestens bei der Besichtigung vorlegen und nach Vertragsschluss übergeben. Ab 2027 gelten neue Vorgaben für Inhalt und Form."),
         ],
         html='''
<p>Viele Verkäufer in Mainz und Umgebung haben in den letzten Jahren gezögert: Ist ein Haus mit Gas- oder Ölheizung überhaupt noch gut verkäuflich? Seit dem 29. Juli 2026 gilt das neue Gebäudemodernisierungsgesetz (GModG). Es bringt mehr Klarheit, aber auch neue Kostenfragen, die Käufer heute in ihre Kalkulation einbeziehen.</p>

<h2>Was sich mit dem GModG geändert hat</h2>
<p>Die Pflicht, beim Heizungstausch mindestens 65 Prozent erneuerbare Energien zu nutzen, ist gestrichen. Auch die Austauschpflicht für Heizkessel, die älter als 30 Jahre sind, ist entfallen. Eine bestehende, funktionierende Gas- oder Ölheizung darf also weiterlaufen und repariert werden. Das ist für Verkäufer eine gute Nachricht: Der Käufer muss nicht sofort in eine neue Heizung investieren.</p>
<p>Wer allerdings nach dem 29. Juli 2026 eine neue Gas- oder Ölheizung einbaut, fällt unter die sogenannte Bio-Treppe (§ 43 GModG): Ab 2029 müssen mindestens 10 Prozent des Brennstoffs biogen sein, ab 2030 15 Prozent, ab 2035 30 Prozent und ab 2040 60 Prozent. Zusätzlich hat die Bundesregierung ein Gesetz zu einer Grüngasquote angekündigt. Wie stark Gas und Öl dadurch teurer werden, ist noch offen.</p>

<h2>Welche Pflichten übernimmt der Käufer?</h2>
<p>Beim Kauf eines Ein- oder Zweifamilienhauses bleiben zwei Nachrüstpflichten, für die der neue Eigentümer zwei Jahre ab Eigentumsübergang Zeit hat: die Dämmung einer bisher ungedämmten obersten Geschossdecke oder alternativ des Dachs (§ 35 GModG) und die Dämmung zugänglicher, ungedämmter Heizungs- und Warmwasserleitungen in unbeheizten Räumen (§ 69 GModG). Die Kosten sind meist überschaubar, gehören aber in jede seriöse Kaufpreisverhandlung.</p>
<p>Für Käufer, die vermieten wollen, ist ein weiterer Punkt wichtig: Für neu eingebaute Gas- und Ölheizungen sollen sich Vermieter und Mieter ab 2028 die CO2-Kosten und Netzentgelte hälftig teilen, ab 2029 auch Mehrkosten für den Bio-Anteil. Das schmälert die Rendite und spricht beim Heizungstausch eher für Alternativen.</p>

<h2>Was heißt das für den Verkaufspreis?</h2>
<p>Käufer rechnen heute genauer: Alter und Zustand der Heizung, Energieausweis, Dämmstandard und absehbare Investitionen fließen in ihr Angebot ein. Ein Haus mit alter Heizung ist gut verkäuflich, wenn der Verkäufer offen mit den Fakten umgeht. Unklare oder fehlende Unterlagen dagegen führen fast immer zu Preisabschlägen, weil der Käufer ein Risiko einpreist.</p>

<div class="article-box">
  <h3>Das Wichtigste in Kürze</h3>
  <ul>
    <li>Seit 29.07.2026: keine 65-%-Pflicht, keine Austauschpflicht für alte Kessel.</li>
    <li>Neue Gas-/Ölheizungen: Bio-Treppe ab 2029 (10 %) bis 2040 (60 %).</li>
    <li>Käufer von Ein-/Zweifamilienhäusern: oberste Geschossdecke und Rohre binnen 2 Jahren dämmen.</li>
    <li>Energieausweis spätestens bei der Besichtigung vorlegen.</li>
  </ul>
</div>

<div class="article-box article-box-gold">
  <h3>Unser Praxistipp</h3>
  <p>Stellen Sie vor dem Verkauf eine Heizungsmappe zusammen: Baujahr und Wartungsprotokolle der Heizung, letzte Schornsteinfegerbescheinigung, Energieausweis, Angaben zur Dämmung von Dach und Leitungen. Mit diesen Unterlagen beantworten Sie die wichtigsten Käuferfragen schon im Exposé und verhindern, dass Unsicherheit zu einem Preisabschlag wird.</p>
</div>

<h2>Häufige Fragen</h2>
<h3>Muss der Käufer die alte Gasheizung austauschen?</h3>
<p>Nein, die Austauschpflicht für alte Kessel ist entfallen. Die Heizung darf weiterlaufen und repariert werden.</p>
<h3>Welche Pflichten hat der Käufer eines Hauses?</h3>
<p>Oberste Geschossdecke und zugängliche Leitungen in unbeheizten Räumen innerhalb von zwei Jahren dämmen, falls noch nicht geschehen.</p>
<h3>Wann muss der Energieausweis vorliegen?</h3>
<p>Spätestens bei der Besichtigung; ab 2027 gelten neue Vorgaben.</p>

<p>Sie überlegen, Ihre Immobilie in Mainz oder Umgebung zu verkaufen? Wir ordnen Heizung und Sanierungsbedarf realistisch ein. <a href="../../kontakt.html">Sprechen Sie uns an</a> oder lesen Sie mehr zu <a href="../../leistungen/immobilienverkauf.html">Immobilienverkauf</a> und <a href="../../leistungen/immobilienbewertung.html">Immobilienbewertung</a>. Passend dazu: <a href="immobilie-verkaufen-mainz.html">Immobilie verkaufen in Mainz – Ablauf und Preisfehler</a>.</p>

<div class="article-sources">
  <h3>Quellen</h3>
  <ul>
    <li><a href="https://www.gmodg.bund.de/GModG/DE/Home/startseite/GModG_News/GModG_News-node.html" target="_blank" rel="noopener">GModG-Infoportal der Bundesregierung</a>, abgerufen 28.09.2026</li>
    <li><a href="https://www.bundesregierung.de/breg-de/aktuelles/neues-gebaeudemodernisierungsgesetz-2430284" target="_blank" rel="noopener">Bundesregierung: Neues Gebäudemodernisierungsgesetz in Kraft getreten</a>, abgerufen 28.09.2026</li>
    <li><a href="https://www.haufe.de/wissen/immobilien/gebaeudemodernisierungsgesetz" target="_blank" rel="noopener">Haufe: GModG statt GEG – das neue Heizungsgesetz 2026</a>, abgerufen 28.09.2026</li>
  </ul>
  <p class="article-disclaimer">Dieser Beitrag dient der allgemeinen Information und ersetzt keine Rechts- oder Steuerberatung. Stand: 28. September 2026.</p>
</div>
'''),
    dict(slug="hausgeld-wirtschaftsplan-weg", tag="WEG", date="24. August 2026", read="4 Min.",
         cats=["weg", "kapitalanleger"],
         title="Hausgeld und Wirtschaftsplan: Warum Ihre WEG großzügig kalkulieren darf",
         seo_title="Hausgeld & Wirtschaftsplan: großzügig planen",
         teaser="Der BGH gibt Eigentümergemeinschaften bei Hausgeldvorschüssen weiten Spielraum. Warum ein realistischer Wirtschaftsplan Sonderumlagen verhindert und worauf Eigentümer in Mainz achten sollten.",
         related_service=("WEG-Verwaltung", "leistungen/weg-verwaltung.html", "Wir kalkulieren Wirtschaftspläne realistisch statt beschlussfreundlich, damit Ihre Gemeinschaft jederzeit zahlungsfähig ist."),
         faq=[
            ("Kann man den Wirtschaftsplan anfechten, wenn das Hausgeld zu hoch ist?",
             "Nur in klaren Fällen. Nach dem BGH (Urteil vom 26.9.2025, V ZR 108/24) haben Eigentümer bei Positionen und Höhe der Vorschüsse ein weites Ermessen. Anfechtbar ist der Beschluss nur, wenn schon bei der Beschlussfassung offensichtlich war, dass die Vorschüsse erheblich zu hoch oder zu niedrig sind."),
            ("Was passiert mit zu viel gezahltem Hausgeld?",
             "Es geht nicht verloren. Über die Jahresabrechnung wird abgerechnet; ein Überschuss wird verrechnet oder ausgezahlt, je nach Beschluss der Gemeinschaft."),
            ("Muss es für die Erhaltungsrücklage einen konkreten Reparaturbedarf geben?",
             "Nein. Die Gemeinschaft muss eine angemessene Rücklage ansammeln (§ 19 Abs. 2 Nr. 4 WEG), auch ohne konkret anstehende Maßnahme."),
         ],
         html='''
<p>Wenn der Wirtschaftsplan auf der Eigentümerversammlung vorgestellt wird, fällt oft der Satz: „Das ist doch viel zu hoch angesetzt.“ Doch ein knapp gerechnetes Hausgeld ist kein Erfolg, sondern ein Risiko. Der Bundesgerichtshof hat klargestellt, dass Gemeinschaften bei der Kalkulation weiten Spielraum haben (Urteil vom 26.9.2025, V ZR 108/24). Anfang August 2026 hat der Infodienst Recht und Steuern der LBS erneut auf diese Entscheidung hingewiesen, zu Recht, denn sie betrifft jede WEG.</p>

<h2>Was der BGH entschieden hat</h2>
<p>Ein Eigentümer hatte die Hausgeldvorschüsse angefochten und vier Positionen als überhöht gerügt, darunter 12.000 Euro für Rechtsberatung und 20.000 Euro Zuführung zur Erhaltungsrücklage. Der BGH wies die Klage ab. Die Eigentümer haben bei der Frage, welche Kosten sie einstellen und in welcher Höhe, ein weites Ermessen. Anfechtbar ist ein Vorschussbeschluss nur, wenn schon bei der Beschlussfassung klar erkennbar war, dass die Vorschüsse erheblich zu hoch sind oder deutlich hinter dem Bedarf zurückbleiben.</p>
<p>Besonders wichtig: Für die Erhaltungsrücklage braucht es keinen konkreten Reparaturbedarf. Das Gesetz verlangt eine angemessene Rücklage (§ 19 Abs. 2 Nr. 4 WEG), und über deren Höhe entscheidet die Gemeinschaft ebenfalls mit weitem Ermessen.</p>

<h2>Warum zu knappes Hausgeld teuer wird</h2>
<p>Der Wirtschaftsplan ist eine Prognose: Er soll die zu erwartenden Ausgaben des Jahres decken und Nachforderungen am Jahresende vermeiden. Wird zu knapp kalkuliert, fehlt der Gemeinschaft im Laufe des Jahres Geld. Rechnungen bleiben liegen, Handwerker warten, und am Ende kommt die Sonderumlage, oft dann, wenn sie am wenigsten passt. Zu viel gezahltes Hausgeld dagegen geht nicht verloren, sondern wird über die Jahresabrechnung ausgeglichen.</p>

<h2>Was bedeutet das für Sie als Eigentümer?</h2>
<p>Für Selbstnutzer heißt das: Ein höherer Vorschuss ist kein Zeichen schlechter Verwaltung, sondern meist von Vorsicht. Für Kapitalanleger ist es wichtig, das Hausgeld richtig einzuordnen: Nur der umlagefähige Teil kann über die Nebenkosten an Mieter weitergegeben werden, die Zuführung zur Erhaltungsrücklage nicht. Fragen Sie bei der Versammlung gezielt nach, welche Positionen geschätzt sind und warum.</p>

<div class="article-box">
  <h3>Das Wichtigste in Kürze</h3>
  <ul>
    <li>BGH (V ZR 108/24): weites Ermessen bei Positionen und Höhe der Hausgeldvorschüsse.</li>
    <li>Anfechtbar nur, wenn die Fehlkalkulation bei Beschlussfassung offensichtlich war.</li>
    <li>Erhaltungsrücklage: angemessene Zuführung auch ohne konkreten Reparaturbedarf.</li>
    <li>Zu knapp kalkuliert führt oft zur Sonderumlage; Überschüsse werden abgerechnet.</li>
  </ul>
</div>

<div class="article-box article-box-gold">
  <h3>Unser Praxistipp</h3>
  <p>Achten Sie darauf, dass der Wirtschaftsplan auf einer tagesaktuellen Buchhaltung und einem Instandhaltungsplan aus der Objektbegehung beruht. Dann lässt sich jede Position begründen, die Versammlung entscheidet schneller, und Anfechtungen haben kaum Angriffsfläche.</p>
</div>

<h2>Häufige Fragen</h2>
<h3>Kann man den Wirtschaftsplan anfechten, wenn das Hausgeld zu hoch ist?</h3>
<p>Nur, wenn die Überhöhung bei der Beschlussfassung offensichtlich war. Ansonsten haben die Eigentümer weites Ermessen.</p>
<h3>Was passiert mit zu viel gezahltem Hausgeld?</h3>
<p>Es wird über die Jahresabrechnung verrechnet oder ausgezahlt.</p>
<h3>Braucht die Erhaltungsrücklage einen konkreten Anlass?</h3>
<p>Nein, eine angemessene Rücklage ist gesetzlich vorgesehen.</p>

<p>Sie wünschen sich für Ihre WEG in Mainz und Umgebung Wirtschaftspläne, die realistisch statt beschlussfreundlich gerechnet sind? <a href="../../kontakt.html">Sprechen Sie uns an</a>. Mehr zur <a href="../../leistungen/weg-verwaltung.html">WEG-Verwaltung</a> oder lesen Sie: <a href="sondereigentumsverwaltung-kapitalanleger.html">Warum Kapitalanleger WEG- und SE-Verwaltung brauchen</a>.</p>

<div class="article-sources">
  <h3>Quellen</h3>
  <ul>
    <li><a href="https://www.haufe.de/immobilien/verwaltung/bgh-bei-hausgeldvorschuessen-haben-eigentuemer-viel-spielraum_258_663888.html" target="_blank" rel="noopener">Haufe: BGH – Bei Hausgeldvorschüssen haben Eigentümer viel Spielraum (zu BGH, Urteil vom 26.9.2025, V ZR 108/24)</a>, abgerufen 24.08.2026</li>
    <li><a href="https://www.gesetze-im-internet.de/woeigg/__28.html" target="_blank" rel="noopener">§ 28 WEG (Wirtschaftsplan, Jahresabrechnung)</a>, abgerufen 24.08.2026</li>
    <li><a href="https://www.gesetze-im-internet.de/woeigg/__19.html" target="_blank" rel="noopener">§ 19 WEG (Ordnungsmäßige Verwaltung, Erhaltungsrücklage)</a>, abgerufen 24.08.2026</li>
  </ul>
  <p class="article-disclaimer">Dieser Beitrag dient der allgemeinen Information und ersetzt keine Rechts- oder Steuerberatung. Stand: 24. August 2026.</p>
</div>
'''),
    dict(slug="gebaeudemodernisierungsgesetz-vermieter-weg", tag="Energie & Gebäude", date="30. Juli 2026", read="5 Min.",
         cats=["mietverwaltung", "weg"],
         title="Neues Heizungsgesetz in Kraft: Was das Gebäudemodernisierungsgesetz für Vermieter und WEGs bedeutet",
         seo_title="Gebäudemodernisierungsgesetz: Was gilt jetzt?",
         teaser="Seit 29. Juli 2026 gilt das Gebäudemodernisierungsgesetz: keine 65-%-Pflicht mehr, dafür Bio-Treppe und neue Kostenteilung. Was Vermieter und WEGs in Mainz jetzt wissen müssen.",
         related_service=("WEG-Verwaltung", "leistungen/weg-verwaltung.html", "Wir bereiten Heizungsentscheidungen für Ihre Gemeinschaft mit Kosten, Fristen und Alternativen beschlussreif auf."),
         faq=[
            ("Gilt die 65-Prozent-Regel für neue Heizungen noch?",
             "Nein. Mit dem Gebäudemodernisierungsgesetz, das am 29. Juli 2026 in Kraft getreten ist, wurde die Pflicht gestrichen, beim Heizungstausch mindestens 65 Prozent erneuerbare Energien zu nutzen."),
            ("Was ist die Bio-Treppe?",
             "Neu eingebaute Gas- und Ölheizungen müssen schrittweise steigende Anteile biogener Brennstoffe oder Wasserstoff nutzen: mindestens 10 Prozent ab 2029, 15 Prozent ab 2030, 30 Prozent ab 2035 und 60 Prozent ab 2040 (§ 43 GModG)."),
            ("Muss eine funktionierende alte Heizung ausgetauscht werden?",
             "Nein. Bestehende Heizungen dürfen weiterbetrieben und repariert werden; die frühere Austauschpflicht für alte Kessel ist entfallen."),
         ],
         html='''
<p>Nach langer Debatte ist es entschieden: Bundestag und Bundesrat haben am 10. Juli 2026 das Gebäudemodernisierungsgesetz (GModG) verabschiedet, das das bisherige Gebäudeenergiegesetz ablöst. Am 28. Juli wurde es verkündet, seit dem 29. Juli 2026 gelten die neuen Heizungsregeln. Für Vermieter und Eigentümergemeinschaften ändert sich damit die Grundlage für jede Heizungsentscheidung.</p>

<h2>Was ist neu?</h2>
<p>Die bekannteste Regel des alten „Heizungsgesetzes“ ist gestrichen: Neue Heizungen müssen nicht mehr zu mindestens 65 Prozent mit erneuerbaren Energien betrieben werden. Auch die Beratungspflicht vor dem Einbau einer fossilen Heizung und die Austauschpflicht für alte Heizkessel sind entfallen. Eigentümer können die Heiztechnik wieder weitgehend frei wählen, auch eine neue Gas- oder Ölheizung ist zulässig.</p>
<p>Dafür gibt es eine neue Pflicht für fossile Neuanlagen, die sogenannte Bio-Treppe (§ 43 GModG). Wer ab dem 29. Juli 2026 eine Gas- oder Ölheizung einbaut, muss steigende Anteile biogener Brennstoffe oder Wasserstoff nutzen: mindestens 10 Prozent ab 2029, 15 Prozent ab 2030, 30 Prozent ab 2035 und 60 Prozent ab 2040. Außerdem soll die Bundesregierung bis 1. Dezember 2026 ein Gesetz zu einer Grüngasquote für Gas- und Heizöllieferanten vorlegen.</p>

<h2>Was bedeutet das für Vermieter?</h2>
<p>Für Vermieter ist vor allem die neue Kostenteilung wichtig. Wer nach dem 29. Juli 2026 eine Gas- oder Ölheizung einbaut, soll ab 2028 die CO2-Kosten und die Gasnetzentgelte hälftig mit seinen Mietern teilen, unabhängig vom energetischen Zustand des Gebäudes. Ab 2029 kommt die Hälfte der Mehrkosten für den Bio-Anteil hinzu. Diese Bestandteile müssen in der Heizkostenabrechnung nachvollziehbar ausgewiesen werden. Eine neue fossile Heizung ist also kurzfristig günstiger in der Anschaffung, langfristig aber mit höheren laufenden Kosten für den Vermieter verbunden. Für bestehende Heizungen bleibt es bei der bisherigen Aufteilung nach dem Stufenmodell.</p>

<h2>Was bedeutet das für Eigentümergemeinschaften?</h2>
<p>In einer WEG entscheidet die Gemeinschaft über die zentrale Heizung. Der Wegfall der 65-Prozent-Pflicht nimmt Zeitdruck aus vielen Versammlungen. Trotzdem lohnt es sich, Heizungsentscheidungen nicht nur nach dem Anschaffungspreis zu treffen: Bio-Treppe, steigende CO2-Preise und eine mögliche Grüngasquote wirken über die gesamte Laufzeit einer Heizung von 20 Jahren und mehr. Sinnvoll ist ein Vergleich der Gesamtkosten verschiedener Varianten, bevor die Gemeinschaft beschließt.</p>

<div class="article-box">
  <h3>Das Wichtigste in Kürze</h3>
  <ul>
    <li>Seit 29.07.2026 gilt das GModG; die 65-%-Pflicht ist gestrichen.</li>
    <li>Bestehende Heizungen dürfen weiterlaufen, keine Austauschpflicht mehr.</li>
    <li>Neue Gas-/Ölheizungen: Bio-Treppe von 10 % (2029) bis 60 % (2040).</li>
    <li>Vermieter tragen bei neuen fossilen Heizungen ab 2028 die Hälfte von CO2-Kosten und Netzentgelten.</li>
  </ul>
</div>

<div class="article-box article-box-gold">
  <h3>Unser Praxistipp</h3>
  <p>Steht in Ihrem Haus oder Ihrer WEG in den nächsten Jahren ein Heizungstausch an, lassen Sie sich mindestens zwei Varianten mit einer Kostenrechnung über 20 Jahre aufstellen: Anschaffung, Brennstoff inklusive Bio-Anteil, CO2-Kosten, Wartung und, bei Vermietung, Ihr Anteil an der Kostenteilung. Erst dann wird sichtbar, welche Heizung wirklich günstiger ist.</p>
</div>

<h2>Häufige Fragen</h2>
<h3>Gilt die 65-Prozent-Regel noch?</h3>
<p>Nein, sie wurde mit dem GModG zum 29. Juli 2026 gestrichen.</p>
<h3>Was ist die Bio-Treppe?</h3>
<p>Ein steigender Pflichtanteil biogener Brennstoffe für neu eingebaute Gas- und Ölheizungen, von 10 % ab 2029 bis 60 % ab 2040.</p>
<h3>Muss eine funktionierende alte Heizung raus?</h3>
<p>Nein, sie darf weiterlaufen und repariert werden.</p>

<p>Sie möchten, dass Ihre WEG oder Ihr Mehrfamilienhaus in Mainz und Umgebung bei Heizungsfragen gut beraten entscheidet? <a href="../../kontakt.html">Sprechen Sie uns an</a>. Mehr zur <a href="../../leistungen/weg-verwaltung.html">WEG-Verwaltung</a> und zur <a href="../../leistungen/mietverwaltung.html">Mietverwaltung</a>.</p>

<div class="article-sources">
  <h3>Quellen</h3>
  <ul>
    <li><a href="https://www.gmodg.bund.de/GModG/DE/Home/startseite/GModG_News/GModG_News-node.html" target="_blank" rel="noopener">GModG-Infoportal der Bundesregierung: Inhalt und Verfahren</a>, abgerufen 30.07.2026</li>
    <li><a href="https://www.bundesregierung.de/breg-de/aktuelles/neues-gebaeudemodernisierungsgesetz-2430284" target="_blank" rel="noopener">Bundesregierung: Neues Gebäudemodernisierungsgesetz in Kraft getreten (29.07.2026)</a>, abgerufen 30.07.2026</li>
    <li><a href="https://www.bundestag.de/dokumente/textarchiv/2026/kw28-de-heizungsgesetz-1194534" target="_blank" rel="noopener">Deutscher Bundestag: Bundestag beschließt Heizungsgesetz-Novelle</a>, abgerufen 30.07.2026</li>
  </ul>
  <p class="article-disclaimer">Dieser Beitrag dient der allgemeinen Information und ersetzt keine Rechts- oder Steuerberatung. Stand: 30. Juli 2026.</p>
</div>
'''),
    dict(slug="weg-verwaltung-wechseln", tag="WEG", date="15. Juni 2026", read="6 Min.",
         cats=["weg"],
         title="WEG-Verwaltung wechseln: So gelingt der Verwalterwechsel Schritt für Schritt",
         seo_title="WEG-Verwaltung wechseln: So geht's",
         teaser="Unzufrieden mit der Hausverwaltung? So wechselt Ihre WEG den Verwalter: Fristen, Beschluss, Übergabe, inkl. Checkliste für Mainz & Rhein-Main.",
         related_service=("WEG-Verwaltung", "leistungen/weg-verwaltung.html", "Verwaltung für Wohnungseigentümergemeinschaften: rechtssicher und transparent."),
         html='''
<p>Nicht erreichbar, Abrechnungen zu spät, Beschlüsse bleiben liegen: Wenn die Verwaltung nicht funktioniert, leidet die ganze Eigentümergemeinschaft. Die gute Nachricht: Ein Verwalterwechsel ist einfacher, als viele denken, wenn er strukturiert angegangen wird.</p>

<h2>Wann ist ein Verwalterwechsel sinnvoll?</h2>
<p>Nicht jede Unzufriedenheit rechtfertigt gleich einen Wechsel. Es gibt aber klare Warnsignale, bei denen Eigentümergemeinschaften handeln sollten:</p>
<ul>
<li>Jahresabrechnung und Wirtschaftsplan kommen regelmäßig zu spät oder sind fehlerhaft</li>
<li>Beschlüsse aus Eigentümerversammlungen werden nicht oder nur schleppend umgesetzt</li>
<li>Die Verwaltung ist für Eigentümer und Beirat schlecht bis gar nicht erreichbar</li>
<li>Instandhaltungsmaßnahmen werden verschleppt, das Objekt verliert sichtbar an Zustand</li>
<li>Es fehlt jede Transparenz über Kosten, Aufträge und laufende Vorgänge</li>
</ul>

<h2>Die rechtliche Grundlage: Bestellung und Abberufung</h2>
<p>Seit der WEG-Reform kann der Verwalter jederzeit abberufen werden: ein wichtiger Grund ist nicht mehr erforderlich. Der Verwaltervertrag endet dann spätestens sechs Monate nach der Abberufung. Für den Wechsel braucht es einen Mehrheitsbeschluss der Eigentümerversammlung.</p>
<p>Praktisch heißt das: Die Gemeinschaft sammelt Angebote neuer Verwaltungen, setzt den Punkt auf die Tagesordnung der nächsten Versammlung (oder beruft eine außerordentliche ein) und beschließt Abberufung und Neubestellung idealerweise im selben Termin.</p>

<h2>Der Ablauf in fünf Schritten</h2>
<p>So läuft ein sauberer Verwalterwechsel in der Praxis ab:</p>
<ul>
<li>1. Angebote einholen: Zwei bis drei Verwaltungen anfragen, Leistungskatalog und Kosten vergleichen</li>
<li>2. Kandidaten prüfen: Referenzen, regionale Präsenz, Erreichbarkeit und digitale Prozesse hinterfragen</li>
<li>3. Beschluss fassen: Abberufung der alten und Bestellung der neuen Verwaltung in der Eigentümerversammlung</li>
<li>4. Übergabe organisieren: Unterlagen, Konten, Verträge und laufende Vorgänge, das übernimmt die neue Verwaltung</li>
<li>5. Kommunikation: Eigentümer, Mieter und Dienstleister über den Wechsel informieren</li>
</ul>

<h2>Worauf Sie bei der neuen Verwaltung achten sollten</h2>
<p>Der häufigste Fehler beim Wechsel: Es wird nur auf den Preis geschaut. Eine Verwaltung, die pro Einheit zwei Euro günstiger ist, aber Abrechnungen verspätet liefert und Beschlüsse nicht umsetzt, kostet die Gemeinschaft am Ende deutlich mehr.</p>
<p>Entscheidend sind stattdessen: eine digitale Vorgangsverwaltung, nachvollziehbare Prozesse für Schadensmeldungen und Beschlussumsetzung, schnelle Rückmeldungen und regionale Präsenz für kurzfristige Objekttermine.</p>

<h2>Fazit</h2>
<p>Ein Verwalterwechsel ist kein Hexenwerk: Mehrheitsbeschluss, saubere Übergabe, klare Kommunikation. Wichtig ist, dass die neue Verwaltung die Übernahme strukturiert führt, dann merken Eigentümer vom Wechsel vor allem eines: dass es endlich funktioniert.</p>
'''),
    dict(slug="nebenkostenabrechnung-fehler", tag="Vermietung", date="28. Mai 2026", read="7 Min.",
         cats=["mietverwaltung", "kapitalanleger"],
         title="Nebenkostenabrechnung: Die 7 häufigsten Fehler, und wie Vermieter sie vermeiden",
         seo_title="Nebenkostenabrechnung: 7 häufige Fehler",
         teaser="Formfehler, verpasste Fristen, falsche Umlageschlüssel: Die 7 häufigsten Fehler in der Nebenkostenabrechnung und wie private Vermieter sie sicher vermeiden.",
         related_service=("Mietverwaltung", "leistungen/mietverwaltung.html", "Komplette Betreuung Ihrer Mietobjekte: von der Korrespondenz bis zur Abrechnung."),
         html='''
<p>Die Betriebskostenabrechnung ist die häufigste Streitquelle zwischen Vermietern und Mietern, und die häufigste Fehlerquelle für private Vermieter. Wer hier Formfehler macht, verliert im Zweifel bares Geld: Nachforderungen verfallen, Kürzungen drohen.</p>

<h2>Fehler 1: Die Abrechnungsfrist verpassen</h2>
<p>Die wichtigste Regel: Die Abrechnung muss dem Mieter spätestens zwölf Monate nach Ende des Abrechnungszeitraums zugehen. Wer die Frist verpasst, kann Nachzahlungen nicht mehr verlangen: Guthaben muss er trotzdem auszahlen. Für das Abrechnungsjahr 2025 heißt das: Zugang beim Mieter bis 31.12.2026.</p>

<h2>Fehler 2: Nicht umlagefähige Kosten abrechnen</h2>
<p>Umlagefähig ist nur, was die Betriebskostenverordnung (BetrKV) erlaubt und was im Mietvertrag vereinbart wurde. Klassische Fehlgriffe:</p>
<ul>
<li>Instandhaltung und Reparaturen (nicht umlagefähig)</li>
<li>Verwaltungskosten (nicht umlagefähig)</li>
<li>Bankgebühren, Porto, Leerstandskosten (trägt der Eigentümer)</li>
<li>Einmalige Anschaffungen statt laufender Kosten</li>
</ul>

<h2>Fehler 3: Falscher oder wechselnder Umlageschlüssel</h2>
<p>Ohne vertragliche Regelung gilt die Wohnfläche als Umlageschlüssel. Wer stattdessen nach Personenzahl oder Einheiten verteilt (oder den Schlüssel von Jahr zu Jahr wechselt) produziert eine angreifbare Abrechnung. Ausnahme: verbrauchsabhängige Kosten wie Heizung und Warmwasser, die nach Heizkostenverordnung überwiegend nach Verbrauch abgerechnet werden müssen.</p>

<h2>Fehler 4-7: Form, Belege, Vorauszahlungen, WEG-Abrechnung</h2>
<p>Vier weitere Stolperfallen, die in der Praxis regelmäßig zu Kürzungen führen:</p>
<ul>
<li>Formfehler: Die Abrechnung muss Gesamtkosten, Umlageschlüssel, Anteil des Mieters und Vorauszahlungen nachvollziehbar ausweisen</li>
<li>Fehlende Belegeinsicht: Mieter haben das Recht, Originalbelege einzusehen, wer sie nicht vorlegen kann, riskiert Kürzungen</li>
<li>Vorauszahlungen falsch verrechnet: Ist-Zahlungen zählen, nicht Soll-Zahlungen</li>
<li>WEG-Hausgeldabrechnung 1:1 übernommen: Die Jahresabrechnung der WEG enthält nicht umlagefähige Positionen, sie muss für Mieter aufbereitet werden</li>
</ul>

<h2>Fazit</h2>
<p>Eine korrekte Nebenkostenabrechnung ist Handwerk: richtige Frist, richtige Kosten, richtiger Schlüssel, richtige Form. Wer mehrere Einheiten verwaltet, unterschätzt den Aufwand schnell, und zahlt Fehler direkt aus eigener Tasche. Eine professionelle Mietverwaltung rechnet fristgerecht, rechtssicher und nachvollziehbar ab.</p>
'''),
    dict(slug="immobilie-verkaufen-mainz", tag="Verkauf", date="10. Mai 2026", read="6 Min.",
         cats=["verkauf"],
         title="Immobilie verkaufen in Mainz: Marktlage, Ablauf und die größten Preisfehler",
         seo_title="Immobilie verkaufen in Mainz",
         teaser="Immobilienverkauf in Mainz & Rhein-Main: Wie Sie den richtigen Angebotspreis finden, welche Unterlagen Sie brauchen und welche Fehler Verkäufer Geld kosten.",
         related_service=("Immobilienverkauf", "leistungen/immobilienverkauf.html", "Vom Exposé bis zum Notartermin: Verkauf mit regionaler Marktkenntnis."),
         html='''
<p>Mainz gehört zu den stabilsten Wohnimmobilienmärkten in Rheinland-Pfalz: Universitätsstadt, Landeshauptstadt, Pendlerlage ins Rhein-Main-Gebiet. Wer hier verkauft, verkauft in einen Nachfragemarkt, und verschenkt trotzdem oft Geld. Meist aus zwei Gründen: falscher Preis oder schlechte Vorbereitung.</p>

<h2>Der größte Fehler: der falsche Angebotspreis</h2>
<p>Zu hoch angesetzte Immobilien "verbrennen" am Markt: Sie liegen monatelang in den Portalen, Interessenten werden misstrauisch, und am Ende wird unter Wert verkauft. Zu niedrig angesetzte Objekte verschenken direkt Geld.</p>
<p>Die Lösung ist eine fundierte Werteinschätzung auf Basis echter Vergleichsdaten aus der Region: nicht der Online-Rechner und nicht der Nachbar, der "gehört hat, was nebenan bezahlt wurde".</p>

<h2>Diese Unterlagen brauchen Sie</h2>
<p>Käufer und deren Banken erwarten heute vollständige Unterlagen. Dazu gehören:</p>
<ul>
<li>Grundbuchauszug (aktuell)</li>
<li>Energieausweis (Pflicht bereits für die Anzeige!)</li>
<li>Grundrisse, Wohnflächenberechnung, Baubeschreibung</li>
<li>Bei Eigentumswohnungen: Teilungserklärung, Protokolle der letzten Eigentümerversammlungen, Hausgeldabrechnungen, Stand der Erhaltungsrücklage</li>
<li>Bei vermieteten Objekten: Mietverträge und aktuelle Mietaufstellung</li>
</ul>

<h2>Der Ablauf: von der Bewertung bis zum Notartermin</h2>
<p>Ein strukturierter Verkauf läuft in klaren Etappen: Werteinschätzung und Preisstrategie, Aufbereitung von Exposé und Unterlagen, gezielte Vermarktung, vorqualifizierte Besichtigungen, Bonitätsprüfung der Kaufinteressenten, Verhandlung, Kaufvertragsabstimmung und Notartermin.</p>
<p>Gerade die Bonitätsprüfung wird von Privatverkäufern oft übersprungen, und genau dort platzen Verkäufe: nach Monaten, kurz vor dem Notartermin, weil die Finanzierung nicht steht.</p>

<h2>Vermietet verkaufen: Chance statt Problem</h2>
<p>Eine vermietete Wohnung schreckt Selbstnutzer ab, ist für Kapitalanleger aber genau richtig. Entscheidend ist, die richtige Käufergruppe anzusprechen: Mit sauber dokumentierten Mietverhältnissen, nachvollziehbarer Rendite und geordneter Verwaltung wird ein vermietetes Objekt zum Anlageprodukt, und erzielt oft bessere Preise als gedacht.</p>

<h2>Fazit</h2>
<p>In Mainz zu verkaufen ist keine Kunst: zum besten Preis zu verkaufen schon. Realistische Bewertung, vollständige Unterlagen, geprüfte Käufer: Wer diese drei Punkte ernst nimmt, verkauft schneller und besser. Ein regionaler Partner mit Verwalter-Know-how kennt dabei beide Seiten: das Objekt und den Markt.</p>
'''),
    dict(slug="hausverwaltung-kosten", tag="Eigentümerwissen", date="20. April 2026", read="5 Min.",
         cats=["weg", "mietverwaltung"],
         title="Was kostet eine Hausverwaltung? Preise, Modelle und woran Sie Qualität erkennen",
         seo_title="Was kostet eine Hausverwaltung?",
         teaser="Was kostet eine Hausverwaltung pro Wohneinheit? Übliche Preisspannen für Miet-, WEG- und SE-Verwaltung, und warum billig oft teuer wird.",
         related_service=("Mietverwaltung", "leistungen/mietverwaltung.html", "Komplette Betreuung Ihrer Mietobjekte: von der Korrespondenz bis zur Abrechnung."),
         html='''
<p>Die Frage nach den Kosten ist meist die erste, und die am häufigsten falsch gestellte. Denn entscheidend ist nicht, was eine Verwaltung pro Monat kostet, sondern was sie Ihnen erspart: an Zeit, an Fehlern und an Wertverlust.</p>

<h2>Übliche Preismodelle im Überblick</h2>
<p>Hausverwaltungen rechnen in der Regel pro Einheit und Monat ab. Die Spannen unterscheiden sich je nach Leistungsart:</p>
<ul>
<li>Mietverwaltung: meist prozentual von der Nettokaltmiete oder als Festbetrag pro Einheit</li>
<li>WEG-Verwaltung: Festbetrag pro Einheit und Monat, abhängig von Objektgröße und Zustand</li>
<li>Sondereigentumsverwaltung: Festbetrag pro Wohnung, oft kombinierbar mit der WEG-Verwaltung</li>
<li>Zusatzleistungen: Neuvermietung, Versammlungen außer der Reihe oder Bauüberwachung werden separat vereinbart</li>
</ul>

<h2>Warum "billig" oft teuer wird</h2>
<p>Eine Verwaltung, die kaum kostendeckend kalkuliert, muss an der Betreuung sparen: keine Objektbegehungen, langsame Reaktion, Standardabrechnungen ohne Prüfung. Die Folgekosten tragen Eigentümer: als Reparaturstau, fehlerhafte Abrechnungen oder Leerstand.</p>
<p>Die richtige Frage ist deshalb nicht "Was kostet die Verwaltung?", sondern "Was bekomme ich dafür?" Ein transparenter Leistungskatalog ist wichtiger als der letzte Euro Preisunterschied.</p>

<h2>Woran Sie eine gute Verwaltung erkennen</h2>
<p>Qualitätsmerkmale, die Sie vor Vertragsschluss prüfen sollten:</p>
<ul>
<li>Digitale Arbeitsweise: Anliegen werden erfasst und geklärt statt vergessen</li>
<li>Klar definierte Reaktionszeiten, besonders für Notfälle</li>
<li>Digitale Vorgangsverwaltung mit nachvollziehbarer Dokumentation</li>
<li>Regionale Präsenz für schnelle Objekttermine</li>
<li>Transparenter Leistungskatalog: Was ist inklusive, was kostet extra?</li>
</ul>

<h2>Fazit</h2>
<p>Verwaltungskosten sind gut investiert, wenn die Leistung stimmt: fristgerechte Abrechnungen, gepflegte Objekte, schnelle Rückmeldungen. Vergleichen Sie Leistungskataloge statt nur Preise, und lassen Sie sich ein konkretes Angebot für Ihr Objekt machen.</p>
'''),
    dict(slug="sondereigentumsverwaltung-kapitalanleger", tag="Eigentümerwissen", date="30. März 2026", read="5 Min.",
         cats=["kapitalanleger", "weg"],
         title="Sondereigentumsverwaltung: Warum Kapitalanleger beides brauchen, WEG und SE",
         seo_title="SE-Verwaltung für Kapitalanleger",
         teaser="WEG-Verwaltung kümmert sich ums Haus, nicht um Ihre Wohnung: Was Sondereigentumsverwaltung leistet, was sie kostet und wann sie sich für Kapitalanleger rechnet.",
         related_service=("Sondereigentumsverwaltung", "leistungen/se-verwaltung.html", "Betreuung Ihrer Eigentumswohnung innerhalb der WEG: speziell für Kapitalanleger."),
         html='''
<p>Viele Wohnungskäufer glauben: "Das Haus hat doch eine Hausverwaltung, die kümmert sich." Ein teurer Irrtum: denn die WEG-Verwaltung ist nur für das Gemeinschaftseigentum zuständig. Um Mieter, Mietvertrag und Abrechnung Ihrer Wohnung kümmert sich: niemand. Außer Ihnen.</p>

<h2>WEG-Verwaltung vs. Sondereigentumsverwaltung</h2>
<p>Die Abgrenzung ist einfach, wenn man sie einmal verstanden hat: Die WEG-Verwaltung betreut alles, was allen gehört, Dach, Fassade, Treppenhaus, Heizungsanlage. Die Sondereigentumsverwaltung (SE-Verwaltung) betreut alles, was nur Ihnen gehört: Ihre Wohnung und Ihr Mietverhältnis.</p>
<ul>
<li>WEG-Verwaltung: Eigentümerversammlung, Hausgeld, Instandhaltung des Gemeinschaftseigentums</li>
<li>SE-Verwaltung: Mieterkontakt, Mietinkasso, Nebenkostenabrechnung, Reparaturen in der Wohnung, Neuvermietung</li>
</ul>

<h2>Für wen sich SE-Verwaltung rechnet</h2>
<p>Die SE-Verwaltung lohnt sich besonders für drei Gruppen: Kapitalanleger, die nicht am Objektstandort wohnen und keinen Mieterkontakt führen können oder wollen. Eigentümer mehrerer Wohnungen, bei denen der Verwaltungsaufwand in Summe erheblich ist. Und Erben, die plötzlich Vermieter sind, ohne es je geplant zu haben.</p>
<p>Der Rechenweg ist einfach: Was kostet Sie eine verpatzte Nebenkostenabrechnung, ein Mietausfall wegen schleppender Neuvermietung oder ein eskalierter Mieterkonflikt, verglichen mit dem monatlichen Festbetrag einer professionellen Betreuung?</p>

<h2>Der unterschätzte Vorteil: Ihre Stimme in der WEG</h2>
<p>Ein guter SE-Verwalter ist auch Ihre Schnittstelle zur Eigentümergemeinschaft: Er prüft Hausgeldabrechnungen, bereitet Versammlungen vor und nimmt auf Wunsch mit Vollmacht teil. Gerade für auswärtige Anleger heißt das: Ihre Interessen werden vertreten, auch wenn Sie nicht vor Ort sind.</p>

<h2>Fazit</h2>
<p>Wer eine vermietete Eigentumswohnung besitzt, braucht zwei Verwaltungsebenen: die WEG fürs Haus, die SE-Verwaltung für die eigene Wohnung. Aus einer Hand koordiniert, wird aus der Kapitalanlage das, was sie sein soll: ein Investment, kein Nebenjob.</p>
'''),
]

BLOG_CATS = [
    ("mietverwaltung", "Mietverwaltung"),
    ("weg", "WEG-Verwaltung"),
    ("kapitalanleger", "Kapitalanleger & SE-Verwaltung"),
    ("verkauf", "Kauf & Verkauf"),
]
BLOG_CAT_LABEL = dict(BLOG_CATS)

def build_blog_index():
    prefix = "../"  # links to root-level pages (used by header/footer/cta banner)
    cards = ""
    for a in ARTICLES:
        cat_names = " · ".join(BLOG_CAT_LABEL[c] for c in a.get("cats", []))
        cards += f'''<a href="{prefix}blog/beitrag/{a['slug']}.html" class="blog-card" data-cats="{' '.join(a.get('cats', []))}">
  <span class="tag"><img src="{prefix}assets/blog/{a['slug']}.png" alt="{a['title']}" loading="lazy"></span>
  <div>
    <span class="meta">{a['tag']} <span>· {a['date']} · {a['read']} Lesezeit</span></span>
    <h3>{a['title']}</h3>
    <p>{a['teaser']}</p>
    <span class="blog-card-cats">{cat_names}</span>
  </div>
</a>'''
    filter_btns = f'<button type="button" class="blog-filter-btn is-active" data-cat="" aria-pressed="true">Alle Themen <span>{len(ARTICLES)}</span></button>'
    for key, label in BLOG_CATS:
        n = sum(1 for a in ARTICLES if key in a.get("cats", []))
        filter_btns += f'<button type="button" class="blog-filter-btn" data-cat="{key}" aria-pressed="false">{label} <span>{n}</span></button>'
    body = f'''
<section class="hero hero-page">
  <div class="container hero-inner">
    <span class="eyebrow">Ratgeber</span>
    <h1>Wissen für Eigentümer: klar erklärt.</h1>
    <p class="hero-lead">Hausverwaltung, WEG-Recht, Vermietung und Verkauf: praxisnahes Wissen aus 7 Jahren Verwaltungsalltag in Mainz und Rhein-Main.</p>
  </div>
</section>
<section class="section-cream">
  <div class="container blog-layout">
    <div class="blog-grid">{cards}<p class="blog-empty" hidden>Zu diesem Thema gibt es noch keine Beiträge.</p></div>
    <aside class="blog-sidebar" aria-label="Beiträge nach Kategorie filtern">
      <div class="blog-filter">
        <h2 class="blog-filter-title">Kategorien</h2>
        <p class="blog-filter-sub">Nur Beiträge zu Ihrem Thema anzeigen:</p>
        <div class="blog-filter-list">{filter_btns}</div>
      </div>
      <div class="blog-filter blog-filter-cta">
        <strong>Frage zu Ihrem Objekt?</strong>
        <p>Im kostenlosen Erstgespräch klären wir sie konkret.</p>
        <a href="{prefix}kontakt.html" class="btn btn-navy">Erstgespräch anfragen</a>
      </div>
    </aside>
  </div>
</section>
<script>
(function () {{
  var btns = document.querySelectorAll('.blog-filter-btn');
  var cards = document.querySelectorAll('.blog-card');
  var empty = document.querySelector('.blog-empty');
  function apply(cat, push) {{
    var shown = 0;
    cards.forEach(function (c) {{
      var ok = !cat || (' ' + c.getAttribute('data-cats') + ' ').indexOf(' ' + cat + ' ') > -1;
      c.hidden = !ok; if (ok) shown++;
    }});
    btns.forEach(function (b) {{
      var on = b.getAttribute('data-cat') === cat;
      b.classList.toggle('is-active', on); b.setAttribute('aria-pressed', on ? 'true' : 'false');
    }});
    if (empty) empty.hidden = shown > 0;
    if (push) {{
      var url = new URL(window.location.href);
      if (cat) url.searchParams.set('kategorie', cat); else url.searchParams.delete('kategorie');
      history.replaceState(null, '', url);
    }}
  }}
  btns.forEach(function (b) {{ b.addEventListener('click', function () {{ apply(b.getAttribute('data-cat'), true); }}); }});
  var initial = new URLSearchParams(window.location.search).get('kategorie') || '';
  if (initial && document.querySelector('.blog-filter-btn[data-cat="' + initial + '"]')) apply(initial, false);
}})();
</script>
{cta_banner(prefix, "Lieber direkt fragen statt lange lesen?", "Im kostenlosen Erstgespräch beantworten wir Ihre Fragen konkret für Ihr Objekt: ohne Fachchinesisch und ohne Verpflichtung.")}
'''
    write("blog/index.html", page(
        "Ratgeber für Eigentümer & Vermieter | HEINAND Immobilien",
        "Der HEINAND-Ratgeber: fundiertes Wissen zu Hausverwaltung, WEG-Recht, Vermietung und Immobilienverkauf in Mainz & Rhein-Main, verständlich erklärt.",
        prefix, "blog", body, relpath="blog/index.html"
    ))

GERMAN_MONTHS = {
    "januar": "01", "februar": "02", "märz": "03", "april": "04", "mai": "05", "juni": "06",
    "juli": "07", "august": "08", "september": "09", "oktober": "10", "november": "11", "dezember": "12",
}

def parse_german_date(s):
    """Wandelt ein Datum wie '15. Juni 2026' in ISO-Format 2026-06-15 um, für datePublished."""
    parts = s.replace(".", "").split()
    day, month_name, year = parts[0], parts[1].lower(), parts[2]
    return f"{year}-{GERMAN_MONTHS.get(month_name, '01')}-{int(day):02d}"

def build_article(a):
    prefix = "../../"
    same = [x for x in ARTICLES if x["slug"] != a["slug"] and set(x.get("cats", [])) & set(a.get("cats", []))]
    rest = [x for x in ARTICLES if x["slug"] != a["slug"] and x not in same]
    others = (same + rest)[:2]
    cat_links = " ".join(f'<a href="{prefix}blog/index.html?kategorie={c}" class="article-cat">{BLOG_CAT_LABEL[c]}</a>' for c in a.get("cats", []))
    related_html = "".join(f'''<a href="{prefix}blog/beitrag/{o['slug']}.html"><span class="meta">{o['tag']} · {o['date']}</span><strong>{o['title']}</strong><span class="rd">Artikel lesen &#8594;</span></a>''' for o in others)
    sname, shref, sdesc = a["related_service"]
    body = f'''
<section class="hero hero-page" style="padding-bottom:56px;">
  <div class="container hero-inner article-header">
    <a href="{prefix}blog/index.html" style="color:var(--gold-light);font-size:14px;font-weight:600;">&#8592; Alle Artikel</a>
    <div style="margin-top:18px;">
      <span class="eyebrow">{a['tag']}</span>
      <span style="color:rgba(255,255,255,0.6);font-size:13px;margin-left:10px;">{a['date']} · {a['read']} Lesezeit</span>
    </div>
    <div class="article-cats">{cat_links}</div>
    <h1 style="font-size:36px;margin-top:14px;">{a['title']}</h1>
  </div>
</section>
<section class="section-white">
  <div class="container article-body">
    {a['html']}
    <div class="article-related-service">
      <span class="eyebrow">Passende Leistung</span>
      <h3>{sname}</h3>
      <p>{sdesc}</p>
      <a href="{prefix}{shref}" class="btn btn-navy">Mehr erfahren</a>
    </div>
  </div>
  <div class="container">
    <h3 style="text-align:center;margin-bottom:20px;font-size:22px;">Weiterlesen</h3>
    <div class="related-articles">{related_html}</div>
  </div>
</section>
{cta_banner(prefix)}
'''
    article_url = DOMAIN + canonical_path(f"blog/beitrag/{a['slug']}.html")
    article_image = f"{DOMAIN}/assets/blog/{a['slug']}.png"
    date_iso = parse_german_date(a["date"])
    write(f"blog/beitrag/{a['slug']}.html", page(
        f"{a.get('seo_title', a['title'])} | HEINAND Immobilien",
        a['teaser'],
        prefix, "blog", body, relpath=f"blog/beitrag/{a['slug']}.html",
        extra_css=article_jsonld(a["title"], a["teaser"], date_iso, article_url, article_image) + ("\n" + faq_jsonld(a["faq"]) if a.get("faq") else ""),
        og_image=article_image, og_type="article", published_time=date_iso
    ))

build_blog_index()
for a in ARTICLES:
    build_article(a)
print("blog done")

build_home()
print("home done")

# ==========================================================================
# SITEMAP.XML + ROBOTS.TXT
# ==========================================================================

def build_sitemap_and_robots():
    import glob as _glob
    from datetime import date
    # standorte/worms.html: gehört nicht mehr zum Einzugsgebiet und wird nicht mehr
    # verlinkt; falls die Datei im Build-Verzeichnis als Altlast liegen bleibt, aus
    # Sitemap/Index ausschließen.
    noindex_files = {"impressum.html", "datenschutz.html", "standorte/worms.html"}
    html_files = sorted(
        os.path.relpath(p, ROOT).replace(os.sep, "/")
        for p in _glob.glob(os.path.join(ROOT, "**", "*.html"), recursive=True)
    )
    today = date.today().isoformat()
    urls = []
    for relpath in html_files:
        if relpath in noindex_files:
            continue
        # Beiträge liegen seit 07.12.2026 unter blog/beitrag/; alte blog/<slug>.html sind Altlasten (Weiterleitung in vercel.json)
        if relpath.startswith("blog/") and relpath.count("/") == 1 and relpath != "blog/index.html":
            continue
        priority = "1.0" if relpath == "index.html" else ("0.8" if relpath.count("/") == 0 else "0.6")
        urls.append(
            f"  <url>\n    <loc>{DOMAIN}{canonical_path(relpath)}</loc>\n"
            f"    <lastmod>{today}</lastmod>\n    <priority>{priority}</priority>\n  </url>"
        )
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls) + "\n</urlset>\n"
    )
    write("sitemap.xml", sitemap)

    robots = f'''User-agent: *
Allow: /
Disallow: /impressum.html
Disallow: /datenschutz.html

Sitemap: {DOMAIN}/sitemap.xml
'''
    write("robots.txt", robots)

build_sitemap_and_robots()
print("sitemap + robots done")

print("ALL PAGES GENERATED")
