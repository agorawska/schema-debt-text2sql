"""Reference lists for the synthetic database.

Public lists (voivodeships, Polish city names, contest editions) and the value
domains used by the application; all names of people, schools, partners,
courses and projects are invented.
"""
import datetime as dt

VOIVODESHIPS = [
    ("00", "szkoła zagraniczna"), ("02", "dolnośląskie"), ("04", "kujawsko-pomorskie"), ("06", "lubelskie"),
    ("08", "lubuskie"), ("10", "łódzkie"), ("12", "małopolskie"), ("14", "mazowieckie"), ("16", "opolskie"),
    ("18", "podkarpackie"), ("20", "podlaskie"), ("22", "pomorskie"), ("24", "śląskie"), ("26", "świętokrzyskie"),
    ("28", "warmińsko-mazurskie"), ("30", "wielkopolskie"), ("32", "zachodniopomorskie"),
]

CITIES = [
    ("Wiedeń", "00"),
    ("Wrocław", "02"), ("Legnica", "02"), ("Wałbrzych", "02"), ("Jelenia Góra", "02"), ("Kłodzko", "02"),
    ("Świdnica", "02"),
    ("Bydgoszcz", "04"), ("Toruń", "04"), ("Włocławek", "04"), ("Grudziądz", "04"),
    ("Lublin", "06"), ("Zamość", "06"), ("Chełm", "06"), ("Kraśnik", "06"), ("Puławy", "06"),
    ("Zielona Góra", "08"), ("Gorzów Wielkopolski", "08"),
    ("Łódź", "10"), ("Piotrków Trybunalski", "10"), ("Kutno", "10"), ("Skierniewice", "10"), ("Sieradz", "10"),
    ("Kraków", "12"), ("Tarnów", "12"), ("Nowy Sącz", "12"), ("Oświęcim", "12"),
    ("Warszawa", "14"), ("Radom", "14"), ("Płock", "14"), ("Siedlce", "14"), ("Ostrołęka", "14"),
    ("Pruszków", "14"), ("Legionowo", "14"),
    ("Opole", "16"), ("Kędzierzyn-Koźle", "16"), ("Nysa", "16"),
    ("Rzeszów", "18"), ("Przemyśl", "18"), ("Krosno", "18"), ("Mielec", "18"),
    ("Białystok", "20"), ("Suwałki", "20"), ("Łomża", "20"),
    ("Gdańsk", "22"), ("Gdynia", "22"), ("Słupsk", "22"), ("Sopot", "22"), ("Kościerzyna", "22"),
    ("Katowice", "24"), ("Gliwice", "24"), ("Zabrze", "24"), ("Bytom", "24"), ("Sosnowiec", "24"),
    ("Częstochowa", "24"), ("Rybnik", "24"), ("Tychy", "24"), ("Bielsko-Biała", "24"), ("Chorzów", "24"),
    ("Jaworzno", "24"), ("Mysłowice", "24"), ("Siemianowice Śląskie", "24"), ("Piekary Śląskie", "24"),
    ("Racibórz", "24"), ("Żory", "24"), ("Knurów", "24"), ("Mikołów", "24"), ("Będzin", "24"),
    ("Kielce", "26"), ("Ostrowiec Świętokrzyski", "26"), ("Starachowice", "26"),
    ("Olsztyn", "28"), ("Elbląg", "28"), ("Ełk", "28"),
    ("Poznań", "30"), ("Kalisz", "30"), ("Konin", "30"), ("Piła", "30"), ("Leszno", "30"), ("Gniezno", "30"),
    ("Kościan", "30"),
    ("Szczecin", "32"), ("Koszalin", "32"), ("Kołobrzeg", "32"), ("Stargard", "32"),
]

TOWN_PREFIXES = ["Nowa", "Stara", "Wola", "Górna", "Dolna", "Mała", "Wielka"]
TOWN_SUFFIXES = ["Wieś", "Łąka", "Huta", "Kolonia", "Dąbrowa", "Brzezina", "Polana"]

FAQ_CATEGORIES = ["projekt", "uczestnicy", "certyfikaty", "nagrody", "konto", "szkoły", "nauczyciele",
                  "kursy", "partnerzy", "wydarzenia", "ankiety", "inne"]
# category id -> number of entries; exactly one category has the most entries
FAQ_COUNTS = {1: 31, 2: 22, 3: 12, 4: 11, 5: 9, 6: 8, 7: 7, 8: 6, 9: 5, 10: 4, 11: 3, 12: 2}

PROJECT_STAGES = [(1, "Inicjacja", "initiation"), (2, "Planowanie", "planning"),
                  (3, "Realizacja", "execution"), (4, "Zakończenie", "closing")]

COURSES = (
    [dict(id=i, name=f"Kurs projektowy {i}", active=0 if i in (5, 9, 12) else 1, base=1 if i == 1 else 0,
          type="project", stages=PROJECT_STAGES) for i in range(1, 14)]
    + [dict(id=101, name="Kurs ambasadorski", active=1, base=1, type="ambassador",
            stages=[(1, "Zgłoszenie", "application"), (2, "Podsumowanie", "planning")]),
       dict(id=102, name="Kurs lidera", active=1, base=1, type="leader", stages=PROJECT_STAGES[:3]),
       dict(id=110, name="Kurs mentora", active=1, base=1, type="mentor", stages=[(1, "Wiedza", "mentor")])]
)

