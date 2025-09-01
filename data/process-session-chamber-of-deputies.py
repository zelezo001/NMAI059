import csv
import os
import sys
import zipfile
from html.parser import HTMLParser
from string import whitespace

SPEAKER_PREFIXES = [
    'Poslanec',
    'Poslankyně',
    'Místopředsedkyně PSP',
    'Místopředseda PSP',
    'Přeceda PSP',
    'Předsedkyně PSP',
    "Předsedající",
]

DEPUTIES = {"Ivan Adamec", "Věra Adámková", "Andrej Babiš", "Andrea Babišová", "Ondřej Babka", "Jana Bačíková",
            "Vladimír Balaš", "Margita Balaštíková", "Ivan Bartoš", "Jan Bartošek", "Jaroslav Bašta", "Jan Bauer",
            "Martin Baxa", "Petr Beitl", "Josef Bělica", "Pavel Bělobrádek", "Romana Bělohlávková", "Roman Bělor",
            "Marek Benda", "Petr Bendl", "Ondřej Benešík", "Jan Berki", "Jana Berkovcová", "Stanislav Berkovec",
            "Josef Bernard", "Stanislav Blaha", "Pavel Blažek", "Kamila Bláhová", "Richard Brabec", "Milan Brázdil",
            "Lubomír Brož", "Jan Bureš", "Jaroslav Bžoch", "Jiří Carbol", "Josef Cogan", "Jana Černochová",
            "Oldřich Černý", "Eva Decroix", "Jaromír Dědeček", "Marcel Dlask", "Martin Dlouhý", "Klára Dostálová",
            "Silvia Doušová", "Lenka Dražilová", "Tomáš Dubský", "Aleš Dufek", "Jaroslav Dvořák", "Martin Exner",
            "Jaroslav Faltýnek", "Kamal Farhan", "Jan Farský", "Milan Feranec", "Petr Fiala", "Radim Fiala",
            "Eva Fialová", "Petr Fifka", "Romana Fischerová", "Josef Flek", "Jaroslav Foldyna", "Stanislav Fridrich",
            "Petr Gazdík", "Pavla Golasowská", "Karel Haas", "Jiří Hájek", "Martin Hájek", "Jana Hanzlíková",
            "Matěj Ondřej Havel", "Karel Havlíček", "Jiří Havránek", "Tomáš Helebrant", "Šimon Heller", "Igor Hendrych",
            "Jan Hofmann", "Radim Holiš", "Jiří Horák", "Jan Hrnčíř", "Bohuslav Hudec", "Ivan Jáč", "Jan Jakob",
            "Jakub Janda", "Miloslav Janulík", "Radim Jirout", "Marie Jílková", "Aleš Juchelka", "Marian Jurečka",
            "Vít Kaňkovský", "David Kasal", "Pavel Kašník", "Zdeněk Kettner", "Pavel Klíma", "Lenka Knechtová",
            "Jiří Kobza", "Klára Kocmanová", "Michael Kohajda", "Tomáš Kohoutek", "Ondřej Kolář", "Martin Kolovratník",
            "Radek Koten", "Josef Kott", "Věra Kovářová", "Václav Král", "Robert Králíček", "Karel Krejza",
            "Jana Krutáková", "Roman Kubíček", "Jan Kubík", "Michal Kučera", "Jan Kuchař", "Martin Kukla",
            "Martin Kupka", "Jan Lacina", "Hubert Lang", "Helena Langšádlová", "Vladimíra Lesenská", "Petr Letocha",
            "Jarmila Levko", "Petr Liška", "Ondřej Lochman", "Ivana Mádlová", "Martin Major", "Taťána Malá",
            "Karla Maříková", "Jiří Mašek", "Lubomír Metnar", "Jakub Michálek", "Jana Mračková Vildumetzová",
            "Tomáš Müller", "Vojtěch Munzar", "Patrik Nacher", "Hana Naiclerová", "Jiří Navrátil",
            "Zdenka Němečková Crkvenjaš", "Marek Novák", "Nina Nováková", "Miloš Nový", "Monika Oborná",
            "Martina Ochodnická", "Hayato Okamura", "Tomio Okamura", "Ladislav Okleštěk", "Eliška Olšáková",
            "Michaela Opltová", "Renata Oulehlová", "Zuzana Ožanová", "Jana Pastuchová", "Markéta Pekarová Adamová",
            "Berenika Peštová", "František Petrtýl", "Tom Philipp", "Pavla Pivoňka Vaňková",
            "Jaroslava Pokorná Jermanová", "Marie Pošarová", "Lucie Potůčková", "David Pražák", "Petra Quittová",
            "Karel Rais", "Vít Rakušan", "Michael Rataj", "Michal Ratiborský", "Jan Richter", "Olga Richterová",
            "Radek Rozvoral", "Pavel Růžička", "Drahoslav Ryba", "Petr Sadovský", "Rudolf Salvetr", "Miroslav Samaš",
            "Alena Schillerová", "Jan Síla", "Jan Skopeček", "Karel Sládeček", "Jiří Slavík", "Karel Smetana",
            "Pavel Staněk", "Zbyněk Stanjura", "Jiří Strýček", "Robert Stržínek", "Bohuslav Svoboda", "Pavel Svoboda",
            "Lucie Šafránková", "Michaela Šebelová", "David Šimek", "Julius Špičák", "Iveta Štefanová", "David Štolpa",
            "Róbert Teleky", "Antonín Tesařík", "Karel Tureček", "Libor Turek", "Barbora Urbanová", "Vlastimil Válek",
            "Helena Válková", "Josef Váňa", "Radovan Vích", "Lukáš Vlček", "Milada Voborská", "Viktor Vojtko",
            "Jan Volný", "Vít Vomáčka", "Radek Vondráček", "Ivo Vondrák", "Petr Vrána", "Marek Výborný",
            "Lubomír Wenzl", "Milan Wenzl", "Renáta Zajíčková", "Miroslav Zborovský", "Vladimír Zlínský", "Michal Zuna",
            "Pavel Žáček", "Marek Ženíšek"}


