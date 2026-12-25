import math
from urllib.parse import quote
import requests
import streamlit as st

AL, AT, AU, BO, ZH, ME, NA, TU = ("Алмалинский", "Алатауский", "Ауэзовский",
    "Бостандыкский", "Жетысуский", "Медеуский", "Наурызбайский", "Турксибский")
DISTRICTS = {AL: (43.255, 76.915), AT: (43.275, 76.82), AU: (43.225, 76.845),
    BO: (43.215, 76.91), ZH: (43.3, 76.93), ME: (43.24, 76.965),
    NA: (43.2, 76.79), TU: (43.34, 76.97)}
CITY = "Весь город"

# название, формат, район, адрес, оценка, цены 1-3, цели, большая компания, бар, источник
# t=поболтать f=быстро поесть w=ноутбук p=день рождения; G=Google S=2ГИС Y=Яндекс
EAT = [
("Qaimaq","Ресторан",BO,"пр. Абая, 46а",4.6,2,"tp",1,0,"G"),
("Villa Dei Fiori","Итальянский ресторан",BO,"пр. аль-Фараби, 140а",4.6,3,"tp",0,0,"G"),
("Del Mar","Рыбный ресторан",BO,"пр. аль-Фараби, 140",4.6,3,"tp",0,0,"G"),
("VISTA","Ресторан на 30 этаже",BO,"пр. аль-Фараби, 77/7",4.5,3,"tp",0,0,"G"),
("Seven Bar and Restaurant","Ресторан-бар",BO,"пр. аль-Фараби, 77/7",4.4,3,"tp",0,1,"G"),
("Baursak City","Казахская кухня",AL,"ул. Муратбаева, 138",4.6,2,"tfp",1,0,"G"),
("Honest Coffeehouse","Кофейня",AL,"ул. Богенбай батыра, 94",4.6,2,"twf",0,0,"G"),
("Nuala","Ресторан",AL,"ул. Богенбай батыра, 134",4.6,3,"tp",0,0,"G"),
("Ocean Basket","Морепродукты",AL,"ул. Панфилова, 100",4.6,2,"tp",0,0,"G"),
("Silver Spoon","Индийский ресторан",AL,"ул. Кожамкулова, 269",4.6,2,"tf",0,0,"G"),
("Korean House","Корейский ресторан",AL,"пр. Абылай хана, 92",4.6,3,"tp",0,0,"G"),
("Sandyq","Казахская кухня",AL,"пр. Абылай хана, 55",4.5,3,"tp",1,0,"G"),
("Daredzhani","Грузинский ресторан",ME,"ул. Кунаева, 85",4.6,2,"tp",1,0,"G"),
("Wine Cafe & Shop","Кафе",ME,"пр. Назарбаева, 128",4.6,2,"tw",0,0,"G"),
("Alasha","Узбекский ресторан",ME,"ул. Оспанова, 20",4.5,2,"tp",1,0,"G"),
("Tarkhun","Национальная кухня",ME,"ул. Кармысова, 84а",4.5,2,"tp",1,0,"G"),
("Navat","Чайхана",ME,"пр. Достык, 48",4.5,2,"tfp",1,0,"G"),
("Entrecote","Стейки",ME,"ул. Хаджи Мукана, 37",4.5,3,"tp",0,0,"G"),
("Bellagio","Ресторан",ME,"ул. Горная, 197",4.5,3,"tp",0,0,"G"),
("Ozyurt","Турецкая кухня",ME,"ул. Толебаева, 13",4.5,1,"tf",1,0,"G"),
("Yard House","Паб",ME,"пр. Достык, 2",4.5,3,"tp",0,1,"G"),
("Sybaga Ethno Restaurant","Семейный ресторан, халяль",NA,"мкр Шугыла, 340/52",4.9,2,"tpf",1,0,"S"),
("Fish Fried","Семейное кафе, халяль",NA,"мкр Шугыла, 340/35 к10",4.8,2,"tfp",1,0,"S"),
("Mubin Cafe & Hogo","Кафе",NA,"ул. Жунисова, 137/31",4.8,2,"tf",0,0,"S"),
("Shugyla","Кафе",NA,"мкр Шугыла, 341/2к8",4.8,2,"twf",0,0,"Y"),
("Coffeebook","Кофейня",NA,"мкр Шугыла, 340/4 к10",4.6,2,"tw",0,0,"S"),
("Ми зы гы","Лапшичная",NA,"ул. Жунисова, 2/23 к6",4.4,1,"tf",0,0,"S"),
("Жайлау","Этнокафе",NA,"ул. Байкена Ашимова, 243",0,2,"tp",1,0,""),
("Borjomi","Кафе",NA,"ул. Бегалиева, 41/1",0,2,"tp",0,0,""),
("Дастархан","Кафе",NA,"мкр Шугыла, 342 к5",0,1,"tf",0,0,""),
("Naryn","Семейное кафе, халяль",AU,"ул. Толе би, 273/4",4.9,2,"tfp",1,0,"S"),
("Лагманхана №1 Sabro","Кафе, халяль",ZH,"пр. Рыскулова, 149",4.7,2,"tf",1,0,"S"),
("Alani","Ресторан, халяль",ME,"ул. Луганского, 19",4.7,2,"tfp",1,0,"S"),
("Abay","Казахская кухня",ME,"Кок-Тобе, ул. Омаровой, 41/2",4.9,3,"tp",1,0,"S"),
]