TOPICS = [("Edukacja", 1), ("Ekologia", 1), ("Kultura", 1), ("Przestrzeń miejska", 1), ("Sport", 1),
          ("Zdrowie", 1), ("Pomoc zwierzętom", 1), ("Integracja", 1), ("Charytatywny", 0), ("Inny", 0),
          ("temp", 0)]

EDITIONS = [
    ("2015/2016", dt.datetime(2015, 4, 1), dt.datetime(2016, 3, 31, 23, 59, 59), 0),
    ("2016/2017", dt.datetime(2016, 4, 1), dt.datetime(2017, 5, 22, 23, 59, 59), 0),
    ("2017/2018", dt.datetime(2017, 5, 23), dt.datetime(2018, 6, 4, 23, 59, 59), 0),
    ("2018/2019", dt.datetime(2018, 6, 5), dt.datetime(2019, 4, 6, 23, 59, 59), 0),
    ("2019/2020", dt.datetime(2019, 4, 7), dt.datetime(2020, 5, 7, 23, 59, 59), 0),
    ("2020/2021", dt.datetime(2020, 5, 8), dt.datetime(2021, 6, 4, 23, 59, 59), 0),
    ("2021/2022", dt.datetime(2021, 6, 5), dt.datetime(2022, 4, 8, 23, 59, 59), 0),
    ("2022/2023", dt.datetime(2022, 4, 9), dt.datetime(2023, 3, 22, 23, 59, 59), 0),
    ("2023/2024", dt.datetime(2023, 3, 23), dt.datetime(2024, 4, 25, 23, 59, 59), 0),
    ("2024/2025", dt.datetime(2024, 4, 26), dt.datetime(2025, 4, 15, 23, 59, 59), 0),
    ("2025/2026", dt.datetime(2025, 4, 16), dt.datetime(2026, 4, 15, 23, 59, 59), 1),
]

# (level, level_int, edition, count); editions are empty or NULL, as in the application
PRIZES = [("Brązowy Wilk", 3, "", 14), ("Złoty Wilk", 1, None, 7), ("Srebrny Wilk", 2, None, 5),
          ("Srebrny Wilk", 2, "", 5), ("Nominacja do Złotego Wilka", 4, None, 3), ("Złoty Wilk", 1, "", 2),
          ("Złoty Wilk Pitch Contest", 1, None, 1), ("Grand Prix", 0, "", 1)]

CERTIFICATES = [("cert-uczestnik", "Certyfikat uczestnika"), ("cert-finalista", "Certyfikat finalisty"),
                ("cert-opiekun", "Certyfikat opiekuna"), ("cert-ambasador", "Certyfikat ambasadora")]

_PC = [(i, "individual" if i not in (7, 8, 9, 10) else "group",
        "project" if i <= 10 or i == 35 else ["ambassador", "mentor", "leader"][i % 3])
       for i in list(range(1, 13)) + list(range(19, 26)) + list(range(28, 36))]
POINT_CATEGORIES = [(i, f"Kategoria punktowa {i}", t, b) for i, t, b in _PC]

# courses with quizzes (base course 1, inactive courses, leader and mentor have none)
QUIZ_COURSES = {2, 3, 4, 6, 7, 8, 10, 11, 13, 101}

# (category, active, course, count): most point types are inactive
POINT_TYPES = ([(8, 1, 1, 5), (9, 1, 1, 4), (7, 1, 1, 3)]
               + [(c, 0, 1, n) for c, n in [(8, 6), (7, 5), (10, 5), (9, 3), (6, 1), (5, 1), (4, 1), (3, 1),
                                           (2, 1), (1, 1), (11, 1), (12, 1)]]
               + [(35, 0, k, 1) for k in (2, 3, 4, 6, 7, 8, 10, 11)]
               + [(c, 0, 101, 1) for c in (11, 20, 23, 25)] + [(c, 0, 102, 1) for c in (21, 24, 31, 32)]
               + [(c, 0, 110, 1) for c in (12, 19, 22, 28, 29, 30)])

E_LEARNINGS = ["Metoda projektu w szkole", "Mentoring uczniów", "Ocenianie kształtujące", "Praca zespołowa",
               "Komunikacja w projekcie", "Bezpieczeństwo w sieci", "Edukacja ekologiczna", "Przedsiębiorczość"]

# partner programmes recur across editions; some editions reuse the same name
PARTNERS = [(f"program{i:02d}{ed}",
             f"Program partnerski {i:02d}" if i % 4 == 0 else f"Program partnerski {i:02d} ({ed[:2]}/{ed[2:]})")
            for i, ed in [(k % 30 + 1, ["2122", "2223", "2324", "2425", "2526"][k // 30 + (k % 2)])
                          for k in range(60)]]

FIRST_NAMES = ["Anna", "Maria", "Zofia", "Julia", "Maja", "Hanna", "Lena", "Alicja", "Oliwia", "Natalia",
               "Jan", "Piotr", "Kacper", "Szymon", "Antoni", "Filip", "Jakub", "Mikołaj", "Wojciech", "Adam"]
LAST_NAMES = ["Nowak", "Kowalczyk", "Wiśniewska", "Wójcik", "Kamińska", "Lewandowski", "Zieliński",
              "Szymańska", "Woźniak", "Dąbrowski", "Kozłowska", "Jankowski", "Mazur", "Kwiatkowska", "Krawczyk",
              "Piotrowski", "Grabowska", "Pawłowski", "Michalska", "Król"]
