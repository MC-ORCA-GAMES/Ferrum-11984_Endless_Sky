"""Textbaukasten fuer FERRUM-Planeten und -Stationen (Beschreibung + Raumhafen).

Wird von tools/ferrum_import.py benutzt. Je Welt wird deterministisch (Schluessel = Planetenname) aus Satzlisten
zusammengesetzt: Art der Welt, Stern, Fraktion, Region, Sicherheitszone, ggf. Tor. Ton: du-Form, nuechtern-duester,
Metall/Kuehlmittel/Rost. Aendern: Listen unten bearbeiten, `python tools/ferrum_import.py` neu starten.
Sonderwelten (Heimat, Start) stehen in SONDER und ueberschreiben den Baukasten.
Regeln: keine Backticks (Datenformat), nur {n} als Platzhalter (Weltname), jeder Satz alleine lesbar.
"""
import hashlib
import random

TAB = "\t"


def _rng(key):
    return random.Random(int(hashlib.sha1(key.encode()).hexdigest()[:12], 16))


ART = {
    "Felswelt": [
        "{n} ist ein kahler Felsbrocken: Basaltebenen, aufgebrochene Kraterränder und ein Himmel, der nie ganz dunkel wird.",
        "Auf {n} gibt es kaum Luft und noch weniger Farbe. Die Landeplätze liegen auf geschliffenem Fels, den die ersten Siedler mit Schmelzfeuer glatt gebrannt haben.",
        "Wer auf {n} aussteigt, steht auf grauem Gestein, das bei jedem Schritt knirscht. Der Staub setzt sich in den Falten der Anzüge fest.",
        "{n} ist eine harte, trockene Welt aus Fels und Schatten. Zwischen den Gebirgskämmen liegen Senken, in denen sich Wärme und Siedlungen sammeln.",
        "Die Oberfläche von {n} ist zerfurcht wie altes Metall: Schluchten, Geröllfelder, scharfe Grate. Eben sind nur die Landefelder.",
    ],
    "Wuestenwelt": [
        "{n} ist eine Wüstenwelt. Rostroter Sand zieht in langen Wellen bis zum Horizont, und der Wind treibt ihn unablässig über die Landefelder.",
        "Auf {n} regnet es nie. Die Siedlungen kauern im Schatten der Dünenkämme und holen ihr Wasser aus tiefen, warmen Bohrungen.",
        "Hitze flimmert über den Ebenen von {n}. Zwischen ausgedörrten Becken und Salzkrusten stehen die Hangars wie Zähne im Sand.",
        "{n} ist trocken, staubig und weit. Schon beim ersten Atemzug hinter der Schleuse schmeckst du Metall und Sand.",
        "Sand, Salz und glühender Fels: {n} wirkt wie eine Welt, die vor langer Zeit ausgetrocknet ist und es ihren Bewohnern nie verziehen hat.",
    ],
    "Ozeanwelt": [
        "{n} ist fast vollständig von Wasser bedeckt. Schwere graue Wellen rollen unter einem Himmel aus Dunst, und die Landeplattformen schwimmen auf Pontons.",
        "Auf {n} gibt es nur Meer und Wolken. Die Siedlungen stehen auf Stelzen und verankerten Flößen, und alles riecht nach Salz und nassem Stahl.",
        "{n} ist eine Wasserwelt mit wenigen Inselketten. Stürme ziehen in Ringen über die See, und die Hafenanlagen sind auf jede einzelne Welle gebaut.",
        "Beim Anflug auf {n} siehst du zuerst ein dunkles Blau, dann Wolkenbänder und erst spät die Lichter der schwimmenden Städte.",
        "Die Ozeane von {n} sind tief und kalt. Zwischen den Plattformen kreuzen Versorgungsschiffe, und nachts leuchtet das Wasser an den Rändern der Docks.",
    ],
    "Eiswelt": [
        "{n} ist eine Eiswelt. Gletscher in der Farbe alter Fensterscheiben bedecken die Ebenen, und die Siedlungen sind tief in den Frost gegraben.",
        "Auf {n} herrscht ein Winter, der nie endet. Der Schnee ist hart wie Schotter, und jeder Atemzug außerhalb der Hallen schmerzt.",
        "Weiße Ebenen, blaue Spalten und ein Himmel, der vor Kälte zu klirren scheint: So zeigt sich {n} jedem, der durch die Wolken sinkt.",
        "{n} liegt unter Eis und Stille. Die Landefelder werden ständig freigeschmolzen, und die Wärme der Triebwerke ist dort der einzige Trost.",
        "Die Hallen von {n} liegen unter dem Eis, verbunden durch beheizte Tunnel. Draußen weht ein Wind, der Metall spröde macht.",
    ],
    "Lavawelt": [
        "{n} ist eine Lavawelt. Zwischen erkalteten Schlackebecken fließt noch immer glühendes Gestein, und der Himmel leuchtet von unten rot.",
        "Auf {n} bebt der Boden ohne Unterlass. Die Landeplätze liegen auf dicken, gekühlten Platten, die jedes Jahr neu verstärkt werden müssen.",
        "Schwefelschwaden und Aschewolken liegen über {n}. Die Bewohner leben von der Hitze ihrer Welt und fürchten sie zugleich.",
        "{n} brennt von innen. Die Oberfläche ist ein Mosaik aus schwarzem Glas, rotglühenden Rissen und stillgelegten Fördertürmen.",
        "Wärme steigt aus jedem Spalt von {n}. Die Siedlungen sitzen auf Kühlpfeilern, und nachts spiegelt sich das Glühen im Dunst.",
    ],
    "Waldwelt": [
        "{n} ist eine Waldwelt. Dunkle Wälder ziehen sich über die Hügel, und die Landeplätze sind Lichtungen im Grün.",
        "Auf {n} wächst alles zu. Wo die Siedler keine Schneisen schlagen, schließt sich das Unterholz innerhalb weniger Wochen.",
        "Feuchte Luft, Moos auf jedem Stein und ein Rauschen, das nie aufhört: {n} ist ein dichter, lebendiger Ort.",
        "{n} trägt Wälder bis hinauf in die Berge. Zwischen den Stämmen hängen Nebelbänke, und die Siedlungen wirken wie kleine Wunden im Grün.",
        "Wer auf {n} landet, hört zuerst die Insekten, dann den Wind in den Kronen. Die Wege sind schmal, und die Wälder sind älter als jede Karte.",
    ],
}

