import http
import html.parser
import os
import sys
from http.client import HTTPConnection
from os import mkdir

REQUEST_HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:142.0) Gecko/20100101 Firefox/142.0",
    "Accept": "text/html",
    "Accept-Encoding": "identity"
}


def log(string: str):
    print(string, file=sys.stderr)

class Session:
    def __init__(self, term: str, session: str, date: str, url: str):
        self.term = term
        self.session = session
        self.date = date
        self.url = url

def list_sessions() -> list[Session]:
    return [
        Session("15", "14", "27.08.2025", "https://www.senat.cz/xqw/webdav/pssenat/original/117230/98336"),
        Session("15", "13", "23.07.2025", "https://www.senat.cz/xqw/webdav/pssenat/original/116967/98103"),
        Session("15", "12", "03.07.2025", "https://www.senat.cz/xqw/webdav/pssenat/original/116719/97929"),
        Session("15", "12", "02.07.2025", "https://www.senat.cz/xqw/webdav/pssenat/original/116663/97873"),
        Session("15", "11", "12.06.2025", "https://www.senat.cz/xqw/webdav/pssenat/original/116295/97603"),
        Session("15", "11", "11.06.2025", "https://www.senat.cz/xqw/webdav/pssenat/original/116223/97531"),
        Session("15", "10", "22.05.2025", "https://www.senat.cz/xqw/webdav/pssenat/original/115949/97308"),
        Session("15", "10", "21.05.2025", "https://www.senat.cz/xqw/webdav/pssenat/original/115903/97267"),
        Session("15", "9", "30.04.2025", "https://www.senat.cz/xqw/webdav/pssenat/original/115632/97040"),
        Session("15", "9", "29.04.2025", "https://www.senat.cz/xqw/webdav/pssenat/original/115616/97024"),
        Session("15", "8", "09.04.2025", "https://www.senat.cz/xqw/webdav/pssenat/original/115356/96803"),
        Session("15", "7", "19.03.2025", "https://www.senat.cz/xqw/webdav/pssenat/original/115073/96566"),
        Session("15", "6", "27.02.2025", "https://www.senat.cz/xqw/webdav/pssenat/original/114884/96409"),
        Session("15", "6", "26.02.2025", "https://www.senat.cz/xqw/webdav/pssenat/original/114839/96364"),
        Session("15", "5", "29.01.2025", "https://www.senat.cz/xqw/webdav/pssenat/original/114626/96181"),
        Session("15", "5", "28.01.2025", "https://www.senat.cz/xqw/webdav/pssenat/original/114597/96154"),
        Session("15", "5", "23.01.2025", "https://www.senat.cz/xqw/webdav/pssenat/original/114523/96102"),
        Session("15", "5", "22.01.2025", "https://www.senat.cz/xqw/webdav/pssenat/original/114457/96036"),
        Session("15", "4", "18.12.2024", "https://www.senat.cz/xqw/webdav/pssenat/original/114233/95858"),
        Session("15", "4", "11.12.2024", "https://www.senat.cz/xqw/webdav/pssenat/original/114100/95749"),
        Session("15", "4", "04.12.2024", "https://www.senat.cz/xqw/webdav/pssenat/original/113941/95620"),
        Session("15", "3", "20.11.2024", "https://www.senat.cz/xqw/webdav/pssenat/original/113819/95514"),
        Session("15", "2", "31.10.2024", "https://www.senat.cz/xqw/webdav/pssenat/original/113553/95282"),
        Session("15", "1", "30.10.2024", "https://www.senat.cz/xqw/webdav/pssenat/original/113469/95200"),
        Session("14", "29", "09.10.2024", "https://www.senat.cz/xqw/webdav/pssenat/original/113267/95011"),
        Session("14", "28", "22.08.2024", "https://www.senat.cz/xqw/webdav/pssenat/original/113037/94811"),
        Session("14", "28", "21.08.2024", "https://www.senat.cz/xqw/webdav/pssenat/original/112991/94765"),
        Session("14", "27", "25.07.2024", "https://www.senat.cz/xqw/webdav/pssenat/original/112767/94584"),
        Session("14", "26", "10.07.2024", "https://www.senat.cz/xqw/webdav/pssenat/original/112585/94432"),
        Session("14", "25", "19.06.2024", "https://www.senat.cz/xqw/webdav/pssenat/original/112451/94327"),
        Session("14", "24", "29.05.2024", "https://www.senat.cz/xqw/webdav/pssenat/original/112187/94103"),
        Session("14", "23", "17.04.2024", "https://www.senat.cz/xqw/webdav/pssenat/original/111802/93786"),
        Session("14", "22", "07.03.2024", "https://www.senat.cz/xqw/webdav/pssenat/original/111498/93544"),
        Session("14", "22", "06.03.2024", "https://www.senat.cz/xqw/webdav/pssenat/original/111404/93450"),
        Session("14", "21", "24.01.2024", "https://www.senat.cz/xqw/webdav/pssenat/original/111019/93123"),
        Session("14", "20", "20.12.2023", "https://www.senat.cz/xqw/webdav/pssenat/original/110707/92849"),
        Session("14", "20", "14.12.2023", "https://www.senat.cz/xqw/webdav/pssenat/original/110590/92757"),
        Session("14", "19", "30.11.2023", "https://www.senat.cz/xqw/webdav/pssenat/original/110355/92582"),
        Session("14", "19", "29.11.2023", "https://www.senat.cz/xqw/webdav/pssenat/original/110297/92527"),
        Session("14", "18", "08.11.2023", "https://www.senat.cz/xqw/webdav/pssenat/original/109904/92197"),
        Session("14", "17", "18.10.2023", "https://www.senat.cz/xqw/webdav/pssenat/original/109613/91952"),
        Session("14", "16", "23.08.2023", "https://www.senat.cz/xqw/webdav/pssenat/original/109233/91628"),
        Session("14", "15", "02.08.2023", "https://www.senat.cz/xqw/webdav/pssenat/original/109025/91438"),
        Session("14", "14", "27.07.2023", "https://www.senat.cz/xqw/webdav/pssenat/original/108916/91345"),
        Session("14", "14", "13.07.2023", "https://www.senat.cz/xqw/webdav/pssenat/original/108719/91192"),
        Session("14", "13", "21.06.2023", "https://www.senat.cz/xqw/webdav/pssenat/original/108500/91023"),
        Session("14", "12", "01.06.2023", "https://www.senat.cz/xqw/webdav/pssenat/original/108287/90855"),
        Session("14", "12", "31.05.2023", "https://www.senat.cz/xqw/webdav/pssenat/original/108195/90774"),
        Session("14", "11", "10.05.2023", "https://www.senat.cz/xqw/webdav/pssenat/original/107901/90539"),
        Session("14", "10", "19.04.2023", "https://www.senat.cz/xqw/webdav/pssenat/original/107645/90321"),
        Session("14", "9", "30.03.2023", "https://www.senat.cz/xqw/webdav/pssenat/original/107371/90085"),
        Session("14", "8", "08.03.2023", "https://www.senat.cz/xqw/webdav/pssenat/original/107196/89929"),
        Session("14", "7", "15.02.2023", "https://www.senat.cz/xqw/webdav/pssenat/original/106986/89748"),
        Session("14", "6", "25.01.2023", "https://www.senat.cz/xqw/webdav/pssenat/original/106764/89564"),
        Session("14", "5", "11.01.2023", "https://www.senat.cz/xqw/webdav/pssenat/original/106553/89378"),
        Session("14", "4", "14.12.2022", "https://www.senat.cz/xqw/webdav/pssenat/original/106368/89221"),
        Session("14", "3", "02.12.2022", "https://www.senat.cz/xqw/webdav/pssenat/original/106233/89121"),
        Session("14", "3", "01.12.2022", "https://www.senat.cz/xqw/webdav/pssenat/original/106154/89042"),
        Session("14", "3", "24.11.2022", "https://www.senat.cz/xqw/webdav/pssenat/original/106048/88950"),
        Session("14", "2", "03.11.2022", "https://www.senat.cz/xqw/webdav/pssenat/original/105705/88674"),
        Session("14", "1", "02.11.2022", "https://www.senat.cz/xqw/webdav/pssenat/original/105620/88589"),
        Session("13", "30", "12.10.2022", "https://www.senat.cz/xqw/webdav/pssenat/original/105388/88398"),
        Session("13", "29", "20.09.2022", "https://www.senat.cz/xqw/webdav/pssenat/original/105230/88257"),
        Session("13", "29", "13.09.2022", "https://www.senat.cz/xqw/webdav/pssenat/original/105161/88192"),
        Session("13", "28", "10.08.2022", "https://www.senat.cz/xqw/webdav/pssenat/original/104961/88010"),
        Session("13", "27", "27.07.2022", "https://www.senat.cz/xqw/webdav/pssenat/original/104793/87876"),
        Session("13", "27", "20.07.2022", "https://www.senat.cz/xqw/webdav/pssenat/original/104665/87765"),
        Session("13", "26", "29.06.2022", "https://www.senat.cz/xqw/webdav/pssenat/original/104462/87598"),
        Session("13", "26", "24.06.2022", "https://www.senat.cz/xqw/webdav/pssenat/original/104392/87539"),
        Session("13", "26", "15.06.2022", "https://www.senat.cz/xqw/webdav/pssenat/original/104242/87412"),
        Session("13", "25", "18.05.2022", "https://www.senat.cz/xqw/webdav/pssenat/original/103938/87152"),
        Session("13", "25", "11.05.2022", "https://www.senat.cz/xqw/webdav/pssenat/original/103790/87034"),
        Session("13", "24", "07.04.2022", "https://www.senat.cz/xqw/webdav/pssenat/original/103405/86742"),
        Session("13", "24", "06.04.2022", "https://www.senat.cz/xqw/webdav/pssenat/original/103316/86653"),
        Session("13", "23", "17.03.2022", "https://www.senat.cz/xqw/webdav/pssenat/original/102998/86408"),
        Session("13", "21", "02.03.2022", "https://www.senat.cz/xqw/webdav/pssenat/original/102760/86213"),
        Session("13", "22", "25.02.2022", "https://www.senat.cz/xqw/webdav/pssenat/original/102675/86151"),
        Session("13", "20", "10.02.2022", "https://www.senat.cz/xqw/webdav/pssenat/original/102448/85960"),
        Session("13", "20", "03.02.2022", "https://www.senat.cz/xqw/webdav/pssenat/original/102339/85870"),
        Session("13", "19", "20.01.2022", "https://www.senat.cz/xqw/webdav/pssenat/original/102149/85708"),
        Session("13", "18", "15.12.2021", "https://www.senat.cz/xqw/webdav/pssenat/original/101839/85446"),
        Session("13", "17", "05.11.2021", "https://www.senat.cz/xqw/webdav/pssenat/original/101519/85187"),
        Session("13", "17", "27.10.2021", "https://www.senat.cz/xqw/webdav/pssenat/original/101391/85098"),
        Session("13", "17", "26.10.2021", "https://www.senat.cz/xqw/webdav/pssenat/original/101318/85027"),
        Session("13", "16", "09.09.2021", "https://www.senat.cz/xqw/webdav/pssenat/original/100945/84709"),
        Session("13", "15", "25.08.2021", "https://www.senat.cz/xqw/webdav/pssenat/original/100848/84621"),
        Session("13", "15", "18.08.2021", "https://www.senat.cz/xqw/webdav/pssenat/original/100745/84533"),
        Session("13", "14", "22.07.2021", "https://www.senat.cz/xqw/webdav/pssenat/original/100411/84272"),
        Session("13", "14", "21.07.2021", "https://www.senat.cz/xqw/webdav/pssenat/original/100343/84204"),
        Session("13", "13", "01.07.2021", "https://www.senat.cz/xqw/webdav/pssenat/original/100136/84054"),
        Session("13", "12", "10.06.2021", "https://www.senat.cz/xqw/webdav/pssenat/original/99822/83790"),
        Session("13", "12", "09.06.2021", "https://www.senat.cz/xqw/webdav/pssenat/original/99760/83728"),
        Session("13", "10", "29.04.2021", "https://www.senat.cz/xqw/webdav/pssenat/original/99360/83399"),
        Session("13", "10", "28.04.2021", "https://www.senat.cz/xqw/webdav/pssenat/original/99292/83331"),
        Session("13", "11", "21.04.2021", "https://www.senat.cz/xqw/webdav/pssenat/original/99144/83213"),
        Session("13", "9", "31.03.2021", "https://www.senat.cz/xqw/webdav/pssenat/original/98942/83033"),
        Session("13", "7", "18.03.2021", "https://www.senat.cz/xqw/webdav/pssenat/original/98789/82915"),
        Session("13", "7", "17.03.2021", "https://www.senat.cz/xqw/webdav/pssenat/original/98708/82835"),
        Session("13", "8", "04.03.2021", "https://www.senat.cz/xqw/webdav/pssenat/original/98502/82677"),
        Session("13", "6", "25.02.2021", "https://www.senat.cz/xqw/webdav/pssenat/original/98403/82597"),
        Session("13", "6", "24.02.2021", "https://www.senat.cz/xqw/webdav/pssenat/original/98366/82560"),
        Session("13", "5", "28.01.2021", "https://www.senat.cz/xqw/webdav/pssenat/original/98081/82302"),
        Session("13", "5", "27.01.2021", "https://www.senat.cz/xqw/webdav/pssenat/original/98029/82250"),
        Session("13", "4", "07.01.2021", "https://www.senat.cz/xqw/webdav/pssenat/original/97839/82086"),
        Session("13", "3", "17.12.2020", "https://www.senat.cz/xqw/webdav/pssenat/original/97679/81958"),
        Session("13", "3", "16.12.2020", "https://www.senat.cz/xqw/webdav/pssenat/original/97594/81875"),
        Session("13", "3", "10.12.2020", "https://www.senat.cz/xqw/webdav/pssenat/original/97487/81802"),
        Session("13", "3", "03.12.2020", "https://www.senat.cz/xqw/webdav/pssenat/original/97356/81679"),
        Session("13", "2", "19.11.2020", "https://www.senat.cz/xqw/webdav/pssenat/original/97132/81473"),
        Session("13", "2", "13.11.2020", "https://www.senat.cz/xqw/webdav/pssenat/original/97012/81381"),
        Session("13", "2", "12.11.2020", "https://www.senat.cz/xqw/webdav/pssenat/original/96940/81309"),
        Session("13", "1", "11.11.2020", "https://www.senat.cz/xqw/webdav/pssenat/original/96858/81227"),
    ]

