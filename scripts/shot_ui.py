#!/usr/bin/python3
"""2日シリーズ（第78弾 LibreDesk）の画面を撮る（2026-12-06）。

前提: scripts/2days/docker-compose.2days.yml で 127.0.0.1:18319 に立ててあること（パスワードは scripts/2days/.pw に1行で置く。撮影後に消した）。
  LIBREDESK_SYSTEM_USER_PASSWORD=$(cat scripts/2days/.pw) docker compose -p libredesk2days -f scripts/2days/docker-compose.2days.yml up -d
  /usr/bin/python3 scripts/shot_ui.py            … 見本のライブチャット受信箱と問い合わせを入れてから撮る
  /usr/bin/python3 scripts/shot_ui.py --shots    … 撮るだけ
出力: outputs/shots_2days/*.png（1280×900・ja-JP）。メールアドレスは example.co.jp の見本だけ。
"""
import json, sys, time, urllib.request, http.cookiejar
from pathlib import Path

BASE = 'http://localhost:18319'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'outputs' / 'shots_2days'
PW = (ROOT / 'scripts' / '2days' / '.pw').read_text().strip()

jar = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))


def csrf():
    for c in jar:
        if c.name == 'csrf_token':
            return c.value
    return ''


def api(method, path, body=None, headers=None):
    h = {'Content-Type': 'application/json'}
    if method != 'GET':
        h['X-CSRFTOKEN'] = csrf()
    h.update(headers or {})
    req = urllib.request.Request(BASE + path, data=None if body is None else json.dumps(body).encode(), headers=h, method=method)
    try:
        with op.open(req) as r:
            return json.loads(r.read() or b'{}')
    except urllib.error.HTTPError as e:
        raise SystemExit(f'{method} {path} -> {e.code} {e.read()[:300]!r}')


def widget(path, body, inbox_uuid, token=None):
    h = {'Content-Type': 'application/json', 'X-Libredesk-Inbox-ID': inbox_uuid, 'User-Agent': UA}
    if token:
        h['Authorization'] = 'Bearer ' + token
    req = urllib.request.Request(BASE + path, data=json.dumps(body).encode(), headers=h, method='POST')
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())


CHATS = [
    ('佐藤 健一', 'sato@example.co.jp', '先週注文した品番 MX-200 がまだ届きません。配送状況を教えていただけますか。注文番号は 10482 です。', 'High', ['配送']),
    ('鈴木 美穂', 'suzuki@example.co.jp', '請求書の宛名を「株式会社すずき商事」に変えて再発行していただくことはできますか。', 'Medium', ['請求書']),
    ('高橋 誠', 'takahashi@example.co.jp', '見積書をいただいた件で、数量を50個から80個に増やした場合の金額を知りたいです。', 'Medium', ['見積']),
    ('田中 由紀', 'tanaka@example.co.jp', '届いた商品の箱がへこんでいて、中身が動きません。交換の手続きを教えてください。', 'High', ['返品・交換']),
    ('伊藤 大輔', 'ito@example.co.jp', '御社の製品は、土曜日も出荷していただけますか。', 'Low', []),
]