STATION = [
    "{n} hängt im Orbit wie ein Ring aus Stahl und Licht. Von außen sieht man Docks, Antennen und die Spuren vieler Frachter.",
    "Die Station {n} besteht aus aneinandergereihten Modulen, die im Lauf der Jahre angebaut wurden. Kein Teil passt ganz zum anderen.",
    "{n} ist eine enge, zweckmäßige Station. Gänge, Schotten und Leitungen bestimmen das Bild, und überall riecht es nach Kühlmittel und warmem Metall.",
    "Wer bei {n} andockt, spürt das leichte Zittern der Triebwerke im Boden. Die Station dreht sich langsam und ist nie ganz still.",
    "{n} kreist als Knotenpunkt für Fracht und Passagiere. Die Wände sind mit Hinweisschildern, Frachtlisten und alten Aufklebern bedeckt.",
]

STERN = {
    "O": ["Der Stern des Systems ist heiß und blauweiß, sein Licht wirft harte Schatten.", "Ein blauer Riese beherrscht den Himmel; wer ohne Filter hineinsieht, bereut es."],
    "B": ["Ein bläulicher Stern steht grell am Himmel und taucht alles in kaltes Licht.", "Das Licht des heißen Sterns macht jede Kante scharf und jeden Schatten schwarz."],
    "A": ["Ein weißer Stern steht kühl und klar am Himmel.", "Das weiße Licht des Sterns lässt die Landefelder wie frisch poliert wirken."],
    "F": ["Der gelblich weiße Stern spendet ein klares, nüchternes Licht.", "Der Tag ist hell und etwas zu blass, als hätte jemand die Farben herausgewaschen."],
    "G": ["Die gelbe Sonne des Systems wirkt beinahe vertraut.", "Das Licht eines gelben Sterns fällt schräg über die Landefelder und wärmt die Metallwände."],
    "K": ["Ein orangefarbener Stern hängt tief am Himmel und färbt alles in Kupfer.", "Das Licht ist warm und rötlich, wie Glut hinter einer Scheibe."],
    "M": ["Ein matter roter Zwerg schwelt am Himmel, mehr Glut als Sonne.", "Das Licht des roten Zwergs ist trüb, und die Tage fühlen sich lang an."],
}

