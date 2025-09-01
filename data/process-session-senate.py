import csv
import os
import sys
import zipfile
from html.parser import HTMLParser
from os import mkdir
from os.path import isfile, isdir, split
from string import whitespace

SPEAKER_PREFIXES = [
    "Senátorka",
    "Senátor",
    "Předseda Senátu",
    "Místopředsedkyně Senátu",
    "Místopředseda Senátu",
    "1. místopředseda Senátu",
]

SENATORS = {
    # senators from 2022-2025
    "Věra Procházková", "Miroslav Balatka", "Miroslav Plevný", "Jan Paparega", "Přemysl Rabas", "Ivo Trešl",
    "Daniela Kovářová", "Pavel Karpíšek", "Lumír Aschenbrenner", "Tomáš Jirsa", "Vladislav Vilímec", "Tomáš Fiala",
    "Marek Slabý", "Ladislav Faktor", "Jaroslav Chalupský", "Jiří Oberfalzer", "Pavel Fischer", "Petr Štěpánek",
    "Hana Kordová Marvanová", "Jiří Drahoš", "Václav Láska", "Jan Pirk", "Lukáš Wagenknecht", "David Smoljak",
    "Jiří Růžička", "Marek Hilšer", "Miroslava Němcová", "Jarmila Smotlachová", "Ladislav Chlupáč", "Adéla Šípová",
    "Martin Krsek", "Hynek Hanza", "Zbyněk Linhart", "Michael Canov", "Jaroslav Zeman", "Jiří Vosecký", "Tomáš Czernin",
    "Raduan Nwelati", "Jan Sobotka", "Bohuslav Procházka", "Zdeněk Hraba", "Pavel Kárník", "Miluše Horská", "Jan Tecl",
    "Jan Holásek", "Petr Fiala", "Martin Červíček", "Jan Grulich", "Jaromíra Vítková", "Michal Kortyš", "Josef Klement",
    "Miloš Vystrčil", "Hana Žáková", "Tomáš Třetina", "Tomáš Töpfer", "Rostislav Koštial", "Karel Zitterbart",
    "Jiří Dušek", "Mikuláš Bek", "Roman Kraus", "Lumír Kantor", "Jitka Chalánková", "Jitka Seitlová",
    "Ladislav Václavec", "Miroslav Adámek", "Marek Ošťádal", "Ivana Váňová", "Herbert Pavera", "Helena Pešatová",
    "Zdeněk Nytra", "Leopold Sulovský", "Ondřej Šimetka", "Zdeněk Matušek", "Petr Vícha", "Ondřej Feber",
    "Jana Zwyrtek Hamplová", "Jiří Čunek", "Tomáš Goláň", "Eva Rajchmanová", "Patrik Kunčar", "Josef Bazala",
    "Věra Procházková", "Jana Mračková Vildumetzová", "Miroslav Plevný", "Jan Paparega", "Přemysl Rabas", "Ivo Trešl",
    "Daniela Kovářová", "Miroslav Kroc", "Lumír Aschenbrenner", "Tomáš Jirsa", "Jan Látka", "Tomáš Fiala",
    "Marek Slabý", "Zbyněk Sýkora", "Jaroslav Chalupský", "Jiří Oberfalzer", "Pavel Fischer", "Petr Štěpánek",
    "Hana Kordová Marvanová", "Jiří Drahoš", "Václav Láska", "Jan Pirk", "Vladimíra Ludková", "David Smoljak",
    "Jiří Růžička", "Miroslav Bárta", "Miroslava Němcová", "Jarmila Smotlachová", "Ondřej Štěrba", "Adéla Šípová",
    "Martin Krsek", "Jan Schiller", "Zbyněk Linhart", "Michael Canov", "Lena Mlejnková", "Jiří Vosecký",
    "Tomáš Czernin", "Ondřej Lochman", "Jan Sobotka", "Bohuslav Procházka", "Zdeněk Hraba", "Pavel Kárník",
    "Miluše Horská", "Jan Tecl", "Jan Holásek", "Petr Fiala", "Martin Červíček", "Jan Grulich", "Jaromíra Vítková",
    "David Šimek", "Josef Klement", "Miloš Vystrčil", "Hana Žáková", "Tomáš Třetina", "Tomáš Töpfer", "Róbert Šlachta",
    "Karel Zitterbart", "Jiří Dušek", "Břetislav Rychlík", "Roman Kraus[pozn. 3]", "Zdeněk Papoušek[pozn. 4]",
    "Lumír Kantor", "František Jura", "Jitka Seitlová", "Ladislav Václavec", "Stanislav Balík", "Marek Ošťádal",
    "Ivana Váňová", "Tomáš Navrátil", "Helena Pešatová", "Zdeněk Nytra", "Martin Bednář", "Ondřej Šimetka",
    "Zdeněk Matušek", "Petr Vícha", "Ondřej Feber", "Jana Zwyrtek Hamplová", "Jiří Čunek", "Tomáš Goláň",
    "Eva Rajchmanová", "Oldřich Hájek", "Josef Bazala", "Jan Horník", "Miroslav Balatka", "Miroslav Plevný",
    "Alena Dernerová", "Přemysl Rabas", "Ivo Trešl", "Václav Chaloupek", "Pavel Karpíšek", "Lumír Aschenbrenner",
    "Tomáš Jirsa", "Vladislav Vilímec", "Tomáš Fiala", "Jaroslav Větrovský", "Ladislav Faktor", "Jaroslav Chalupský",
    "Jiří Oberfalzer", "Pavel Fischer", "Petr Štěpánek", "Ladislav Kos", "Jiří Drahoš", "Václav Láska",
    "Renata Chmelová", "Lukáš Wagenknecht", "David Smoljak", "Jiří Růžička", "Marek Hilšer", "Miroslava Němcová",
    "Petr Holeček", "Ladislav Chlupáč", "Adéla Šípová", "Jaroslav Doubrava", "Hynek Hanza", "Zbyněk Linhart",
    "Michael Canov", "Jaroslav Zeman", "Jiří Vosecký", "Tomáš Czernin", "Raduan Nwelati", "Jan Sobotka",
    "Jaromír Strnad", "Zdeněk Hraba", "Pavel Karník", "Miluše Horská", "Jan Tecl", "Jan Holásek", "Petr Šilar",
    "Martin Červíček", "Jan Grulich", "Jaromíra Vítková", "Michal Kortyš", "Josef Klement", "Miloš Vystrčil",
    "Hana Žáková", "Tomáš Třetina", "Jan Žaloudík", "Rostislav Koštial", "Karel Zitterbart", "Jiří Dušek",
    "Mikuláš Bek", "Roman Kraus", "Lumír Kantor", "Jitka Chalánková", "Jitka Seitlová", "Ladislav Václavec",
    "Miroslav Adámek", "Marek Ošťádal", "Petr Orel", "Herbert Pavera", "Helena Pešátová", "Zdeněk Nytra",
    "Leopold Sulovský", "Ondřej Šimetka", "Jiří Cieńciała", "Petr Vícha", "Ondřej Feber", "Šárka Jelínková",
    "Jiří Čunek", "Tomáš Goláň", "Anna Hubáčková", "Patrik Kunčar", "Josef Bazala",
}