def seed():
    api('POST', '/api/v1/auth/login', {'email': 'System', 'password': PW})
    for c in jar:  # Secure 付きのクッキーを http の 127.0.0.1 でも送る（撮影用の一時環境だけ）
        c.secure = False
    inboxes = api('GET', '/api/v1/inboxes')['data']
    lc = [i for i in inboxes if i.get('channel') == 'livechat']
    if lc:
        print('受信箱は作成済み。問い合わせの投入は省く'); return
    cfg = {
        'brand_name': 'エクスサンプル株式会社',
        'colors': {'primary': '#0e7490'},
        'launcher': {'position': 'right', 'spacing': {'side': 20, 'bottom': 20}},
        'session_duration': '4h',
        'visitors': {'allow_start_conversation': True},
        'users': {'allow_start_conversation': True},
        'prechat_form': {'enabled': True, 'title': 'お名前とメールアドレスを入力してください', 'fields': [
            {'key': 'name', 'type': 'text', 'label': 'お名前', 'placeholder': '', 'required': True, 'enabled': True, 'order': 1, 'is_default': True},
            {'key': 'email', 'type': 'email', 'label': 'メールアドレス', 'placeholder': '', 'required': True, 'enabled': True, 'order': 2, 'is_default': True},
        ]},
    }
    ib = api('POST', '/api/v1/inboxes', {'name': 'Webサイトのチャット', 'channel': 'livechat', 'enabled': True,
                                         'from': 'サポート窓口 <support@example.co.jp>', 'config': cfg})['data']
    for t in ['配送', '請求書', '見積', '返品・交換']:
        api('POST', '/api/v1/tags', {'name': t})
    g = api('GET', '/api/v1/settings/general')['data']
    g.update({'app.site_name': 'エクスサンプル サポート', 'app.timezone': 'Asia/Tokyo'})
    api('PUT', '/api/v1/settings/general', g)
    for name, email, msg, prio, tags in CHATS:
        r = widget('/api/v1/widget/chat/conversations/init', {'message': msg, 'form_data': {'name': name, 'email': email}}, ib['uuid'])
        cu = r['data']['conversation']['uuid']
        # 優先度・タグを API で付けると「System set priority to High」の英語の履歴行が会話に入るので、撮影用には付けない
        if name == '佐藤 健一':
            api('POST', f'/api/v1/conversations/{cu}/messages', {'message': '<p>佐藤様、お問い合わせありがとうございます。注文番号 10482 の配送状況を確認いたしますので、少々お待ちください。</p>', 'private': False, 'sender_type': 'agent', 'to': [], 'cc': [], 'bcc': [], 'attachments': [], 'mentions': []})
            api('POST', f'/api/v1/conversations/{cu}/messages', {'message': '<p>倉庫に確認中。明日の便で出荷予定とのこと。</p>', 'private': True, 'sender_type': 'agent', 'to': [], 'cc': [], 'bcc': [], 'attachments': [], 'mentions': []})
        time.sleep(1.2)
    print('受信箱と問い合わせ', len(CHATS), '件を入れた')


def shots():
    from playwright.sync_api import sync_playwright
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 1280, 'height': 900}, locale='ja-JP')
        pg.goto(BASE + '/')
        pg.wait_for_timeout(1500)
        pg.fill('input[type=email], input[name=email], #email', 'System')
        pg.fill('input[type=password]', PW)
        pg.keyboard.press('Enter')
        pg.wait_for_timeout(3000)
        pages = sys.argv[sys.argv.index('--urls') + 1].split(',') if '--urls' in sys.argv else [
            '01_all=/inboxes/all', '03_admin_inbox=/admin/inboxes', '04_admin_general=/admin/general',
            '05_inbox_edit=/admin/inboxes/1/edit', '06_contacts=/contacts', '07_sla=/admin/sla', '08_teams=/admin/teams/teams']
        for item in pages:
            name, url = item.split('=', 1)
            pg.goto(BASE + url)
            pg.wait_for_timeout(4000)
            pg.screenshot(path=str(OUT / f'{name}.png'))
            print('撮った', name, pg.url)
        # 会話: 一覧の先頭（佐藤様）を開く
        pg.goto(BASE + '/inboxes/all')
        pg.wait_for_timeout(2500)
        for who, fn in [('佐藤 健一', '02_conversation'), ('田中 由紀', '02b_conversation')]:
            el = pg.get_by_text(who).first
            if el.count():
                el.click(); pg.wait_for_timeout(4000)
                pg.screenshot(path=str(OUT / f'{fn}.png'))
                print('撮った', fn, pg.url)
        b.close()


if __name__ == '__main__':
    if '--shots' not in sys.argv:
        seed()
    shots()