# название, формат, район, адрес, оценка 2ГИС, категории (p=играть s=петь m=кино), бар
PLAY = [
("MYROOM","Антикафе, PS5, настолки","","ул. Биокомбинатская, 9",4.9,"ps",0),
("MYROOM","Антикафе, PS5, караоке","","ул. Тлендиева, 339",4.9,"ps",0),
("CONNECT","Антикафе",BO,"ул. Жандосова, 36",4.8,"p",0),
("anticafe.kz","Антикафе",BO,"ул. Байзакова, 223",4.9,"p",0),
("Usetime","Антикафе",AU,"5 мкр, 21Б",4.9,"p",0),
("Time Kafe по Правде","Антикафе",AU,"8 мкр, 8",4.9,"p",0),
("MonoPlay","Антикафе, караоке","","ул. Янтарная, 58в",4.9,"ps",0),
("Letsplay","Антикафе","","ул. Жазылбека, 20/1а",5.0,"p",0),
("Pingwin Premium","Боулинг","","пр. Сейфуллина, 617",4.8,"p",0),
("Madison","Боулинг и караоке","","пр. Сейфуллина, 617",4.7,"ps",1),
("Bastau","Развлекательный центр",AL,"ул. Шагабутдинова, 109а",4.9,"ps",0),
("Pandora","Квесты","","ул. Акан Серы, 117",4.7,"p",0),
("Ухо и Медведь","Караоке-бар",AL,"ул. Курмангазы, 107",4.9,"s",1),
("Janym Soul","Караоке-бар",BO,"ул. Жандосова, 58/1",4.7,"s",1),
("Do Re Mi","Караоке",AL,"ул. Муканова, 130",4.7,"s",0),
("Рыба Моей Мечты","Караоке-залы",ME,"пр. Достык, 91/2",4.8,"s",0),
("Quartet","Караоке-клуб",AU,"12 мкр, 3/1",4.7,"s",1),
("Batu","Караоке-клуб",AL,"ул. Нурмакова, 25",4.7,"s",1),
("Avatar Kinoroom","Кинорум",AL,"ул. Ауэзова, 65",5.0,"m",0),
("Kinoroom Secret","Кинорум","","ул. Лебедева, 62",4.9,"m",0),
("Moviemax","Кинорум, игры",BO,"ул. Сатпаева, 7а",4.9,"mps",0),
("Euphoria Mountains","Лаундж-кинорум","","ул. Кенесары хана, 102",4.9,"m",0),
("Gotham","Кинотеатр","","ул. Шарипканова, 21а",4.9,"m",0),
]

WHAT = {"eat": "Поесть", "p": "Поиграть", "s": "Попеть", "m": "Кино"}
GOALS = {"t": "Поболтать", "f": "Быстро поесть", "w": "С ноутбуком", "p": "День рождения"}
BUDGETS = {1: "Эконом", 2: "Средний", 3: "Выше среднего"}
SOURCES = {"G": "Google", "S": "2ГИС", "Y": "Яндекс Картах"}


def gis(text):
    return "https://2gis.kz/almaty/search/" + quote(text)


def km(a, b):
    return math.hypot((a[0] - b[0]) * 111, (a[1] - b[1]) * 81)


@st.cache_data(ttl=86400, show_spinner="Загружаю...")
def load_osm():
    query = ('[out:json][timeout:60][bbox:43.17,76.75,43.40,77.05];'
             '(nwr[amenity~"^(cafe|restaurant|fast_food|bar|pub|cinema|karaoke_box)$"][name];'
             'nwr[leisure~"^(bowling_alley|amusement_arcade|escape_game)$"][name];);out center;')
    res = requests.post("https://overpass-api.de/api/interpreter", data={"data": query},
                        headers={"User-Agent": "MeetPin/1.0"}, timeout=90)
    res.raise_for_status()
    result = []
    for item in res.json()["elements"]:
        tags, pos = item["tags"], item.get("center", item)
        kind = {"cinema": "m", "karaoke_box": "s"}.get(tags.get("amenity"))
        kind = kind or ("eat" if "amenity" in tags else "p")
        area = min(DISTRICTS, key=lambda d: km(DISTRICTS[d], (pos["lat"], pos["lon"])))
        street = f'{tags.get("addr:street", "")} {tags.get("addr:housenumber", "")}'.strip()
        result.append((tags["name"], street, area, kind))
    return sorted(result)


st.set_page_config(page_title="MeetPin", page_icon="📍")
st.title("📍 MeetPin")
st.caption("Где поесть и развлечься компанией в Алматы")