GOV_WELT = {
    "KARDOX AUTHORITY": [
        "Die KARDOX AUTHORITY verwaltet die Siedlung streng, aber verlässlich: Die Gebühren stehen an der Wand, und die Docks arbeiten nach Plan.",
        "Hier gelten die Vorschriften der KARDOX AUTHORITY. Alles ist beschriftet, nummeriert und abgestempelt, und es funktioniert erstaunlich oft.",
        "Beamte der KARDOX AUTHORITY führen Listen über jede Landung. Wer sich an die Regeln hält, wird in Ruhe gelassen.",
        "Über dem Hafentor der KARDOX AUTHORITY hängt ein Phönix aus Bronze, schon grün angelaufen. Beschlüsse fallen hier im Konsens, und das dauert.",
        "Die KARDOX AUTHORITY entscheidet nie allein: Jeder Beschluss geht durch den Rat, und an den Wänden hängen die Siegel derer, die zugestimmt haben.",
    ],
    "ORDANT": [
        "Das ORDANT kontrolliert jede Landung. Wer ohne Anmeldung ankommt, wird höflich, aber bestimmt zum Schalter geleitet.",
        "Überall stehen Wachposten des ORDANT. Sie schauen selten auf dein Gesicht, aber immer auf deine Papiere.",
        "Das ORDANT hat die Siedlung zu einer kleinen Festung ausgebaut: Zäune, Scanner und Wachtürme an jeder Kreuzung.",
        "Hier hält das ORDANT die Ordnung. Man fühlt sich sicher und beobachtet zugleich.",
        "Auf den Wachtürmen des ORDANT kreisen Suchscheinwerfer wie die Augen eines Raubvogels. An jedem Tor hängt das Wappen mit dem Adler im Sturzflug.",
        "Das ORDANT kennt für alles einen Dienstweg. Wer ihn verlässt, wird gefunden, meistens von jemandem mit einem sehr geduldigen Hund.",
        "Das ORDANT dient keiner Fraktion, sondern dem Gesetz der Tore. Seine Streifen sichern jedes Tor der sicheren Systeme, und seine Eingreiftrupps kommen ohne Vorwarnung.",
    ],
    "VANTRA": [
        "Die VANTRA haben hier ihren Handel aufgebaut: Marktstände, Lagerhallen und ein ständiges Feilschen.",
        "Auf den Landefeldern drängen sich Händler der VANTRA. Jeder hat etwas anzubieten und niemand das Ganze zum festen Preis.",
        "Die Siedlung lebt vom Durchgangsverkehr. Die VANTRA nehmen alles an, was sich weiterverkaufen lässt.",
        "Die VANTRA führen die Geschäfte nach einer einzigen Regel: Wer zahlt, darf landen.",
        "Zunftzeichen und Wimpel der VANTRA hängen an jedem Mast. Eine Karawane bricht nie ohne ihre Zunft auf, und keine Zunft lässt eine Karawane im Stich.",
        "Eine Karawane der VANTRA wartet am Rand des Landefelds, die Frachter hintereinander vertäut wie Lasttiere am Seil. Gekämpft wird hier selten; gerechnet immer.",
    ],
    "VESPARA": [
        "Die VESPARA leben von dem, was sie aus dem Gestein holen. Maschinen dröhnen bis spät in die Nacht, und das Erz stapelt sich neben den Landeplätzen.",
        "Auf den Landefeldern stehen Förderfahrzeuge und Erzcontainer der VESPARA. Alles ist staubig, laut und überraschend freundlich.",
        "Die VESPARA sind stolz darauf, niemandem zu gehören. Dafür gehört ihnen jedes Gramm Erz, das sie selbst herausbringen.",
        "Bohrtürme der VESPARA ragen über die Siedlung. Die Arbeit hört hier nie auf, nur die Schichten wechseln.",
        "Die VESPARA bauen nicht ein gutes Schiff, sondern hundert brauchbare. Die Solarsegel schimmern grünlich wie Käferflügel, die Rümpfe sind alle gleich geschnitten.",
        "Fällt bei den VESPARA ein Schiff aus, rückt das nächste nach, und niemand fragt, wessen es war. Der Schwarm zählt, nicht der Einzelne.",
    ],
    "ZARKHEN": [
        "Das ZARKHEN betreibt hier Messstationen und Labore. Die Wege sind in Kürzeln beschriftet, die kaum jemand erklärt.",
        "Forscher des ZARKHEN laufen mit Datenpads durch die Gänge und bleiben nur stehen, wenn etwas Interessantes piept.",
        "Das ZARKHEN lässt hier Proben, Sensoren und Probebohrungen von früh bis spät laufen. Besucher sind willkommen, solange sie nichts anfassen.",
        "Die Siedlung ist ein Außenposten des ZARKHEN: viel Technik, wenig Komfort und überall Kaffeebecher.",
        "Das ZARKHEN wartet. Es rechnet in Jahren, nicht in Tagen, und hat noch nie eine Entscheidung bereut, die es nicht getroffen hat.",
        "Die Hallen des ZARKHEN liegen flach und dick gepanzert im Staub, wie Echsen in der Sonne. Aus den Fenstern fällt bernsteinfarbenes Licht.",
    ],
    "THALAR": [
        "Die THALAR hat die Landeplätze mit Fundstücken gefüllt: Rümpfe, Triebwerke, Container, alles nach Wert sortiert.",
        "Hier lebt die THALAR von den Resten anderer. In den Hallen hängen Schiffsteile an Ketten, und jedes Teil hat ein Preisschild.",
        "Die THALAR betreibt Schrottplätze, so weit das Auge reicht. Was hier rostet, wartet nur auf den nächsten Käufer.",
        "Mitglieder der THALAR ziehen Wrackteile über die Landefelder. Sie sind laut, geschäftig und überraschend ordentlich.",
        "Die THALAR arbeiten im Rudel: Wer ein Wrack findet, ruft alle, und die Beute wird geteilt. Wer allein davonfährt, kommt nicht wieder.",
        "An den Kaimauern der THALAR schimmert nachts ein schwaches Cyan, als hätte jemand das Meer in die Docks gelassen. Alle Rümpfe hier sind glatt wie Flossen.",
    ],
    "NYXARA": [
        "Hier gelten die Regeln der NYXARA. Eine Landegebühr gibt es nicht, aber jeder weiß, wem die Docks gehören.",
        "Bewaffnete der NYXARA lungern an den Eingängen. Sie mustern jeden Neuankömmling und lassen ihn dann meistens durch.",
        "Die Siedlung ist ein Unterschlupf der NYXARA: improvisiert, schlecht beleuchtet und voller Gerüchte.",
        "Die NYXARA haben hier alles besetzt, was sich besetzen ließ. Das Recht ist, was die Lautesten durchsetzen.",
        "Zwischen den Masten spannen sich Netze aus Kabeln und Draht. Die NYXARA nennen sie Antennen; wer hineingeraten ist, nennt sie anders.",
        "Die NYXARA teilen nichts. Jeder hat sein eigenes Versteck, seine eigene Falle und seinen eigenen Plan, und niemand fragt nach dem der anderen.",
    ],
}

