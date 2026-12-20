from config import API_TOKEN
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton

from random import randint
import sqlite3 

bot = telebot.TeleBot(API_TOKEN)

# ---------- ДОБАВЛЕНО: создание/инициализация базы данных ----------
def init_db():
    con = sqlite3.connect("movie_database.db")
    with con:
        cur = con.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS movies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                poster TEXT,
                title TEXT,
                year TEXT,
                genres TEXT,
                rating TEXT,
                description TEXT
            )
        """)
        cur.execute("SELECT COUNT(*) FROM movies")
        count = cur.fetchone()[0]
        if count == 0:
            # Несколько фильмов-заглушек, чтобы бот сразу работал
            demo = [
                ("https://via.placeholder.com/300x450?text=Matrix",
                 "The Matrix", "1999", "Action, Sci-Fi", "8.7",
                 "A computer hacker learns about the true nature of his reality."),
                ("https://via.placeholder.com/300x450?text=Inception",
                 "Inception", "2010", "Action, Sci-Fi, Thriller", "8.8",
                 "A thief who steals corporate secrets through dream-sharing."),
                ("https://via.placeholder.com/300x450?text=Interstellar",
                 "Interstellar", "2014", "Adventure, Drama, Sci-Fi", "8.6",
                 "A team of explorers travel through a wormhole in space."),
            ]
            cur.executemany(
                "INSERT INTO movies (poster, title, year, genres, rating, description) VALUES (?,?,?,?,?,?)",
                demo
            )
        cur.close()

init_db()

# ---------- ДОБАВЛЕНО: таблица избранного ----------
def init_favorites():
    con = sqlite3.connect("movie_database.db")
    with con:
        cur = con.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS favorites (
                user_id INTEGER,
                movie_id INTEGER,
                UNIQUE(user_id, movie_id)
            )
        """)
        cur.close()

init_favorites()
# ------------------------------------------------------------------


def senf_info(bot, message, row):
        
        info = f"""
📍Title of movie:   {row[2]}
📍Year:                   {row[3]}
📍Genres:              {row[4]}
📍Rating IMDB:      {row[5]}


🔻🔻🔻🔻🔻🔻🔻🔻🔻🔻🔻
{row[6]}
"""
        bot.send_photo(message.chat.id,row[1])
        bot.send_message(message.chat.id, info, reply_markup=add_to_favorite(row[0]))


def add_to_favorite(id):
        markup = InlineKeyboardMarkup()
        markup.row_width = 1
        markup.add(InlineKeyboardButton("Добавить фильм в избранное 🌟", callback_data=f'favorite_{id}'))
        return markup


def main_markup():
  markup = ReplyKeyboardMarkup()
  markup.add(KeyboardButton('/random'))
  return markup


@bot.callback_query_handler(func=lambda call: True)
def callback_query(call):
    if call.data.startswith("favorite"):
        id = call.data[call.data.find("_")+1:]
        # ---------- ДОБАВЛЕНО: сохранение в избранное ----------
        con = sqlite3.connect("movie_database.db")
        with con:
            cur = con.cursor()
            try:
                cur.execute(
                    "INSERT OR IGNORE INTO favorites (user_id, movie_id) VALUES (?, ?)",
                    (call.from_user.id, int(id))
                )
                con.commit()
                bot.answer_callback_query(call.id, "Фильм добавлен в избранное 🌟")
            except Exception:
                bot.answer_callback_query(call.id, "Не удалось добавить фильм")
            finally:
                cur.close()
        # --------------------------------------------------------


@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.send_message(message.chat.id, """Hello! You're welcome to the best Movie-Chat-Bot🎥!
Here you can find 1000 movies 🔥
Click /random to get random movie
Or write the title of movie and I will try to find it! 🎬 """, reply_markup=main_markup())

@bot.message_handler(commands=['random'])
def random_movie(message):
    con = sqlite3.connect("movie_database.db")
    with con:
        cur = con.cursor()
        cur.execute(f"SELECT * FROM movies ORDER BY RANDOM() LIMIT 1")
        row = cur.fetchall()[0]
        cur.close()
    senf_info(bot, message, row)

    
@bot.message_handler(func=lambda message: True)
def echo_message(message):

    con = sqlite3.connect("movie_database.db")
    with con:
        cur = con.cursor()
        # ---------- ИЗМЕНЕНО: параметризованный запрос вместо f-строки ----------
        cur.execute("select * from movies where LOWER(title) = ?", (message.text.lower(),))
        # ---------------------------------------------------------------------
        row = cur.fetchall()
        if row:
            row = row[0]
            bot.send_message(message.chat.id,"Of course! I know this movie😌")
            senf_info(bot, message, row)
        else:
            bot.send_message(message.chat.id,"I don't know this movie ")

        cur.close()



bot.infinity_polling()