def speaker_is_senator(speaker: str) -> bool:

    return 'senátor' in speaker.lower()

def log(string: str):
    print(string, file=sys.stderr)


class SpeechTranscriptionParser(HTMLParser):
    skippedChars = whitespace + ".,:?\xa0*/-"

    def __init__(self):
        super().__init__()
        self.stats = {}
        self._speaker = ""
        self._process_data = False
        self.speaker_is_ignored = False
        self._data_are_speaker_name = False
        self._speech_counter = 0

    def handle_starttag(self, tag, attrs):
        if tag == 'p':
            if ('align', 'justify') in attrs or ('align', 'center') in attrs:
                self._process_data = True
            return
        if tag == 'a' and self._process_data:
            if 'id' in dict(attrs).keys():
                self._data_are_speaker_name = True

    def handle_endtag(self, tag):
        if tag == 'p':
            self._process_data = False

    def handle_data(self, data):
        if self._data_are_speaker_name:
            self._data_are_speaker_name = False
            self._speaker = data.strip()
            self.speaker_is_ignored = False

            for prefix in SPEAKER_PREFIXES:
                if self._speaker.startswith(prefix):
                    self._speaker = self._speaker[len(prefix):].strip()

            cz = self._speaker.find('ČR')
            while cz != -1:
                self._speaker = self._speaker[cz + 2:].strip()
                cz = self._speaker.find('ČR')
            # there are some conflict names between the lower and the upper chamber
            if not self._speaker in DEPUTIES or speaker_is_senator(self._speaker):
                self.speaker_is_ignored = True
            self._speech_counter += 1

            return
        if not self._process_data:
            return
        if self.speaker_is_ignored:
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
        log("Usage: python process-session-chamber-of-deputies.py <session>")
        return
    session = sys.argv[1]
    sessionName = os.path.basename(session).replace(".zip", "").replace("schuz", "")
    log("Processing compressed session file {}".format(session))
    parser = SpeechTranscriptionParser()
    with zipfile.ZipFile(session) as f:
        speeches = []
        for name in f.namelist():
            if not name.startswith("s"):
                continue
            speeches.append(name)
        speeches.sort()
        for name in speeches:
            parser.feed(f.read(name).decode('windows-1250'))

    for speech in parser.stats:
        (speaker, speechNumber) = speech
        csv.writer(sys.stdout).writerow([sessionName, speaker, parser.stats[speech]])


if __name__ == '__main__':
    main()