GOV_STATION = {
    "KARDOX AUTHORITY": [
        "Die Station untersteht der KARDOX AUTHORITY. Frachtpapiere werden gestempelt, Liegeplätze zugeteilt und Beschwerden schriftlich entgegengenommen.",
        "Büros der KARDOX AUTHORITY füllen die Ringe der Station. Wer ein Anliegen hat, zieht eine Nummer und wartet.",
        "Die KARDOX AUTHORITY hält die Station sauber und die Wartezeiten lang. Das Essen ist gut und der Tonfall höflich.",
        "Im Ratssaal der Station hängt ein Phönix aus Bronze und Gold. Beschlüsse der KARDOX AUTHORITY werden im Konsens gefasst, und die Station wartet geduldig mit.",
    ],
    "ORDANT": [
        "Das ORDANT sichert die Station mit Schleusenkontrollen und Wachpatrouillen. Waffen bleiben an Bord.",
        "An jedem Zugang der Station steht ein Scanner des ORDANT. Das Summen der Geräte begleitet dich bis zum Dock.",
        "Das ORDANT behandelt die Station wie einen Posten im Krieg: Dienstpläne, Wachwechsel und kurze Anweisungen über Lautsprecher.",
        "Blaue und rote Lichtleisten ziehen sich durch die Gänge des ORDANT. Wenn sie wechseln, bleibt jeder stehen, wo er ist.",
        "Das ORDANT hat keine Besitzer und keine Verbündeten, nur Zuständigkeiten. Seine Wachposten sind überall in den sicheren Systemen, und kein Verbrechen bleibt lange ohne Antwort.",
    ],
    "VANTRA": [
        "Auf der Station der VANTRA gibt es mehr Marktstände als Gänge. Alles ist verhandelbar, außer dem Liegeplatz.",
        "Die VANTRA betreiben die Station als offene Börse: Frachtangebote hängen an jeder Wand, und niemand fragt nach deinem Namen.",
        "Händler der VANTRA rufen Preise durch die Ringgänge. Zwischen den Ständen riecht es nach Gewürzen und heißem Öl.",
        "Im Ring der Station liegen die Karawanen vertäut, Wimpel an den Masten, Seile an den Haken. Morgens brechen sie gemeinsam auf, abends kommen sie gemeinsam zurück.",
    ],
    "VESPARA": [
        "Die Station der VESPARA ist ein Umschlagplatz für Erz. Containerzüge rollen durch die Ringe, und die Bar ist voller müder Gesichter.",
        "Die VESPARA haben die Station aus Förderschrott gebaut. Sie ist laut, warm und zuverlässig.",
        "Wer bei den VESPARA andockt, bekommt einen Becher Brühe und einen Platz am Tisch. Gesprochen wird über Erzpreise.",
        "Die Wohnzellen der VESPARA sind wie Waben aneinandergereiht, hunderte gleiche Türen, und hinter jeder ein Bett, das nie lange kalt wird.",
    ],
    "ZARKHEN": [
        "Das ZARKHEN nutzt die Station als Labor im Orbit. Zwischen den Docks stehen Messgeräte, deren Zweck niemand erklärt.",
        "Ein Teil der Station ist für Besucher gesperrt. Das ZARKHEN sagt nur, es seien empfindliche Versuche.",
        "Die Gänge des ZARKHEN sind hell, still und voller Bildschirme. Hier flüstern selbst die Maschinen.",
        "Auf der Station des ZARKHEN ist es warm, fast zu warm. Bernsteinfarbene Lampen brennen auch dann, wenn niemand im Raum ist, und das ZARKHEN rechnet jeden Verbrauch nach.",
    ],
    "THALAR": [
        "Die THALAR betreibt die Station als schwimmenden Schrottplatz. In den Dockhallen hängen Teile von Hunderten Schiffen.",
        "Die Werkstätten der THALAR füllen ganze Ringe der Station. Funken, Lärm und das Knirschen von Schweißbrennern gehören zum Alltag.",
        "Wer bei der THALAR andockt, sollte wissen, was sein eigenes Schiff wert ist. Die Händler hier wissen es.",
        "In den Docks der THALAR liegen die Bergungsschiffe nebeneinander im Rudel. Wenn eines ausläuft, laufen oft alle aus.",
    ],
    "NYXARA": [
        "Die Station ist ein Unterschlupf der NYXARA. Die Beleuchtung ist schlecht, die Wände sind bemalt und die Docks voller Narben.",
        "Die NYXARA lassen jeden an, der zahlt oder genug Mut zeigt. Die Gänge sind eng, und niemand läuft sie allein.",
        "Hier legen Raubschiffe an, die lieber nicht gesehen werden wollen. Die Station schweigt dazu, solange die Rechnung stimmt.",
        "Violettes und magentafarbenes Licht fällt aus den Nischen der NYXARA-Station. Zwischen den Streben hängen Kabelgespinste, und in den Ecken wartet immer jemand.",
    ],
}

