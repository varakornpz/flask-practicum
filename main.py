import hmac
import os
from datetime import datetime

from flask import Flask, abort, redirect, render_template, request, url_for

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024  # 16 KB max request size

MAX_NEWS_ITEMS = 50
MAX_TITLE_LEN = 120
MAX_BODY_LEN = 2000

news_items = {
    1: {'id': 1, 
        'title': 'COVID-19 update', 
        'body': 'This is a news on COVID-19'},
    2: {'id': 2, 
        'title': 'Facemasks found', 
        'body': 'Recent news on facemask production'},
    3: {'id': 3,
        'title':'Python 4', 
        'body':'Python 4 will be out soon.... this is FAKE'},
}


def get_post_secret():
    return os.environ.get('POST_SECRET', '').strip()


@app.context_processor
def inject_asset_version():
    css_path = os.path.join(app.static_folder, 'css', 'style.css')
    try:
        css_v = int(os.path.getmtime(css_path))
    except OSError:
        css_v = 1
    return {'css_v': css_v}


@app.after_request
def add_security_headers(response):
    response.headers.setdefault('X-Content-Type-Options', 'nosniff')
    response.headers.setdefault('X-Frame-Options', 'SAMEORIGIN')
    response.headers.setdefault('Referrer-Policy', 'no-referrer')
    return response


@app.route('/')
def index():
    name = 'Somchai'
    time = datetime.now()
    return render_template('index.html', 
                           name=name, 
                           time=time,
                           news_items=news_items.values(),
                           require_secret=bool(get_post_secret()))


@app.route('/news/<int:id>/')
def show_news_item(id):
    news_item = news_items.get(int(id))
    if news_item is None:
        abort(404)
    return render_template('news_item.html',
                           id=news_item['id'],
                           title=news_item['title'],
                           body=news_item['body'])


def new_news_item(title, body):
    new_id = max(news_items.keys(), default=0) + 1
    return {
        'id': new_id,
        'title': title,
        'body': body
    }


@app.route('/news/create/', methods=['POST'])
def create_news_item():
    expected_secret = get_post_secret()
    if expected_secret:
        submitted_secret = request.form.get('secret', '')
        if not hmac.compare_digest(submitted_secret, expected_secret):
            abort(403, description='Invalid secret.')

    if len(news_items) >= MAX_NEWS_ITEMS:
        abort(400, description='Maximum number of news items reached.')

    title = request.form.get('title', '').strip()[:MAX_TITLE_LEN]
    body = request.form.get('body', '').strip()[:MAX_BODY_LEN]
    if not title or not body:
        abort(400, description='Title and body are required.')

    item = new_news_item(title, body)
    news_items[item['id']] = item
    return redirect(url_for('index'))


@app.route('/free-bitcoin/')
def free_bitcoin():
    return redirect('https://www.youtube.com/watch?v=dQw4w9WgXcQ')
