import http
import html.parser
import os
import sys
from http.client import HTTPConnection
from os import mkdir

REQUEST_HEADERS = {
    # to trick server to think that we are accessing it from a browser
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:142.0) Gecko/20100101 Firefox/142.0",

    "Accept": "text/html",
    "Accept-Encoding": "identity"
}

def log(string: str):
    print(string, file=sys.stderr)

class ParliamentarySessionsParser(html.parser.HTMLParser):
    _insideMainBodyCounter = 0

    def __init__(self, *args, **kwargs):
        super(ParliamentarySessionsParser, self).__init__(*args, **kwargs)
        self._sessions = []
        # 0 < means parser is _insideMainBodyCounter divs inside the main body element
        self._insideMainBodyCounter = 0

    def handle_starttag(self, tag, attrs):
        if tag == 'div' and (self._insideMainBodyCounter > 0 or ("id", "main-content") in attrs):
            self._insideMainBodyCounter += 1
        if tag == 'a' and self._insideMainBodyCounter > 0:
            for name, value in attrs:
                if name == 'href':
                    self._sessions.append(value)

    def handle_endtag(self, tag):
        if tag == 'div' and self._insideMainBodyCounter > 0:
            self._insideMainBodyCounter -= 1

    def get_sessions(self):
        return self._sessions


def get_parliamentary_sessions(connection: HTTPConnection) -> list[str]:
    connection.request('GET', "/eknih/2021ps/stenprot/zip/", headers=REQUEST_HEADERS)
    response = connection.getresponse()
    if response.status != 200:
        raise RuntimeError("cannot GET list of parliamentary sessions: HTTP status {}".format(response.status))
    content = response.read().decode('windows-1250')
    response.close()
    parser = ParliamentarySessionsParser()
    parser.feed(content)
    return parser.get_sessions()


def download_parliamentary_session(connection: HTTPConnection, session: str, targetFolder: str) -> None:
    sessionFileName = "{}/{}".format(targetFolder.rstrip('/'), session)
    if os.path.exists(sessionFileName):
        log("session {} already exists".format(session))
        return
    path = "/eknih/2021ps/stenprot/zip/{}".format(session)
    log("Downloading parliamentary session {}".format(session))
    connection.request('GET',path, headers=REQUEST_HEADERS)
    response = connection.getresponse()
    if response.status != 200:
        raise RuntimeError("cannot GET parliamentary session {}: HTTP status {}".format(path, response.status))

    file = os.open(sessionFileName, os.O_RDWR | os.O_CREAT)
    os.write(file, response.read())
    os.close(file)
    response.close()

def main():
    if len(sys.argv) != 2:
        log("Usage: python process-session-chamber-of-deputies.py <path-to-download-folder>")
        exit(1)
    targetFolder = sys.argv[1]
    if not os.path.isdir(targetFolder):
        log("{} does not exist or is not a folder".format(targetFolder))
        exit(1)
    connection = http.client.HTTPSConnection('www.psp.cz')
    parliamentarySessions = get_parliamentary_sessions(connection)
    for session in parliamentarySessions:
        download_parliamentary_session(connection, session, targetFolder)
    connection.close()

if __name__ == '__main__':
    main()