REGION = {
    "KARDOX-MARK": [
        "Die KARDOX-MARK ist das Herz der Verwaltung: ordentlich, überfüllt und immer ein wenig müde.",
        "Im Kerngebiet der KARDOX-MARK laufen die Tore dicht an dicht, und der Funkverkehr reißt nie ab.",
        "In der KARDOX-MARK sind die Wege kurz und die Formulare lang.",
    ],
    "AMBOSS-GÜRTEL": [
        "Im AMBOSS-GÜRTEL hört man das Hämmern der Werften noch im Funk: Metall wird gegossen, geschnitten und wieder zusammengesetzt.",
        "Der AMBOSS-GÜRTEL lebt von Stahl und Schweiß. Wer hier arbeitet, hat Hände wie Schmiedezangen.",
        "Der Gürtel um den AMBOSS ist ein Gewirr aus Werften, Hallen und Förderanlagen, in dem die VESPARA ihre Schwärme bauen und nie ganz zur Ruhe kommen.",
    ],
    "HELLMARK": [
        "Die HELLMARK ist hell ausgeleuchtet und scharf bewacht. Hier soll nichts im Dunkeln bleiben.",
        "In der HELLMARK stehen Wachtürme in Sichtweite voneinander, und die Tore sind nachts erleuchtet wie Landebahnen.",
        "Die HELLMARK gilt als sicher. Das liegt weniger an ihren Bewohnern als an den Kontrollen des ORDANT.",
    ],
    "ESSENFELD": [
        "Im ESSENFELD qualmen die Essen Tag und Nacht. Wo Rauch aufsteigt, wird gearbeitet.",
        "Das ESSENFELD ist eine Industrielandschaft, in der Hitze, Lärm und Geruch nach verbranntem Öl zum Alltag gehören.",
        "Im ESSENFELD wird geschmolzen, gewalzt und verladen. Die Schichtpläne sind länger als die Straßen.",
    ],
    "ROSTSAUM": [
        "Der ROSTSAUM ist der ausgefranste Rand der besiedelten Welt. Hier wird repariert, was anderswo längst ersetzt wurde.",
        "Im ROSTSAUM hängt der Geruch von altem Eisen in jeder Schleuse. Nichts ist neu, vieles ist geflickt.",
        "Der ROSTSAUM erinnert an eine Naht, die mehrfach aufgerissen und jedes Mal anders zugenäht wurde. Die THALAR halten sie zusammen.",
    ],
    "KUPFERDRIFT": [
        "Die KUPFERDRIFT leuchtet im Licht ihrer Sterne grünlich und rötlich zugleich, als hätte die Patina den Raum ergriffen.",
        "In der KUPFERDRIFT liegen die Systeme weit verstreut, und der Funk rauscht in jedem Kanal.",
        "Die KUPFERDRIFT ist ein stilles Revier. Kupfer klingt hier nach Geld, nach Kabeln und nach langen Reisen.",
    ],
    "SCHLACKENFELD": [
        "Das SCHLACKENFELD ist ein Feld aus Abfall und Möglichkeiten. Was hier landet, ist meistens schon einmal verkauft worden.",
        "Im SCHLACKENFELD liegen die Karawanenstraßen der VANTRA kreuz und quer, und der Schmutz der Hochöfen ist überall.",
        "Das SCHLACKENFELD riecht nach verbranntem Eisen und frischem Geschäft.",
    ],
    "GLUTBANK": [
        "Die GLUTBANK glüht im Licht heißer Sterne. Die Schiffe hier sind vom Schweiß der Triebwerke gezeichnet.",
        "In der GLUTBANK sind die Tage lang und die Nächte kurz. Die Kühlanlagen laufen immer an der Grenze.",
        "Die GLUTBANK brennt sich in jede Erinnerung. Wer sie verlässt, nimmt ihre Hitze noch Wochen mit.",
    ],
    "DUNKELWALD": [
        "Im DUNKELWALD stehen Antennen und Sensormasten wie Bäume im Dunkeln. Das ZARKHEN lauscht hier in die Leere.",
        "Der DUNKELWALD ist ein dichtes, stilles Revier. Selbst das Funkrauschen klingt leiser als anderswo.",
        "Im DUNKELWALD verirren sich selbst erfahrene Piloten. Die Sterne stehen eng und das Licht ist schwach. Das ZARKHEN hat Geduld; der Wald auch.",
    ],
    "ASCHENKRONE": [
        "Die ASCHENKRONE ist das Reich der Verbrannten: ein Revier aus Ruinen, Hinterhalten und alten Feuern.",
        "Rund um die ASCHENKRONE liegt ein Ring aus Asche und Trümmern. Wer ihn durchfliegt, schaltet besser den Funk ab.",
        "In der ASCHENKRONE gilt das Recht des Stärkeren. Die NYXARA haben ihre Fallen in den alten Kriegsschäden versteckt.",
    ],
    "STERNENFRIEDHOF": [
        "Der STERNENFRIEDHOF ist ein Feld aus erloschenen Sonnen und treibenden Wracks. Nirgendwo ist es stiller und nirgendwo lohnender für Bergungsleute.",
        "Im STERNENFRIEDHOF ziehen Wracks ihre Bahnen wie Grabsteine ohne Namen.",
        "Der STERNENFRIEDHOF erzählt von Schiffen, die nie zurückgekehrt sind. Die THALAR erzählen von dem, was sie darin gefunden haben.",
    ],
    "TODESSAUM": [
        "Der TODESSAUM ist der letzte Rand, an dem sich noch jemand ansiedelt. Dahinter beginnt nichts mehr, was auf Karten steht.",
        "Im TODESSAUM warnen Funkbaken vor Gefahren, die niemand mehr beim Namen nennt.",
        "Am TODESSAUM enden die Handelsrouten und beginnen die Gerüchte. Die NYXARA sitzen dort in ihren Netzen und warten.",
    ],
    "DER ABGRUND": [
        "Der ABGRUND ist ein Gebiet, das den Blick schluckt. Selbst die Sterne stehen hier weit auseinander.",
        "Wer in den ABGRUND fliegt, hört bald nur noch das eigene Triebwerk und sein Herz.",
        "Der ABGRUND ist leer und still, und genau darum nutzen ihn die NYXARA: Wer nichts sehen kann, kann auch nicht fliehen.",
    ],
}