IGNORED = [
    'ministr',
    'prezident',
    'poslanec',
    'poslankyně',
    'předseda vlády',
    'prezident',
]


def is_speaker_ignored(name):
    lower = name.lower()
    for ignored in IGNORED:
        if ignored in lower:
            return True

    return False


def log(string: str):
    print(string, file=sys.stderr)


class SpeechTranscriptionParser(HTMLParser):
    skippedChars = whitespace + ".,:?\xa0*/-"

    def __init__(self):
        super().__init__()
        self.stats = {}
        self._speaker = ""
        self._process_data = False
        self._data_are_speaker_name = False
        self._speaker_is_ignored = False
        self._speech_counter = 0

    def handle_starttag(self, tag, attrs):
        if tag == 'span' and ('class', 'stenovystupujici') in attrs:
            self._data_are_speaker_name = True
        if tag == 'div' and ('class', 'stenovystoupeni') in attrs:
            self._process_data = True

    def handle_endtag(self, tag):
        if tag == 'div':
            self._process_data = False

    def handle_data(self, data):
        if self._data_are_speaker_name:
            self._data_are_speaker_name = False
            self._speaker = data.strip().strip(":")

            if is_speaker_ignored(self._speaker):
                self._speaker_is_ignored = True
                return

            for prefix in SPEAKER_PREFIXES:
                if self._speaker.startswith(prefix):
                    self._speaker = self._speaker[len(prefix):].strip()

            self._speaker_is_ignored = not self._speaker in SENATORS

            return
        if not self._process_data or self._speaker_is_ignored:
            return
        skip = False
        for char in data:
            if char == '(':
                skip = True
            elif char == ')':
                skip = False
            elif skip or char in self.skippedChars:
                continue
            elif self._speaker != "":
                key = (self._speaker, self._speech_counter)
                n = self.stats.get(key, 0)
                self.stats[key] = n + 1
                continue


def main():
    if len(sys.argv) != 2:
        log("Usage: python process-session-senate.py <path-to-file-to-process>")
        return
    dataFile = sys.argv[1]

    # extract session number and term from filename
    data = os.path.basename(dataFile).split("-")
    if len(data) != 3:
        log("processed file must be in format {term}-{session}-{date}.html")
        exit(1)
    term = data[0]
    session = data[1]
    parser = SpeechTranscriptionParser()
    log("Processing senate session file {}".format(dataFile))
    with open(dataFile, encoding='windows-1250') as f:
        parser.feed(f.read())
    output = csv.writer(sys.stdout)
    for speech in parser.stats:
        (speaker, speechNumber) = speech
        output.writerow([term, session, speaker, parser.stats[speech]])


if __name__ == '__main__':
    main()