what = st.radio("Что делаем?", WHAT, format_func=WHAT.get, horizontal=True)
people = st.slider("Количество человек", 1, 30, 6)
age = st.radio("Состав компании",
               ["16–20", "21–30", "31–45", "Семья с детьми", "Смешанный"],
               index=1, horizontal=True)
goal, level = "t", 3
if what == "eat":
    goal = st.radio("Цель встречи", GOALS, format_func=GOALS.get, horizontal=True)
    level = st.radio("Бюджет", BUDGETS, index=1, format_func=BUDGETS.get, horizontal=True)
district = st.selectbox("Район", [CITY, *DISTRICTS])
use_distance = st.checkbox("Учесть расстояние между участниками")
others = st.multiselect("Откуда ещё едут", list(DISTRICTS)) if use_distance else []
with st.expander("Дополнительно"):
    extras = [x for x in ["с животными", "для людей с инвалидностью", "парковка",
              "детская комната", "терраса", "халяль", "отдельный зал", "Wi-Fi"]
              if st.checkbox(x)]

places = []
if what == "eat":
    for name, fmt, area, addr, rating, price, goals, big, bar, src in EAT:
        notes = []
        if goal not in goals:
            notes.append("формат не совсем под цель")
        if price > level:
            notes.append("дороже бюджета")
        if people > 12 and not big:
            notes.append("может не хватить мест")
        places.append(dict(name=name, fmt=fmt, area=area, addr=addr, rating=rating,
                           price=price, bar=bar, src=src, notes=notes))
else:
    for name, fmt, area, addr, rating, cats, bar in PLAY:
        if what in cats:
            places.append(dict(name=name, fmt=fmt, area=area, addr=addr, rating=rating,
                               price=0, bar=bar, src="S", notes=[]))
if age in ("16–20", "Семья с детьми"):
    places = [p for p in places if not p["bar"]]

points = [DISTRICTS[d] for d in dict.fromkeys([district, *others]) if d in DISTRICTS]


def rank(p):
    away = district != CITY and not use_distance and p["area"] != district
    dist = 0
    if points and (use_distance or away):
        dist = (sum(km(x, DISTRICTS[p["area"]]) for x in points) / len(points)
                if p["area"] else 99)
    return away, len(p["notes"]), dist, -p["rating"]


st.subheader("Подборка")
for number, p in enumerate(sorted(places, key=rank), 1):
    with st.container(border=True):
        url = gis(f'{p["name"]} {p["addr"]}')
        st.markdown(f'**{number}. {p["name"]}**')
        st.write(f'⭐ {p["rating"]} в {SOURCES[p["src"]]}' if p["rating"] else "Оценки нет")
        st.caption(f'{p["fmt"]} · {p["addr"]} {p["area"]}')
        if p["price"]:
            st.write("Цены: " + "₸" * p["price"])
        if p["notes"]:
            st.caption("Учтите: " + ", ".join(p["notes"]))
        if extras:
            st.caption("Уточните: " + ", ".join(extras))
        st.link_button("Открыть в 2ГИС", url)
        with st.popover("Скопировать для чата"):
            st.code(f'Предлагаю {p["name"]}, {p["addr"]}.\n{url}', language=None)

st.subheader("Все заведения (OpenStreetMap)")
if st.checkbox("Загрузить"):
    try:
        text = st.text_input("Поиск по названию").lower()
        found = [x for x in load_osm()
                 if x[3] == what and district in (CITY, x[2]) and text in x[0].lower()]
        st.write(f"Найдено: {len(found)}")
        for name, street, area, kind in found[:100]:
            st.markdown(f'[{name} {street}]({gis(name + " " + street)})')
    except requests.RequestException:
        st.error("Не удалось загрузить. Попробуйте позже.")


# K-means: группы заведений по оценке и уровню цен
def kmeans(points, k, steps=20):
    order = sorted(points)
    centers = [order[i * (len(order) - 1) // (k - 1)] for i in range(k)]
    for _ in range(steps):  # повторяем не больше 20 раз
        groups = [[] for _ in range(k)]
        for p in points:  # каждую точку к ближайшему центру
            dists = [(p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2 for c in centers]
            groups[dists.index(min(dists))].append(p)
        new = [tuple(sum(x) / len(g) for x in zip(*g)) if g else centers[i]
               for i, g in enumerate(groups)]
        if new == centers:  # центры не меняются: стоп
            break
        centers = new
    return centers, groups


st.subheader("Группы заведений (K-means)")
rated = [x for x in EAT if x[4]]
low, high = min(x[4] for x in rated), max(x[4] for x in rated)
points = [((x[4] - low) / (high - low), (x[5] - 1) / 2) for x in rated]
centers, groups = kmeans(points, 4)
for number, center in enumerate(centers):
    names = [x[0] for x, p in zip(rated, points) if p in groups[number]]
    st.write(f"**Группа {number + 1}:** оценка около {center[0] * (high - low) + low:.1f}, "
             f"цены {center[1] * 2 + 1:.1f} из 3")
    st.caption(", ".join(names))

st.caption("Оценки, цены и районы ориентировочные. Проверьте перед визитом.")