SICHER = {
    "HOCH": [
        "Patrouillen sind hier häufig, und der Funk ist selten still.",
        "Das System gilt als sicher; Überfälle sind selten und werden schnell beantwortet.",
        "Die nächste Patrouille ist nie weit, und das merkt man den Piloten an.",
        "Streifen des ORDANT fliegen hier in jedem Sektor. Sie gehören keiner Fraktion und greifen bei jedem Überfall sofort ein, ganz gleich, wer ihn begangen hat.",
        "Wer in diesem System eine Waffe auf einen Unbeteiligten richtet, hat Sekunden, bis die Eingreiftrupps des ORDANT auftauchen. Danach bleibt nur noch das Wrack.",
    ],
    "NIEDRIG": [
        "Die Sicherheitslage ist dünn: Patrouillen kommen selten und selten rechtzeitig.",
        "Wer hier fliegt, tut gut daran, die Schilde geladen zu halten.",
        "Das System hat keine eigene Flotte. Jeder muss sehen, wie er bis zum nächsten Tor kommt.",
    ],
    "NULL": [
        "Hier hält niemand Ordnung. Wer fliegt, fliegt auf eigenes Risiko.",
        "Im System gibt es kein Gesetz außer dem der Waffen.",
        "Funkbaken warnen vor Hinterhalten, aber niemand wartet auf eine Antwort.",
    ],
}

