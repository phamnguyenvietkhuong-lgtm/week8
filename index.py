import firebase_admin
from firebase_admin import credentials, firestore
from flask import Flask, render_template, request
import requests
from bs4 import BeautifulSoup

# Kết nối Firebase bằng file json ông vừa tải
if not firebase_admin._apps:
    cred = credentials.Certificate("serviceAccountKey.json")
    firebase_admin.initialize_app(cred)
db = firestore.client()

app = Flask(__name__)

# Giao diện tìm kiếm chính
@app.route("/", methods=["GET", "POST"])
def index():
    my_name = "范阮越姜"
    results = []
    if request.method == "POST":
        keyword = request.form.get("keyword")
        # Truy vấn dữ liệu từ Firebase
        movies = db.collection("電影").get()
        for doc in movies:
            data = doc.to_dict()
            if keyword in data['title']:
                results.append(data)
        return render_template("index.html", name=my_name, results=results, keyword=keyword)
    
    return render_template("index.html", name=my_name, results=None)

# Đường dẫn để cào dữ liệu (Chạy cái này trước để có data)
@app.route("/crawl")
def crawl():
    res = requests.get("http://www.atmovies.com.tw/movie/next/")
    res.encoding = "utf-8"
    sp = BeautifulSoup(res.text, "html.parser")
    films = sp.select(".filmListAllX li")
    for f in films:
        try:
            title = f.find("div", class_="filmtitle").text.strip()
            link = "http://www.atmovies.com.tw" + f.find("a").get("href")
            db.collection("電影").add({"title": title, "hyperlink": link})
        except: continue
    return "Đã cào dữ liệu xong cho Việt Khương!"

if __name__ == "__main__":
    app.run(debug=True)