def download_parliamentary_session(connection: HTTPConnection, session: Session, targetFolder: str) -> None:

    sessionFileName = "{}/{}-{}-{}.html".format(targetFolder.rstrip('/'), session.term, session.session, session.date)
    if os.path.exists(sessionFileName):
        log("session {} already exists".format(session))
        return
    path = session.url.replace("https://www.senat.cz", "")
    log("Downloading parliamentary date {} of session {} from term {}".format(session.date, session.session, session.term))
    connection.request('GET', path, headers=REQUEST_HEADERS)
    response = connection.getresponse()
    if response.status != 200:
        raise RuntimeError("cannot GET parliamentary session {}: HTTP status {}".format(path, response.status))

    file = os.open(sessionFileName, os.O_RDWR | os.O_CREAT)
    os.write(file, response.read())
    os.close(file)
    response.close()


def main():
    if len(sys.argv) != 2:
        log("Usage: python process-session-senate.py <path-to-download-folder>")
        exit(1)
    targetFolder = sys.argv[1]
    if not os.path.isdir(targetFolder):
        log("{} does not exist or is not a folder".format(targetFolder))
        exit(1)
    connection = http.client.HTTPSConnection('www.senat.cz')
    parliamentarySessions = list_sessions()
    for session in parliamentarySessions:
        download_parliamentary_session(connection, session, targetFolder)
    connection.close()

if __name__ == '__main__':
    main()