TOR = [
    "Das nächste Tor ist nur einen kurzen Flug entfernt.",
    "Von der Landung aus siehst du bei klarem Wetter die Streifen der Tore am Systemrand.",
    "Die Tore sind der Grund, warum es hier überhaupt etwas gibt.",
]

RAUMHAFEN_WELT = {
    "KARDOX AUTHORITY": ["Ein geordneter Landeplatz mit Schaltern, Schildern und einer Hafenverwaltung, die dir einen Stempel für alles gibt.", "Der Raumhafen ist sauber und streng. Frachtscheine werden zweifach geprüft.", "Am Hafentor ist ein bronzener Phönix eingelassen. Darunter steht, wer den Hafen verwaltet, und wer nicht."],
    "ORDANT": ["Ein bewachter Landeplatz mit Schleusenkontrolle und Wachposten an jedem Zugang.", "Der Raumhafen ist umzäunt und gut ausgeleuchtet. Fremde bleiben im Besucherbereich.", "Scanner, Suchscheinwerfer und Streifenmarkierungen auf dem Boden: Der Raumhafen des ORDANT lässt keinen Winkel ungesehen."],
    "VANTRA": ["Ein lärmender Marktplatz am Landefeld, auf dem Fracht und Gerüchte den Besitzer wechseln.", "Der Raumhafen besteht aus Lagerhallen, Marktständen und einer Kantine, in der die Preise verhandelt werden.", "Wimpel an langen Masten, Frachtgestelle an Seilen und eine Karawane, die gerade beladen wird: der Raumhafen der VANTRA."],
    "VESPARA": ["Ein staubiger Landeplatz neben Erzhalden, mit einer Kantine, die nie ganz leer ist.", "Der Raumhafen riecht nach Maschinenöl und heißem Eintopf.", "Hunderte gleiche Förderschiffe stehen in Reihen auf dem Landefeld, und alle paar Minuten hebt eines ab."],
    "ZARKHEN": ["Ein nüchterner Landeplatz zwischen Messmasten und Containern voller Proben.", "Der Raumhafen ist klein und still. Besucher tragen ein Namensschild.", "Flache, dick gepanzerte Hangars und bernsteinfarbene Lampen: Der Raumhafen des ZARKHEN wartet auf dich, ohne Eile."],
    "THALAR": ["Ein Landeplatz zwischen Schrotthaufen, an dem alles seinen Preis hat und nichts seinen Platz.", "Der Raumhafen ist ein Hof aus Teilen, Schweißfunken und lauten Händlern.", "Zwischen Wrackteilen und Kranhaken liegen die Bergungsschiffe der THALAR dicht an dicht, alle mit der Nase in dieselbe Richtung."],
    "NYXARA": ["Ein notdürftiger Landeplatz, der wirkt, als wäre er in einer Nacht errichtet worden.", "Der Raumhafen hat keine Verwaltung. Dafür gibt es Wächter, die dich ansehen, bis du bezahlt hast.", "Kabelnetze hängen über dem Landefeld, violettes Licht flackert dazwischen. Der Raumhafen der NYXARA sieht dich schon, bevor du ihn siehst."],
}
RAUMHAFEN_STATION = {
    "KARDOX AUTHORITY": ["Docks mit Zugangsschleusen, Hafenamt und einer Kantine, in der immer Dienstschluss ist.", "Ein geordneter Ring aus Docks, Büros und kleinen Läden.", "Docks, Hafenamt und ein Ratssaal, in dem ein bronzener Phönix über den Siegeln wacht."],
    "ORDANT": ["Gesicherte Docks mit Scanner-Schleusen und einem Besucherring unter Aufsicht.", "Die Docks sind abgeriegelt, aber der Betrieb läuft ruhig und präzise.", "Blau-rote Lichtleisten, Scannerkuppeln und Wachposten: Die Docks des ORDANT sind wie ein Revier, das nie schläft."],
    "VANTRA": ["Docks, Frachtbuchten und eine Börse, auf der bis spät in die Nacht gehandelt wird.", "Der Marktring der Station ist eng, laut und voller Angebote.", "Die Karawanen liegen vertäut an den Docks, Wimpel im Luftzug der Lüfter, und an jedem Mast hängt ein Zunftzeichen."],
    "VESPARA": ["Erzdocks mit Containerlagern und einer Messe, die nach Eintopf und Öl riecht.", "Docks, Frachtbuchten und eine Bar für Bergleute nach der Schicht.", "Gleiche Docks, gleiche Türen, gleiche Schichtglocken: Bei den VESPARA ist alles in Serie, nur die Gesichter wechseln."],
    "ZARKHEN": ["Ruhige Docks, ein Besucherring und viele Türen, an denen Zutritt verboten steht.", "Kleine Docks neben Laboren, in denen es leise summt.", "Warme, stille Docks mit bernsteinfarbenem Licht. Das ZARKHEN protokolliert jede Landung und jede Pause."],
    "THALAR": ["Werkstattdocks, Teilelager und ein Markt für Gebrauchtes aller Art.", "Dockhallen voller Wrackteile und ein Markt, auf dem alles gebraucht ist.", "Die Docks der THALAR schimmern nachts schwach cyan. Dazwischen liegen Bergungsschiffe im Rudel, und die Händler kennen jedes Teil beim Namen."],
    "NYXARA": ["Dunkle Docks, ein schiefer Markt und eine Bar, in der niemand Fragen stellt.", "Provisorische Anleger und ein Markt, der nur bei Bedarf öffnet.", "Docks im Zwielicht, Kabelgespinste an der Decke und eine Bar, in der jeder allein am Tisch sitzt."],
}

# Sonderwelten (Heimat KARDOX, Start TRIVAR): ueberschreiben den Baukasten komplett.
SONDER = {
    "KARDOX-SYSTEM I": (
        [
            "KARDOX-SYSTEM I ist die Heimatwelt der KARDOX AUTHORITY und der Ausgangspunkt der ganzen Mark. Hier wurde das erste Tor gebaut, lange bevor es Karten gab.",
            "Die Hauptstadt liegt in einer Senke aus Basalt: lange Verwaltungsriegel, Landeflächen und darüber ein Himmel, der von Funkverkehr und Kondensstreifen gezeichnet ist.",
            "Fast jede Akte der Region führt irgendwann hierher. Wer etwas beantragen will, landet früher oder später auf KARDOX-SYSTEM I.",
        ],
        "Ein großer, geordneter Raumhafen mit Dutzenden Schaltern, Wartehallen und einem Kantinendach, unter dem man dich schon beim Eintreten zuordnet.",
    ),
    "KARDOX-SYSTEM I-1": (
        [
            "KARDOX-SYSTEM I-1 ist die Hauptstation im Orbit der Heimatwelt. Sie wurde als Verwaltungsring gebaut und ist über die Jahre zum Verkehrsknoten der Mark geworden.",
            "Zwischen den Docks hängen Anzeigetafeln mit Fahrplänen und Frachtlisten. Die Station ist laut, sauber und selten leer.",
        ],
        "Zentrale Docks der KARDOX AUTHORITY mit Hafenamt, Frachtbörse und einem Markt, der alles führt, was gesetzlich erlaubt ist.",
    ),
    "TRIVAR III-1": (
        [
            "Die Docks von TRIVAR III-1 riechen nach Metall, Kühlmittel und heißem Kaffee. TRIVAR ist der Knotenpunkt am Rand der KARDOX-MARK, und von hier gehen acht Tore in alle Richtungen.",
            "Die Station ist eng, laut und nie ganz still. Frachter reihen sich an den Liegeplätzen, und über den Schaltern flackern Anzeigetafeln mit Torzeiten und Frachtpreisen.",
            "Wer ein Schiff, einen Auftrag oder einen Anfang sucht, kommt irgendwann nach TRIVAR. Hier beginnt dein Weg.",
        ],
        "Die Docks von TRIVAR III-1: Werft, Frachtbörse und eine Kantine, in der Piloten, Händler und Schrauber um die gleichen Tische sitzen.",
    ),
}


def _satz(lst, r):
    return r.choice(lst)


def beschreibung(name, art, station, reg, gov, star, sec, with_spaceport=True):
    """Gibt (Absaetze, Raumhafentext) fuer eine Welt zurueck. Absaetze beginnen schon mit einem Tab."""
    if name in SONDER:
        paras, port = SONDER[name]
        return [TAB + p for p in paras], port
    r = _rng(name + "|text")
    g = gov if gov in GOV_WELT else "VANTRA"
    if station:
        p1 = _satz(STATION, r).format(n=name) + " " + _satz(STERN.get(star, STERN["G"]), r)
        p2 = _satz(GOV_STATION[g], r) + " " + _satz(REGION.get(reg, ["Die Gegend ist ruhig."]), r)
        port = _satz(RAUMHAFEN_STATION[g], r)
    else:
        p1 = _satz(ART.get(art, ART["Felswelt"]), r).format(n=name) + " " + _satz(STERN.get(star, STERN["G"]), r)
        p2 = _satz(GOV_WELT[g], r) + " " + _satz(REGION.get(reg, ["Die Gegend ist ruhig."]), r)
        port = _satz(RAUMHAFEN_WELT[g], r)
    p3 = _satz(SICHER.get(sec, SICHER["NIEDRIG"]), r)
    if r.random() < 0.5:
        p3 += " " + _satz(TOR, r)
    return [TAB + p1, TAB + p2, TAB + p3], port
