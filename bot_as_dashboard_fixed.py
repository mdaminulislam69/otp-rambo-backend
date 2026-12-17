import requests
import time
import json
import os
import sqlite3
import uuid
import threading
import random
import re
import html
try:
    import pyotp
except ImportError:
    pyotp = None  # 2FA feature will show a clear message; core bot can still start.
from collections import Counter 
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
from datetime import datetime, timedelta, timezone 
from urllib.parse import urljoin


import os

# ==========================================
# Configuration (Token & Owner ID)
# ==========================================

TOKEN = "8888171127:AAHQbo7sd1gZQ7z4LcbLTXm_WtjbnEGyJ4A"

BASE_URL = f"https://api.telegram.org/bot{TOKEN}"
FILE_URL = f"https://api.telegram.org/file/bot{TOKEN}/"

OWNER_ID = 6361595486
BOT_USERNAME = "@shahadotXdevSMS_bot"
DB_FILE = "bot_data.json"


# ==========================================
# Premium Emoji Database
# ==========================================
PEM = {
    "ok": '<tg-emoji emoji-id="5352694861990501856">✅</tg-emoji>',
    "no": '<tg-emoji emoji-id="5420130255174145507">❌</tg-emoji>',
    "warn": '<tg-emoji emoji-id="5336944168944047463">⚠️</tg-emoji>',
    "admin": '<tg-emoji emoji-id="5353032893096567467">📊</tg-emoji>',
    "user": '<tg-emoji emoji-id="5352861489541714456">👤</tg-emoji>',
    "file": '<tg-emoji emoji-id="5352721946054268944">📁</tg-emoji>',
    "rocket": '<tg-emoji emoji-id="5352597830089347330">🚀</tg-emoji>',
    "graph": '<tg-emoji emoji-id="5352877703043258544">📊</tg-emoji>',
    "money": '<tg-emoji emoji-id="5348469219761626211">💸</tg-emoji>',
    "gift": '<tg-emoji emoji-id="5420396762189831222">🎁</tg-emoji>',
    "msg": '<tg-emoji emoji-id="5337302974806922068">💬</tg-emoji>',
    "gear": '<tg-emoji emoji-id="5420155432272438703">⚙️</tg-emoji>',
    "link": '<tg-emoji emoji-id="5420517437885943844">🔗</tg-emoji>',
    "trash": '<tg-emoji emoji-id="5422557736330106570">🗑</tg-emoji>',
    "upload": '<tg-emoji emoji-id="5353001161878182134">📤</tg-emoji>',
    "world": '<tg-emoji emoji-id="5336972142066047577">🌐</tg-emoji>',
    "lock": '<tg-emoji emoji-id="5353022963132174959">🔐</tg-emoji>',
    "phone": '<tg-emoji emoji-id="5337132498965010628">📱</tg-emoji>',
    "num": '<tg-emoji emoji-id="5352862640592949843">🔢</tg-emoji>',
    "pin": '<tg-emoji emoji-id="5309748255637118475">📍</tg-emoji>',
    "star": '<tg-emoji emoji-id="5352552689983067014">✨</tg-emoji>',
    "hi": '<tg-emoji emoji-id="5353027129250453493">👋</tg-emoji>'
}

GLOBAL_BODY_EMOJIS = {
    "➖": "5870818207383686839", "🚫": "5334807341109908955", "😒": "5334763399299506604",
    "🖥": "5334880948259427772", "🌐": "5334590977837403844", "🌟": "5337102391244263212",
    "🕓": "5336983442125001376", "⌛": "5226530798965897017", "💬": "5337302974806922068",
    "🔐": "5337255927735163754", "🍏": "5337132498965010628", "❔": "5336850036145823599",
    "⚠️": "5336944168944047463", "🔥": "5337267511261960341", "💸": "5348469219761626211",
    "🥚": "5348390922507817684", "👨‍⚖": "5334763399299506604", "🐁": "5348494358205207761",
    "🧻": "5348486915026884464", "⚗": "5346311574221000149", "🛴": "5348075478634766440",
    "📊": "5353032893096567467", "🔢": "5352862640592949843", "👤": "5352861489541714456",
    "📁": "5352721946054268944", "🚀": "5352597830089347330", "💎": "5352838545826420397",
    "📍": "5309748255637118475", "👋": "5353027129250453493", "✅": "5352694861990501856",
    "1️⃣": "5352651766288652742", "2️⃣": "5355186458418257716", "3️⃣": "5352867219028091093",
    "4️⃣": "5352566657216714037", "5️⃣": "5353086880835474989", "6️⃣": "5354859211975071385",
    "7️⃣": "5352859127309707652", "8️⃣": "5352957533600389988", "9️⃣": "5353060913463204207",
    "🔤": "5352727417842606016", "📣": "5352980533150259581", "📤": "5353001161878182134",
    "✨": "5352552689983067014", "🔹": "5352638632278660622", "🎙": "5355102594886833928",
    "💴": "5352985330628730418", "📅": "5352585194295564660", "📴": "5352974971167611327",
    "✏️": "5395444784611480792", "📱": "5337132498965010628", "🔗": "5420517437885943844",
    "❌": "5420130255174145507", "⚙️": "5420155432272438703", "🫂": "5420145051336485498",
    "➕": "5420323438508155202", "🗑": "5422557736330106570", "🎁": "5420396762189831222",
    "➤": "5420618897898381296", "🏢": "5420156334215565595", "💳": "5190899075968441286",
    "📝": "5192739271886282680", "🛡": "5190447043545438788", "🤝": "5192805934073685937",
    "💰": "5190576863226933563", "👀": "5190645917711114179", "🕹": "5193100774988617665",
    "🟢": "5192812028632274956", "🧪": "5190781475468915802", "🎨": "5190751148704833975",
    "📂": "5257969839313526622", "🌍": "5780471598922337683", "📌": "5309748255637118475",
    "📢": "5789428375261023681", "🆔": "5352862640592949843", "📈": "5352877703043258544",
    "🔔": "5352980533150259581", "🏦": "5348469219761626211", "🧾": "5192739271886282680",
    "👨‍⚖️": "5334763399299506604", "🔍": "5463352748751753567",
    "🔑": "5197288647275071607"
}

DEFAULT_CUSTOM_MESSAGES = {
    "start": {"text": "<b>𝙏𝙝𝙚 𝙋𝙧𝙤𝙛𝙞𝙩 𝙋𝙡𝙖𝙮𝙚𝙧 𝙉𝙪𝙢𝙗𝙚𝙧 𝘽𝙤𝙩</b> <tg-emoji emoji-id=\"6206404510689007446\">⭐</tg-emoji>\n━━━━━━━━━━━━━━━━━━\n<tg-emoji emoji-id=\"5217449524410199951\">👋</tg-emoji> Hello, <b>{name}</b>!\n\nGet OTP codes instantly using virtual phone numbers — fast, reliable, global.\n\n<tg-emoji emoji-id=\"6267107057304868214\">⚡</tg-emoji> Instant Delivery · <tg-emoji emoji-id=\"5224450179368767019\">🌍</tg-emoji> Global Numbers\n<tg-emoji emoji-id=\"6158892349805040268\">🤖</tg-emoji> Auto OTP Detection\n━━━━━━━━━━━━━━━━━━\n<tg-emoji emoji-id=\"6118209143972040877\">👇</tg-emoji> Use the menu buttons below:", "buttons": []},
    "get_number": {"text": f"{PEM['pin']} Select a service:", "buttons": []},
    "select_country": {"text": f"📌 Select a country for {{service}}:", "buttons": []}, 
    "search_number": {"text": "╔═══════════╗\n     🔍 <b>SEARCH NUMBER</b>\n╚═══════════╝\n✅ Enter 3 to 9 digits  \nto search for a number.\n━━━━━━━━━━━━━\n📝 Example:\n➥ 880\n➥ 9227373\n━━━━━━━━━━━━━\n🔍 Fast Number Lookup System", "buttons": []},
    "get_number": {"text": f"{PEM['pin']} Select a service:", "buttons": []},
    "select_country": {"text": f"📌 Select a country for {{service}}:", "buttons": []}, 
    "search_number": {"text": "╔═══════════╗\n     🔍 <b>SEARCH NUMBER</b>\n╚═══════════╝\n✅ Enter 3 to 9 digits  \nto search for a number.\n━━━━━━━━━━━━━\n📝 Example:\n➥ 880\n➥ 9227373\n━━━━━━━━━━━━━\n🔍 Fast Number Lookup System", "buttons": []},
    "traffic": {"text": f"{PEM['graph']} <b>Traffic Overview</b>\n\n{PEM['ok']} Available Numbers: {{avail}}\n{PEM['rocket']} Assigned Numbers: {{assigned}}", "buttons": []},
    "refer": {"text": "🫂 <b>Refer & Earn</b>\n━━━━━━━━━━━━━━━━━━\n🎉 আপনার বন্ধুদের এই লিংক দিয়ে ইনভাইট করুন। ওরা bot এ জয়েন করলেই আপনি <b>{ref_reward} TK</b> বোনাস সরাসরি আপনার ব্যালেন্সে পাবেন!\n\n👥 Total Referred: <b>{total_ref}</b>\n💸 Total Referral Earning: <b>{total_earn} TK</b>\n━━━━━━━━━━━━━━━━━━\n🔗 <b>Your Referral Link:</b>\n<code>{ref_link}</code>", "buttons": []},
        "withdrawal": {"text": "➖➖➖➖➖➖➖\n《 😒 WITHDRAWAL 》\n➖➖➖➖➖➖➖\n👋 Total Otp: {total_otp}\n➖➖➖➖➖➖➖\n🫂 Total Reffer :{total_ref}\n➖➖➖➖➖➖➖\n📅 BALANCE: {bal}৳\n➖➖➖➖➖➖➖\n🔐 MINIMUM: {min_w} ৳\n➖➖➖➖➖➖➖\nSELECT METHOD:", "buttons": []},
        "support": {"text": "<tg-emoji emoji-id=\"6039398100408209720\">👨‍💻</tg-emoji> <b>NEED HELP?</b>\n━━━━━━━━━━━━━━━━━━\n<blockquote><tg-emoji emoji-id=\"5337302974806922068\">💬</tg-emoji> <b>কোনো সমস্যা বা জিজ্ঞাসা আছে?</b>\nআমাদের সাপোর্ট টিমের সাথে যোগাযোগ করুন।</blockquote>\n━━━━━━━━━━━━━━━━━━\n<tg-emoji emoji-id=\"6131765946248860260\">✨</tg-emoji> <i>We are always ready to help you!</i>", "buttons": []}
}

# ==========================================
# Local Database (SQLite) — Firebase/Firestore এর বদলে
# সব ইউজার, ব্যালেন্স, উইথড্র, লিডারবোর্ড ডাটা এখন বটের লোকাল ফাইলে থাকবে
# ==========================================
LOCAL_DB_FILE = "bot_database.sqlite3"

class _Sentinel:
    def __init__(self, name): self.name = name

class _Increment:
    def __init__(self, value): self.value = value

class firestore:  # পুরনো কোডের firestore.Increment / SERVER_TIMESTAMP যেন কাজ করে
    Increment = _Increment
    SERVER_TIMESTAMP = _Sentinel("SERVER_TIMESTAMP")

def _ldb_enc(v):
    if isinstance(v, datetime):
        return {"__ts__": v.isoformat()}
    if isinstance(v, dict):
        return {str(k): _ldb_enc(x) for k, x in v.items()}
    if isinstance(v, (list, tuple, set)):
        return [_ldb_enc(x) for x in v]
    if isinstance(v, (str, int, float, bool)) or v is None:
        return v
    return str(v)

def _ldb_dec(v):
    if isinstance(v, dict):
        if set(v.keys()) == {"__ts__"}:
            try: return datetime.fromisoformat(v["__ts__"])
            except Exception: return v["__ts__"]
        return {k: _ldb_dec(x) for k, x in v.items()}
    if isinstance(v, list):
        return [_ldb_dec(x) for x in v]
    return v

def _ldb_deep_merge(old, new):
    out = dict(old)
    for k, v in new.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict) and set(v.keys()) != {"__ts__"}:
            out[k] = _ldb_deep_merge(out[k], v)
        else:
            out[k] = v
    return out

class _LDoc:
    def __init__(self, doc_id, data):
        self.id = str(doc_id)
        self._data = data
        self.exists = data is not None
    def to_dict(self):
        import copy
        return None if self._data is None else copy.deepcopy(self._data)
    def get(self, field, default=None):
        return (self._data or {}).get(field, default)

class _LDocRef:
    def __init__(self, store, coll, doc_id):
        self._s, self._c, self.id = store, coll, str(doc_id)

    def get(self):
        return _LDoc(self.id, self._s._read(self._c, self.id))

    def _apply(self, current, data, now_iso):
        out = dict(current)
        for k, v in data.items():
            if isinstance(v, _Increment):
                base = out.get(k, 0)
                if not isinstance(base, (int, float)) or isinstance(base, bool): base = 0
                out[k] = base + v.value
            elif v is firestore.SERVER_TIMESTAMP:
                out[k] = {"__ts__": now_iso}
            else:
                out[k] = _ldb_enc(v)
        return out

    def set(self, data, merge=False):
        now_iso = datetime.now(timezone.utc).isoformat()
        with self._s._lock:
            cur = (self._s._read(self._c, self.id) or {}) if merge else {}
            if merge:
                plain = {k: v for k, v in data.items() if not isinstance(v, (_Increment, _Sentinel))}
                special = {k: v for k, v in data.items() if isinstance(v, (_Increment, _Sentinel))}
                merged = _ldb_deep_merge(cur, _ldb_enc(plain))
                new = self._apply(merged, special, now_iso)
            else:
                new = self._apply({}, data, now_iso)
            self._s._write(self._c, self.id, new)

    def update(self, data):
        now_iso = datetime.now(timezone.utc).isoformat()
        with self._s._lock:
            cur = self._s._read(self._c, self.id) or {}
            self._s._write(self._c, self.id, self._apply(cur, data, now_iso))

    def delete(self):
        self._s._delete(self._c, self.id)

class _LQuery:
    def __init__(self, store, coll, filters=None, order=None, lim=None):
        self._s, self._c = store, coll
        self._filters = filters or []
        self._order = order
        self._lim = lim

    def _clone(self, **kw):
        d = dict(filters=list(self._filters), order=self._order, lim=self._lim)
        d.update(kw)
        return _LQuery(self._s, self._c, **d)

    def select(self, *a, **k): return self
    def where(self, field, op, value): return self._clone(filters=self._filters + [(field, op, value)])
    def order_by(self, field, direction="ASCENDING"): return self._clone(order=(field, str(direction).upper().startswith("DESC")))
    def limit(self, n): return self._clone(lim=int(n))

    @staticmethod
    def _match(val, op, tgt):
        try:
            if op == "==": return val == tgt
            if op == "!=": return val != tgt
            if op == "<": return val < tgt
            if op == "<=": return val <= tgt
            if op == ">": return val > tgt
            if op == ">=": return val >= tgt
            if op == "in": return val in tgt
            if op == "array_contains": return tgt in (val or [])
        except Exception:
            return False
        return False

    def stream(self):
        rows = self._s._read_all(self._c)
        out = []
        for doc_id, data in rows:
            ok = True
            for f, op, tgt in self._filters:
                if f not in data or not self._match(data[f], op, tgt):
                    ok = False
                    break
            if ok and self._order and self._order[0] not in data:
                ok = False
            if ok: out.append((doc_id, data))
        if self._order:
            f, desc = self._order
            def _key(item):
                v = item[1].get(f)
                if isinstance(v, bool): v = int(v)
                if isinstance(v, (int, float)): return (0, v, "")
                if isinstance(v, datetime): return (1, v.timestamp(), "")
                return (2, 0, str(v))
            out.sort(key=_key, reverse=desc)
        if self._lim is not None:
            out = out[:self._lim]
        return iter([_LDoc(i, d) for i, d in out])

class _LCollection(_LQuery):
    def __init__(self, store, coll):
        super().__init__(store, coll)
    def document(self, doc_id):
        return _LDocRef(self._s, self._c, doc_id)

class _LBatch:
    def __init__(self): self._ops = []
    def set(self, ref, data, merge=False): self._ops.append(("set", ref, data, merge))
    def update(self, ref, data): self._ops.append(("update", ref, data, False))
    def delete(self, ref): self._ops.append(("delete", ref, None, False))
    def commit(self):
        for kind, ref, data, merge in self._ops:
            if kind == "set": ref.set(data, merge=merge)
            elif kind == "update": ref.update(data)
            else: ref.delete()
        self._ops = []

class LocalDB:
    """Firestore এর মতো একই কমান্ডে কাজ করে, কিন্তু ডাটা SQLite ফাইলে সেভ হয়।"""
    def __init__(self, path):
        self._lock = threading.RLock()
        self._conn = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
        try:
            self._conn.execute("PRAGMA journal_mode=WAL")
            self._conn.execute("PRAGMA synchronous=NORMAL")
        except Exception:
            pass
        self._conn.execute(
            "CREATE TABLE IF NOT EXISTS docs ("
            "coll TEXT NOT NULL, id TEXT NOT NULL, data TEXT NOT NULL, "
            "PRIMARY KEY (coll, id)) WITHOUT ROWID"
        )

    def collection(self, name): return _LCollection(self, str(name))
    def batch(self): return _LBatch()

    def _read(self, coll, doc_id):
        with self._lock:
            row = self._conn.execute("SELECT data FROM docs WHERE coll=? AND id=?", (coll, str(doc_id))).fetchone()
        return _ldb_dec(json.loads(row[0])) if row else None

    def _read_all(self, coll):
        with self._lock:
            rows = self._conn.execute("SELECT id, data FROM docs WHERE coll=?", (coll,)).fetchall()
        return [(r[0], _ldb_dec(json.loads(r[1]))) for r in rows]

    def _write(self, coll, doc_id, data):
        with self._lock:
            self._conn.execute(
                "INSERT OR REPLACE INTO docs (coll, id, data) VALUES (?,?,?)",
                (coll, str(doc_id), json.dumps(_ldb_enc(data), ensure_ascii=False))
            )

    def _delete(self, coll, doc_id):
        with self._lock:
            self._conn.execute("DELETE FROM docs WHERE coll=? AND id=?", (coll, str(doc_id)))

try:
    db = LocalDB(LOCAL_DB_FILE)
    print("✅ Local Database Ready! (bot_database.sqlite3)")
except Exception as e:
    print(f"❌ Local Database Error: {e}")
    db = None

COUNTRY_META = {
    "AC": ("Ascension Island", "247"), "AD": ("Andorra", "376"), "AE": ("United Arab Emirates", "971"),
    "AF": ("Afghanistan", "93"), "AG": ("Antigua and Barbuda", "1"), "AI": ("Anguilla", "1"),
    "AL": ("Albania", "355"), "AM": ("Armenia", "374"), "AO": ("Angola", "244"),
    "AR": ("Argentina", "54"), "AS": ("American Samoa", "1"), "AT": ("Austria", "43"),
    "AU": ("Australia", "61"), "AW": ("Aruba", "297"), "AX": ("Aland Islands", "358"),
    "AZ": ("Azerbaijan", "994"), "BA": ("Bosnia and Herzegovina", "387"), "BB": ("Barbados", "1"),
    "BD": ("Bangladesh", "880"), "BE": ("Belgium", "32"), "BF": ("Burkina Faso", "226"),
    "BG": ("Bulgaria", "359"), "BH": ("Bahrain", "973"), "BI": ("Burundi", "257"),
    "BJ": ("Benin", "229"), "BL": ("Saint Barthélemy", "590"), "BM": ("Bermuda", "1"),
    "BN": ("Brunei", "673"), "BO": ("Bolivia", "591"), "BQ": ("Caribbean Netherlands", "599"),
    "BR": ("Brazil", "55"), "BS": ("Bahamas", "1"), "BT": ("Bhutan", "975"),
    "BW": ("Botswana", "267"), "BY": ("Belarus", "375"), "BZ": ("Belize", "501"),
    "CA": ("Canada", "1"), "CC": ("Cocos Islands", "61"), "CD": ("DR Congo", "243"),
    "CF": ("Central African Republic", "236"), "CG": ("Congo", "242"), "CH": ("Switzerland", "41"),
    "CI": ("Cote d'Ivoire", "225"), "CK": ("Cook Islands", "682"), "CL": ("Chile", "56"),
    "CM": ("Cameroon", "237"), "CN": ("China", "86"), "CO": ("Colombia", "57"),
    "CR": ("Costa Rica", "506"), "CU": ("Cuba", "53"), "CV": ("Cabo Verde", "238"),
    "CW": ("Curaçao", "599"), "CX": ("Christmas Island", "61"), "CY": ("Cyprus", "357"),
    "CZ": ("Czechia", "420"), "DE": ("Germany", "49"), "DJ": ("Djibouti", "253"),
    "DK": ("Denmark", "45"), "DM": ("Dominica", "1"), "DO": ("Dominican Republic", "1"),
    "DZ": ("Algeria", "213"), "EC": ("Ecuador", "593"), "EE": ("Estonia", "372"),
    "EG": ("Egypt", "20"), "EH": ("Western Sahara", "212"), "ER": ("Eritrea", "291"),
    "ES": ("Spain", "34"), "ET": ("Ethiopia", "251"), "FI": ("Finland", "358"),
    "FJ": ("Fiji", "679"), "FK": ("Falkland Islands", "500"), "FM": ("Micronesia", "691"),
    "FO": ("Faroe Islands", "298"), "FR": ("France", "33"), "GA": ("Gabon", "241"),
    "GB": ("United Kingdom", "44"), "GD": ("Grenada", "1"), "GE": ("Georgia", "995"),
    "GF": ("French Guiana", "594"), "GG": ("Guernsey", "44"), "GH": ("Ghana", "233"),
    "GI": ("Gibraltar", "350"), "GL": ("Greenland", "299"), "GM": ("Gambia", "220"),
    "GN": ("Guinea", "224"), "GP": ("Guadeloupe", "590"), "GQ": ("Equatorial Guinea", "240"),
    "GR": ("Greece", "30"), "GT": ("Guatemala", "502"), "GU": ("Guam", "1"),
    "GW": ("Guinea-Bissau", "245"), "GY": ("Guyana", "592"), "HK": ("Hong Kong", "852"),
    "HN": ("Honduras", "504"), "HR": ("Croatia", "385"), "HT": ("Haiti", "509"),
    "HU": ("Hungary", "36"), "ID": ("Indonesia", "62"), "IE": ("Ireland", "353"),
    "IL": ("Israel", "972"), "IM": ("Isle of Man", "44"), "IN": ("India", "91"),
    "IO": ("British Indian Ocean Territory", "246"), "IQ": ("Iraq", "964"), "IR": ("Iran", "98"),
    "IS": ("Iceland", "354"), "IT": ("Italy", "39"), "JE": ("Jersey", "44"),
    "JM": ("Jamaica", "1"), "JO": ("Jordan", "962"), "JP": ("Japan", "81"),
    "KE": ("Kenya", "254"), "KG": ("Kyrgyzstan", "996"), "KH": ("Cambodia", "855"),
    "KI": ("Kiribati", "686"), "KM": ("Comoros", "269"), "KN": ("Saint Kitts and Nevis", "1"),
    "KP": ("North Korea", "850"), "KR": ("South Korea", "82"), "KW": ("Kuwait", "965"),
    "KY": ("Cayman Islands", "1"), "KZ": ("Kazakhstan", "7"), "LA": ("Laos", "856"),
    "LB": ("Lebanon", "961"), "LC": ("Saint Lucia", "1"), "LI": ("Liechtenstein", "423"),
    "LK": ("Sri Lanka", "94"), "LR": ("Liberia", "231"), "LS": ("Lesotho", "266"),
    "LT": ("Lithuania", "370"), "LU": ("Luxembourg", "352"), "LV": ("Latvia", "371"),
    "LY": ("Libya", "218"), "MA": ("Morocco", "212"), "MC": ("Monaco", "377"),
    "MD": ("Moldova", "373"), "ME": ("Montenegro", "382"), "MF": ("Saint Martin (French part)", "590"),
    "MG": ("Madagascar", "261"), "MH": ("Marshall Islands", "692"), "MK": ("North Macedonia", "389"),
    "ML": ("Mali", "223"), "MM": ("Myanmar", "95"), "MN": ("Mongolia", "976"),
    "MO": ("Macao", "853"), "MP": ("Northern Mariana Islands", "1"), "MQ": ("Martinique", "596"),
    "MR": ("Mauritania", "222"), "MS": ("Montserrat", "1"), "MT": ("Malta", "356"),
    "MU": ("Mauritius", "230"), "MV": ("Maldives", "960"), "MW": ("Malawi", "265"),
    "MX": ("Mexico", "52"), "MY": ("Malaysia", "60"), "MZ": ("Mozambique", "258"),
    "NA": ("Namibia", "264"), "NC": ("New Caledonia", "687"), "NE": ("Niger", "227"),
    "NF": ("Norfolk Island", "672"), "NG": ("Nigeria", "234"), "NI": ("Nicaragua", "505"),
    "NL": ("Netherlands", "31"), "NO": ("Norway", "47"), "NP": ("Nepal", "977"),
    "NR": ("Nauru", "674"), "NU": ("Niue", "683"), "NZ": ("New Zealand", "64"),
    "OM": ("Oman", "968"), "PA": ("Panama", "507"), "PE": ("Peru", "51"),
    "PF": ("French Polynesia", "689"), "PG": ("Papua New Guinea", "675"), "PH": ("Philippines", "63"),
    "PK": ("Pakistan", "92"), "PL": ("Poland", "48"), "PM": ("Saint Pierre and Miquelon", "508"),
    "PR": ("Puerto Rico", "1"), "PS": ("Palestine", "970"), "PT": ("Portugal", "351"),
    "PW": ("Palau", "680"), "PY": ("Paraguay", "595"), "QA": ("Qatar", "974"),
    "RE": ("Réunion", "262"), "RO": ("Romania", "40"), "RS": ("Serbia", "381"),
    "RU": ("Russia", "7"), "RW": ("Rwanda", "250"), "SA": ("Saudi Arabia", "966"),
    "SB": ("Solomon Islands", "677"), "SC": ("Seychelles", "248"), "SD": ("Sudan", "249"),
    "SE": ("Sweden", "46"), "SG": ("Singapore", "65"), "SH": ("Saint Helena", "290"),
    "SI": ("Slovenia", "386"), "SJ": ("Svalbard and Jan Mayen", "47"), "SK": ("Slovakia", "421"),
    "SL": ("Sierra Leone", "232"), "SM": ("San Marino", "378"), "SN": ("Senegal", "221"),
    "SO": ("Somalia", "252"), "SR": ("Suriname", "597"), "SS": ("South Sudan", "211"),
    "ST": ("Sao Tome and Principe", "239"), "SV": ("El Salvador", "503"), "SX": ("Sint Maarten", "1"),
    "SY": ("Syria", "963"), "SZ": ("Eswatini", "268"), "TA": ("Tristan da Cunha", "290"),
    "TC": ("Turks and Caicos Islands", "1"), "TD": ("Chad", "235"), "TG": ("Togo", "228"),
    "TH": ("Thailand", "66"), "TJ": ("Tajikistan", "992"), "TK": ("Tokelau", "690"),
    "TL": ("Timor-Leste", "670"), "TM": ("Turkmenistan", "993"), "TN": ("Tunisia", "216"),
    "TO": ("Tonga", "676"), "TR": ("Turkey", "90"), "TT": ("Trinidad and Tobago", "1"),
    "TV": ("Tuvalu", "688"), "TW": ("Taiwan", "886"), "TZ": ("Tanzania", "255"),
    "UA": ("Ukraine", "380"), "UG": ("Uganda", "256"), "US": ("United States", "1"),
    "UY": ("Uruguay", "598"), "UZ": ("Uzbekistan", "998"), "VA": ("Vatican City", "39"),
    "VC": ("Saint Vincent and the Grenadines", "1"), "VE": ("Venezuela", "58"), "VG": ("British Virgin Islands", "1"),
    "VI": ("US Virgin Islands", "1"), "VN": ("Vietnam", "84"), "VU": ("Vanuatu", "678"),
    "WF": ("Wallis and Futuna", "681"), "WS": ("Samoa", "685"), "XK": ("Kosovo", "383"),
    "YE": ("Yemen", "967"), "YT": ("Mayotte", "262"), "ZA": ("South Africa", "27"),
    "ZM": ("Zambia", "260"), "ZW": ("Zimbabwe", "263"),
}

# ==========================================


def _provider_country_prefix(country_name):
    label = str(country_name or "").strip().lower()
    aliases = {"usa":"US","us":"US","united states":"US","uk":"GB","united kingdom":"GB",
               "bd":"BD","bangladesh":"BD","india":"IN","in":"IN","pakistan":"PK","pk":"PK"}
    iso = aliases.get(label)
    if not iso:
        for code, (name, dial) in COUNTRY_META.items():
            if label in (name.lower(), code.lower()):
                iso = code
                break
    return COUNTRY_META.get(iso, ("", ""))[1] if iso else ""

def provider_country(provider_key, service, range_id):
    services = bot_settings.get(f"{provider_key}_services", {}).get(service, {})
    candidate = str(range_id or "").replace("+", "").replace("X", "").replace("x", "")
    for country, ranges in services.items():
        for rng in ranges or []:
            prefix = str(rng).replace("+", "").replace("X", "").replace("x", "")
            if prefix and candidate.startswith(prefix):
                return _provider_country_prefix(country)
    return ""

def normalize_provider_number(raw_number, country_hint=""):
    digits = re.sub(r"\D", "", str(raw_number or ""))
    hint = re.sub(r"\D", "", str(country_hint or ""))
    if digits and hint and not digits.startswith(hint):
        digits = hint + digits.lstrip("0")
    return digits

def resolve_manual_service_rate(provider_key, service, range_id):
    services = bot_settings.get(f"{provider_key}_services", {}).get(service, {})
    rates = bot_settings.get(f"{provider_key}_service_rates", {}).get(service, {})
    for country, ranges in services.items():
        if range_id in (ranges or []):
            try:
                return float(rates.get(country, bot_settings.get("otp_reward", 0.0)))
            except (TypeError, ValueError):
                break
    return float(bot_settings.get("otp_reward", 0.0))

def get_country_flag_info(country_name):
    label = str(country_name or "").strip().lower()
    for code, (name, dial) in COUNTRY_META.items():
        if label in (name.lower(), code.lower()):
            for flag in bot_settings.get("premium_flags", {}).values():
                if str(flag.get("iso", "")).upper() == code:
                    return flag.get("char", "🌍"), flag.get("id", "")
            return "🌍", ""
    return "🌍", ""

def country_display_name(value):
    value = str(value or "").strip()
    if not value:
        return "Unknown"
    for code, (name, dial) in COUNTRY_META.items():
        if value.upper() == code or value.lower() == name.lower():
            return name
    return value.title()

bot_settings = {
    "admins": [OWNER_ID],
    "panels": [], 
    "fw_groups": [], 
    "otp_link": "https://t.me/earnhubotpgroup",
    "otp_format": "normal",
    "withdraw_on": True,
    "min_withdraw": 30.0,
    "otp_reward": 0.1,
    "refer_reward": 0.2,
    "cooldown": 10,
    "num_req": 3,
    "num_share": 1, 
    "support_link": "http://t.me/owner_of_OIZ",
    "w_methods": ["bKash", "Nagad"],
    "w_group": "", 
    
    "bulk_users": {},
    "fj_on": False,
    "fj_channels": [], 
    "stex_keys": [], 
    "voltx_keys": [],
    "zebrasms_keys": [],
    "yesms_keys": [],
    "slvn_keys": [],
    "slvn_services": {},
    "slvn_country_meta": {},
    "zenex_keys": [],
    "search_countries": [],
    "stex_services": {},
    "voltx_services": {},
    "zebrasms_services": {},
    "yesms_services": {},
    "zebrasms_service_rates": {},
    "yesms_service_rates": {},
    "zenex_services": {},
    "fake_otp_on": False,
    "fake_otp_interval": 30,
    "fake_otp_services": ["WHATSAPP", "FACEBOOK", "TELEGRAM", "TINDER"],
    "fake_otp_prefixes": ["261386", "393360", "223703", "224612", "1", "91"],
    "fake_otp_templates": ["{otp} is your {service} verification code. Don't share it.", "{otp} is your {service} code.", "Your {service} verification code is {otp}"],
    "fake_otp_lengths": [6],
    "premium_flags": {
        "1": {"char": "🇺🇸", "iso": "US", "name": "United States", "id": "5913463998522592692"},
        "880": {"char": "🇧🇩", "iso": "BD", "name": "Bangladesh", "id": "5911365056594973179"},
        "91": {"char": "🇮🇳", "iso": "IN", "name": "India", "id": "5913754823643107921"},
        "92": {"char": "🇵🇰", "iso": "PK", "name": "Pakistan", "id": "5913705895375672082"},
        "44": {"char": "🇬🇧", "iso": "GB", "name": "United Kingdom", "id": "5913443365499703513"}
    },
    "premium_apps": {
        "FACEBOOK": {"char": "📘", "id": "6026186540487548120", "name": "Facebook"},
        "WHATSAPP": {"char": "💬", "id": "6024095621558833461", "name": "WhatsApp"},
        "INSTAGRAM": {"char": "📸", "id": "6026210317426495697", "name": "Instagram"},
        "TIKTOK": {"char": "🎵", "id": "6023997945412588120", "name": "TikTok"},
        "TWITTER": {"char": "🐦", "id": "6026251712321295610", "name": "Twitter"},
        "YOUTUBE": {"char": "▶️", "id": "6023725524226937667", "name": "YouTube"},
        "TELEGRAM": {"char": "✈️", "id": "5364125616801073577", "name": "Telegram"},
        "IMO": {"char": "💬", "id": "5337155807752524558", "name": "IMO"},
        "PLAYSTATION": {"char": "🎮", "id": "6026031371909074667", "name": "PlayStation"},
        "SPOTIFY": {"char": "🎧", "id": "6026196311538143691", "name": "Spotify"},
        "APPLE": {"char": "🍎", "id": "6026114299137626957", "name": "Apple"},
        "IOS": {"char": "📱", "id": "6025881009399010995", "name": "iOS"},
        "MACOS": {"char": "💻", "id": "6024018355097178681", "name": "macOS"},
        "BINANCE": {"char": "🟡", "id": "6026182941304950744", "name": "Binance"}
    },
    "custom_messages": json.loads(json.dumps(DEFAULT_CUSTOM_MESSAGES))
}

FS_KEYS = [
    "admins", "panels", "fw_groups", "otp_link", "otp_format", "withdraw_on", 
    "min_withdraw", "otp_reward", "refer_reward", "cooldown", 
    "num_req", "num_share", "support_link", "w_methods", "w_group", "bulk_users", "stex_keys", "voltx_keys", "zebrasms_keys", "yesms_keys", "search_countries", "stex_services", "voltx_services",
    "zebrasms_services", "yesms_services", "zebrasms_service_rates", "yesms_service_rates", "slvn_keys", "slvn_services", "slvn_country_meta",
    "fj_on", "fj_channels", "voltx_auto", "stex_auto", "zenex_auto", "zenex_keys", "zenex_services", "zenex_search_countries",
    "fake_otp_on", "fake_otp_interval", "fake_otp_on", "fake_otp_interval", "fake_otp_services", "fake_otp_prefixes", "fake_otp_templates", "fake_otp_lengths", "main_menu_btns", "main_menu_btns_d2", "ui_design", "svc_emoji_v1", "svc_emoji_v2", "d2_bold_v1", "grp_btns", "temp_mail", "country_cols", "country_per_page", "support_mode", "mask_text"
]

number_batches = {}
used_numbers_list = []
stex_assigned_numbers = {} 
voltx_assigned_numbers = {}
zebrasms_assigned_numbers = {}
yesms_assigned_numbers = {}
slvn_assigned_numbers = {}
slvn_rental_map = {}
assigned_number_rates = {}
zenex_assigned_numbers = {}
STEX_BASE_URL = "https://api.2oo9.cloud/MXS47FLFX0U/tness/@public/api"
VOLTX_BASE_URL = "https://api.2oo9.cloud/MXS47FLFX0U/tnevs/@public/api"
ZEBRASMS_BASE_URL = "https://zebrasms.com/api/v1"
YESMS_BASE_URL = "https://yesms.online/api"
SLVN_BASE_URL = "https://slvirtualnumber.com/api/v1/developer"
ZENEX_BASE_URL = "https://api.zenexnetwork.com"
total_uploaded_stats = 0
total_assigned_stats = 0
processed_otps = set() 
recent_traffic = []
user_banned_cache = {}

# Active HTTP sessions for Auto Captcha Panels
panel_sessions = {}

# 🌟 sAjaxSource (AJAX/DataTable) এবং Fallback HTML Parser Helper Function
def fetch_cpt_panel_cdrs(p, session, check_url):
    res = session.get(check_url, timeout=15)
    html_text = res.text
    
    # সেশন শেষ হয়েছে বা লগইন পেজে রিডাইরেক্ট করেছে কি না তা চেক করা
    if "login" in html_text.lower() or "signin" in html_text.lower() or any(x in html_text for x in ["Sign in to your account", "Please sign in", "Welcome back!"]):
        raise Exception("Session expired")
        
    soup = BeautifulSoup(html_text, 'html.parser')
    s_ajax_source = ""
    for script in soup.find_all("script"):
        script_text = script.string or ""
        match = re.search(r'sAjaxSource":\s*"([^"]+)"', script_text)
        if match:
            s_ajax_source = match.group(1)
            break
            
    results = []
    
    n_col_name = p.get("num_col_name", "number").lower()
    m_col_name = p.get("msg_col_name", "message").lower()
    n_idx = int(p.get("num_col_idx", 1)) - 1 if p.get("num_col_idx") else 1
    m_idx = int(p.get("msg_col_idx", 2)) - 1 if p.get("msg_col_idx") else 2

    # ৫.১ যদি sAjaxSource AJAX লিংক পাওয়া যায়
    if s_ajax_source:
        baseUrl = p.get("login_url", "").split("/client")[0].split("/login")[0].strip()
        if not baseUrl.startswith("http"):
            baseUrl = "http://" + baseUrl
            
        full_ajax_url = ""
        if s_ajax_source.startswith("http"):
            full_ajax_url = s_ajax_source
        elif s_ajax_source.startswith("/"):
            full_ajax_url = f"{baseUrl}{s_ajax_source}"
        else:
            last_slash_idx = check_url.rfind("/")
            current_dir = check_url[:last_slash_idx]
            full_ajax_url = f"{current_dir}/{s_ajax_source}"

        if "iDisplayLength" not in full_ajax_url:
            # 250 এর জায়গায় 10000 করে দেওয়া হলো যাতে সব মেসেজ ফেচ করতে পারে
            query_params = "sEcho=1&iColumns=7&iDisplayStart=0&iDisplayLength=10000&sSearch=&iSortingCols=1&iSortCol_0=0&sSortDir_0=desc"
            divider = "&" if "?" in full_ajax_url else "?"
            full_ajax_url += f"{divider}{query_params}"

        ajax_headers = {
            "Referer": check_url,
            "X-Requested-With": "XMLHttpRequest"
        }
        
        ajax_res = session.get(full_ajax_url, headers=ajax_headers, timeout=15)
        data_dict = ajax_res.json()
        rows = data_dict.get("aaData", [])
        for row_val in rows:
            if not isinstance(row_val, list):
                continue
                
            if len(row_val) < max(n_idx, m_idx) + 1:
                continue
                
            num_val = row_val[n_idx] if (0 <= n_idx < len(row_val)) else row_val[2]
            msg_val = row_val[m_idx] if (0 <= m_idx < len(row_val)) else row_val[4]
            
            clean_num = re.sub(r'\D', '', str(num_val))
            if clean_num and 5 <= len(clean_num) <= 18:
                otp = extract_otp_code(msg_val)
                if otp and len(msg_val) > 4:
                    results.append({"number": clean_num, "message": msg_val, "otp": otp})
                    
    else:
        # ৫.২ ডাইরেক্ট HTML টেবিল থেকে রিড করার ব্যাকআপ লজিক
        tables = soup.find_all('table')
        for table in tables:
            rows = table.find_all('tr')
            if not rows: continue
            
            final_n_idx = n_idx
            final_m_idx = m_idx
            
            header_cells = rows[0].find_all(['th', 'td'])
            for i, cell in enumerate(header_cells):
                c_text = cell.get_text(strip=True).lower()
                if n_col_name in c_text: final_n_idx = i
                if m_col_name in c_text: final_m_idx = i

            for row in rows:
                cols = row.find_all(['td', 'th'])
                if all(c.name == 'th' for c in cols): continue
                
                if len(cols) > max(final_n_idx, final_m_idx):
                    num_text = cols[final_n_idx].get_text(separator=" ", strip=True)
                    msg_text = cols[final_m_idx].get_text(separator=" ", strip=True)
                    
                    clean_num = re.sub(r'\D', '', num_text)
                    if clean_num and 5 <= len(clean_num) <= 18:
                        otp = extract_otp_code(msg_text)
                        if otp and len(msg_text) > 4:
                            results.append({"number": clean_num, "message": msg_text, "otp": otp})
                            
    return results, html_text

# Track active number sessions to expire them automatically
user_active_sessions = {}

assigned_number_rates = {}

# 📦 Bulk Number: persistent owner registry (clean_number -> {uid: {"exp": ts, "rate": float}})
bulk_number_owners = {}
bulk_owner_lock = threading.RLock()

def _bulk_owners_snapshot():
    with bulk_owner_lock:
        return {n: {u: dict(m) for u, m in per.items()} for n, per in bulk_number_owners.items()}

def load_db():
    global bot_settings, number_batches, used_numbers_list, total_uploaded_stats, total_assigned_stats, recent_traffic, stex_assigned_numbers, voltx_assigned_numbers, zebrasms_assigned_numbers, yesms_assigned_numbers, slvn_assigned_numbers, slvn_rental_map, processed_otps, assigned_number_rates
    
    loaded_from_local = False
    
    # ১. প্রথমে Local DB লোড করবে (এটি সবচেয়ে আপডেট থাকে, তাই Key হারাবে না)
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r", encoding='utf-8') as f:
                data = json.load(f)
                saved_settings = data.get("bot_settings", {})
                for key, val in saved_settings.items():
                    if key == "custom_messages":
                        for m_key, m_val in val.items():
                            bot_settings["custom_messages"][m_key] = m_val
                    else:
                        bot_settings[key] = val
                        
                for m_key, m_val in DEFAULT_CUSTOM_MESSAGES.items():
                    if m_key not in bot_settings["custom_messages"]:
                        bot_settings["custom_messages"][m_key] = json.loads(json.dumps(m_val))
                        
                number_batches = data.get("number_batches", {})
                used_numbers_list = data.get("used_numbers_list", [])
                total_uploaded_stats = data.get("total_uploaded_stats", 0)
                total_assigned_stats = data.get("total_assigned_stats", 0)
                recent_traffic = data.get("recent_traffic", [])
                stex_assigned_numbers = data.get("stex_assigned_numbers", {})
                voltx_assigned_numbers = data.get("voltx_assigned_numbers", {})
                zebrasms_assigned_numbers = data.get("zebrasms_assigned_numbers", {})
                yesms_assigned_numbers = data.get("yesms_assigned_numbers", {})
                slvn_assigned_numbers = data.get("slvn_assigned_numbers", {})
                slvn_rental_map = data.get("slvn_rental_map", {})
                zenex_assigned_numbers = data.get("zenex_assigned_numbers", {})
                processed_otps = set(data.get("processed_otps", []))
                assigned_number_rates = data.get("assigned_number_rates", {})
                with bulk_owner_lock:
                    bulk_number_owners.clear()
                    _loaded_bulk = data.get("bulk_number_owners", {})
                    if isinstance(_loaded_bulk, dict):
                        bulk_number_owners.update(_loaded_bulk)
                loaded_from_local = True
            print("✅ Local Stock/UI DB Loaded Successfully!")
        except Exception as e:
            print(f"❌ Error loading local DB: {e}")

def save_local_db():
    local_data = {
        "bot_settings": bot_settings,
        "number_batches": number_batches,
        "used_numbers_list": used_numbers_list,
        "total_uploaded_stats": total_uploaded_stats,
        "total_assigned_stats": total_assigned_stats,
        "recent_traffic": recent_traffic,
        "stex_assigned_numbers": stex_assigned_numbers,
        "voltx_assigned_numbers": voltx_assigned_numbers,
        "zebrasms_assigned_numbers": zebrasms_assigned_numbers,
        "yesms_assigned_numbers": yesms_assigned_numbers,
        "slvn_assigned_numbers": slvn_assigned_numbers,
        "slvn_rental_map": slvn_rental_map,
        "zenex_assigned_numbers": zenex_assigned_numbers,
        "processed_otps": list(processed_otps),
        "assigned_number_rates": assigned_number_rates,
        "bulk_number_owners": _bulk_owners_snapshot()
    }
    try:
        with open(DB_FILE, "w", encoding='utf-8') as f:
            json.dump(local_data, f, indent=4)
    except Exception as e:
        pass

def save_db():
    # সব সেটিংস লোকাল ফাইলে সেভ হয়
    save_local_db()

# 🌟 ডিফল্ট সার্ভিস ইমোজি (একবারই বসবে, পরে অ্যাডমিন চাইলে Premium Emoji থেকে বদলাতে পারবে)
DEFAULT_SERVICE_EMOJIS = {
    "FACEBOOK": {"char": "📘", "id": "6026186540487548120", "name": "Facebook"},
    "WHATSAPP": {"char": "💬", "id": "6024095621558833461", "name": "WhatsApp"},
    "INSTAGRAM": {"char": "📸", "id": "6026210317426495697", "name": "Instagram"},
    "TIKTOK": {"char": "🎵", "id": "6023997945412588120", "name": "TikTok"},
    "TWITTER": {"char": "🐦", "id": "6026251712321295610", "name": "Twitter"},
    "YOUTUBE": {"char": "▶️", "id": "6023725524226937667", "name": "YouTube"},
    "TELEGRAM": {"char": "✈️", "id": "5364125616801073577", "name": "Telegram"},
    "IMO": {"char": "💬", "id": "5337155807752524558", "name": "IMO"},
    "PLAYSTATION": {"char": "🎮", "id": "6026031371909074667", "name": "PlayStation"},
    "SPOTIFY": {"char": "🎧", "id": "6026196311538143691", "name": "Spotify"},
    "APPLE": {"char": "🍎", "id": "6026114299137626957", "name": "Apple"},
    "IOS": {"char": "📱", "id": "6025881009399010995", "name": "iOS"},
    "MACOS": {"char": "💻", "id": "6024018355097178681", "name": "macOS"},
    "BINANCE": {"char": "🟡", "id": "6026182941304950744", "name": "Binance"}
}

def apply_default_service_emojis():
    # একবারই: পুরনো (ভুল) সার্ভিস ইমোজি লিস্ট পুরো মুছে নতুন সঠিক লিস্ট বসানো
    if bot_settings.get("svc_emoji_v2"):
        return
    bot_settings["premium_apps"] = {k: dict(v) for k, v in DEFAULT_SERVICE_EMOJIS.items()}
    bot_settings["svc_emoji_v1"] = True
    bot_settings["svc_emoji_v2"] = True
    save_db()

load_db()
apply_default_service_emojis()

user_states = {}
temp_data = {}
user_cooldowns = {}
pending_withdrawals = {}

# ==========================================
# Telegram API & Helpers
# ==========================================
tg_session = requests.Session() # 🌟 Keep-Alive Connection (Makes bot 10x faster)

def api_call(method, payload=None):
    url = f"{BASE_URL}/{method}"
    try:
        # 🌟 Added timeout to prevent hanging!
        res = tg_session.post(url, json=payload, timeout=15)
        return res.json()
    except Exception as e:
        return {}

# ==========================================
# 🛡 Safe Send System: একটা ভুল বাটনের জন্য পুরো মেসেজ যেন আটকে না যায়
# ==========================================
LONG_CB_MAP = {}
TG_ERR_SEEN = set()

def _short_cb(data):
    # টেলিগ্রাম callback_data সর্বোচ্চ 64 byte নেয়, বড় হলে ছোট কোড বানিয়ে মনে রাখা
    import hashlib
    token = "lcb_" + hashlib.md5(data.encode("utf-8")).hexdigest()[:20]
    LONG_CB_MAP[token] = data
    return token

def _fix_url(url):
    u = str(url or "").strip()
    if u.startswith(("http://", "https://", "tg://")): return u
    if u.startswith("@") and len(u) > 1: return "https://t.me/" + u[1:]
    if u.startswith("t.me/") or u.startswith("www."): return "https://" + u
    return None

def sanitize_markup(markup, strip_icons=False):
    if not isinstance(markup, dict): return markup
    m = dict(markup)
    for k in ("inline_keyboard", "keyboard"):
        if k not in m or not isinstance(m[k], list): continue
        new_rows = []
        for row in m[k]:
            if not isinstance(row, list): continue
            new_row = []
            for btn in row:
                if not isinstance(btn, dict): continue
                b = dict(btn)
                if strip_icons or str(b.get("icon_custom_emoji_id", "")) in BAD_EMOJI_IDS: b.pop("icon_custom_emoji_id", None)
                elif "icon_custom_emoji_id" in b and not str(b.get("icon_custom_emoji_id") or "").isdigit():
                    b.pop("icon_custom_emoji_id", None)
                if not str(b.get("text", "")).strip(): b["text"] = "•"
                if "callback_data" in b and len(str(b["callback_data"]).encode("utf-8")) > 64:
                    b["callback_data"] = _short_cb(str(b["callback_data"]))
                if "url" in b:
                    fixed = _fix_url(b["url"])
                    if not fixed: continue
                    b["url"] = fixed
                new_row.append(b)
            if new_row: new_rows.append(new_row)
        m[k] = new_rows
    return m

def _report_tg_error(method, desc):
    key = f"{method}:{desc}"
    if key in TG_ERR_SEEN: return
    TG_ERR_SEEN.add(key)
    print(f"⚠️ Telegram {method} error: {desc}")
    try: tg_session.post(f"{BASE_URL}/sendMessage", json={"chat_id": OWNER_ID, "text": f"⚠️ Bot Error ({method}):\n{desc}\n\n(বট নিজে থেকে ঠিক করে আবার পাঠানোর চেষ্টা করেছে)"}, timeout=10)
    except Exception: pass

def limit_custom_emojis(text, max_n=100):
    # 100টার বেশি প্রিমিয়াম ইমোজি থাকলে বাকিগুলো সাধারণ ইমোজি হয়ে যাবে (নইলে টেলিগ্রাম মেসেজ ফেরত দেয়)
    count = [0]
    def _r(m):
        count[0] += 1
        return m.group(0) if count[0] <= max_n else m.group(1)
    return re.sub(r'<tg-emoji[^>]*>(.*?)</tg-emoji>', _r, str(text), flags=re.S)

BAD_EMOJI_IDS = set()
GOOD_EMOJI_IDS = set()

def _strip_bad_emojis(text):
    # ভুল (অস্তিত্বহীন) প্রিমিয়াম ইমোজি ID থাকলে সেটাকে সাধারণ ইমোজি বানিয়ে দেওয়া
    if not BAD_EMOJI_IDS or "<tg-emoji" not in str(text): return text
    def _r(m):
        return m.group(0) if m.group(1) not in BAD_EMOJI_IDS else m.group(2)
    return re.sub(r'<tg-emoji\s+emoji-id=["\']?(\d+)["\']?\s*>(.*?)</tg-emoji>', _r, str(text), flags=re.S)

def _collect_emoji_ids(text, markup):
    ids = set(re.findall(r'emoji-id=["\']?(\d+)', str(text)))
    if isinstance(markup, dict):
        for k in ("inline_keyboard", "keyboard"):
            for row in markup.get(k, []) or []:
                for b in row or []:
                    if isinstance(b, dict) and str(b.get("icon_custom_emoji_id", "")).isdigit():
                        ids.add(str(b["icon_custom_emoji_id"]))
    return ids

def _find_bad_emoji_ids(ids):
    # টেলিগ্রামকে জিজ্ঞেস করে কোন ID গুলো আসল না সেটা বের করা
    unknown = [i for i in ids if i not in GOOD_EMOJI_IDS and i not in BAD_EMOJI_IDS]
    new_bad = []
    for k in range(0, len(unknown), 200):
        part = unknown[k:k+200]
        r = api_call("getCustomEmojiStickers", {"custom_emoji_ids": part})
        if r.get("ok"):
            found = set(str(st.get("custom_emoji_id")) for st in (r.get("result") or []))
            for i in part:
                if i in found: GOOD_EMOJI_IDS.add(i)
                else:
                    BAD_EMOJI_IDS.add(i); new_bad.append(i)
        else:
            for i in part[:150]:
                r1 = api_call("getCustomEmojiStickers", {"custom_emoji_ids": [i]})
                if r1.get("ok") and r1.get("result"): GOOD_EMOJI_IDS.add(i)
                else:
                    BAD_EMOJI_IDS.add(i); new_bad.append(i)
    if new_bad:
        print(f"⚠️ Invalid premium emoji IDs: {new_bad}")
        try: tg_session.post(f"{BASE_URL}/sendMessage", json={"chat_id": OWNER_ID, "text": "⚠️ এই প্রিমিয়াম ইমোজি ID গুলো ভুল/অস্তিত্বহীন, বট এগুলোর জায়গায় সাধারণ ইমোজি দেখাচ্ছে। Premium Emoji থেকে ঠিক করে দিন:\n" + "\n".join(new_bad[:50])}, timeout=10)
        except Exception: pass
    return new_bad

EMOJI_ALT = {}       # emoji-id -> টেলিগ্রামের দেওয়া আসল ইমোজি
WORKED_EMOJI_IDS = set()  # যেসব ID দিয়ে আগে মেসেজ সফলভাবে গেছে
TG_EMOJI_RE = re.compile(r'<tg-emoji\s+emoji-id=["\']?(\d+)["\']?\s*>(.*?)</tg-emoji>', re.S)

def _lookup_emoji_ids(ids):
    # টেলিগ্রাম থেকে প্রতিটা ID-র আসল ইমোজি জেনে নেওয়া (একবার জানলে মনে রাখে)
    unknown = [i for i in ids if i not in EMOJI_ALT and i not in BAD_EMOJI_IDS]
    new_bad = []
    for k in range(0, len(unknown), 200):
        part = unknown[k:k+200]
        r = api_call("getCustomEmojiStickers", {"custom_emoji_ids": part})
        if not r.get("ok"):
            continue
        found = {}
        for st in (r.get("result") or []):
            cid = str(st.get("custom_emoji_id", ""))
            if cid: found[cid] = st.get("emoji") or ""
        for i in part:
            if i in found and found[i]:
                EMOJI_ALT[i] = found[i]
                GOOD_EMOJI_IDS.add(i)
            else:
                BAD_EMOJI_IDS.add(i)
                new_bad.append(i)
    if new_bad:
        print(f"⚠️ Invalid premium emoji IDs: {new_bad}")
        try: tg_session.post(f"{BASE_URL}/sendMessage", json={"chat_id": OWNER_ID, "text": "⚠️ এই প্রিমিয়াম ইমোজি ID গুলো ভুল/অস্তিত্বহীন, বট এগুলোর জায়গায় সাধারণ ইমোজি দেখাচ্ছে। Premium Emoji থেকে ঠিক করে দিন:\n" + "\n".join(new_bad[:50])}, timeout=10)
        except Exception: pass
    return new_bad

def _normalize_emojis(text, only_ids=None):
    # প্রতিটা প্রিমিয়াম ইমোজির ভেতরের লেখা টেলিগ্রামের আসল ইমোজি দিয়ে বদলানো, ভুল ID সাধারণ ইমোজি হয়ে যায়
    t = str(text)
    if "<tg-emoji" not in t: return t
    ids = list(set(m.group(1) for m in TG_EMOJI_RE.finditer(t)))
    _lookup_emoji_ids(ids)
    def _r(m):
        eid, inner = m.group(1), m.group(2)
        if eid in BAD_EMOJI_IDS or (only_ids is not None and eid not in only_ids):
            return inner
        alt = EMOJI_ALT.get(eid) or inner
        return f'<tg-emoji emoji-id="{eid}">{alt}</tg-emoji>'
    return TG_EMOJI_RE.sub(_r, t)

def _escape_unsupported_tg_html(text):
    """Escape literal/unsupported HTML tags while preserving Telegram-supported markup."""
    allowed = {"b", "strong", "i", "em", "u", "ins", "s", "strike", "del", "span", "tg-emoji", "a", "code", "pre", "blockquote"}
    tag_re = re.compile(r"</?([A-Za-z][A-Za-z0-9-]*)(?:\s+[^<>]*?)?/?>")
    def fix(match):
        name = match.group(1).lower()
        return match.group(0) if name in allowed else html.escape(match.group(0))
    return tag_re.sub(fix, str(text))

def _safe_text_call(method, payload, reply_markup):
    is_html = payload.get("parse_mode") == "HTML"
    orig_text = str(payload.get("text", ""))
    if is_html:
        orig_text = _escape_unsupported_tg_html(orig_text)
        payload["text"] = orig_text
    if is_html:
        payload["text"] = _normalize_emojis(orig_text)
        if payload["text"].count("<tg-emoji") > 100:
            payload["text"] = limit_custom_emojis(payload["text"], 100)
    if reply_markup:
        _lookup_emoji_ids(list(_collect_emoji_ids("", reply_markup)))
        payload["reply_markup"] = sanitize_markup(reply_markup)
    res = api_call(method, payload)
    if not res: return res
    if res.get("ok"):
        if is_html: WORKED_EMOJI_IDS.update(m.group(1) for m in TG_EMOJI_RE.finditer(payload["text"]))
        return res
    desc = str(res.get("description", ""))
    if "message is not modified" in desc or "message to edit not found" in desc: return res
    _report_tg_error(method, desc)
    # ২য় চেষ্টা: শুধু আগে সফলভাবে কাজ করা প্রিমিয়াম ইমোজি রেখে (বাকিগুলো সাধারণ ইমোজি), বোল্ড ও বাটন আইকন ঠিক থাকবে
    if is_html and "<tg-emoji" in payload["text"]:
        p2 = dict(payload)
        p2["text"] = _normalize_emojis(orig_text, only_ids=WORKED_EMOJI_IDS)
        r2 = api_call(method, p2)
        if r2.get("ok"): return r2
        # ৩য় চেষ্টা: লেখার সব প্রিমিয়াম ইমোজি সাধারণ করে, কিন্তু বোল্ড/HTML রেখে
        p2["text"] = TG_EMOJI_RE.sub(lambda m: m.group(2), payload["text"])
        r3 = api_call(method, p2)
        if r3.get("ok"): return r3
    # ৪র্থ চেষ্টা: বাটনের কাস্টম ইমোজি সরিয়ে
    if reply_markup:
        payload["reply_markup"] = sanitize_markup(reply_markup, strip_icons=True)
        if is_html: payload["text"] = TG_EMOJI_RE.sub(lambda m: m.group(2), payload["text"])
        r4 = api_call(method, payload)
        if r4.get("ok"): return r4
    # শেষ চেষ্টা: একদম সাধারণ লেখা
    p5 = dict(payload)
    p5["text"] = html.unescape(re.sub(r'<[^>]+>', '', str(payload.get("text", "")))) or "."
    p5.pop("parse_mode", None)
    r5 = api_call(method, p5)
    return r5 if r5.get("ok") else res


def send_message(chat_id, text, reply_markup=None, parse_mode="HTML"):
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": parse_mode,
        "disable_web_page_preview": True
    }
    return _safe_text_call("sendMessage", payload, reply_markup)


def send_photo(chat_id, photo_url_or_file_id, caption="", reply_markup=None, parse_mode="HTML"):
    payload = {
        "chat_id": chat_id,
        "photo": photo_url_or_file_id,
        "caption": caption,
        "parse_mode": parse_mode
    }
    if reply_markup:
        payload["reply_markup"] = reply_markup
    return api_call("sendPhoto", payload)


def edit_message(chat_id, message_id, text, reply_markup=None, parse_mode="HTML"):
    payload = {
        "chat_id": chat_id,
        "message_id": message_id,
        "text": text,
        "parse_mode": parse_mode,
        "disable_web_page_preview": True
    }
    return _safe_text_call("editMessageText", payload, reply_markup)

def delete_message(chat_id, message_id):
    return api_call("deleteMessage", {"chat_id": chat_id, "message_id": message_id})

def answer_callback(callback_id, text="", show_alert=False):
    api_call("answerCallbackQuery", {"callback_query_id": callback_id, "text": text, "show_alert": show_alert})

def send_document(chat_id, filename, text_content):
    url = f"{BASE_URL}/sendDocument"
    files = {'document': (filename, text_content)}
    data = {'chat_id': chat_id}
    try: requests.post(url, data=data, files=files)
    except: pass

# 🌟 Local User List to completely remove Firebase Read Costs!
all_known_users = set()

def sync_users_list():
    global all_known_users
    try:
        if os.path.exists("users_list.json"):
            with open("users_list.json", "r") as f:
                all_known_users = set(json.load(f))
        if not all_known_users and db:
            for doc in db.collection('users').select([]).stream():
                all_known_users.add(doc.id)
            with open("users_list.json", "w") as f:
                json.dump(list(all_known_users), f)
    except: pass

threading.Thread(target=sync_users_list, daemon=True).start()

def _save_users_list():
    try:
        with open("users_list.json", "w") as f:
            json.dump(list(all_known_users), f)
    except: pass

def register_user_local(uid):
    uid_str = str(uid)
    if uid_str not in all_known_users:
        all_known_users.add(uid_str)
        # 🌟 Non-blocking background save (Prevents lag)
        threading.Thread(target=_save_users_list, daemon=True).start()

def broadcast_copymessage(from_chat_id, msg_id):
    success = 0
    failed = 0
    users = list(all_known_users)
    total = len(users)
    
    # 🌟 Create a Live Status Message
    status_msg = send_message(from_chat_id, render_body_text(f"📢 <b>Broadcast Started...</b>\n⏳ Progress: 0 / {total}"))
    status_msg_id = status_msg.get("result", {}).get("message_id") if status_msg else None
    
    # 🌟 Dedicated Connection Pool for Broadcast (Fixes Port Exhaustion & Network Lag)
    b_session = requests.Session()
    url = f"{BASE_URL}/copyMessage"
    
    for i, user_id in enumerate(users, 1):
        payload = {"chat_id": user_id, "from_chat_id": from_chat_id, "message_id": msg_id}
        try:
            res = b_session.post(url, json=payload, timeout=5).json()
            if res.get("ok"): success += 1
            else: failed += 1
        except:
            failed += 1
            
        # 🌟 Live Update every 50 messages to avoid flood wait
        if status_msg_id and i % 50 == 0:
            try: edit_message(from_chat_id, status_msg_id, render_body_text(f"📢 <b>Broadcasting (Live)...</b>\n\n✅ Success: {success}\n❌ Failed: {failed}\n📊 Processed: {i} / {total}"))
            except: pass
            
        time.sleep(0.035) # Safe speed (28 msgs/sec) to prevent Telegram Ban
        
    final_text = f"📢 <b>Broadcast Completed!</b>\n\n✅ Success: {success}\n❌ Failed: {failed}\n👥 Total Sent: {total}"
    if status_msg_id:
        try: edit_message(from_chat_id, status_msg_id, render_body_text(final_text))
        except: send_message(from_chat_id, render_body_text(final_text))
    else:
        send_message(from_chat_id, render_body_text(final_text))

def render_body_text(text):
    if not text: return str(text)
    parts = re.split(r'(<tg-emoji.*?</tg-emoji>)', str(text))
    for i in range(len(parts)):
        if not parts[i].startswith('<tg-emoji'):
            for normal_emj, prem_id in GLOBAL_BODY_EMOJIS.items():
                if normal_emj in parts[i]:
                    parts[i] = parts[i].replace(normal_emj, f'<tg-emoji emoji-id="{prem_id}">{normal_emj}</tg-emoji>')
    return "".join(parts)

def extract_premium_html(msg):
    text = msg.get("text", msg.get("caption", ""))
    entities = msg.get("entities", msg.get("caption_entities", []))
    if not entities: return text
    try:
        b_text = text.encode('utf-16-le')
        c_entities = [e for e in entities if e.get("type") == "custom_emoji"]
        c_entities.sort(key=lambda x: x["offset"], reverse=True)
        for ent in c_entities:
            offset = ent["offset"] * 2
            length = ent["length"] * 2
            eid = ent["custom_emoji_id"]
            emoji_char = b_text[offset:offset+length].decode('utf-16-le')
            html_tag = f'<tg-emoji emoji-id="{eid}">{emoji_char}</tg-emoji>'
            replacement = html_tag.encode('utf-16-le')
            b_text = b_text[:offset] + replacement + b_text[offset+length:]
        return b_text.decode('utf-16-le')
    except Exception as e:
        return text 


def _country_flag_emoji(iso):
    """Build a Unicode flag from a two-letter ISO region code."""
    iso = str(iso or "").upper()
    if len(iso) != 2 or not iso.isalpha():
        return "🌍"
    return "".join(chr(0x1F1E6 + ord(ch) - ord("A")) for ch in iso)

# Fallback calling-code database. phonenumbers remains preferred when installed.
# Keys are international calling codes (not local prefixes).
_CALLING_CODE_REGIONS = {
    "1": "US", "20": "EG", "211": "SS", "212": "MA", "213": "DZ", "216": "TN", "218": "LY",
    "220": "GM", "221": "SN", "222": "MR", "223": "ML", "224": "GN", "225": "CI", "226": "BF",
    "227": "NE", "228": "TG", "229": "BJ", "230": "MU", "231": "LR", "232": "SL", "233": "GH",
    "234": "NG", "235": "TD", "236": "CF", "237": "CM", "238": "CV", "239": "ST", "240": "GQ",
    "241": "GA", "242": "CG", "243": "CD", "244": "AO", "245": "GW", "246": "IO", "248": "SC",
    "249": "SD", "250": "RW", "251": "ET", "252": "SO", "253": "DJ", "254": "KE", "255": "TZ",
    "256": "UG", "257": "BI", "258": "MZ", "260": "ZM", "261": "MG", "262": "RE", "263": "ZW",
    "264": "NA", "265": "MW", "266": "LS", "267": "BW", "268": "SZ", "269": "KM", "27": "ZA",
    "290": "SH", "291": "ER", "297": "AW", "298": "FO", "299": "GL",
    "30": "GR", "31": "NL", "32": "BE", "33": "FR", "34": "ES", "350": "GI", "351": "PT",
    "352": "LU", "353": "IE", "354": "IS", "355": "AL", "356": "MT", "357": "CY", "358": "FI",
    "359": "BG", "36": "HU", "370": "LT", "371": "LV", "372": "EE", "373": "MD", "374": "AM",
    "375": "BY", "376": "AD", "377": "MC", "378": "SM", "380": "UA", "381": "RS", "382": "ME",
    "383": "XK", "385": "HR", "386": "SI", "387": "BA", "389": "MK", "39": "IT",
    "40": "RO", "41": "CH", "420": "CZ", "421": "SK", "423": "LI", "43": "AT", "44": "GB",
    "45": "DK", "46": "SE", "47": "NO", "48": "PL", "49": "DE",
    "500": "FK", "501": "BZ", "502": "GT", "503": "SV", "504": "HN", "505": "NI", "506": "CR",
    "507": "PA", "508": "PM", "509": "HT", "51": "PE", "52": "MX", "53": "CU", "54": "AR",
    "55": "BR", "56": "CL", "57": "CO", "58": "VE", "590": "GP", "591": "BO", "592": "GY",
    "593": "EC", "594": "GF", "595": "PY", "596": "MQ", "597": "SR", "598": "UY", "599": "CW",
    "60": "MY", "61": "AU", "62": "ID", "63": "PH", "64": "NZ", "65": "SG", "66": "TH",
    "670": "TL", "672": "NF", "673": "BN", "674": "NR", "675": "PG", "676": "TO", "677": "SB",
    "678": "VU", "679": "FJ", "680": "PW", "681": "WF", "682": "CK", "683": "NU", "685": "WS",
    "686": "KI", "687": "NC", "688": "TV", "689": "PF", "690": "TK", "691": "FM", "692": "MH",
    "7": "RU", "81": "JP", "82": "KR", "84": "VN", "850": "KP", "852": "HK", "853": "MO",
    "855": "KH", "856": "LA", "86": "CN", "880": "BD", "886": "TW", "90": "TR", "91": "IN",
    "92": "PK", "93": "AF", "94": "LK", "95": "MM", "960": "MV", "961": "LB", "962": "JO",
    "963": "SY", "964": "IQ", "965": "KW", "966": "SA", "967": "YE", "968": "OM", "970": "PS",
    "971": "AE", "972": "IL", "973": "BH", "974": "QA", "975": "BT", "976": "MN", "977": "NP",
    "98": "IR", "992": "TJ", "993": "TM", "994": "AZ", "995": "GE", "996": "KG", "998": "UZ"
}

# NANP area-code ranges for countries sharing +1. This is intentionally
# conservative: unknown +1 ranges default to US rather than an invented country.
_NANP_CA_AREA_CODES = set("204 226 236 249 250 263 289 306 343 354 365 367 368 382 387 403 416 418 428 431 437 438 450 468 474 506 514 519 548 579 581 584 587 604 613 639 647 672 683 705 709 742 753 778 780 782 807 819 825 867 873 879 902 905".split())

def _fallback_phone_region(digits):
    if not digits:
        return None
    # +1 is shared by US, Canada and several Caribbean territories.
    if digits.startswith("1") and len(digits) >= 4:
        area = digits[1:4]
        if area in _NANP_CA_AREA_CODES:
            return "CA"
        # Selected NANP territories; avoid incorrectly labeling them as US.
        nanp = {"242":"BS", "246":"BB", "264":"AI", "268":"AG", "284":"VG", "340":"VI", "345":"KY", "441":"BM", "473":"GD", "649":"TC", "658":"JM", "664":"MS", "670":"MP", "671":"GU", "684":"AS", "721":"SX", "758":"LC", "767":"DM", "784":"VC", "787":"PR", "809":"DO", "829":"DO", "849":"DO", "868":"TT", "869":"KN", "876":"JM"}
        return nanp.get(area, "US")
    # +7 is shared by Russia and Kazakhstan.
    if digits.startswith("7") and len(digits) >= 4:
        return "KZ" if digits[1:4] in {"600", "601", "602", "603", "604", "605", "606", "607", "608", "609", "700", "701", "702", "705", "706", "707", "708", "747", "750", "751", "760", "761", "762", "763", "764", "771", "775", "776", "777", "778"} else "RU"
    for length in (3, 2, 1):
        region = _CALLING_CODE_REGIONS.get(digits[:length])
        if region:
            return region
    return None

def _detect_phone_region(number):
    """Return (ISO region, country name) from a complete international number."""
    raw = str(number or "").strip()
    digits = re.sub(r"\D", "", raw)
    if not digits:
        return None, None
    if digits.startswith("00"):
        digits = digits[2:]
    # OTP providers commonly return full international numbers as digits-only
    # (for example 393534161470), even though the UI later displays +39... .
    # Accept + / 00 / digits-only international formats. Reject short local
    # numbers and only infer a region when a recognized calling code exists.
    had_intl_prefix = raw.startswith("+") or raw.startswith("00")
    if not had_intl_prefix:
        if not (8 <= len(digits) <= 15):
            return None, None
        if not any(digits.startswith(code) for code in _CALLING_CODE_REGIONS):
            return None, None
    region = None
    try:
        import phonenumbers
        parsed = phonenumbers.parse("+" + digits, None)
        region = phonenumbers.region_code_for_number(parsed)
        if region == "001":
            region = None
    except Exception:
        region = None
    # The calling-code fallback works even when the server did not install
    # phonenumbers, and also handles numbers whose ranges are not yet in metadata.
    if not region:
        region = _fallback_phone_region(digits)
    if not region:
        return None, None
    country_name = None
    try:
        import pycountry
        country = pycountry.countries.get(alpha_2=region)
        if country:
            country_name = country.name
    except Exception:
        pass
    if not country_name:
        country_name = {"GB":"United Kingdom", "US":"United States", "KR":"South Korea", "KP":"North Korea", "RU":"Russia", "CZ":"Czechia", "TW":"Taiwan", "VN":"Vietnam", "LA":"Laos", "MD":"Moldova", "BO":"Bolivia", "IR":"Iran", "SY":"Syria", "TZ":"Tanzania", "VE":"Venezuela", "PS":"Palestine", "XK":"Kosovo"}.get(region, region)
    return region, country_name

def _phone_calling_code(number):
    raw = str(number or "").strip()
    digits = re.sub(r"\D", "", raw)
    if digits.startswith("00"):
        digits = digits[2:]
    if not (raw.startswith("+") or raw.startswith("00")) and not (8 <= len(digits) <= 15):
        return ""
    for length in (3, 2, 1):
        code = digits[:length]
        if code in _CALLING_CODE_REGIONS:
            return code
    return ""

def get_flag_info_from_num(num):
    region, _ = _detect_phone_region(num)
    if region:
        for data in bot_settings.get("premium_flags", {}).values():
            if str(data.get("iso", "")).upper() == region:
                return data.get("char") or _country_flag_emoji(region), region, data.get("id")
        return _country_flag_emoji(region), region, None
    # Last-resort compatibility for old configurations that only store prefixes.
    clean = re.sub(r"\D", "", str(num or ""))
    for code in sorted(bot_settings.get("premium_flags", {}).keys(), key=lambda x: len(str(x)), reverse=True):
        if clean.startswith(str(code)):
            data = bot_settings["premium_flags"][code]
            return data.get("char", "🌍"), data.get("iso", "XX"), data.get("id")
    return "🌍", "XX", None

def get_flag_and_code(num):
    char, iso, _ = get_flag_info_from_num(num)
    return char, iso

def get_flag_info_html(num_or_iso, return_full_name=False):
    value = str(num_or_iso or "").strip()
    if len(value) == 2 and value.isalpha():
        iso = value.upper()
    else:
        _, iso = get_flag_and_code(value)
    if iso and iso != "XX":
        for data in bot_settings.get("premium_flags", {}).values():
            if str(data.get("iso", "")).upper() == iso:
                if return_full_name:
                    return str(data.get("name", iso)).split(",")[0].split("(")[0].strip()
                eid = data.get("id")
                char = data.get("char") or _country_flag_emoji(iso)
                return f'<tg-emoji emoji-id="{eid}">{char}</tg-emoji>' if eid else char
        if return_full_name:
            _, name = _detect_phone_region(value) if not (len(value) == 2 and value.isalpha()) else (iso, None)
            if name:
                return name
            try:
                import pycountry
                country = pycountry.countries.get(alpha_2=iso)
                if country:
                    return country.name
            except Exception:
                pass
            return iso
        return _country_flag_emoji(iso)
    return "XX" if return_full_name else "🌍"

def get_mask_text(default="•••"):
    # 🌟 অ্যাডমিন প্যানেল থেকে সেট করা লেখা (খালি থাকলে ডিফল্ট ••• থাকবে)
    t = str(bot_settings.get("mask_text", "") or "").strip()
    return t if t else default

def mask_number(num):
    clean = num.replace("+", "").replace(" ", "")
    mk = html.escape(get_mask_text("•••"))
    if len(clean) > 6: return f"{clean[:3]}{mk}{clean[-3:]}"
    elif len(clean) > 2: return f"{clean[:1]}{mk}{clean[-1:]}"
    return clean

LANG_MAP = {
    "#EN": "English", "#BN": "Bengali", "#AR": "Arabic", "#HI": "Hindi", 
    "#PA": "Punjabi", "#GU": "Gujarati", "#OR": "Odia", "#TA": "Tamil", 
    "#TE": "Telugu", "#KN": "Kannada", "#ML": "Malayalam", "#SI": "Sinhala", 
    "#TH": "Thai", "#LO": "Lao", "#BO": "Tibetan", "#MY": "Burmese", 
    "#AM": "Amharic", "#KM": "Khmer", "#KA": "Georgian", "#HY": "Armenian", 
    "#HE": "Hebrew", "#EL": "Greek", "#RU": "Russian", "#ZH": "Chinese", 
    "#JA": "Japanese", "#KO": "Korean", "#ID": "Indonesian", "#MS": "Malay", 
    "#VN": "Vietnamese", "#TL": "Filipino", "#ES": "Spanish", "#PT": "Portuguese", 
    "#FR": "French", "#DE": "German", "#IT": "Italian", "#PL": "Polish", 
    "#TR": "Turkish", "#NL": "Dutch", "#SV": "Swedish", "#DA": "Danish", 
    "#NO": "Norwegian", "#FI": "Finnish", "#CS": "Czech", "#SK": "Slovak", 
    "#HU": "Hungarian", "#RO": "Romanian", "#HR": "Croatian", "#BG": "Bulgarian", 
    "#UK": "Ukrainian", "#SW": "Swahili", "#AF": "Afrikaans"
}

# ==========================================
# 🌟 ADVANCED SERVICE & LANGUAGE DETECTION
# ==========================================

SERVICE_SMS_KEYWORDS = {
    # 🟢 Social Media & Chat (Added Arabic Keywords)
    "whatsapp": ["whatsapp", "whatsa", "whatsap", "whats", "whatsapp business", "whatsapp me", "whatsapp code", "whatsap", "واتساب", "واتساپ", "واٹس ایپ", "व्हाट्सएप", "वाट्सएप", "वॉट्सऐप", "व्हाट्सप्प", "হোয়াটসঅ্যাপ", "হোটসঅ্যাপ", "ватсап", "уотсап", "вотсап", "ватс апп", "వాట్సాప్", "വാട്‌സ്ആപ്പ്", "வாட்ஸ்அப்", "ವಾಟ್ಸಾಪ್", "વોટ્સએપ", "ਵਟਸਐਪ", "ହ୍ଵାଟସ୍ ଆପ୍", "වට්ස්ඇප්", "วอตส์แอปป์", "วอทส์แอพ", "ဝက်စ်အက်ပ်", "វ៉តសាប់", "ວອດແອັບ", "ワッツアップ", "왓츠앱", "whatsapp的", "whatsapp验证码", "וואטסאפ", "γουάτσαπ", "ዋትስአፕ", "ვოთსאფი", "վոթսափ"],
    "facebook": ["facebook", "fb", "meta", "fbook", "fb code", "facebook code", "فيسبوك", "فيس بوك"],
    "instagram": ["instagram", "insta", "ig", "ig code", "instagram code", "انستغرام", "انستقرام"],
    "telegram": ["telegram", "tg", "tele", "telegram code", "tg code", "t.me", "تيليجرام", "تليجرام"],
    "tiktok": ["tiktok", "tik tok", "tikvideo", "tiktok code", "tik code", "تيك توك"],
    "snapchat": ["snapchat", "snap", "snap code", "سناب شات"],
    "twitter": ["twitter", "x.com", "x code", "twitter code", "تويتر"],
    "discord": ["discord", "discord code", "ديسكورد"],
    "viber": ["viber", "viber code", "فايبر"],
    "line": ["line", "line code", "line verification", "لاين"],
    "wechat": ["wechat", "we chat", "wechat code", "وي تشات"],
    "signal": ["signal", "signal code", "سيجنال"],
    "linkedin": ["linkedin", "linked in", "لينكد إن"],
    "imo": ["imo", "imo code", "imo verification", "ايمو"],
    "kakaotalk": ["kakao", "kakaotalk", "كاكاو"],
    "qq": ["qq", "tencent qq"],
    "vk": ["vk", "vkontakte"],

    # 🔵 Tech & Mail
    "google": ["google", "gmail", "youtube", "g-", "google voice", "جوجل", "غوغل"],
    "microsoft": ["microsoft", "ms", "outlook", "live.com", "hotmail"],
    "apple": ["apple", "icloud", "itunes", "apple id"],
    "yahoo": ["yahoo", "yahoo code", "ymail"],
    "protonmail": ["proton", "protonmail"],
    
    # 💰 Crypto & Trading
    "binance": ["binance", "bnb", "binances"],
    "coinbase": ["coinbase"],
    "okx": ["okx", "okex"],
    "kucoin": ["kucoin"],
    "bybit": ["bybit"],
    "huobi": ["huobi", "htx"],
    "mexc": ["mexc"],
    "trustwallet": ["trust wallet", "trustwallet"],

    # 💳 Finance & Wallets
    "bkash": ["bkash", "b-kash", "bkash code"],
    "nagad": ["nagad", "nagad code"],
    "rocket": ["rocket", "dutch bangla"],
    "upay": ["upay", "upay code"],
    "paypal": ["paypal", "pay pal"],
    "paytm": ["paytm"],
    "cashapp": ["cash app", "cashapp"],
    "wise": ["wise", "transferwise"],

    # 🛒 E-commerce & Delivery
    "amazon": ["amazon", "amzn", "amazon code"],
    "ebay": ["ebay"],
    "aliexpress": ["aliexpress", "ali express"],
    "alibaba": ["alibaba"],
    "daraz": ["daraz", "daraz code"],
    "foodpanda": ["foodpanda", "food panda"],
    "uber": ["uber", "uber code", "uber verification", "uber eats"],
    "pathao": ["pathao", "pathao ride"],

    # 🎮 Gaming & Entertainment
    "netflix": ["netflix", "netflix code"],
    "spotify": ["spotify", "spotify code"],
    "steam": ["steam", "steam guard"],
    "epicgames": ["epic games", "epicgames"],
    "roblox": ["roblox", "roblox code"],
    "riotgames": ["riot", "riot games", "valorant", "league of legends"],
    "garena": ["garena", "free fire", "freefire"],
    "playstation": ["playstation", "psn"],

    # 🎲 Betting & Casino
    "1xbet": ["1xbet", "1x bet"],
    "melbet": ["melbet", "melbet code"],
    "linebet": ["linebet"],
    "bet365": ["bet365"],
    "megapari": ["megapari"],

    # ❤️ Dating
    "tinder": ["tinder", "tinder code"],
    "bumble": ["bumble"],
    "badoo": ["badoo"]
}

def detect_service(text):
    text_lower = str(text).lower()
    
    # 🌟 ১. ইউজারের সেভ করা Premium Apps থেকে খুঁজবে
    for app_name in bot_settings.get("premium_apps", {}).keys():
        if app_name.lower() in text_lower:
            return app_name.upper()
            
    # 🌟 ২. ডিফল্ট Keywords থেকে খুঁজবে
    for service_key, keywords in SERVICE_SMS_KEYWORDS.items():
        for kw in keywords:
            if kw in text_lower:
                return service_key.upper()
                
    # 🌟 Smart Dynamic Service Detection for Unknown Apps
    match = re.search(r'([a-zA-Z0-9\-]+)\s+(?:verification|code|otp|password|pin)', text_lower, re.IGNORECASE)
    if match:
        found = match.group(1)
        ignore_words = ['your', 'the', 'a', 'an', 'is', 'verification', 'code', 'otp', 'new', 'sms', 'message', 'this']
        if found.lower() not in ignore_words and len(found) > 2:
            return found.upper()
            
    match2 = re.search(r'(?:your|the)\s+([a-zA-Z0-9\-]+)\s+(?:code|otp|verification|account)', text_lower, re.IGNORECASE)
    if match2:
        found = match2.group(1)
        if len(found) > 2:
            return found.upper()
            
    return None

def get_service_info_html(service_text, msg_text="", num=None):
    s = str(service_text).upper().strip()
    m = str(msg_text).lower().strip()
    apps = bot_settings.get("premium_apps", {})
    
    detected_service = s
    
    # 🌟 ১. স্মার্ট ট্র্যাকিং: ইউজারের অর্ডার করা রিয়েল সার্ভিস খুঁজবে
    if num:
        clean_n = str(num).replace("+", "").replace("-", "").replace(" ", "").strip()
        for uid, s_data in list(user_active_sessions.items()):
            for a_n in s_data.get("nums", []):
                act_clean = str(a_n).replace("+", "").replace("-", "").replace(" ", "").strip()
                if act_clean == clean_n or (len(act_clean) >= 8 and act_clean.endswith(clean_n[-8:])) or (len(clean_n) >= 8 and clean_n.endswith(act_clean[-8:])):
                    if s_data.get("service"):
                        detected_service = s_data["service"].upper()
                    break
    
    # 🌟 ২. মেসেজ থেকে স্মার্টলি সার্ভিস খুঁজবে (যদি আগে না পায়)
    if m and detected_service == s:
        found_service = detect_service(msg_text)
        if found_service:
            detected_service = found_service.upper()

    clean_s = re.sub(r'[^\w\s]', '', detected_service).strip()
    
    for app_name, data in apps.items():
        if app_name == detected_service or app_name == clean_s or app_name in detected_service or detected_service in app_name:
            full_name = data.get("name", app_name.title())
            char = data.get("char", "📱")
            eid = data.get("id")
            if eid: return full_name, f'<tg-emoji emoji-id="{eid}">{char}</tg-emoji>'
            return full_name, char
            
    if len(detected_service) > 20:
        return "Message", "💬"
        
    return detected_service.title(), "📱"

def generate_emoji_txt(mode):
    txt = ""
    if mode == "flags":
        for code, data in bot_settings.get("premium_flags", {}).items():
            txt += f"{data.get('name', 'Unknown')} ({code}) ({data.get('iso', 'XX')}) {data.get('char', '')} {json.dumps({'emoji': data.get('char', ''), 'id': data.get('id', '')})}\n"
    else:
        for name, data in bot_settings.get("premium_apps", {}).items():
            txt += f"{data.get('name', name)} {data.get('char', '')} {json.dumps({'emoji': data.get('char', ''), 'id': data.get('id', '')})}\n"
    return txt

def detect_language(text):
    if not text: return "#EN"
    text_str = str(text)

    # ১. Unicode Block দিয়ে নিখুঁত বর্ণমালা শনাক্তকরণ (100% Accurate for scripts)
    if any('\u0600' <= c <= '\u06ff' for c in text_str): return "#AR" # Arabic / Persian / Urdu
    if any('\u0980' <= c <= '\u09ff' for c in text_str): return "#BN" # Bengali
    if any('\u0900' <= c <= '\u097f' for c in text_str): return "#HI" # Hindi / Marathi / Nepali
    if any('\u0a00' <= c <= '\u0a7f' for c in text_str): return "#PA" # Punjabi (Gurmukhi)
    if any('\u0a80' <= c <= '\u0aff' for c in text_str): return "#GU" # Gujarati
    if any('\u0b00' <= c <= '\u0b7f' for c in text_str): return "#OR" # Odia
    if any('\u0b80' <= c <= '\u0bff' for c in text_str): return "#TA" # Tamil
    if any('\u0c00' <= c <= '\u0c7f' for c in text_str): return "#TE" # Telugu
    if any('\u0c80' <= c <= '\u0cff' for c in text_str): return "#KN" # Kannada
    if any('\u0d00' <= c <= '\u0d7f' for c in text_str): return "#ML" # Malayalam
    if any('\u0d80' <= c <= '\u0dff' for c in text_str): return "#SI" # Sinhala
    if any('\u0e00' <= c <= '\u0e7f' for c in text_str): return "#TH" # Thai
    if any('\u0e80' <= c <= '\u0eff' for c in text_str): return "#LO" # Lao
    if any('\u0f00' <= c <= '\u0fff' for c in text_str): return "#BO" # Tibetan
    if any('\u1000' <= c <= '\u109f' for c in text_str): return "#MY" # Burmese (Myanmar)
    if any('\u1200' <= c <= '\u137f' for c in text_str): return "#AM" # Amharic (Ethiopic)
    if any('\u1780' <= c <= '\u17ff' for c in text_str): return "#KM" # Khmer
    if any('\u10a0' <= c <= '\u10ff' for c in text_str): return "#KA" # Georgian
    if any('\u0530' <= c <= '\u058f' for c in text_str): return "#HY" # Armenian
    if any('\u0590' <= c <= '\u05ff' for c in text_str): return "#HE" # Hebrew
    if any('\u0370' <= c <= '\u03ff' for c in text_str): return "#EL" # Greek
    if any('\u0400' <= c <= '\u04ff' for c in text_str): return "#RU" # Russian / Ukrainian (Cyrillic)
    if any('\u4e00' <= c <= '\u9fff' for c in text_str): return "#ZH" # Chinese
    if any('\u3040' <= c <= '\u309f' or '\u30a0' <= c <= '\u30ff' for c in text_str): return "#JA" # Japanese
    if any('\uac00' <= c <= '\ud7af' for c in text_str): return "#KO" # Korean

    # ২. OTP Keyword দিয়ে ভাষা শনাক্তকরণ (Latin script languages)
    text_lower = text_str.lower()
    
    # Asian / Pacific
    if any(w in text_lower for w in ["kode verifikasi", "jangan bagikan", "rahasia"]): return "#ID" # Indonesian
    if any(w in text_lower for w in ["kod pengesahan", "jangan kongsi"]): return "#MS" # Malay
    if any(w in text_lower for w in ["mã của bạn", "không chia sẻ", "mã xác minh"]): return "#VN" # Vietnamese
    if any(w in text_lower for w in ["ang iyong code", "huwag ibahagi"]): return "#TL" # Tagalog / Filipino
    
    # European / Americas
    if any(w in text_lower for w in ["código", "tu código", "verificación", "no compartas"]): return "#ES" # Spanish
    if any(w in text_lower for w in ["seu código", "código de verificação", "não compartilhe"]): return "#PT" # Portuguese
    if any(w in text_lower for w in ["code secret", "ne partagez pas", "votre code"]): return "#FR" # French
    if any(w in text_lower for w in ["dein code", "bestätigungscode", "nicht teilen"]): return "#DE" # German
    if any(w in text_lower for w in ["il tuo codice", "codice di verifica", "non condividere"]): return "#IT" # Italian
    if any(w in text_lower for w in ["twój kod", "nie udostępniaj", "kod weryfikacyjny"]): return "#PL" # Polish
    if any(w in text_lower for w in ["doğrulama kodu", "paylaşmayın", "onay kodu"]): return "#TR" # Turkish
    if any(w in text_lower for w in ["jouw code", "verificatiecode", "niet delen"]): return "#NL" # Dutch
    if any(w in text_lower for w in ["din kod", "verifieringskod", "dela inte"]): return "#SV" # Swedish
    if any(w in text_lower for w in ["bekræftelseskode", "del ikke"]): return "#DA" # Danish
    if any(w in text_lower for w in ["bekreftelseskode", "ikke del"]): return "#NO" # Norwegian
    if any(w in text_lower for w in ["vahvistuskoodi", "älä jaa"]): return "#FI" # Finnish
    if any(w in text_lower for w in ["váš kód", "ověřovací kód", "nesdílejte"]): return "#CS" # Czech
    if any(w in text_lower for w in ["overovací kód", "nezdieľajte"]): return "#SK" # Slovak
    if any(w in text_lower for w in ["ellenőrző kód", "ne oszd meg"]): return "#HU" # Hungarian
    if any(w in text_lower for w in ["codul tău", "codul de verificare", "nu partaja"]): return "#RO" # Romanian
    if any(w in text_lower for w in ["kontrolni kod", "kod za potvrdu", "ne delite"]): return "#HR" # Croatian/Serbian
    if any(w in text_lower for w in ["код за потвърждение", "не споделяйте"]): return "#BG" # Bulgarian
    if any(w in text_lower for w in ["ваш код", "код підтвердження"]): return "#UK" # Ukrainian
    
    # African
    if any(w in text_lower for w in ["msimbo wako", "usishiriki"]): return "#SW" # Swahili
    if any(w in text_lower for w in ["verifikasiekode", "moenie deel nie"]): return "#AF" # Afrikaans
    
    # ৩. উপরের কোনোটি না মিললে ডিফল্ট
    return "#EN"

def parse_chat_id(text):
    text = text.strip()
    if text.startswith("-100") or (text.startswith("-") and text[1:].isdigit()):
        return text
    if "t.me/" in text:
        parts = text.split("/")
        username = parts[-1]
        if username: return "@" + username if not username.startswith("@") else username
    if text.startswith("@"):
        return text
    return "@" + text

def is_admin(user_id):
    return user_id in bot_settings["admins"] or user_id == OWNER_ID

def check_force_join(user_id):
    if not bot_settings["fj_on"] or not bot_settings["fj_channels"]: return True
    if is_admin(user_id): return True
    for ch in bot_settings["fj_channels"]:
        res = api_call("getChatMember", {"chat_id": ch, "user_id": user_id})
        if res.get("ok") and res["result"]["status"] not in ["left", "kicked"]: continue
        else: return False
    return True

def send_force_join_msg(chat_id):
    kb = []
    for ch in bot_settings["fj_channels"]:
        url = f"https://t.me/{ch.replace('@', '')}" if ch.startswith("@") else ch
        kb.append([{"text": f"Join Channel", "icon_custom_emoji_id": "5789428375261023681", "url": url, "style": "primary"}])
    kb.append([{"text": "Check Joined", "icon_custom_emoji_id": "5352694861990501856", "callback_data": "check_fj", "style": "success"}])
    send_message(chat_id, render_body_text(f"{PEM['warn']} <b>Please join our channels to use the bot!</b>"), reply_markup={"inline_keyboard": kb})

def is_user_banned(user_id):
    if is_admin(user_id): return False
    if user_id in user_banned_cache and time.time() - user_banned_cache[user_id]['time'] < 60:
        return user_banned_cache[user_id]['banned']
    banned = False
    if db:
        try:
            doc = db.collection('users').document(str(user_id)).get()
            banned = doc.exists and doc.to_dict().get("banned", False)
        except: pass
    user_banned_cache[user_id] = {'banned': banned, 'time': time.time()}
    return banned

# ==========================================
# Captcha Auto Login & Parsing Core
# ==========================================
def extract_otp_code(text):
    clean_text = re.sub(r'[\u200B-\u200D\uFEFF]', '', str(text))

    # 1. Multi-part OTPs (e.g. 123-456 or 809-761)
    multi_part = re.search(r'(\d{3}[-\s]+\d{3})|(\d{2}[-\s]+\d{2}[-\s]+\d{2})', clean_text)
    if multi_part:
        # হাইফেন (-) থাকলে সেটা রেখে দিবে, কিন্তু স্পেস থাকলে মুছে একসাথে করে দিবে
        return multi_part.group(0).replace(" ", "")

    # 2. Keyword-based extraction
    otp_keywords = ['code', 'is', 'otp', 'pin', 'verification', 'auth', 'কোড', 'رمز', 'your code']
    keywords_pattern = '|'.join(otp_keywords)
    keyword_match = re.search(rf'(?:{keywords_pattern})\s*(?:is|:|-|=)?\s*([a-z0-9]{{4,10}})', clean_text, re.I)
    if keyword_match and keyword_match.group(1).isdigit():
        return keyword_match.group(1)
        
    keyword_match_rev = re.search(rf'([a-z0-9]{{4,10}})\s*(?:is your|is the|কোড)', clean_text, re.I)
    if keyword_match_rev and keyword_match_rev.group(1).isdigit():
        return keyword_match_rev.group(1)

    # 3. Google OTP
    g_match = re.search(r'G-(\d{6})', clean_text, re.IGNORECASE)
    if g_match: return g_match.group(1)

    # 4. Digit sequences fallback
    digit_matches = re.findall(r'(?<!\d)\d{4,8}(?!\d)', clean_text)
    if digit_matches: return digit_matches[0]

    return None

def parse_panel_response(response_text, p_config=None):
    results = []
    p_type = p_config.get("type", "API Panel") if p_config else "API Panel"
    
    n_col_name = p_config.get("num_col_name", "number").lower() if p_config else "number"
    m_col_name = p_config.get("msg_col_name", "message").lower() if p_config else "message"
    n_idx = int(p_config.get("num_col_idx", 1)) - 1 if p_config and p_config.get("num_col_idx") else 1
    m_idx = int(p_config.get("msg_col_idx", 2)) - 1 if p_config and p_config.get("msg_col_idx") else 2

    if p_type == "Auto Captcha Panel":
        try:
            soup = BeautifulSoup(response_text, 'html.parser')
            tables = soup.find_all('table')
            
            for table in tables:
                rows = table.find_all('tr')
                if not rows: continue
                
                # 🌟 Option 1 + Smart HTML Detection: কলামের নাম ও ব্যবহারকারীর দেওয়া সিরিয়াল দিয়ে সঠিক পজিশন বের করা
                final_n_idx = n_idx
                final_m_idx = m_idx
                
                # প্রথম রো (Header) চেক করে কলামের আসল সিরিয়াল মিলিয়ে নেওয়া
                header_cells = rows[0].find_all(['th', 'td'])
                for i, cell in enumerate(header_cells):
                    c_text = cell.get_text(strip=True).lower()
                    if n_col_name in c_text: final_n_idx = i
                    if m_col_name in c_text: final_m_idx = i

                for row in rows:
                    cols = row.find_all(['td', 'th'])
                    
                    # হেডার রো (যেখানে সব th থাকে) সেগুলো থেকে ডাটা নিবে না
                    if all(c.name == 'th' for c in cols): continue
                    
                    if len(cols) > max(final_n_idx, final_m_idx):
                        # HTML টেবিল থেকে টেক্সট বের করা
                        num_text = cols[final_n_idx].get_text(separator=" ", strip=True)
                        msg_text = cols[final_m_idx].get_text(separator=" ", strip=True)
                        
                        clean_num = re.sub(r'\D', '', num_text)
                        
                        # নাম্বারটা আসলেই ৫-১৮ ডিজিটের কিনা তা নিশ্চিত করা (যাতে উল্টাপাল্টা টেক্সট না আসে)
                        if clean_num and 5 <= len(clean_num) <= 18:
                            otp = extract_otp_code(msg_text)
                            if otp and len(msg_text) > 4:
                                results.append({"number": clean_num, "message": msg_text, "otp": otp})
        except Exception as e:
            pass
    else:
        try:
            data = json.loads(response_text)
            temp_results = []
            
            def process_item(item):
                pot_nums_list = []
                pot_msg = None
                values = []
                
                if isinstance(item, dict):
                    # ১. প্রথমে পরিচিত JSON Key (যেমন: num, phone, sms) দিয়ে খোঁজার চেষ্টা
                    lower_keys = {str(k).lower(): v for k, v in item.items()}
                    for k in ["number", "num", "phone", "msisdn", "sender"]:
                        if k in lower_keys:
                            clean_val = re.sub(r'\D', '', str(lower_keys[k]))
                            if 5 <= len(clean_val) <= 18:
                                if clean_val not in pot_nums_list: pot_nums_list.append(clean_val)
                    for k in ["message", "msg", "sms", "content", "text"]:
                        if k in lower_keys:
                            val = str(lower_keys[k])
                            if len(val) > 4:
                                pot_msg = val
                                break
                    values = list(item.values())
                elif isinstance(item, list):
                    values = item

                # ২. যদি Key দিয়ে না পাওয়া যায়, তবে Smart Blind Scan (সব ভ্যালু চেক করবে)
                for v in values:
                    if isinstance(v, (dict, list)) or v is None: continue
                    v_str = str(v).strip()
                    
                    # Number Detection: 7 থেকে 18 ডিজিট
                    clean_v = re.sub(r'\D', '', v_str)
                    if 7 <= len(clean_v) <= 18 and not re.search(r'[a-zA-Z]', v_str):
                        # Date/Time/IP এড়ানোর লজিক
                        if not re.search(r'\d{4}[-/]\d{2}[-/]\d{2}', v_str) and not re.search(r'\d{2}:\d{2}:\d{2}', v_str) and "." not in v_str:
                            if clean_v not in pot_nums_list:
                                pot_nums_list.append(clean_v)
                    
                    # Message Detection: 5 অক্ষরের বেশি এবং শুধু সংখ্যা নয়
                    if len(v_str) > 4 and not v_str.isdigit():
                        if extract_otp_code(v_str):
                            if pot_msg is None or len(v_str) > len(pot_msg):
                                pot_msg = v_str
                                
                # 🌟 ৩. Multiple Numbers Logic (User Priority > Second Number > First Number)
                pot_num = None
                if pot_nums_list:
                    matched_user_num = None
                    for n in pot_nums_list:
                        # চেক করবে ইউজারের অ্যাসাইন করা নাম্বারের তালিকায় এই নাম্বারটি আছে কি না
                        if n in stex_assigned_numbers or any(n in str(key) for key in stex_assigned_numbers.keys()):
                            matched_user_num = n
                            break
                    
                    if matched_user_num:
                        pot_num = matched_user_num
                    elif len(pot_nums_list) >= 2:
                        pot_num = pot_nums_list[1] # ইউজারের কাছে না থাকলে সরাসরি দ্বিতীয় নাম্বারটি নেবে
                    else:
                        pot_num = pot_nums_list[0]
                            
                if pot_num and pot_msg:
                    otp = extract_otp_code(pot_msg)
                    if otp:
                        temp_results.append({"number": pot_num, "message": pot_msg, "otp": otp})
                        
            def traverse_json(node):
                if isinstance(node, list):
                    if len(node) > 0 and not isinstance(node[0], (dict, list)):
                        # It's a flat list representing one record
                        process_item(node)
                    for child in node:
                        if isinstance(child, (dict, list)):
                            traverse_json(child)
                elif isinstance(node, dict):
                    process_item(node)
                    for val in node.values():
                        if isinstance(val, (dict, list)):
                            traverse_json(val)

            traverse_json(data)
            
            # 🌟 ডুপ্লিকেট OTP রিমুভ করার সিস্টেম বন্ধ করা হলো, যাতে সবগুলো OTP বটের কাছে যায়
            results = temp_results
        except: pass
        
    return results

# 🌟 Advanced Automated Background Captcha Solver 🌟
def attempt_auto_login(p, idx):
    login_url = p.get("login_url", "").strip()
    if not login_url.startswith("http"):
        login_url = "http://" + login_url
        
    if not login_url.lower().endswith('/login') and not login_url.lower().endswith('.php'):
        login_url = f"{login_url.rstrip('/')}/login"
        
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'
    })
    
    try:
        res = session.get(login_url, timeout=15)
        soup = BeautifulSoup(res.text, 'html.parser')
        all_text = res.text
        
        # 1. SOLVE CAPTCHA (Exact bot 3.py logic)
        captcha_match = re.search(r'(\d+\s*[\+\-\*]\s*\d+)\s*[=\?:]', all_text)
        if not captcha_match:
            captcha_match = re.search(r'what is\s*(\d+\s*[\+\-\*]\s*\d+)', all_text, re.I)
        if not captcha_match:
            elements = soup.find_all(["label", "div", "span", "p", "strong"])
            for el in elements:
                txt = el.get_text(separator=" ", strip=True)
                if any(op in txt for op in ["+", "-", "*"]):
                    m = re.search(r'(\d+\s*[\+\-\*]\s*\d+)', txt)
                    if m:
                        captcha_match = m
                        break
                        
        captcha_text = captcha_match.group(1) if captcha_match else "0 + 0"
        answer = "0"
        m2 = re.search(r'(\d+)\s*([\+\-\*])\s*(\d+)', captcha_text)
        if m2:
            a, op, b = int(m2.group(1)), m2.group(2), int(m2.group(3))
            if op == '+': answer = str(a + b)
            elif op == '-': answer = str(a - b)
            elif op == '*': answer = str(a * b)

        # 2. FIND FORM
        form = soup.find("form")
        if not form:
            p["login_status"] = "❌ No login form found"
            return False
            
        action = form.get("action")
        from urllib.parse import urljoin
        post_url = urljoin(login_url, action) if action else login_url

        form_data = {}
        for hidden in form.find_all("input", type="hidden"):
            name = hidden.get("name")
            if name: form_data[name] = hidden.get("value") or ""
        
        user_input = form.find("input", {"name": re.compile(r"user|email|id", re.I)}) or \
                     form.find("input", {"type": "text", "placeholder": re.compile(r"user|email", re.I)}) or \
                     form.find("input", {"type": "text"})
                     
        pass_input = form.find("input", {"name": re.compile(r"pass", re.I)}) or \
                     form.find("input", {"type": "password"})
                     
        captcha_input = form.find("input", {"placeholder": re.compile(r"answer|ans|code|verification|value|captcha", re.I)}) or \
                        form.find("input", {"name": re.compile(r"ans|captcha|ver|code", re.I)})
        
        user_field = user_input.get("name") if user_input else "username"
        pass_field = pass_input.get("name") if pass_input else "password"
        captcha_field = captcha_input.get("name") if captcha_input else "answer"

        form_data[user_field] = p.get("username", "")
        form_data[pass_field] = p.get("password", "")
        if captcha_field:
            form_data[captcha_field] = answer

        # 3. SUBMIT
        login_req = session.post(post_url, data=form_data, allow_redirects=True, timeout=15)
        
        # 4. VERIFY (Exact bot 3.py check logic)
        msg_link = p.get("msg_link", "").strip()
        if not msg_link.startswith("http") and msg_link != "":
            msg_link = "http://" + msg_link
            
        check_url = msg_link if msg_link else f"{login_url.split('/login')[0]}/client/SMSCDRStats"
        
        check_res = session.get(check_url, timeout=10)
        
        if 'logout' in login_req.text.lower() or 'logout' in check_res.text.lower() or 'sms reports' in check_res.text.lower() or 'dashboard' in check_res.text.lower() or 'cdrs' in check_res.text.lower():
            panel_sessions[idx] = session
            p["login_status"] = "✅ Active & Fetching"
            return True
        else:
            # এখানে ফেইল হলে অংক কী পেয়েছিল তা দেখা যাবে
            p["login_status"] = f"❌ Login Failed (Math: {captcha_text} = {answer})"
            return False
            
    except Exception as e:
        p["login_status"] = f"❌ Error: {str(e)[:20]}"
        
    return False

def panel_monitor_thread():
    global processed_otps, recent_traffic, panel_sessions
    while True:
        try:
            for idx, p in enumerate(bot_settings.get("panels", [])):
                if p.get("status") == "ON":
                    
                    if p.get("type") == "Auto Captcha Panel":
                        sess = panel_sessions.get(idx)
                        
                        if not sess:
                            now = time.time()
                            if now - p.get("last_login_attempt", 0) < 30: 
                                continue 
                            p["last_login_attempt"] = now
                            
                            success = attempt_auto_login(p, idx)
                            save_db() # Save login status text to show in settings
                            if not success:
                                continue 
                            sess = panel_sessions.get(idx)
                            
                        try:
                            # 🌟 auto sessions with sAjaxSource and Fallback HTML Parser
                            parsed_data, res_text = fetch_cpt_panel_cdrs(p, sess, p["msg_link"])
                            p["login_status"] = "✅ Active & Fetching"
                        except Exception as e:
                            p["login_status"] = "❌ Session Expired (Retrying...)"
                            del panel_sessions[idx]
                            save_db()
                            continue

                    elif p.get("api_url") or p.get("full_api_url"): 
                        full_url = p.get("full_api_url", "").strip()
                        url = p.get("api_url", "").strip()
                        token = p.get("token", "").strip()
                        if not full_url and not url: continue
                        
                        urls_to_try = []
                        if full_url:
                            urls_to_try.append(full_url)
                        else:
                            if "{token}" in url or "{key}" in url:
                                urls_to_try.append(url.replace("{token}", token).replace("{key}", token))
                            elif "token=" in url or "key=" in url:
                                urls_to_try.append(url)
                            else:
                                sep = '&' if '?' in url else '?'
                                urls_to_try.append(f"{url}{sep}token={token}")
                                urls_to_try.append(f"{url}{sep}key={token}&start=0")
                                urls_to_try.append(f"{url}{sep}key={token}")
                            
                        parsed_data = []
                        # 🌟 Browser Bypass (403 Forbidden Fix)
                        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
                        for try_url in urls_to_try:
                            try:
                                res = requests.get(try_url, headers=headers, timeout=10)
                                parsed_data = parse_panel_response(res.text, p)
                                if parsed_data:
                                    if not full_url and try_url != url and token:
                                        p["api_url"] = try_url.replace(token, "{token}")
                                        save_db()
                                    break
                            except: continue
                        if not parsed_data: continue
                    else:
                        continue
                    
                    if p.get("type") != "Auto Captcha Panel":
                        limit = p.get("records", 0)
                        if limit > 0: 
                            # 🌟 Fix: লিমিট থাকলে শুধু প্রথম থেকে না নিয়ে, শেষ থেকেও ডাটা নিবে যাতে নতুন ওটিপি মিস না হয়
                            parsed_data = parsed_data[:limit] + parsed_data[-limit:] if len(parsed_data) > limit else parsed_data
                        else:
                            # 🌟 API Panel Lag Fix: বিশাল ডেটা আসলে লিমিট করে দেবে যেন বট হ্যাং না হয়
                            if len(parsed_data) > 300:
                                parsed_data = parsed_data[:150] + parsed_data[-150:]
                    
                    # 🌟 FIX: প্যানেলের একই লিস্টে কয়টি ডুপ্লিকেট OTP আছে তা কাউন্ট করার লজিক
                    current_batch_counts = {}

                    for item in parsed_data:
                        num = item["number"]
                        otp = item["otp"]
                        msg_text = item["message"]
                        
                        # ডুপ্লিকেট OTP-কে ইউনিক হিসেবে চিহ্নিত করা
                        base_id = f"{num}_{otp}"
                        current_batch_counts[base_id] = current_batch_counts.get(base_id, 0) + 1
                        
                        if current_batch_counts[base_id] == 1:
                            unique_id = base_id
                        else:
                            unique_id = f"{base_id}_{current_batch_counts[base_id]}"
                        
                        if unique_id not in processed_otps:
                            processed_otps.add(unique_id)
                            # 🌟 মেমোরি লিমিট ৫০০০ থেকে ৫০,০০০ করা হলো যেন পুরনো ওটিপি আবার প্রসেস না হয়
                            if len(processed_otps) > 50000: processed_otps.clear()
                                 
                            char, iso = get_flag_and_code(num)
                            app_full_name, prem_app_html = get_service_info_html(p.get("name", "Panel"), msg_text, num=num)
                            current_time = time.time()
                            
                            recent_traffic = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                            recent_traffic.append({
                                "service": app_full_name,
                                "iso": iso,
                                "flag": char,
                                "number": num,
                                "time": current_time
                            })
                            # 🌟 শুধু লোকাল ফাইলে সেভ করবে, Firestore এ অহেতুক Write করবে না!
                            save_local_db()
                                 
                            # নতুন OTP Group Forwarding System
                            # 🌟 শুধু লোকাল ফাইলে সেভ করবে, Firestore এ অহেতুক Write করবে না!
                            save_local_db()
                                 
                            owners = []
                            clean_api_num = str(num).replace("+", "").replace(" ", "").replace("-", "").strip()
                            
                            # 🌟 ALGORITHM FIX: সরাসরি Active Sessions থেকে মালিক খোঁজা 
                            for uid, session_data in list(user_active_sessions.items()):
                                for act_num in session_data.get("nums", []):
                                    act_clean = str(act_num).replace("+", "").replace(" ", "").replace("-", "").strip()
                                    if act_clean == clean_api_num or (len(act_clean) >= 8 and act_clean.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(act_clean[-8:])):
                                        owners.append(uid)
                                        break
                                        
                            # ব্যাকআপ হিসেবে StexSMS-তে চেক করা 
                            if not owners:
                                for stex_n, n_owner in stex_assigned_numbers.items():
                                    clean_stex = str(stex_n).replace("+", "").replace(" ", "").replace("-", "").strip()
                                    if clean_stex == clean_api_num or (len(clean_stex) >= 8 and clean_stex.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(clean_stex[-8:])):
                                        owners.append(n_owner)
                                        
                            owners = list(set(owners)) 
                            for owner_id in owners:
                                display_num = f"+{num}" if not str(num).startswith("+") else str(num)
                                
                                # রিওয়ার্ড যোগ করার লজিক
                                reward = float(assigned_number_rates.get(num, bot_settings.get("otp_reward", 0.0)))
                                if reward > 0:
                                    update_balance(owner_id, reward)
                                    
                                u_data = get_user(owner_id)
                                current_bal = u_data.get('balance', 0.0)
                                
                                inbox_msg = build_inbox_otp_msg(display_num, otp, msg_text, reward, current_bal, prem_app_html, app_full_name)
                                
                                inbox_kb = [[{"text": f"{otp}", "copy_text": {"text": otp}, "style": "success"}]]
                                
                                # 🌟 FAST DELIVERY: আগে ইনবক্সে মেসেজ যাবে (জিরো ল্যাগ)
                                threading.Thread(target=send_message, args=(owner_id, inbox_msg), kwargs={"reply_markup": {"inline_keyboard": inbox_kb}}).start()
                                
                                if db:
                                    try: 
                                        lb_add(owner_id)
                                        db.collection('users').document(str(owner_id)).update({"total_otps": firestore.Increment(1)})
                                        if owner_id in user_cache:
                                            user_cache[owner_id]["total_otps"] = user_cache[owner_id].get("total_otps", 0) + 1
                                    except: pass
                                    
                            # 🌟 ইনবক্সে যাওয়ার পর ব্যাকগ্রাউন্ডে গ্রুপে মেসেজ ফরোয়ার্ড হবে
                            deliver_otp_to_bulk_owners(num, otp, msg_text, prem_app_html, app_full_name, exclude=owners)
                            detected_app_pnl = detect_service(msg_text)
                            app_name_pnl = detected_app_pnl if detected_app_pnl else p.get("name", "Panel")
                            threading.Thread(target=send_otp_to_group, args=(num, otp, msg_text, app_name_pnl)).start()
        except Exception as e:
            pass
        time.sleep(5) 

# ==========================================
# Local User Management
# ==========================================
# 🌟 Local User Cache: বারবার Firestore থেকে Read করা বন্ধ করবে!
class SmartCache(dict):
    def __setitem__(self, key, value): super().__setitem__(str(key), value)
    def __getitem__(self, key): return super().__getitem__(str(key))
    def __contains__(self, key): return super().__contains__(str(key))
    def get(self, key, default=None): return super().get(str(key), default)
    
user_cache = SmartCache()

def get_user(user_id):
    uid_str = str(user_id)
    if uid_str in user_cache: return user_cache[uid_str]
    
    # 🌟 Fix: Database না থাকলেও যেন মেমোরিতে ইউজারের ডাটা সেভ হয়
    if not db: 
        new_user = {"user_id": uid_str, "balance": 0.0, "total_refers": 0, "total_otps": 0, "banned": False, "verified": False}
        user_cache[uid_str] = new_user
        return new_user
    
    doc_ref = db.collection('users').document(uid_str)
    doc = doc_ref.get()
    if doc.exists: 
        data = doc.to_dict()
        if "total_otps" not in data: data["total_otps"] = 0
        if "banned" not in data: data["banned"] = False
        if "verified" not in data: data["verified"] = False
        user_cache[uid_str] = data
        return data
    else:
        new_user = {"user_id": uid_str, "balance": 0.0, "total_refers": 0, "total_otps": 0, "banned": False, "verified": False}
        doc_ref.set(new_user)
        user_cache[uid_str] = new_user
        return new_user

def update_balance(user_id, amount):
    u_data = get_user(user_id)
    u_data["balance"] = u_data.get("balance", 0.0) + float(amount)
    if not db: return
    try:
        doc_ref = db.collection('users').document(str(user_id))
        doc_ref.set({"user_id": str(user_id), "balance": firestore.Increment(float(amount))}, merge=True)
    except: pass

def add_otp_count(user_id):
    uid_str = str(user_id)
    u_data = get_user(uid_str)
    u_data["total_otps"] = u_data.get("total_otps", 0) + 1
    lb_add(uid_str)
    if not db: return
    try:
        db.collection('users').document(uid_str).set({"user_id": uid_str, "total_otps": firestore.Increment(1)}, merge=True)
    except: pass

def add_referral(inviter_id, new_user_id):
    if not db.collection('users').document(str(new_user_id)).get().exists:
        get_user(new_user_id) 
        reward = bot_settings.get("refer_reward", 0.2)
        update_balance(inviter_id, reward)
        db.collection('users').document(str(inviter_id)).update({"total_refers": firestore.Increment(1)})
        if inviter_id in user_cache:
            user_cache[inviter_id]["total_refers"] = user_cache[inviter_id].get("total_refers", 0) + 1
        
        # আপনার দেওয়া নতুন ডিজাইন
        ref_msg = (
            f"{PEM['gift']} <b>New Referral !</b>\n"
            f"------------------\n"
            f"🔥 <b>You Received {reward} TK</b>\n"
            f"------------------\n"
            f"{PEM['user']} <b>From User ID:</b> <code>{new_user_id}</code>"
        )
        send_message(inviter_id, render_body_text(ref_msg))

# ==========================================
# UI Keyboards & Menu Builders
# ==========================================
# ==========================================
# 🏆 DAILY LEADERBOARD SYSTEM (Mini App)
# ==========================================
BD_TZ = timezone(timedelta(hours=6))
LB_WEBAPP_URL = os.environ.get("LB_WEBAPP_URL", "https://mdaminulislam69.github.io/lb/").strip()
LB_SYNC_SECONDS = 20

LB_DEFAULT_CFG = {
    "enabled": True,
    "auto_reward": True,
    "title": "TODAY LEADERBOARD",
    "theme": "dark",
    "mask_names": True,
    "top_n": 10,
    "tiers": [
        {"from": 1, "to": 1, "reward": 0.40, "min": 100},
        {"from": 2, "to": 2, "reward": 0.30, "min": 80},
        {"from": 3, "to": 3, "reward": 0.20, "min": 50},
        {"from": 4, "to": 10, "reward": 0.10, "min": 40}
    ],
    "excluded": [],
    "show_photos": True,
    "show_yday": True,
    "rules": "• Every OTP you receive today counts +1.\n• Reach the minimum OTPs of your rank to win its prize.\n• Prizes are added to your balance automatically when the day ends (12:00 AM, Bangladesh time).\n• The leaderboard resets every day.",
    "salt": ""
}
lb_cfg = json.loads(json.dumps(LB_DEFAULT_CFG))
lb_counts = {}
lb_names = {}
lb_yday = {}
lb_avatars = {}
lb_own_av_time = {}
lb_day = ""
lb_lock = threading.Lock()
lb_flags = {"dirty": True}

def lb_today():
    return datetime.now(BD_TZ).strftime("%Y-%m-%d")

def lb_next_midnight_iso():
    now = datetime.now(BD_TZ)
    nxt = (now + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    return nxt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def lb_hash(uid):
    import hashlib
    return hashlib.sha256((str(lb_cfg.get("salt", "")) + ":" + str(uid)).encode()).hexdigest()[:16]

def lb_mask_name(uid):
    uid = str(uid)
    uname = lb_names.get(uid, "")
    if not lb_cfg.get("mask_names", True):
        return ("@" + uname) if uname else ("user_" + uid)
    if uname:
        if len(uname) <= 4:
            return "@" + uname[:1] + "•••••" + uname[-1:]
        return "@" + uname[:2] + "•••••" + uname[-2:]
    return "user_" + uid[:3] + "•••••" + uid[-3:]

def lb_mask_id(uid):
    uid = str(uid)
    if not lb_cfg.get("mask_names", True):
        return uid
    if len(uid) > 6:
        return uid[:3] + "•••••" + uid[-3:]
    return uid

def lb_initial(uid):
    u = lb_names.get(str(uid), "")
    return u[:1].upper() if u else "U"

def lb_fetch_avatar(uid):
    import base64
    try:
        res = api_call("getUserProfilePhotos", {"user_id": int(uid), "limit": 1})
        photos = (res.get("result") or {}).get("photos") or []
        if not photos:
            return ""
        sizes = photos[0]
        pick = sizes[0]
        for sz in sizes:
            if sz.get("width", 0) >= 100:
                pick = sz
                break
        f = api_call("getFile", {"file_id": pick["file_id"]})
        path = (f.get("result") or {}).get("file_path")
        if not path:
            return ""
        url = BASE_URL.replace("api.telegram.org/bot", "api.telegram.org/file/bot", 1) + "/" + path
        r = requests.get(url, timeout=15)
        if r.status_code != 200 or len(r.content) > 16000:
            return ""
        return "data:image/jpeg;base64," + base64.b64encode(r.content).decode()
    except Exception:
        return ""

def lb_ensure_avatars(uids, max_new=8):
    now = time.time()
    fetched = 0
    for u in uids:
        a = lb_avatars.get(u)
        ttl = 21600 if (a and a["uri"]) else 3600
        if a and now - a["t"] < ttl:
            continue
        if fetched >= max_new:
            break
        lb_avatars[u] = {"uri": lb_fetch_avatar(u), "t": now}
        fetched += 1

def lb_push_avatars(uids):
    import hashlib
    m = {}
    total = 0
    for u in uids:
        a = lb_avatars.get(u)
        if a and a["uri"]:
            if total + len(a["uri"]) > 850000:
                break
            m[lb_hash(u)] = a["uri"]
            total += len(a["uri"])
    sig = hashlib.md5(json.dumps(m, sort_keys=True).encode()).hexdigest()[:10]
    if sig != lb_flags.get("av_sig"):
        db.collection('lb_public').document('avatars').set({"v": sig, "m": m})
        lb_flags["av_sig"] = sig
    return lb_flags.get("av_sig", "")

def lb_publish_own_avatar(uid):
    try:
        if not db or not lb_cfg.get("show_photos", True):
            return
        uid = str(uid)
        if time.time() - lb_own_av_time.get(uid, 0) < 21600:
            return
        lb_own_av_time[uid] = time.time()
        uri = lb_fetch_avatar(uid)
        if uri:
            db.collection('lb_public').document('av_' + lb_hash(uid)).set({"u": uri})
    except Exception as e:
        print(f"❌ Leaderboard avatar error: {e}")

def lb_ranking(counts=None):
    if counts is None:
        counts = lb_counts
    ex = set(str(x) for x in lb_cfg.get("excluded", []))
    items = [(u, c) for u, c in list(counts.items()) if c > 0 and u not in ex]
    items.sort(key=lambda x: (-x[1], x[0]))
    return items

def lb_tier_for_rank(rank):
    for t in lb_cfg.get("tiers", []):
        if t["from"] <= rank <= t["to"]:
            return t
    return None

def lb_note_user(msg):
    try:
        uid = str(msg["chat"]["id"])
        uname = (msg.get("from") or {}).get("username") or ""
        if uname and lb_names.get(uid) != uname:
            lb_names[uid] = uname
    except Exception:
        pass

def lb_save_state():
    if not db:
        return
    try:
        db.collection('settings').document('lb_state').set({
            "cfg": lb_cfg,
            "day": lb_day,
            "counts": dict(lb_counts),
            "names": dict(lb_names),
            "yday": lb_yday
        })
    except Exception as e:
        print(f"❌ Leaderboard state save error: {e}")

def lb_push_board():
    if not db:
        return
    ranking = lb_ranking()
    top_n = int(lb_cfg.get("top_n", 10))
    show_photos = bool(lb_cfg.get("show_photos", True))
    top = []
    top_uids = []
    for i, (u, c) in enumerate(ranking[:top_n], start=1):
        top.append({"r": i, "n": lb_mask_name(u), "s": lb_mask_id(u), "c": c, "k": lb_hash(u), "i": lb_initial(u)})
        top_uids.append(u)
    hmap = {}
    for u, c in ranking[:20000]:
        hmap[lb_hash(u)] = c
    order = [lb_hash(u) for u, c in ranking[:200]]
    yday_pub = {}
    yday_uids = []
    if lb_cfg.get("show_yday", True) and lb_yday.get("entries"):
        yday_pub = {"day": lb_yday.get("day", ""), "entries": lb_yday["entries"]}
        yday_uids = list(lb_yday.get("uids", []))[:10]
    av_v = ""
    if show_photos:
        av_uids = []
        for u in top_uids[:30] + yday_uids:
            if u not in av_uids:
                av_uids.append(u)
        lb_ensure_avatars(av_uids)
        av_v = lb_push_avatars(av_uids)
    board = {
        "bday": lb_day,
        "updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "closes_at": lb_next_midnight_iso(),
        "enabled": bool(lb_cfg.get("enabled", True)),
        "title": lb_cfg.get("title", "TODAY LEADERBOARD"),
        "theme": lb_cfg.get("theme", "dark"),
        "salt": lb_cfg.get("salt", ""),
        "tiers": lb_cfg.get("tiers", []),
        "top_n": top_n,
        "top": top,
        "h": hmap,
        "order": order,
        "total": len(ranking),
        "show_photos": show_photos,
        "av_v": av_v,
        "yday": yday_pub,
        "rules": lb_cfg.get("rules", "")
    }
    db.collection('lb_public').document('board').set(board)

def lb_finish_day(day, counts, key=None):
    global lb_yday
    key = key or day
    try:
        if db:
            if db.collection('lb_history').document(key).get().exists:
                return []
        ranking = lb_ranking(counts)
        top_n = int(lb_cfg.get("top_n", 10))
        winners = []
        for i, (uid, cnt) in enumerate(ranking[:top_n], start=1):
            t = lb_tier_for_rank(i)
            if t and cnt >= t["min"] and float(t["reward"]) > 0:
                winners.append({"uid": uid, "rank": i, "count": cnt, "reward": float(t["reward"])})
        yd_entries = []
        yd_uids = []
        for i, (uid, cnt) in enumerate(ranking[:top_n], start=1):
            t = lb_tier_for_rank(i)
            rw = float(t["reward"]) if (t and cnt >= t["min"]) else 0.0
            yd_entries.append({"r": i, "n": lb_mask_name(uid), "s": lb_mask_id(uid), "c": cnt, "k": lb_hash(uid), "i": lb_initial(uid), "rw": rw})
            yd_uids.append(uid)
        if yd_entries:
            lb_yday = {"day": day, "entries": yd_entries, "uids": yd_uids}
            lb_flags["dirty"] = True
        paid = False
        if lb_cfg.get("auto_reward", True):
            for w in winners:
                try:
                    update_balance(w["uid"], w["reward"])
                    send_message(int(w["uid"]), render_body_text(
                        f"🏆 <b>DAILY LEADERBOARD REWARD</b>\n"
                        f"━━━━━━━━━━━━━━━\n"
                        f"📅 Date: <b>{day}</b>\n"
                        f"🥇 Your Rank: <b>#{w['rank']}</b>\n"
                        f"📩 Your OTPs: <b>{w['count']}</b>\n"
                        f"💰 Reward: <b>+{w['reward']:.2f} ৳</b> added to your balance!"
                    ))
                except Exception:
                    pass
            paid = True
        if db:
            db.collection('lb_history').document(key).set({
                "day": day,
                "key": key,
                "paid": paid,
                "total_players": len(ranking),
                "winners": winners,
                "top": [{"uid": u, "count": c} for u, c in ranking[:top_n]],
                "created": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            })
        return winners
    except Exception as e:
        print(f"❌ Leaderboard finish error: {e}")
        return []

def lb_check_rollover():
    global lb_day, lb_counts
    today = lb_today()
    if lb_day == today:
        return
    with lb_lock:
        if lb_day == today:
            return
        old_day = lb_day
        old_counts = lb_counts
        lb_day = today
        lb_counts = {}
    lb_flags["dirty"] = True
    if old_counts:
        threading.Thread(target=lb_finish_day, args=(old_day, old_counts)).start()

def lb_end_day_now():
    global lb_counts
    with lb_lock:
        old_counts = lb_counts
        lb_counts = {}
    lb_flags["dirty"] = True
    key = f"{lb_day}_manual_{datetime.now(BD_TZ).strftime('%H%M%S')}"
    return lb_finish_day(lb_day, old_counts, key=key)

def lb_add(uid):
    try:
        if not lb_cfg.get("enabled", True):
            return
        lb_check_rollover()
        uid = str(uid)
        if uid in [str(x) for x in lb_cfg.get("excluded", [])]:
            return
        with lb_lock:
            lb_counts[uid] = lb_counts.get(uid, 0) + 1
        lb_flags["dirty"] = True
    except Exception as e:
        print(f"❌ Leaderboard count error: {e}")

def lb_load():
    global lb_day, lb_counts, lb_yday
    lb_day = lb_today()
    if db:
        try:
            doc = db.collection('settings').document('lb_state').get()
            if doc.exists:
                st = doc.to_dict() or {}
                saved = st.get("cfg", {}) or {}
                for k in LB_DEFAULT_CFG:
                    if k in saved:
                        lb_cfg[k] = saved[k]
                for k, v in (st.get("names", {}) or {}).items():
                    lb_names[str(k)] = v
                lb_yday = st.get("yday", {}) or {}
                old_counts = {str(k): int(v) for k, v in (st.get("counts", {}) or {}).items()}
                if st.get("day") == lb_day:
                    lb_counts = old_counts
                elif st.get("day") and old_counts:
                    threading.Thread(target=lb_finish_day, args=(st.get("day"), old_counts)).start()
        except Exception as e:
            print(f"❌ Leaderboard load error: {e}")
    if not lb_cfg.get("salt"):
        lb_cfg["salt"] = uuid.uuid4().hex[:12]
    lb_flags["dirty"] = True
    print("🏆 Leaderboard System Loaded!")

def lb_background_thread():
    while True:
        try:
            lb_check_rollover()
            if lb_flags.get("dirty"):
                lb_flags["dirty"] = False
                lb_push_board()
                lb_save_state()
        except Exception as e:
            lb_flags["dirty"] = True
            print(f"❌ Leaderboard sync error: {e}")
        time.sleep(LB_SYNC_SECONDS)

def lb_user_open(chat_id):
    if not lb_cfg.get("enabled", True):
        send_message(chat_id, render_body_text("🏆 <b>Leaderboard is currently closed.</b>\nPlease check back later!"))
        return
    threading.Thread(target=lb_publish_own_avatar, args=(chat_id,)).start()
    kb = {"inline_keyboard": [[{"text": "Open Leaderboard", "icon_custom_emoji_id": "6267091732861555879", "web_app": {"url": LB_WEBAPP_URL}, "style": "primary"}]]}
    send_message(chat_id, render_body_text("🏆 To view today's leaderboard, use the \"Open Leaderboard\" option below."), reply_markup=kb)

def lb_admin_text():
    rows = ""
    for t in lb_cfg.get("tiers", []):
        rk = f"#{t['from']}" if t['from'] == t['to'] else f"#{t['from']}-{t['to']}"
        rows += f"├ Rank {rk}: <b>{float(t['reward']):.2f} ৳</b> (min {t['min']} OTP)\n"
    txt = (
        f"━━━━━━━━━━━━━━━\n《 {PEM['admin']} <b>LEADERBOARD MANAGEMENT</b> 》\n━━━━━━━━━━━━━━━\n"
        f"📅 Day: <b>{lb_day}</b>\n"
        f"👥 Players today: <b>{len(lb_ranking())}</b>\n"
        f"🔝 Board shows: <b>Top {lb_cfg.get('top_n', 10)}</b>\n\n"
        f"<b>Prizes:</b>\n{rows}━━━━━━━━━━━━━━━"
    )
    return render_body_text(txt)

def lb_admin_keyboard():
    c = lb_cfg
    on = c.get("enabled", True)
    ar = c.get("auto_reward", True)
    mk = c.get("mask_names", True)
    return {"inline_keyboard": [
        [{"text": "Leaderboard: ON" if on else "Leaderboard: OFF", "icon_custom_emoji_id": "6267264360482084046" if on else "6267237615720731788", "callback_data": "lbm_toggle", "style": "primary"}],
        [{"text": "Auto Reward: ON" if ar else "Auto Reward: OFF", "icon_custom_emoji_id": "6267264360482084046" if ar else "6267237615720731788", "callback_data": "lbm_auto", "style": "primary"}],
        [{"text": "Edit Prizes", "icon_custom_emoji_id": "6266864696595323855", "callback_data": "lbm_prizes", "style": "success"},
         {"text": f"Top Count: {c.get('top_n', 10)}", "icon_custom_emoji_id": "6265004494719816749", "callback_data": "lbm_topn", "style": "primary"}],
        [{"text": "Page Title", "icon_custom_emoji_id": "6267117038808870117", "callback_data": "lbm_title", "style": "success"},
         {"text": "Theme: " + str(c.get("theme", "dark")).title(), "icon_custom_emoji_id": "6285222151322604164", "callback_data": "lbm_theme", "style": "primary"}],
        [{"text": "Names: Hidden" if mk else "Names: Visible", "icon_custom_emoji_id": "6267186570034419608", "callback_data": "lbm_mask", "style": "success"},
         {"text": f"Excluded: {len(c.get('excluded', []))}", "icon_custom_emoji_id": "6267237615720731788", "callback_data": "lbm_ex", "style": "primary"}],
        [{"text": "Photos: ON" if c.get("show_photos", True) else "Photos: OFF", "icon_custom_emoji_id": "6267186570034419608", "callback_data": "lbm_photos", "style": "success"},
         {"text": "Yesterday: ON" if c.get("show_yday", True) else "Yesterday: OFF", "icon_custom_emoji_id": "6264510702329797113", "callback_data": "lbm_yday", "style": "primary"}],
        [{"text": "Rules Text", "icon_custom_emoji_id": "6266818250818983044", "callback_data": "lbm_rules", "style": "success"}],
        [{"text": "Today's Board", "icon_custom_emoji_id": "6206343625232619150", "callback_data": "lbm_view", "style": "success"},
         {"text": "History", "icon_custom_emoji_id": "6266827283135207188", "callback_data": "lbm_hist", "style": "primary"}],
        [{"text": "End Day Now", "icon_custom_emoji_id": "6267091732861555879", "callback_data": "lbm_endday", "style": "danger"}],
        [{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]
    ]}

def lb_back_kb(target="lbm_menu"):
    return {"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": target, "style": "danger"}]]}

def lb_admin_menu(chat_id):
    send_message(chat_id, lb_admin_text(), reply_markup=lb_admin_keyboard())

def lb_handle_callback(chat_id, msg_id, data, call):
    if not is_admin(chat_id):
        return
    c = lb_cfg

    def show():
        edit_message(chat_id, msg_id, lb_admin_text(), reply_markup=lb_admin_keyboard())

    if data == "lbm_menu":
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]
        show()

    elif data == "lbm_toggle":
        c["enabled"] = not c.get("enabled", True)
        lb_flags["dirty"] = True
        show()

    elif data == "lbm_auto":
        c["auto_reward"] = not c.get("auto_reward", True)
        lb_flags["dirty"] = True
        show()

    elif data == "lbm_theme":
        c["theme"] = "light" if c.get("theme", "dark") == "dark" else "dark"
        lb_flags["dirty"] = True
        show()

    elif data == "lbm_mask":
        c["mask_names"] = not c.get("mask_names", True)
        lb_flags["dirty"] = True
        show()

    elif data == "lbm_photos":
        c["show_photos"] = not c.get("show_photos", True)
        lb_flags["dirty"] = True
        show()

    elif data == "lbm_yday":
        c["show_yday"] = not c.get("show_yday", True)
        lb_flags["dirty"] = True
        show()

    elif data == "lbm_rules":
        user_states[chat_id] = "wait_for_lb_rules"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new <b>rules text</b> shown in the page's \"?\" button (max 800 characters). You can use many lines.\n\nNow:\n" + html.escape(str(c.get("rules", "")))), reply_markup=lb_back_kb())

    elif data == "lbm_prizes":
        kb = []
        for i, t in enumerate(c.get("tiers", [])):
            rk = f"Rank {t['from']}" if t['from'] == t['to'] else f"Rank {t['from']}-{t['to']}"
            kb.append([{"text": f"{rk}: {float(t['reward']):.2f} ৳ / {t['min']}+ OTP", "icon_custom_emoji_id": "6266864696595323855", "callback_data": f"lbm_tier_{i}", "style": "primary"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "lbm_menu", "style": "danger"}])
        edit_message(chat_id, msg_id, render_body_text("🎁 <b>Edit Prizes</b>\n\nSelect a rank to change its reward and minimum OTP:"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("lbm_tier_"):
        idx = int(data.split("_")[2])
        user_states[chat_id] = "wait_for_lb_tier"
        temp_data[chat_id] = {"msg_id": msg_id, "tier": idx}
        t = c["tiers"][idx]
        edit_message(chat_id, msg_id, render_body_text(f"📝 Send <b>reward</b> and <b>minimum OTP</b> in one message.\n\nExample: <code>0.40 100</code>\n\nNow: {float(t['reward']):.2f} ৳ / {t['min']} OTP"), reply_markup=lb_back_kb("lbm_prizes"))

    elif data == "lbm_topn":
        user_states[chat_id] = "wait_for_lb_topn"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 How many users should the board show? Send a number from 4 to 50:"), reply_markup=lb_back_kb())

    elif data == "lbm_title":
        user_states[chat_id] = "wait_for_lb_title"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new page title (max 40 characters):"), reply_markup=lb_back_kb())

    elif data == "lbm_ex":
        user_states[chat_id] = "wait_for_lb_ex"
        temp_data[chat_id] = {"msg_id": msg_id}
        ex = c.get("excluded", [])
        ex_txt = "\n".join([f"• <code>{x}</code>" for x in ex]) if ex else "<i>No one is excluded.</i>"
        edit_message(chat_id, msg_id, render_body_text(f"🚫 <b>Excluded Users</b>\n\n{ex_txt}\n\nSend a User ID to exclude it. Send the same ID again to include it back:"), reply_markup=lb_back_kb())

    elif data == "lbm_view":
        ranking = lb_ranking()
        top_n = int(c.get("top_n", 10))
        lines = ""
        for i, (u, cnt) in enumerate(ranking[:top_n], start=1):
            t = lb_tier_for_rank(i)
            mark = "✅" if (t and cnt >= t["min"]) else "⏳"
            lines += f"{i}. <a href='tg://user?id={u}'>{u}</a> ➔ <b>{cnt}</b> OTP {mark}\n"
        if not lines:
            lines = "<i>No OTP yet today.</i>\n"
        edit_message(chat_id, msg_id, render_body_text(f"📊 <b>Today's Board ({lb_day})</b>\n\n{lines}"), reply_markup=lb_back_kb())

    elif data == "lbm_hist":
        lines = ""
        try:
            if db:
                docs = db.collection('lb_history').order_by('day', direction="DESCENDING").limit(5).stream()
                for d in docs:
                    x = d.to_dict() or {}
                    ws = x.get("winners", [])
                    total_paid = sum(float(w.get("reward", 0)) for w in ws)
                    first = ws[0] if ws else None
                    first_txt = f" | #1: {first['uid']} ({first['count']} OTP)" if first else ""
                    paid_txt = "paid" if x.get("paid") else "not paid"
                    lines += f"📅 <b>{x.get('key', d.id)}</b>\n└ Winners: {len(ws)} | {total_paid:.2f} ৳ ({paid_txt}){first_txt}\n\n"
        except Exception as e:
            lines = f"❌ Error: {e}"
        if not lines:
            lines = "<i>No history yet.</i>"
        edit_message(chat_id, msg_id, render_body_text(f"📜 <b>Last 5 Days</b>\n\n{lines}"), reply_markup=lb_back_kb())

    elif data == "lbm_endday":
        kb = {"inline_keyboard": [
            [{"text": "Yes, End Day Now", "icon_custom_emoji_id": "6266827283135207188", "callback_data": "lbm_endday_yes", "style": "danger"}],
            [{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "lbm_menu", "style": "primary"}]
        ]}
        edit_message(chat_id, msg_id, render_body_text("⚠️ <b>End today's leaderboard now?</b>\n\nRewards will be paid (if Auto Reward is ON) and all counters reset to zero."), reply_markup=kb)

    elif data == "lbm_endday_yes":
        winners = lb_end_day_now()
        total = sum(w["reward"] for w in winners)
        edit_message(chat_id, msg_id, render_body_text(f"✅ <b>Day ended.</b>\nWinners: <b>{len(winners)}</b>\nTotal reward: <b>{total:.2f} ৳</b>"), reply_markup=lb_back_kb())

def lb_handle_text(chat_id, text, msg):
    state = user_states.get(chat_id, "")
    data = temp_data.get(chat_id, {})
    mid = data.get("msg_id")
    try:
        if state == "wait_for_lb_tier":
            parts = text.replace(",", " ").split()
            reward = float(parts[0])
            minimum = int(parts[1])
            if reward < 0 or minimum < 1:
                raise ValueError("bad")
            idx = data["tier"]
            lb_cfg["tiers"][idx]["reward"] = round(reward, 2)
            lb_cfg["tiers"][idx]["min"] = minimum
        elif state == "wait_for_lb_topn":
            n = int(text.strip())
            if n < 4 or n > 50:
                raise ValueError("bad")
            lb_cfg["top_n"] = n
            lb_cfg["tiers"][-1]["to"] = n
        elif state == "wait_for_lb_title":
            t = text.strip()
            if not t or len(t) > 40:
                raise ValueError("bad")
            lb_cfg["title"] = t
        elif state == "wait_for_lb_rules":
            t = text.strip()
            if not t or len(t) > 800:
                raise ValueError("bad")
            lb_cfg["rules"] = t
        elif state == "wait_for_lb_ex":
            uid = text.strip()
            if not uid.isdigit():
                raise ValueError("bad")
            ex = [str(x) for x in lb_cfg.get("excluded", [])]
            if uid in ex:
                ex.remove(uid)
            else:
                ex.append(uid)
                with lb_lock:
                    if uid in lb_counts:
                        del lb_counts[uid]
            lb_cfg["excluded"] = ex
        else:
            return
    except Exception:
        send_message(chat_id, render_body_text("❌ Invalid input! Please try again."), reply_markup=lb_back_kb())
        return
    if chat_id in user_states: del user_states[chat_id]
    if chat_id in temp_data: del temp_data[chat_id]
    lb_flags["dirty"] = True
    try: delete_message(chat_id, msg["message_id"])
    except Exception: pass
    if mid:
        edit_message(chat_id, mid, lb_admin_text(), reply_markup=lb_admin_keyboard())
    else:
        lb_admin_menu(chat_id)

def resolve_upload_country(service, country):
    """আপলোডের দেশ যদি ওই সার্ভিসে প্যানেল (Stex/Voltx/Zenex) রেঞ্জে আগে থেকেই থাকে, তাহলে 'ITALY 2' নাম দেবে।"""
    service_u = str(service).upper().strip()
    country_u = str(country).upper().strip()
    panel_countries = set()
    for key in ("stex_services", "voltx_services", "zenex_services"):
        for s_name, c_dict in bot_settings.get(key, {}).items():
            if str(s_name).upper() == service_u:
                for c_name in c_dict.keys():
                    panel_countries.add(str(c_name).upper().strip())
    if country_u in panel_countries:
        n = 2
        while f"{country_u} {n}" in panel_countries:
            n += 1
        return f"{country_u} {n}"
    return country_u

# ==========================================
# 📦 BULK NUMBER SYSTEM
# Admin-controlled access · TXT file delivery · OTPs keep arriving for 30 days
# ==========================================
BULK_ASSIGNMENT_TTL_SECONDS = 30 * 24 * 3600   # bulk numbers keep receiving OTPs for 30 days
BULK_COOLDOWN_SECONDS = 20
BULK_PUBLIC_NAME = re.sub(r"[^A-Za-z0-9_ -]", "", str(BOT_USERNAME)).strip() or "Numbers"
bulk_cooldowns = {}
bulk_request_lock = threading.RLock()        # serialises quota / cooldown / reservation per request
number_assignment_lock = threading.RLock()   # serialises number pick + reserve
_bulk_suffix = {"built": False, "map": {}}   # last-8-digit index for fuzzy OTP matching

def log_admin_action(admin_id, action, target=""):
    try:
        print(f"🛡 ADMIN {admin_id}: {action} {target}")
    except Exception:
        pass

def _dhaka_today():
    return (datetime.now(timezone.utc) + timedelta(hours=6)).date()

def _bulk_clean(value):
    return re.sub(r"\D", "", str(value or ""))

def _bulk_filename(count):
    return re.sub(r"[^A-Za-z0-9_-]", "_", f"{BULK_PUBLIC_NAME}_{count}") + ".txt"

def _bulk_index_rebuild():          # call with bulk_owner_lock held
    m = {}
    for clean in bulk_number_owners:
        if len(clean) >= 8:
            m.setdefault(clean[-8:], set()).add(clean)
    _bulk_suffix["map"] = m
    _bulk_suffix["built"] = True

def register_bulk_owner(number, user_id, rate, ttl=BULK_ASSIGNMENT_TTL_SECONDS):
    clean = _bulk_clean(number)
    if not clean or user_id is None:
        return
    with bulk_owner_lock:
        bulk_number_owners.setdefault(clean, {})[str(int(user_id))] = {
            "exp": time.time() + ttl, "rate": float(rate or 0.0)
        }
        if _bulk_suffix["built"] and len(clean) >= 8:
            _bulk_suffix["map"].setdefault(clean[-8:], set()).add(clean)

def get_bulk_owners(number):
    """Return [(user_id, rate), ...] for every user whose bulk assignment of this number is still valid."""
    clean = _bulk_clean(number)
    if not clean:
        return []
    now = time.time()
    with bulk_owner_lock:
        if not bulk_number_owners:
            return []
        if not _bulk_suffix["built"]:
            _bulk_index_rebuild()
        keys = [clean] if clean in bulk_number_owners else []
        if not keys and len(clean) >= 8:
            keys = [k for k in _bulk_suffix["map"].get(clean[-8:], ())
                    if k in bulk_number_owners and (k.endswith(clean) or clean.endswith(k))]
        out = {}
        for k in keys:
            for uid_s, meta in bulk_number_owners.get(k, {}).items():
                try:
                    if now < float((meta or {}).get("exp", 0) or 0):
                        out[int(uid_s)] = float((meta or {}).get("rate", 0) or 0)
                except (TypeError, ValueError):
                    continue
        return list(out.items())

def cleanup_expired_bulk_owners():
    now = time.time()
    removed = 0
    with bulk_owner_lock:
        for clean in list(bulk_number_owners.keys()):
            per = bulk_number_owners.get(clean) or {}
            for uid_s in list(per.keys()):
                try:
                    alive = now < float((per[uid_s] or {}).get("exp", 0) or 0)
                except (TypeError, ValueError):
                    alive = False
                if not alive:
                    per.pop(uid_s, None)
                    removed += 1
            if not per:
                bulk_number_owners.pop(clean, None)
        if removed:
            _bulk_suffix["built"] = False
    if removed:
        save_local_db()
    return removed

def bulk_cleanup_thread():
    while True:
        time.sleep(3600)
        try:
            cleanup_expired_bulk_owners()
        except Exception as e:
            print(f"Bulk cleanup error: {e}")

def deliver_otp_to_bulk_owners(num, otp, msg_text, prem_app_html, app_full_name, exclude=None):
    """Send the OTP to every bulk owner of this number and credit their balance.
    `exclude` = users that the normal delivery path already served (no double reward)."""
    try:
        owners = get_bulk_owners(num)
        if not owners:
            return
        skip = set()
        if exclude is not None:
            for e in (exclude if isinstance(exclude, (list, tuple, set)) else [exclude]):
                try:
                    skip.add(int(e))
                except (TypeError, ValueError):
                    pass
        clean = _bulk_clean(num)
        display_num = f"+{clean}"
        for uid, rate in owners:
            if uid in skip:
                continue
            reward = float(rate or 0.0)
            if reward > 0:
                update_balance(uid, reward)
            current_bal = get_user(uid).get("balance", 0.0)
            inbox_msg = build_inbox_otp_msg(display_num, otp, msg_text, reward, current_bal, prem_app_html, app_full_name)
            inbox_kb = [[{"text": f"{otp}", "copy_text": {"text": str(otp)}, "style": "success"}]]
            threading.Thread(target=send_message, args=(uid, inbox_msg),
                             kwargs={"reply_markup": {"inline_keyboard": inbox_kb}}, daemon=True).start()
            add_otp_count(uid)
    except Exception as e:
        print(f"⚠️ Bulk OTP delivery error: {e}")

def is_bulk_allowed(user_id):
    try:
        return str(int(user_id)) in (bot_settings.get("bulk_users") or {})
    except (TypeError, ValueError):
        return False

def get_bulk_limit(user_id):
    try:
        info = (bot_settings.get("bulk_users") or {}).get(str(int(user_id))) or {}
        return max(0, int(info.get("limit", 0)))
    except (TypeError, ValueError):
        return 0

def get_bulk_file_limit(user_id, b_id):
    try:
        info = (bot_settings.get("bulk_users") or {}).get(str(int(user_id))) or {}
        v = int((info.get("file_limits") or {}).get(b_id, 0) or 0)
        return v if v > 0 else get_bulk_limit(user_id)
    except (TypeError, ValueError):
        return get_bulk_limit(user_id)

def bulk_public_name(b=None):
    return BULK_PUBLIC_NAME

def batch_label(b):
    return str(b.get("filename") or "File")

def _batch_rate(b):
    return b.get("rate", bot_settings.get("otp_reward", 0.0))

def bulk_daily_status(user_id):
    info = (bot_settings.get("bulk_users") or {}).get(str(int(user_id))) or {}
    today = _dhaka_today().isoformat()
    if info.get("day") != today:
        info["day"] = today
        info["taken"] = 0
    limit = max(0, int(info.get("daily_limit", 0) or 0))
    taken = max(0, int(info.get("taken", 0) or 0))
    return limit, taken, (max(0, limit - taken) if limit else None)

def bulk_allowed_files(user_id):
    try:
        info = (bot_settings.get("bulk_users") or {}).get(str(int(user_id))) or {}
        return list(info.get("files") or [])
    except (TypeError, ValueError):
        return []

def bulk_visible_batches(user_id, service=None, country=None):
    allowed = set(bulk_allowed_files(user_id))
    out = []
    for b_id, b in number_batches.items():
        if not b.get("numbers"):
            continue
        if allowed and b_id not in allowed:
            continue
        if service is not None and b.get("service") != service:
            continue
        if country is not None and b.get("country") != country:
            continue
        out.append((b_id, b))
    return out

def _bulk_service_icon(service):
    for app_key, app_data in bot_settings.get("premium_apps", {}).items():
        if str(service).upper() == app_key or str(service).upper() in app_key or app_key in str(service).upper():
            if "id" in app_data:
                return app_data["id"]
    return "5352694861990501856"

def _bulk_country_btn_text(country, live):
    return f"{country_display_name(country)} ({live})"

def _bulk_daily_line(user_id):
    d_limit, taken, remaining = bulk_daily_status(user_id)
    if not d_limit:
        return ""
    return f"📅 Daily limit: <b>{taken}/{d_limit}</b> used today • <b>{remaining}</b> left\n"

def bulk_home(chat_id):
    limit = get_bulk_limit(chat_id)
    services = sorted({b.get("service") for _, b in bulk_visible_batches(chat_id) if b.get("service")})
    if not services:
        return render_body_text(f"{PEM['no']} No numbers available right now!"), None
    kb = [[{"text": f"{s}", "icon_custom_emoji_id": _bulk_service_icon(s),
            "callback_data": f"bkn_s_{s}", "style": "primary"}] for s in services]
    kb.append([{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])
    txt = render_body_text(
        "📦 <b>BULK NUMBER</b>\n━━━━━━━━━━━━━━━━━━\n"
        f"You get <b>{limit}</b> numbers per request as a <b>.txt file</b>.\n"
        f"{_bulk_daily_line(chat_id)}"
        "OTPs for these numbers arrive here in the bot and your balance is added automatically.\n"
        "━━━━━━━━━━━━━━━━━━\n📌 Select a service:")
    return txt, {"inline_keyboard": kb}

def _send_bulk_file(chat_id, filename, content, caption=""):
    """Retry Telegram document delivery; caller falls back to text if upload fails."""
    for attempt in range(3):
        try:
            r = requests.post(
                f"{BASE_URL}/sendDocument",
                data={"chat_id": chat_id, "caption": caption, "parse_mode": "HTML"},
                files={"document": (filename, content.encode("utf-8"))},
                timeout=60
            )
            if r.ok and r.json().get("ok"):
                return True
        except Exception as e:
            print(f"Bulk sendDocument retry {attempt + 1} for {chat_id}: {e}")
        time.sleep(1 + attempt)
    return False

def assign_bulk_numbers(chat_id, want, batch_id):
    """Pick up to `want` numbers from ONE uploaded file for this user and do all bookkeeping
    (owner registration for 30-day OTP delivery, reward rate, share count, stock removal, stats).
    Caller must hold number_assignment_lock."""
    global total_assigned_stats
    batch = number_batches.get(batch_id)
    want = max(0, int(want))
    if not batch or want == 0:
        return []
    nums = batch.get("numbers") or []
    idxs = [i for i, n in enumerate(nums) if chat_id not in n.get("used_by", ())]
    if not idxs:
        return []
    picked = random.sample(idxs, min(want, len(idxs)))
    share_limit = int(bot_settings.get("num_share", 1) or 1)
    rate = float(batch.get("rate", bot_settings.get("otp_reward", 0.0)) or 0.0)
    fetched = []
    for i in picked:
        n_obj = nums[i]
        num_str = n_obj["num"]
        fetched.append(num_str)
        register_bulk_owner(num_str, chat_id, rate)
        assigned_number_rates[num_str.replace("+", "")] = rate
        n_obj["shares"] = int(n_obj.get("shares", 0)) + 1
        n_obj.setdefault("used_by", []).append(chat_id)
        total_assigned_stats += 1
        if n_obj["shares"] >= share_limit:
            n_obj["to_remove"] = True
            used_numbers_list.append(num_str)
    batch["numbers"] = [n for n in nums if not n.get("to_remove")]
    return fetched

def bulk_access_text():
    users = bot_settings.get("bulk_users") or {}
    lines = [
        "📦 <b>BULK NUMBER ACCESS</b>", "━━━━━━━━━━━━━━━━━━",
        "<i>Only listed users can take numbers in bulk as a .txt file. Tap a user to configure allowed ranges.</i>",
        "━━━━━━━━━━━━━━━━━━"
    ]
    if users:
        for uid, info in list(users.items())[:40]:
            n_files = len((info or {}).get("files") or [])
            rng = f"{n_files} range(s)" if n_files else "all ranges"
            dl = int((info or {}).get("daily_limit", 0) or 0)
            lines.append(f"👤 <code>{uid}</code> — <b>{(info or {}).get('limit', 0)}</b> / request • {'<b>' + str(dl) + '</b>/day' if dl else 'no daily cap'} • {rng}")
        if len(users) > 40:
            lines.append(f"… and {len(users) - 40} more")
    else:
        lines.append("No users added yet.")
    lines.append(f"\n⏳ Number validity: <b>{BULK_ASSIGNMENT_TTL_SECONDS // 86400} days</b>")
    return render_body_text("\n".join(lines))

def bulk_access_keyboard():
    users = bot_settings.get("bulk_users") or {}
    kb = [[{"text": "Add / Edit User", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "bulk_add", "style": "success"}]]
    for uid, info in list(users.items())[:40]:
        n_files = len((info or {}).get("files") or [])
        kb.append([
            {"text": f"{uid} ({(info or {}).get('limit', 0)}) • {n_files or 'all'} ranges", "icon_custom_emoji_id": "5352861489541714456",
             "callback_data": f"bulk_u_{uid}", "style": "primary"},
            {"text": "Remove", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"bulk_del_{uid}", "style": "danger"}
        ])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "user_management", "style": "primary"}])
    return {"inline_keyboard": kb}

def _dl_txt(uid):
    try:
        d_limit, taken, remaining = bulk_daily_status(uid)
    except Exception:
        return "?"
    return "unlimited" if not d_limit else f"{d_limit}/day (used today: {taken}, left: {remaining})"

def bulk_user_text(uid):
    info = (bot_settings.get("bulk_users") or {}).get(str(uid)) or {}
    files = info.get("files") or []
    return render_body_text(
        f"📦 <b>BULK USER</b> <code>{uid}</code>\n━━━━━━━━━━━━━━━━━━\n"
        f"Per request: <b>{info.get('limit', 0)}</b> numbers\n"
        f"Daily limit: <b>{_dl_txt(uid)}</b>\n"
        f"Allowed ranges: <b>{'all uploaded files' if not files else str(len(files)) + ' selected'}</b>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "✅ = this user can take it   ⬜ = not allowed\n"
        "🔢 = numbers this user gets per request from that file (Default = the per-request number above)\n"
        "<i>If nothing is selected the user can take from every uploaded file.</i>")

def bulk_user_keyboard(uid):
    info = (bot_settings.get("bulk_users") or {}).get(str(uid)) or {}
    files = set(info.get("files") or [])
    kb = []
    for b_id, b in number_batches.items():
        mark = "✅" if b_id in files else "⬜"
        flimit = int((info.get("file_limits") or {}).get(b_id, 0) or 0)
        kb.append([
            {"text": f"{mark} {batch_label(b)} | {country_display_name(b.get('country', '?'))} | {_batch_rate(b)} TK",
             "callback_data": f"bulk_t_{uid}_{b_id}", "style": "success" if b_id in files else "primary"},
            {"text": f"🔢 {flimit if flimit else 'Default'}", "callback_data": f"bulk_fl_{uid}_{b_id}", "style": "primary"}
        ])
    kb.insert(0, [
        {"text": "Set Daily Limit", "icon_custom_emoji_id": "5352585194295564660", "callback_data": f"bulk_d_{uid}", "style": "success"},
        {"text": "Reset Today", "icon_custom_emoji_id": "5192812028632274956", "callback_data": f"bulk_r_{uid}", "style": "primary"}
    ])
    kb.append([{"text": "Allow All Ranges", "icon_custom_emoji_id": "5352638632278660622", "callback_data": f"bulk_all_{uid}", "style": "primary"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "bulk_access", "style": "danger"}])
    return {"inline_keyboard": kb}


def get_cancel_kb():
    return {"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "cancel_state", "style": "danger"}]]}

# ==========================================
# 🎛 MAIN MENU BUTTON EDITOR (Admin -> Menu Design -> Main Menu Buttons)
# 🎨 DESIGN SWITCH SYSTEM (Design 1 = পুরনো লুক, Design 2 = নতুন লুক)
# ==========================================
DEFAULT_MAIN_MENU_BTNS = [
    {"key": "Get Number", "text": "Get Number", "icon": "6282996898701775483", "char": "⭐", "style": "success", "visible": True, "admin_only": False, "wide": False},
    {"key": "Bulk Number", "text": "Bulk Number", "icon": "5352862640592949843", "char": "🔢", "style": "primary", "visible": True, "admin_only": False, "wide": False},
    {"key": "Search Number", "text": "Search Number", "icon": "6206446249181189526", "char": "⭐", "style": "primary", "visible": True, "admin_only": False, "wide": False},
    {"key": "Traffic", "text": "Traffic", "icon": "5190806721286657692", "char": "⭐", "style": "primary", "visible": True, "admin_only": False, "wide": False},
    {"key": "2FA Online", "text": "2FA Online", "icon": "5197288647275071607", "char": "⭐", "style": "success", "visible": True, "admin_only": False, "wide": False},
    {"key": "Refer", "text": "Refer", "icon": "6239757001916684461", "char": "⭐", "style": "success", "visible": True, "admin_only": False, "wide": False},
    {"key": "My Profile", "text": "My Profile", "icon": "5244725650526329029", "char": "⭐", "style": "primary", "visible": True, "admin_only": False, "wide": False},
    {"key": "Leaderboard", "text": "Leaderboard", "icon": "6267091732861555879", "char": "⭐", "style": "primary", "visible": True, "admin_only": False, "wide": False},
    {"key": "Support", "text": "Support", "icon": "6039398100408209720", "char": "⭐", "style": "danger", "visible": True, "admin_only": False, "wide": False},
    {"key": "Temp Mail", "text": "Temp Mail", "icon": "6026148577271615272", "char": "📧", "style": "primary", "visible": True, "admin_only": False, "wide": True}
]
DEFAULT_MAIN_MENU_BTNS_D2 = [
    {"key": "Get Number", "text": "𝗚𝗲𝘁 𝗡𝘂𝗺𝗯𝗲𝗿", "icon": "6282996898701775483", "char": "⭐", "style": "primary", "visible": True, "admin_only": False, "wide": True},
    {"key": "Bulk Number", "text": "🔢 𝗕𝘂𝗹𝗸 𝗡𝘂𝗺𝗯𝗲𝗿", "icon": "5352862640592949843", "char": "🔢", "style": "success", "visible": True, "admin_only": False, "wide": False},
    {"key": "Live Feed", "text": "𝗟𝗶𝘃𝗲 𝗙𝗲𝗲𝗱", "icon": "5190806721286657692", "char": "⭐", "style": "primary", "visible": True, "admin_only": False, "wide": False},
    {"key": "Daily Mission", "text": "𝗗𝗮𝗶𝗹𝗬 𝗠𝗶𝗦𝗦𝗶𝗼𝗻", "icon": "5192812028632274956", "char": "🎯", "style": "primary", "visible": True, "admin_only": False, "wide": False},
    {"key": "My OTP", "text": "𝗠𝗬 𝗢𝗧𝗣", "icon": "5353001161878182134", "char": "📩", "style": "success", "visible": True, "admin_only": False, "wide": False},
    {"key": "Profile", "text": "𝗣𝗿𝗼𝗳𝗶𝗹𝗲", "icon": "5940629606540251454", "char": "⭐", "style": "primary", "visible": True, "admin_only": False, "wide": False},
    {"key": "Balance", "text": "𝗕𝗮𝗹𝗮𝗻𝗰𝗲", "icon": "6267068789146260253", "char": "⭐", "style": "success", "visible": True, "admin_only": False, "wide": False},
    {"key": "Support", "text": "𝗦𝘂𝗽𝗽𝗼𝗿𝘁", "icon": "6039398100408209720", "char": "⭐", "style": "success", "visible": True, "admin_only": False, "wide": False},
    {"key": "Search Number", "text": "Search Number", "icon": "6206446249181189526", "char": "⭐", "style": "primary", "visible": False, "admin_only": False, "wide": False},
    {"key": "2FA Online", "text": "2FA Online", "icon": "5197288647275071607", "char": "⭐", "style": "success", "visible": False, "admin_only": False, "wide": False},
    {"key": "Leaderboard", "text": "Leaderboard", "icon": "6267091732861555879", "char": "⭐", "style": "primary", "visible": False, "admin_only": False, "wide": False},
    {"key": "Traffic", "text": "Traffic", "icon": "5190806721286657692", "char": "⭐", "style": "primary", "visible": False, "admin_only": False, "wide": False},
    {"key": "Temp Mail", "text": "𝗧𝗲𝗺𝗽 𝗠𝗮𝗶𝗹", "icon": "6026148577271615272", "char": "📧", "style": "primary", "visible": True, "admin_only": False, "wide": True}
]
MMB_STYLES = ["primary", "success", "danger", "default"]

def active_design():
    return 2 if str(bot_settings.get("ui_design", 1)) == "2" else 1

def mmb_store_key(d=None):
    d = d or active_design()
    return "main_menu_btns_d2" if d == 2 else "main_menu_btns"

def mmb_defaults(d=None):
    d = d or active_design()
    return DEFAULT_MAIN_MENU_BTNS_D2 if d == 2 else DEFAULT_MAIN_MENU_BTNS

def get_main_menu_btns(d=None):
    # সেভ করা লিস্ট ঠিক আছে কি না চেক করে, কোনো বাটন মিসিং থাকলে ডিফল্ট থেকে যোগ করে
    d = d or active_design()
    store = mmb_store_key(d)
    defaults = mmb_defaults(d)
    btns = bot_settings.get(store)
    if not isinstance(btns, list):
        btns = []
    valid_keys = [x["key"] for x in defaults]
    clean = []
    seen = set()
    for b in btns:
        if isinstance(b, dict) and b.get("key") in valid_keys and b["key"] not in seen:
            seen.add(b["key"])
            clean.append(b)
    for x in defaults:
        if x["key"] not in seen:
            clean.append(dict(x))
    # একবারই: Design 2-এর যেসব বাটনের নাম বদলানো হয়নি, সেগুলোতে নতুন বোল্ড নাম বসানো
    if d == 2 and not bot_settings.get("d2_bold_v1"):
        def_text = {x["key"]: x["text"] for x in defaults}
        for b in clean:
            if str(b.get("text", "")).strip() == b["key"] and def_text.get(b["key"]):
                b["text"] = def_text[b["key"]]
        bot_settings["d2_bold_v1"] = True
        bot_settings[store] = clean
        save_db()
    # Always expose Bulk Number in the active main menu, even when an older
    # saved bot_data.json / Firestore menu configuration predates this button.
    bulk_default = next((dict(x) for x in defaults if x.get("key") == "Bulk Number"), None)
    if bulk_default:
        bulk_entry = next((b for b in clean if b.get("key") == "Bulk Number"), None)
        if bulk_entry is None:
            clean.insert(1, bulk_default)
            bulk_entry = clean[1]
        bulk_entry["visible"] = True
        bulk_entry["admin_only"] = False
        if not bulk_entry.get("text"):
            bulk_entry["text"] = bulk_default.get("text", "Bulk Number")
        if not bulk_entry.get("icon"):
            bulk_entry["icon"] = bulk_default.get("icon", "5352862640592949843")
        if not bulk_entry.get("style"):
            bulk_entry["style"] = "success"
        if bulk_entry not in clean:
            clean.append(bulk_entry)
    bot_settings[store] = clean
    return clean

def mmb_resolve(user_id, text):
    # ইউজারের চাপা বাটনের লেখা থেকে আসল কমান্ড বের করে। return: (command_text, status) — status: "ok" / "blocked" / "old"
    if not text:
        return text, "ok"
    t = text.strip()
    if t.lower().replace(" ", "") in {"bulk number", "🔢bulk number", "🔢𝗯𝘂𝗹𝗸𝗻𝘂𝗺𝗯𝗲𝗿"}:
        return "Bulk Number", "ok"
    for b in get_main_menu_btns():
        if t == str(b.get("text", "")).strip() or t == b["key"]:
            if not b.get("visible", True) or (b.get("admin_only", False) and not is_admin(user_id)):
                return b["key"], "blocked"
            return b["key"], "ok"
    # অন্য ডিজাইনের পুরনো বাটন চাপলে নতুন কিবোর্ড পাঠানো হবে
    other = 1 if active_design() == 2 else 2
    for b in get_main_menu_btns(other):
        if t == str(b.get("text", "")).strip() or t == b["key"]:
            return b["key"], "old"
    return text, "ok"

DAILY_MISSION_LEVELS = [
    {"level": 1, "target": 100, "reward": 5.0},
    {"level": 2, "target": 500, "reward": 10.0},
    {"level": 3, "target": 1000, "reward": 30.0},
]

def ensure_daily_mission_state(chat_id):
    u_data = get_user(chat_id)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if u_data.get("mission_day") != today:
        u_data["mission_day"] = today
        u_data["mission_start_otps"] = int(u_data.get("total_otps", 0) or 0)
        u_data["mission_claimed"] = []
        if db:
            try:
                db.collection("users").document(str(chat_id)).set({
                    "mission_day": today,
                    "mission_start_otps": u_data["mission_start_otps"],
                    "mission_claimed": [],
                }, merge=True)
            except Exception as exc:
                print(f"Mission state save error: {exc}")
    return u_data

def daily_mission_progress(chat_id):
    u_data = ensure_daily_mission_state(chat_id)
    start = int(u_data.get("mission_start_otps", 0) or 0)
    total = int(u_data.get("total_otps", 0) or 0)
    return max(0, total - start), u_data

def send_daily_mission(chat_id):
    progress, u_data = daily_mission_progress(chat_id)
    claimed = [int(x) for x in (u_data.get("mission_claimed") or [])]
    lines = ["🎯 <b>DAILY MISSION</b>", "━━━━━━━━━━━━━━━━━━", f"Today's OTP Progress: <b>{progress}</b>"]
    kb = []
    for item in DAILY_MISSION_LEVELS:
        level, target, reward = item["level"], item["target"], item["reward"]
        done = progress >= target
        claimed_label = "✅ Claimed" if level in claimed else ""
        status = claimed_label or ("✅ Completed" if done else f"{max(0, target - progress)} OTP left")
        lines.append(f"Level {level} - {target} OTP - {reward:g} TK — {status}")
        if done and level not in claimed:
            kb.append([{"text": f"Claim Level {level} ({reward:g} TK)", "callback_data": f"dm_claim_{level}", "style": "success"}])
    kb.append([{"text": "Back", "callback_data": "close_msg", "style": "danger"}])
    send_message(chat_id, render_body_text("\n".join(lines)), reply_markup={"inline_keyboard": kb})

def main_menu(user_id):
    admin = is_admin(user_id)
    kb = []
    pending = []
    for b in get_main_menu_btns():
        if not b.get("visible", True):
            continue
        if b.get("admin_only", False) and not admin:
            continue
        if b.get("key") == "Bulk Number" and not is_bulk_allowed(user_id):
            continue  # Bulk Number is shown only to users an admin has granted access
        btn = {"text": b.get("text") or b["key"]}
        if b.get("icon"):
            btn["icon_custom_emoji_id"] = b["icon"]
        if b.get("style") in ["primary", "success", "danger"]:
            btn["style"] = b["style"]
        if b.get("wide", False):
            if pending:
                kb.append(pending)
                pending = []
            kb.append([btn])
        else:
            pending.append(btn)
            if len(pending) == 2:
                kb.append(pending)
                pending = []
    if pending:
        kb.append(pending)
    if admin: 
        kb.append([{"text": "Admin Panel", "icon_custom_emoji_id": "5420155432272438703", "style": "danger"}])
    return {"keyboard": kb, "resize_keyboard": True}

def mmb_list_view():
    btns = get_main_menu_btns()
    kb = []
    for i, b in enumerate(btns):
        label = b.get("text") or b["key"]
        if not b.get("visible", True): label += " (Hidden)"
        elif b.get("admin_only", False): label += " (Admin)"
        btn = {"text": label, "callback_data": f"mmb_edit_{i}"}
        if b.get("icon"): btn["icon_custom_emoji_id"] = b["icon"]
        if b.get("style") in ["primary", "success", "danger"]: btn["style"] = b["style"]
        kb.append([btn])
    kb.append([{"text": "Preview Menu", "icon_custom_emoji_id": "5190645917711114179", "callback_data": "mmb_preview", "style": "success"},
               {"text": "Reset All", "icon_custom_emoji_id": "5192812028632274956", "callback_data": "mmb_reset", "style": "danger"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "menu_design_list", "style": "primary"}])
    txt = render_body_text(f"🎛 <b>Main Menu Buttons (Design {active_design()})</b>\n\nইউজারের মেইন মেনুর যে বাটন এডিট করতে চান সেটাতে চাপ দিন।\n<i>এখানে যা বদলাবেন, সেটা শুধু এখন চালু থাকা Design {active_design()}-এ বসবে। Admin Panel বাটনটি সবসময় অ্যাডমিনদের জন্য থাকবে।</i>")
    return txt, {"inline_keyboard": kb}

def mmb_edit_view(i):
    btns = get_main_menu_btns()
    b = btns[i]
    style = b.get("style", "default") or "default"
    vis = b.get("visible", True)
    adm = b.get("admin_only", False)
    wide = b.get("wide", False)
    emo_html = f'<tg-emoji emoji-id="{b["icon"]}">{b.get("char") or "⭐"}</tg-emoji>' if b.get("icon") else "None"
    txt = (
        f"🎛 <b>Edit Button (Design {active_design()})</b>\n━━━━━━━━━━━━━━━\n"
        f"<b>Name:</b> {html.escape(str(b.get('text') or b['key']))}\n"
        f"<b>Function:</b> {html.escape(b['key'])}\n"
        f"<b>Emoji:</b> {emo_html}\n"
        f"<b>Style:</b> {style}\n"
        f"<b>Visible:</b> {'YES' if vis else 'NO'}\n"
        f"<b>Admin Only:</b> {'YES' if adm else 'NO'}\n"
        f"<b>Full Width:</b> {'YES' if wide else 'NO'}\n━━━━━━━━━━━━━━━"
    )
    kb = [
        [{"text": "Rename Button", "icon_custom_emoji_id": "5395444784611480792", "callback_data": f"mmb_ren_{i}", "style": "primary"}],
        [{"text": "Set Emoji", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"mmb_emo_{i}", "style": "success"},
         {"text": "Remove Emoji", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"mmb_remo_{i}", "style": "danger"}],
        [{"text": f"Style: {style}", "icon_custom_emoji_id": "5190751148704833975", "callback_data": f"mmb_sty_{i}", "style": style if style in ["primary", "success", "danger"] else "primary"},
         {"text": "Visible" if vis else "Hidden", "icon_custom_emoji_id": "5352694861990501856" if vis else "5334807341109908955", "callback_data": f"mmb_vis_{i}", "style": "success" if vis else "danger"}],
        [{"text": f"Admin Only: {'YES' if adm else 'NO'}", "icon_custom_emoji_id": "5420155432272438703", "callback_data": f"mmb_adm_{i}", "style": "primary"},
         {"text": f"Full Width: {'YES' if wide else 'NO'}", "icon_custom_emoji_id": "5352638632278660622", "callback_data": f"mmb_wide_{i}", "style": "primary"}],
        [{"text": "Move Up", "icon_custom_emoji_id": "5420618897898381296", "callback_data": f"mmb_up_{i}", "style": "primary"},
         {"text": "Move Down", "icon_custom_emoji_id": "5420618897898381296", "callback_data": f"mmb_dn_{i}", "style": "primary"}],
        [{"text": "Reset This Button", "icon_custom_emoji_id": "5192812028632274956", "callback_data": f"mmb_rst_{i}", "style": "danger"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "mmb_list", "style": "danger"}]
    ]
    return render_body_text(txt), {"inline_keyboard": kb}

# ---------- DESIGN 2 SCREENS ----------
D2_DEV_URL = "http://t.me/Shahadotxdev"

def d2_emo(eid, char="⭐"):
    return f'<tg-emoji emoji-id="{eid}">{char}</tg-emoji>'

def get_number_header_text(c_msg):
    if active_design() == 2:
        return f"{d2_emo('6267056707403257333', '⭐')} <b>Select Your Service?</b>"
    return render_body_text(c_msg.get("text", f"{PEM['pin']} Select Service"))

def d2_start_text(first_name):
    return (
        f"<b>Welcome! {html.escape(str(first_name))}</b> {d2_emo('6179122444633116924', '🤠')}\n"
        f"We're glad to have you here - enjoy your time with us!"
    )

def d2_country_flag_html(c_name):
    c = re.sub(r'\s+\d+$', '', str(c_name)).strip().upper()
    for code, fdata in bot_settings.get("premium_flags", {}).items():
        iso = str(fdata.get("iso", "")).upper()
        name = str(fdata.get("name", "")).upper()
        short = name.split(",")[0].split("(")[0].strip()
        if c == iso or c == name or c == short or (len(c) > 3 and (c in name or short in c and len(short) > 3)):
            if fdata.get("id"):
                return d2_emo(fdata["id"], fdata.get("char", "🌍"))
            return fdata.get("char", "🌍")
    return "🌍"

def d2_live_feed(chat_id):
    local_srvs = set([b["service"] for b in number_batches.values() if b["numbers"]])
    stex_srvs = set(bot_settings.get("stex_services", {}).keys())
    voltx_srvs = set(bot_settings.get("voltx_services", {}).keys())
    zebrasms_srvs = set(bot_settings.get("zebrasms_services", {}).keys())
    yesms_srvs = set(bot_settings.get("yesms_services", {}).keys())
    slvn_srvs = set(bot_settings.get("slvn_services", {}).keys())
    zenex_srvs = set(bot_settings.get("zenex_services", {}).keys())
    all_services = local_srvs.union(stex_srvs).union(voltx_srvs).union(zebrasms_srvs).union(yesms_srvs).union(slvn_srvs).union(zenex_srvs)

    # টেলিগ্রাম এক মেসেজে সর্বোচ্চ 100টা প্রিমিয়াম ইমোজি নেয়, তাই লম্বা লিস্ট কয়েকটা মেসেজে ভাগ হবে
    now_t = time.time()
    t_recent = [t for t in list(recent_traffic) if now_t - t.get("time", 0) <= 900]
    iso_name_cache = {}
    def t_iso_name(iso):
        if iso not in iso_name_cache:
            iso_name_cache[iso] = str(get_flag_info_html(iso, return_full_name=True)).upper().strip()
        return iso_name_cache[iso]
    lines = [f"{d2_emo('6026239398650056451', '📂')} <b>AVAILABLE NUMBER STOCKS</b>"]
    if not all_services:
        lines.append("")
        lines.append("<i>No numbers available right now.</i>")
    for srv in sorted(all_services):
        local_cnt = {}
        for b in number_batches.values():
            if str(b.get("service", "")).upper() == str(srv).upper():
                cn = b.get("country", "")
                valid = [n for n in b.get("numbers", []) if not n.get("to_remove")]
                if valid:
                    local_cnt[cn] = local_cnt.get(cn, 0) + len(valid)
        # একই দেশ বড়/ছোট হাতের অক্ষরে দুইবার না আসে, তাই UPPER দিয়ে মেলানো
        up_cnt = {}
        for cn, v in local_cnt.items():
            up_cnt[str(cn).upper().strip()] = up_cnt.get(str(cn).upper().strip(), 0) + v
        local_cnt = up_cnt
        countries = set(local_cnt.keys())
        for key in ("stex_services", "voltx_services", "zenex_services"):
            countries |= set(str(c).upper().strip() for c in bot_settings.get(key, {}).get(srv, {}).keys())
        countries = [c for c in countries if c != "XX"]
        # 🌟 শুধু যেসব দেশে গত 15 মিনিটে ট্রাফিক আছে সেগুলো দেখাবে
        hits = {}
        srv_u = str(srv).upper().strip()
        for c in countries:
            base = re.sub(r'\s+\d+$', '', c).strip()
            n = 0
            for t in t_recent:
                tsrv = str(t.get("service", "")).upper().strip()
                if not tsrv or not (tsrv == srv_u or tsrv in srv_u or srv_u in tsrv):
                    continue
                iso = str(t.get("iso", "")).upper()
                if base == iso or base == t_iso_name(iso):
                    n += 1
            if n > 0:
                hits[c] = n
        countries = [c for c in countries if c in hits]
        if not countries:
            continue
        countries.sort(key=lambda c: (-hits.get(c, 0), c))
        countries = countries[:6]  # প্রতি সার্ভিসে সর্বোচ্চ 6টা দেশ (সবচেয়ে বেশি ট্রাফিক)
        app_full_name, prem_app_html = get_service_info_html(srv)
        lines.append("")
        lines.append(f"{prem_app_html} <b>{html.escape(str(srv))}</b>")
        for c in countries:
            stock = str(local_cnt[c]) if local_cnt.get(c) else "Live"
            lines.append(f"• {d2_country_flag_html(c)} {html.escape(str(c).title(), quote=False)} | <b>Stock:</b> {stock}")

    if len(lines) == 1:
        lines.append("")
        lines.append("<i>No live traffic right now. Please check again later.</i>")
    kb = [[{"text": "Leaderboard", "icon_custom_emoji_id": "6267091732861555879", "callback_data": "d2_lb", "style": "primary"},
           {"text": "Live Traffic", "icon_custom_emoji_id": "5190806721286657692", "callback_data": "d2_traffic", "style": "primary"}]]
    chunks = []
    cur, cur_emo, cur_len = [], 0, 0
    for ln in lines:
        r = render_body_text(ln) if ln else ""
        e = len(re.findall(r'<(?:tg-emoji|b|i|u|s|code|pre|a|blockquote)[\s>]', r))
        l = len(re.sub(r'<[^>]+>', '', r)) + 1
        if cur and (cur_emo + e > 90 or cur_len + l > 3500):
            chunks.append("\n".join(cur).strip("\n"))
            cur, cur_emo, cur_len = [], 0, 0
        if not cur and not r:
            continue
        cur.append(r)
        cur_emo += e
        cur_len += l
    if cur:
        chunks.append("\n".join(cur).strip("\n"))
    for i, ch in enumerate(chunks):
        is_last = (i == len(chunks) - 1)
        send_message(chat_id, ch, reply_markup={"inline_keyboard": kb} if is_last else None)

def d2_profile(chat_id, first_name):
    u_data = get_user(chat_id)
    bal = float(u_data.get("balance", 0.0))
    total = u_data.get("total_otps", 0)
    today = lb_counts.get(str(chat_id), 0) if lb_day == lb_today() else 0
    today_earn = today * float(bot_settings.get("otp_reward", 0.0))
    ref_link = f"https://t.me/{str(BOT_USERNAME).replace('@', '')}?start={chat_id}"
    ref_reward = bot_settings.get("refer_reward", 0.2)
    txt = (
        f"{d2_emo('5940629606540251454', '🥷')} <b>PROFILE DETAILS</b>\n\n"
        f"{d2_emo('6269375366972838934', '📛')} <b>Name:</b> {html.escape(str(first_name))}\n"
        f"{d2_emo('5213403875670765022', '💳')} <b>Uid:</b> <code>{chat_id}</code>\n"
        f"{d2_emo('5814557301196984341', '💵')} <b>Balance:</b> {bal:.2f} ৳\n\n"
        f"{d2_emo('6032678155922181525', '📈')} <b>Your Statistics</b>\n\n"
        f"{d2_emo('5413879192267805083', '📅')} Today's OTP: {today}\n"
        f"{d2_emo('5409048419211682843', '💲')} Today's Earn: {today_earn:.3f} ৳\n"
        f"🔥 Lifetime OTP: {total}\n\n"
        f"{d2_emo('6267115986541877538', '🔗')} <b>Your Referral Link:</b>\n{ref_link}\n\n"
        f"{d2_emo('6266887537231402474', '👋')} <i>Share this link with friends! When they join the bot, you will earn {ref_reward} ৳ automatically.</i>"
    )
    kb = [[{"text": "Refer History", "icon_custom_emoji_id": "6239757001916684461", "callback_data": "d2_refhist", "style": "primary"}]]
    send_message(chat_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

D2_METHOD_ICONS = {
    "bkash": ("6084377871265041519", "💗"),
    "nagad": ("6082388335039351641", "🟠"),
    "rocket": ("6084843995475742197", "🟣"),
    "binance": ("6087120955207851591", "🟡")
}

def d2_balance(chat_id):
    bal = float(get_user(chat_id).get("balance", 0.0))
    min_w = bot_settings.get("min_withdraw", 30.0)
    lines = ""
    for m in bot_settings.get("w_methods", []):
        m_clean = str(m).strip()
        icon = d2_emo("5190899075968441286", "💳")
        low = m_clean.lower()
        for k, (eid, ch) in D2_METHOD_ICONS.items():
            if k in low:
                icon = d2_emo(eid, ch)
                break
        else:
            if "bsc" in low or "bep" in low: icon = "🟡"
            elif "sol" in low: icon = "🟢"
        lines += f"{icon} <b>{html.escape(m_clean)}</b> : {min_w} ৳\n"
    txt = (
        f"{d2_emo('6267068789146260253', '💰')} <b>Balance</b>\n\n"
        f"💳 <b>Current Balance:</b> {bal:.2f} ৳\n"
        f"📉 <b>Minimum withdraw</b> {d2_emo('6278237112865133660', '⤵️')}\n"
        f"{lines}\n"
        f"Choose a withdrawal method below:"
    )
    kb = [[{"text": "Withdraw", "icon_custom_emoji_id": "5190576863226933563", "callback_data": "show_withdraw_methods", "style": "primary"},
           {"text": "Status", "icon_custom_emoji_id": "5353032893096567467", "callback_data": "d2_wstatus", "style": "success"}]]
    send_message(chat_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

def d2_support(chat_id):
    txt = (
        "Welcome To Support 🤝\n"
        "We're here to help you-feel free to ask anything!\n"
        "OTP সংক্রান্ত সমস্যার জন্য Support এ ম্যাসেজ করুন।"
    )
    kb = []
    sup_link = bot_settings.get("support_link", "")
    if sup_link:
        kb.append([{"text": "Contact Support", "icon_custom_emoji_id": "6039398100408209720", "url": sup_link, "style": "primary"}])
    kb.append([{"text": "Bot Developer", "icon_custom_emoji_id": "5971831809506282660", "url": D2_DEV_URL, "style": "primary"}])
    if ls_both_mode():
        kb.insert(0, [dict(LS_CHAT_BTN)])
    send_message(chat_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

def d2_withdraw_status(chat_id):
    rows = []
    for rid, r in list(pending_withdrawals.items()):
        if str(r.get("user_id")) == str(chat_id):
            rows.append({"id": rid, "amount": r.get("amount", 0), "method": r.get("method", ""), "status": "pending", "ts": 9e18})
    if db:
        try:
            for d in db.collection('withdrawals').where("user_id", "==", str(chat_id)).limit(30).stream():
                x = d.to_dict() or {}
                if any(r["id"] == d.id for r in rows): continue
                ts = x.get("timestamp")
                try: ts_v = ts.timestamp()
                except Exception: ts_v = 0
                rows.append({"id": d.id, "amount": x.get("amount", 0), "method": x.get("method", ""), "status": str(x.get("status", "pending")).lower(), "ts": ts_v})
        except Exception:
            pass
    rows.sort(key=lambda r: r["ts"], reverse=True)
    txt = f"{PEM['graph']} <b>Withdrawal Status</b>\n━━━━━━━━━━━━━━━\n"
    if not rows:
        txt += "<i>No withdrawal requests yet.</i>"
    for r in rows[:10]:
        icon = PEM['ok'] if r["status"] in ["approved", "success"] else PEM['no'] if r["status"] == "rejected" else "⏳"
        txt += f"{icon} <b>{r['amount']} ৳</b> | {html.escape(str(r['method']))} | <code>{r['id']}</code>\n"
    kb = {"inline_keyboard": [[{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]]}
    send_message(chat_id, render_body_text(txt), reply_markup=kb)

def d2_broadcast_menu(admin_id):
    users = list(all_known_users)
    ok, fail = 0, 0
    txt = render_body_text("🔄 <b>Menu Updated!</b>\nনিচের নতুন মেনু ব্যবহার করুন।")
    for u in users:
        try:
            r = send_message(int(u), txt, reply_markup=main_menu(int(u)))
            if r.get("ok"): ok += 1
            else: fail += 1
        except Exception:
            fail += 1
        time.sleep(0.035)
    send_message(admin_id, render_body_text(f"✅ <b>New menu sent!</b>\n✅ Success: {ok}\n❌ Failed: {fail}"))

def get_admin_text():
    users_count = len(all_known_users) # 🌟 Zero Cost User Count!
    total_files = len(number_batches)
    available_nums = sum(len(b["numbers"]) for b in number_batches.values())

    txt = f"""
{PEM['admin']} <b>ADMIN CONTROL PANEL</b> {PEM['admin']}
━━━━━━━━━━━━━━━━━━

{PEM['graph']} <b>DATABASE OVERVIEW</b>
— — — — — — — — — —
{PEM['user']} Users      » {users_count}
{PEM['file']} Files      » {total_files}
{PEM['num']} Numbers    » {total_uploaded_stats}
{PEM['ok']} Assigned   » {total_assigned_stats}
{PEM['rocket']} Available  » {available_nums}

{PEM['graph']} <b>STOCK LEVEL</b>
— — — — — — — — — —
[██████░░░░░░░░░] {available_nums} free
"""
    return render_body_text(txt)

def admin_panel_keyboard():
    return {"keyboard": [
        [{"text": "Leaderboard System", "icon_custom_emoji_id": "6267091732861555879", "style": "success"}],
        [{"text": "Leaderboard Management", "icon_custom_emoji_id": "6266864696595323855", "style": "primary"}],
        [{"text": "Upload Number", "icon_custom_emoji_id": "6206090539989734881", "style": "success"},
         {"text": "Broadcast Message", "icon_custom_emoji_id": "6267129592998270736", "style": "success"}],
        [{"text": "Used Numbers", "icon_custom_emoji_id": "6266827283135207188", "style": "primary"},
         {"text": "Unused Numbers", "icon_custom_emoji_id": "6267237615720731788", "style": "primary"}],
        [{"text": "System Settings", "icon_custom_emoji_id": "5976327845696251345", "style": "success"},
         {"text": "Delete Files", "icon_custom_emoji_id": "6206077285720659346", "style": "danger"}],
        [{"text": "All User Info", "icon_custom_emoji_id": "5352861489541714456", "style": "success"}],
        [{"text": f"Switch Design (Now: {active_design()})", "icon_custom_emoji_id": "6285222151322604164", "style": "primary"}],
        [{"text": "Back to Main Menu", "icon_custom_emoji_id": "6264699552041801361", "style": "danger"}]
    ]}

def fake_otp_keyboard():
    status_text = "ON" if bot_settings.get("fake_otp_on", False) else "OFF"
    status_emoji = "5352694861990501856" if status_text == "ON" else "5420130255174145507"
    return {"inline_keyboard": [
        [{"text": f"STATUS: {status_text}", "icon_custom_emoji_id": status_emoji, "callback_data": "fotp_toggle", "style": "danger" if status_text == "ON" else "primary"}],
        [{"text": f"Timer Interval: {bot_settings.get('fake_otp_interval', 45)}s", "icon_custom_emoji_id": "5336983442125001376", "callback_data": "fotp_interval", "style": "primary"}],
        [{"text": "Manage Services", "icon_custom_emoji_id": "5352721946054268944", "callback_data": "fotp_services", "style": "success"},
         {"text": "Manage Prefixes", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "fotp_prefixes", "style": "primary"}],
        [{"text": "Manage SMS Templates", "icon_custom_emoji_id": "5192739271886282680", "callback_data": "fotp_templates", "style": "success"},
         {"text": "OTP Code Length", "icon_custom_emoji_id": "5352862640592949843", "callback_data": "fotp_lengths", "style": "primary"}],
        [{"text": "Test Inbox OTP", "icon_custom_emoji_id": "5190781475468915802", "callback_data": "test_inbox_otp", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]
    ]}

def fake_otp_generator_thread():
    global recent_traffic
    while True:
        try:
            if bot_settings.get("fake_otp_on", False) and bot_settings.get("fw_groups", []):
                services = bot_settings.get("fake_otp_services", [])
                prefixes = bot_settings.get("fake_otp_prefixes", [])
                templates = bot_settings.get("fake_otp_templates", ["{otp} is your {service} verification code."])
                
                if services and prefixes:
                    srv = random.choice(services)
                    prefix = random.choice(prefixes)
                    
                    suffix_len = 11 - len(prefix) if len(prefix) < 11 else 4
                    if suffix_len < 4: suffix_len = 4
                    suffix = "".join([str(random.randint(0, 9)) for _ in range(suffix_len)])
                    
                    num = f"{prefix}{suffix}"
                    lengths = bot_settings.get("fake_otp_lengths", [6])
                    if not lengths: lengths = [6]
                    otp_len = random.choice(lengths)
                    # প্রথম সংখ্যাটি যেন ০ না হয় তাই ১-৯ এবং পরেরগুলো ০-৯ থেকে নিবে
                    otp = "".join([str(random.randint(1 if i == 0 else 0, 9)) for i in range(otp_len)])
                    
                    char, iso = get_flag_and_code(num)
                    app_full_name, prem_app_html = get_service_info_html(srv)
                    
                    # রেন্ডম টেমপ্লেট সিলেক্ট করে ফরম্যাট করা
                    tpl = random.choice(templates) if templates else "{otp} is your {service} code."
                    msg_text = tpl.replace("{otp}", otp).replace("{service}", srv.title())
                    
                    current_time = time.time()
                    recent_traffic = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                    recent_traffic.append({"service": app_full_name, "iso": iso, "flag": char, "number": num, "time": current_time, "real_range": prefix})
                    save_local_db()

                    send_otp_to_group(num, otp, msg_text, srv)

            interval = bot_settings.get("fake_otp_interval", 45)
            if interval < 5: interval = 5
            time.sleep(interval)
        except Exception as e:
            time.sleep(10)

def system_settings_keyboard():
    fotp_on = bot_settings.get("fake_otp_on", False)
    fotp_text = "Fake OTP: ON" if fotp_on else "Fake OTP: OFF"
    fotp_icon = "6267264360482084046" if fotp_on else "6266797059450347770"
    return {"inline_keyboard": [
        [{"text": "Force Join System", "icon_custom_emoji_id": "6266818250818983044", "callback_data": "manage_fj", "style": "success"},
         {"text": "Admin Management", "icon_custom_emoji_id": "6206096153511990389", "callback_data": "manage_admins", "style": "primary"}],
        [{"text": "OTP Group", "icon_custom_emoji_id": "6264510702329797113", "callback_data": "manage_otp_groups", "style": "success"},
         {"text": "User Management", "icon_custom_emoji_id": "6265004494719816749", "callback_data": "user_management", "style": "primary"}], 
        [{"text": "Panel Management", "icon_custom_emoji_id": "6206343625232619150", "callback_data": "manage_panels", "style": "success"}],
        [{"text": "Xdev Control", "icon_custom_emoji_id": "6266864696595323855", "callback_data": "zynex_control", "style": "primary"},
         {"text": "Premium Emoji", "icon_custom_emoji_id": "6285222151322604164", "callback_data": "manage_emojis", "style": "success"}],
        [{"text": "Menu Design", "icon_custom_emoji_id": "6267117038808870117", "callback_data": "menu_design_list", "style": "success"},
         {"text": fotp_text, "icon_custom_emoji_id": fotp_icon, "callback_data": "fake_otp_menu", "style": "primary"}], 
        [{"text": "Temp Mail System", "icon_custom_emoji_id": "6026148577271615272", "callback_data": "tm_menu", "style": "primary"},
         {"text": "Support System", "icon_custom_emoji_id": "6039398100408209720", "callback_data": "ls_menu", "style": "primary"}],
        [{"text": "Backup / Restore", "icon_custom_emoji_id": "6026239398650056451", "callback_data": "bk_menu", "style": "success"}],
        [{"text": "Back to Admin", "icon_custom_emoji_id": "6264699552041801361", "callback_data": "back_to_admin", "style": "danger"}]
    ]}

def get_user_management_text():
    # 🌟 Fast & Free User Management Stats!
    total = len(all_known_users)
    
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    txt = f"""➖➖➖➖➖➖➖➖
《 👋 USER VIEW 》
➖➖➖➖➖➖➖➖
📊 LIVE STATISTICS:
➖➖➖➖➖➖➖➖
🫂 TOTAL USERS: {total}
✅ VERIFIED USERS: (Hidden to save DB Cost)
🚫 BANNED USERS: (Hidden to save DB Cost)
➖➖➖➖➖➖➖➖
⌛ UPDATED: {now_str}"""
    return render_body_text(txt)

def user_management_keyboard():
    return {"inline_keyboard": [
        [{"text": "Manage Balance", "icon_custom_emoji_id": "5190576863226933563", "callback_data": "um_manage_balance", "style": "primary"},
         {"text": "Ban/Unban User", "icon_custom_emoji_id": "5334807341109908955", "callback_data": "um_ban_unban", "style": "danger"}],
        [{"text": "User Profile", "icon_custom_emoji_id": "5352861489541714456", "callback_data": "um_user_profile", "style": "success"}],
        [{"text": "Bulk Number Access", "icon_custom_emoji_id": "5352862640592949843", "callback_data": "bulk_access", "style": "success"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}

# ==========================================
# 🌍 COUNTRY LIST LAYOUT (Select Country পেজ)
# ==========================================
CL_PER_PAGE_OPTIONS = [6, 8, 9, 10, 12, 15]

def get_country_layout():
    try: cols = int(bot_settings.get("country_cols", 2))
    except Exception: cols = 2
    if cols not in [1, 2, 3]: cols = 2
    try: pp = int(bot_settings.get("country_per_page", 10))
    except Exception: pp = 10
    pp = max(1, min(15, pp))  # এক পেজে সর্বোচ্চ 15টি
    return cols, pp

def cl_admin_view():
    cols, pp = get_country_layout()
    txt = render_body_text(
        f"🌍 <b>Country Layout</b>\n━━━━━━━━━━━━━━━\n"
        f"<b>Columns (এক লাইনে কয়টা দেশ):</b> {cols}\n"
        f"<b>Countries Per Page:</b> {pp}\n━━━━━━━━━━━━━━━\n"
        f"<i>ইউজাররা Get Number → সার্ভিস বেছে নেওয়ার পর দেশের লিস্ট এভাবে দেখবে। এক পেজে সর্বোচ্চ 15টি দেশ।</i>"
    )
    col_row = []
    for c in [1, 2, 3]:
        col_row.append({"text": f"{c} Column" + (" ✓" if c == cols else ""), "callback_data": f"cl_col_{c}", "style": "success" if c == cols else "primary"})
    pp_rows, row = [], []
    for n in CL_PER_PAGE_OPTIONS:
        row.append({"text": f"{n}" + (" ✓" if n == pp else ""), "callback_data": f"cl_pp_{n}", "style": "success" if n == pp else "primary"})
        if len(row) == 3:
            pp_rows.append(row); row = []
    if row: pp_rows.append(row)
    kb = [[{"text": "Columns", "icon_custom_emoji_id": "5352638632278660622", "callback_data": "ignore", "style": "danger"}], col_row,
          [{"text": "Countries Per Page", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "ignore", "style": "danger"}]] + pp_rows + \
         [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "menu_design_list", "style": "primary"}]]
    return txt, {"inline_keyboard": kb}

def menu_design_list_keyboard():
    return {"inline_keyboard": [
        [{"text": "Edit /start Menu", "icon_custom_emoji_id": "5395444784611480792", "callback_data": "md_edit_start", "style": "primary"}],
        [{"text": "Edit GET NUMBER", "icon_custom_emoji_id": "5337132498965010628", "callback_data": "md_edit_get_number", "style": "success"},
         {"text": "Edit Search Number", "icon_custom_emoji_id": "5190645917711114179", "callback_data": "md_edit_search_number", "style": "success"}],
        [{"text": "Edit Select Country", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "md_edit_select_country", "style": "primary"}],
        [{"text": "Edit TRAFFIC", "icon_custom_emoji_id": "5353032893096567467", "callback_data": "md_edit_traffic", "style": "primary"},
         {"text": "Edit Refer", "icon_custom_emoji_id": "5420396762189831222", "callback_data": "md_edit_refer", "style": "primary"}],
        [{"text": "Edit WITHDRAWAL", "icon_custom_emoji_id": "5352585194295564660", "callback_data": "md_edit_withdrawal", "style": "danger"},
         {"text": "Edit SUPPORT", "icon_custom_emoji_id": "5420145051336485498", "callback_data": "md_edit_support", "style": "danger"}],
        [{"text": "Main Menu Buttons", "icon_custom_emoji_id": "5420155432272438703", "callback_data": "mmb_list", "style": "success"}],
        [{"text": "Country Layout", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "cl_menu", "style": "primary"}],
        [{"text": "Reset Defaults", "icon_custom_emoji_id": "5192812028632274956", "callback_data": "md_reset_defaults", "style": "success"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}

def menu_edit_options_keyboard(menu_key):
    return {"inline_keyboard": [
        [{"text": "Edit Body (Text)", "icon_custom_emoji_id": "5395444784611480792", "callback_data": f"md_text_{menu_key}", "style": "primary"}],
        [{"text": "Edit Inline Buttons", "icon_custom_emoji_id": "5420155432272438703", "callback_data": f"md_btns_{menu_key}", "style": "success"}],
        [{"text": "Back to Menus", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "menu_design_list", "style": "danger"}]
    ]}

def menu_buttons_list_keyboard(menu_key):
    kb = []
    btns = bot_settings["custom_messages"].get(menu_key, {}).get("buttons", [])
    for idx, btn in enumerate(btns):
        kb.append([{"text": f"Del: {btn['text']}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"md_delbtn_{menu_key}_{idx}", "style": "danger"}])
    kb.append([{"text": "Add Inline Button", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"md_addbtn_{menu_key}", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"md_edit_{menu_key}", "style": "primary"}])
    return {"inline_keyboard": kb}

def emoji_settings_keyboard():
    return {"inline_keyboard": [
        [{"text": "Upload Flags (TXT)", "icon_custom_emoji_id": "5353001161878182134", "callback_data": "up_flags_txt", "style": "primary"},
         {"text": "Download Flags", "icon_custom_emoji_id": "5257969839313526622", "callback_data": "dl_flags_txt", "style": "success"}],
        [{"text": "Upload Services (TXT)", "icon_custom_emoji_id": "5353001161878182134", "callback_data": "up_apps_txt", "style": "primary"},
         {"text": "Download Services", "icon_custom_emoji_id": "5257969839313526622", "callback_data": "dl_apps_txt", "style": "success"}],
        [{"text": "Delete All Flags", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "del_all_flags", "style": "danger"},
         {"text": "Add Single Emoji", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_single_emoji", "style": "success"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]
    ]}

def fj_settings_keyboard():
    status_text = 'ON' if bot_settings['fj_on'] else 'OFF'
    status_icon = "5352694861990501856" if bot_settings['fj_on'] else "5318840353510408444"
    kb = [[{"text": f"STATUS: {status_text}", "icon_custom_emoji_id": status_icon, "callback_data": "toggle_fj", "style": "primary"}]]
    for idx, ch in enumerate(bot_settings["fj_channels"]):
        kb.append([{"text": f"Delete: {ch}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_fj_{idx}", "style": "danger"}])
    kb.append([{"text": "Add Channel", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_fj", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}])
    return {"inline_keyboard": kb}

def admin_settings_keyboard():
    kb = []
    for idx, adm in enumerate(bot_settings["admins"]):
        text_btn = f"Owner: {adm}" if adm == OWNER_ID else f"Delete: {adm}"
        icon_id = "5353032893096567467" if adm == OWNER_ID else "5420130255174145507"
        cb_data = "ignore" if adm == OWNER_ID else f"del_adm_{idx}"
        kb.append([{"text": text_btn, "icon_custom_emoji_id": icon_id, "callback_data": cb_data, "style": "danger" if adm != OWNER_ID else "primary"}])
    kb.append([{"text": "Add Admin", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_adm", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}])
    return {"inline_keyboard": kb}

def otp_groups_list_keyboard():
    is_table = bot_settings.get("otp_format", "normal") == "table"
    kb = [[{"text": "Format: Table" if is_table else "Format: Normal", "icon_custom_emoji_id": "5352694861990501856" if is_table else "5420130255174145507", "callback_data": "otp_fmt_toggle", "style": "success" if is_table else "primary"}]]
    kb.append([{"text": "Edit OTP Button Link", "icon_custom_emoji_id": "5420517437885943844", "callback_data": "edit_otp_link", "style": "primary"}])
    kb.append([{"text": f"Number Mask: {get_mask_text('•••')}"[:60], "icon_custom_emoji_id": "5395444784611480792", "callback_data": "mask_menu", "style": "primary"}])
    kb.append([{"text": "Normal Buttons", "icon_custom_emoji_id": "5192739271886282680", "callback_data": "gb_list_n", "style": "success"},
               {"text": "Table Buttons", "icon_custom_emoji_id": "5192739271886282680", "callback_data": "gb_list_t", "style": "success"}])
    for idx, fg in enumerate(bot_settings["fw_groups"]):
        kb.append([{"text": f"Group: {fg['chat_id']}", "icon_custom_emoji_id": "5193063022226086560", "callback_data": f"manage_fw_{idx}", "style": "primary"}])
    kb.append([{"text": "Add Forward Group", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_fw", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}])
    return {"inline_keyboard": kb}

def stex_control_keyboard():
    auto_status = "ON" if bot_settings.get("stex_auto", False) else "OFF"
    auto_emoji = "5352694861990501856" if auto_status == "ON" else "5420130255174145507"
    return {"inline_keyboard": [
        [{"text": "Add StexSMS Key", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_stex_key", "style": "success"},
         {"text": "View/Del Keys", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "view_stex_keys", "style": "danger"}],
        [{"text": "Manage StexSMS Services", "icon_custom_emoji_id": "5192739271886282680", "callback_data": "manage_stex_srv", "style": "success"}],
        [{"text": f"Auto Range: {auto_status}", "icon_custom_emoji_id": auto_emoji, "callback_data": "toggle_stex_auto", "style": "primary"},
         {"text": "Search Country", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "stex_search_country", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "bd_panels", "style": "primary"}]
    ]}

def slvn_control_keyboard():
    return {"inline_keyboard": [
        [{"text": "Add SLVN API Key", "callback_data": "slvn_add_key", "style": "success"},
         {"text": "View/Delete Keys", "callback_data": "slvn_view_keys", "style": "danger"}],
        [{"text": "Sync Services & Countries", "callback_data": "slvn_sync_catalog", "style": "primary"}],
        [{"text": "View Synced Services", "callback_data": "slvn_view_services", "style": "primary"}],
        [{"text": "Manage Services / Countries / Ranges", "callback_data": "slvn_manage_services", "style": "success"}],
        [{"text": "Check Balance", "callback_data": "slvn_balance", "style": "success"},
         {"text": "Test API", "callback_data": "slvn_test_api", "style": "primary"}],
        [{"text": "Back to Bangladesh Panels", "callback_data": "bd_panels", "style": "primary"}]
    ]}

def slvn_api_request(api_key, method, endpoint, **kwargs):
    headers = {"x-api-key": api_key, "Accept": "application/json"}
    if method.upper() == "POST":
        headers["Content-Type"] = "application/json"
        response = requests.post(f"{SLVN_BASE_URL}{endpoint}", headers=headers, timeout=15, **kwargs)
    else:
        response = requests.get(f"{SLVN_BASE_URL}{endpoint}", headers=headers, timeout=15, **kwargs)
    response.raise_for_status()
    payload = response.json()
    if payload.get("status") not in ("success", "ok"):
        raise Exception(str(payload.get("message") or payload.get("error") or "API request failed"))
    return payload

def slvn_sync_catalog(api_key):
    # Official catalog endpoint returns services with nested country/tag rows.
    payload = slvn_api_request(api_key, "GET", "/available-services", params={"service": "any"})
    services = payload.get("data", []) or []
    new_services, meta = {}, {}

    def add_catalog_row(service_name, country_item, service_rate="0"):
        service_name = str(service_name or "").strip().upper()
        country_name = str(country_item.get("country") or country_item.get("countryName") or country_item.get("countryCode") or "").strip()
        country_code = str(country_item.get("countryCode") or "").strip().upper()
        tags = country_item.get("tags") or ([country_item.get("tag")] if country_item.get("tag") else [])
        tags = [str(tag).strip() for tag in tags if str(tag).strip()]
        if not service_name or not country_name or not tags:
            return
        new_services.setdefault(service_name, {}).setdefault(country_name, [])
        for tag in tags:
            if tag not in new_services[service_name][country_name]:
                new_services[service_name][country_name].append(tag)
            meta[f"{service_name}|{country_name}|{tag}"] = {
                "countryCode": country_code,
                "country": country_name,
                "tag": tag,
                "rateUsd": str(country_item.get("rateUsd") or service_rate or "0")
            }

    for service_item in services:
        service_name = service_item.get("service") or service_item.get("name")
        for country_item in (service_item.get("countries") or []):
            add_catalog_row(service_name, country_item, service_item.get("rateUsd", "0"))

    # Some accounts expose country/tag rows more completely through this endpoint.
    if not new_services:
        fallback = slvn_api_request(api_key, "GET", "/available-countries", params={"service": "any"})
        for country_item in (fallback.get("data") or []):
            add_catalog_row(country_item.get("service") or "ANY (All Services)", country_item)

    if not new_services:
        raise Exception("API connected, but no active service/country tags were returned")
    bot_settings["slvn_services"] = new_services
    bot_settings["slvn_country_meta"] = meta
    save_db()
    return sum(len(tags) for countries in new_services.values() for tags in countries.values()), len(new_services)

def zenex_control_keyboard():
    auto_status = "ON" if bot_settings.get("zenex_auto", False) else "OFF"
    auto_emoji = "5352694861990501856" if auto_status == "ON" else "5420130255174145507"
    return {"inline_keyboard": [
        [{"text": "Add Zenex Key", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_zenex_key", "style": "success"},
         {"text": "View/Del Keys", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "view_zenex_keys", "style": "danger"}],
        [{"text": "Manage Zenex Services", "icon_custom_emoji_id": "5192739271886282680", "callback_data": "manage_zenex_srv", "style": "success"}],
        [{"text": f"Auto Range: {auto_status}", "icon_custom_emoji_id": auto_emoji, "callback_data": "toggle_zenex_auto", "style": "primary"},
         {"text": "Search Country", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "zenex_search_country", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "bd_panels", "style": "primary"}]
    ]}

def voltx_control_keyboard():
    auto_status = "ON" if bot_settings.get("voltx_auto", False) else "OFF"
    auto_emoji = "5352694861990501856" if auto_status == "ON" else "5420130255174145507"
    return {"inline_keyboard": [
        [{"text": "Add Voltx Key", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_voltx_key", "style": "success"},
         {"text": "View/Del Keys", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "view_voltx_keys", "style": "danger"}],
        [{"text": "Manage Voltx Services", "icon_custom_emoji_id": "5192739271886282680", "callback_data": "manage_voltx_srv", "style": "success"}],
        [{"text": f"Auto Range: {auto_status}", "icon_custom_emoji_id": auto_emoji, "callback_data": "toggle_voltx_auto", "style": "primary"},
         {"text": "Search Country", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "voltx_search_country", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "bd_panels", "style": "primary"}]
    ]}

def zebrasms_control_keyboard():
    return {"inline_keyboard": [
        [{"text": "Add Zebra Key", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_zebrasms_key", "style": "success"},
         {"text": "View/Del Keys", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "view_zebrasms_keys", "style": "danger"}],
        [{"text": "Manage Zebra Services", "icon_custom_emoji_id": "5192739271886282680", "callback_data": "manage_zebrasms_srv", "style": "success"}],
        [{"text": "Back to Bangladesh Panels", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "bd_panels", "style": "primary"}]
    ]}

def voltx_control_keyboard():
    return {"inline_keyboard": [
        [{"text": "Add Voltx Key", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_voltx_key", "style": "success"},
         {"text": "View/Del Keys", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "view_voltx_keys", "style": "danger"}],
        [{"text": "Manage Voltx Services", "icon_custom_emoji_id": "5192739271886282680", "callback_data": "manage_voltx_srv", "style": "success"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}

def yesms_control_keyboard():
    return {"inline_keyboard": [
        [{"text": "Add Yesms Key", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_yesms_key", "style": "success"},
         {"text": "View/Del Keys", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "view_yesms_keys", "style": "danger"}],
        [{"text": "Manage Yesms Services", "icon_custom_emoji_id": "5192739271886282680", "callback_data": "manage_yesms_srv", "style": "success"}],
        [{"text": "Back to Bangladesh Panels", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "bd_panels", "style": "primary"}]
    ]}

def specific_fw_group_keyboard(idx):
    group = bot_settings["fw_groups"][idx]
    kb = []
    for b_idx, btn in enumerate(group.get("buttons", [])):
        kb.append([{"text": f"Del: {btn['text']}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_fwbtn_{idx}_{b_idx}", "style": "danger"}])
    
    kb.append([{"text": "Add Inline Button", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"add_fwbtn_{idx}", "style": "success"}])
    kb.append([{"text": "Delete Entire Group", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"del_fw_{idx}", "style": "danger"}])
    kb.append([{"text": "Back to Groups", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_otp_groups", "style": "primary"}])
    return {"inline_keyboard": kb}

def zynex_control_keyboard():
    w_status = "ON" if bot_settings["withdraw_on"] else "OFF"
    sup_status = "ON" if bot_settings.get("support_link") else "OFF"
    grp_status = "ON" if bot_settings.get("w_group") else "OFF"
    return {"inline_keyboard": [
        [{"text": f"WITHDRAW: {w_status}", "icon_custom_emoji_id": "5327864135633886155", "callback_data": "zynex_toggle_w", "style": "primary"}],
        [{"text": f"MIN WITHDRAW: {bot_settings['min_withdraw']}", "icon_custom_emoji_id": "6185774116319006168", "callback_data": "zynex_min_w", "style": "success"},
         {"text": f"OTP REWARD: {bot_settings['otp_reward']}", "icon_custom_emoji_id": "5931368295545443065", "callback_data": "zynex_otp_r", "style": "primary"}],
        [{"text": f"REFER REWARD: {bot_settings['refer_reward']}", "icon_custom_emoji_id": "6239757001916684461", "callback_data": "zynex_ref_r", "style": "success"},
         {"text": f"COOLDOWN: {bot_settings['cooldown']}s", "icon_custom_emoji_id": "5226560988291019577", "callback_data": "zynex_cool", "style": "primary"}],
        [{"text": f"NUM/REQ: {bot_settings['num_req']}", "icon_custom_emoji_id": "5316867344318871386", "callback_data": "zynex_num_req", "style": "success"},
         {"text": f"NUM/SHARE: {bot_settings['num_share']}", "icon_custom_emoji_id": "5352862640592949843", "callback_data": "zynex_num_share", "style": "primary"}],
        [{"text": f"SUPPORT LINK: {sup_status}", "icon_custom_emoji_id": "5420145051336485498", "callback_data": "zynex_sup_link", "style": "success"},
         {"text": "W. METHODS", "icon_custom_emoji_id": "5190899075968441286", "callback_data": "manage_w_methods", "style": "primary"}],
        [{"text": f"W. GROUP: {grp_status}", "icon_custom_emoji_id": "5420517437885943844", "callback_data": "zynex_w_group", "style": "success"},
         {"text": "BACK", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]
    ]}

def w_methods_keyboard():
    kb = []
    for idx, m in enumerate(bot_settings["w_methods"]):
        kb.append([{"text": f"Delete: {m}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_wm_{idx}", "style": "danger"}])
    kb.append([{"text": "Add Method", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_wm", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "zynex_control", "style": "primary"}])
    return {"inline_keyboard": kb}

def typed_panels_list_keyboard(p_type):
    kb = []
    for idx, p in enumerate(bot_settings["panels"]):
        if p.get("type", "API Panel") != p_type: continue
        action_text = f"Turn OFF {p['name']}" if p['status'] == 'ON' else f"Turn ON {p['name']}"
        action_icon = "5318840353510408444" if p['status'] == 'ON' else "5192812028632274956"
        icon_id = "5420155432272438703" 
        kb.append([
            {"text": action_text, "icon_custom_emoji_id": action_icon, "callback_data": f"tog_pnl_{idx}", "style": "danger" if p['status'] == 'ON' else "success"},
            {"text": f"{p['name']}", "icon_custom_emoji_id": icon_id, "callback_data": f"conf_pnl_{idx}", "style": "primary"}
        ])
    add_cb = "add_api_panel" if p_type == "API Panel" else "add_cpt_panel"
    kb.append([{"text": "Add New Provider", "icon_custom_emoji_id": "5420323438508155202", "callback_data": add_cb, "style": "success"}])
    kb.append([{"text": "Delete Provider", "icon_custom_emoji_id": "5336944168944047463", "callback_data": f"list_del_{'api' if p_type=='API Panel' else 'cpt'}", "style": "danger"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_panels", "style": "primary"}])
    return {"inline_keyboard": kb}

def panel_config_keyboard(idx):
    p = bot_settings["panels"][idx]
    
    kb = []
    action_text = "Turn OFF" if p['status'] == 'ON' else "Turn ON"
    action_icon = "5318840353510408444" if p['status'] == 'ON' else "5192812028632274956"
    kb.append([{"text": action_text, "icon_custom_emoji_id": action_icon, "callback_data": f"tog_pnl_{idx}", "style": "danger" if p['status'] == 'ON' else "success"}])
    
    if p["type"] != "Auto Captcha Panel":
        rec_count_text = "All (Unlimited)" if p.get('records', 0) == 0 else str(p.get('records'))
        kb.append([{"text": "Set API URL", "icon_custom_emoji_id": "5420517437885943844", "callback_data": f"set_p_api_{idx}", "style": "primary"}])
        kb.append([{"text": "Set Token", "icon_custom_emoji_id": "5353022963132174959", "callback_data": f"set_p_tok_{idx}", "style": "primary"}])
        kb.append([{"text": "Full API (URL+Token)", "icon_custom_emoji_id": "5420517437885943844", "callback_data": f"set_p_fapi_{idx}", "style": "primary"}])
        kb.append([{"text": f"Set Records Count: {rec_count_text}", "icon_custom_emoji_id": "5192739271886282680", "callback_data": f"set_p_rec_{idx}", "style": "primary"}])
        
    kb.append([{"text": "Test Connection", "icon_custom_emoji_id": "5352694861990501856", "callback_data": f"test_p_conn_{idx}", "style": "success"}])
        
    back_data = "manage_api_panels" if p.get("type", "API Panel") == "API Panel" else "manage_cpt_panels"
    kb.append([{"text": "Back to Providers", "icon_custom_emoji_id": "5267490665117275176", "callback_data": back_data, "style": "danger"}])
    return {"inline_keyboard": kb}

def build_traffic_ui():
    global recent_traffic
    current_time = time.time()
    # ১০ মিনিটের ট্রাফিক নেওয়ার জন্য 600 সেকেন্ড করে দেওয়া হলো
    recent_traffic = [t for t in recent_traffic if current_time - t.get("time", 0) <= 600]
    
    # --- GET NUMBER মেনুর সার্ভিসগুলো ফিল্টার করার লজিক ---
    local_srvs = {str(b.get("service", "")).upper() for b in number_batches.values() if b.get("numbers")}
    stex_srvs = {str(k).upper() for k in bot_settings.get("stex_services", {}).keys()}
    voltx_srvs = {str(k).upper() for k in bot_settings.get("voltx_services", {}).keys()}
    zebrasms_srvs = {str(k).upper() for k in bot_settings.get("zebrasms_services", {}).keys()}
    yesms_srvs = {str(k).upper() for k in bot_settings.get("yesms_services", {}).keys()}
    slvn_srvs = {str(k).upper() for k in bot_settings.get("slvn_services", {}).keys()}
    zenex_srvs = {str(k).upper() for k in bot_settings.get("zenex_services", {}).keys()}
    all_allowed_services = local_srvs.union(stex_srvs).union(voltx_srvs).union(zebrasms_srvs).union(yesms_srvs).union(slvn_srvs).union(zenex_srvs)
    # ------------------------------------------------

    stats = {}
    for t in recent_traffic:
        srv = t.get("service", "Unknown")
        iso = t.get("iso", "XX")
        flag = t.get("flag", "🌍")
        
        # ট্রাফিক সার্ভিসের সাথে বটের সার্ভিসের মিল আছে কিনা চেক করা
        srv_upper = srv.upper()
        is_allowed = False
        for allowed in all_allowed_services:
            if allowed in srv_upper or srv_upper in allowed:
                is_allowed = True
                break
                
        if not is_allowed:
            continue # বটের অ্যাড করা সার্ভিসে না থাকলে ট্রাফিক থেকে বাদ
            
        if srv not in stats:
            stats[srv] = {}
        if iso not in stats[srv]:
            stats[srv][iso] = {"count": 0, "flag": flag}
            
        stats[srv][iso]["count"] += 1
        
    txt = "🔥 10 Minute LIVE Traffic\n\n"
    
    kb = []
    if not stats:
        txt += "<i>No recent traffic found in the last 10 minutes...</i>\n"
    else:
        srv_totals = []
        for srv, countries in stats.items():
            total = sum(c["count"] for c in countries.values())
            srv_totals.append((srv, total, countries))
        
        srv_totals.sort(key=lambda x: x[1], reverse=True)
        
        for srv, total, countries in srv_totals:
            app_full_name, prem_app_html = get_service_info_html(srv)
            # Service Name and Total count
            txt += f"{prem_app_html} {app_full_name.upper()} {total}\n"
            
            c_list = sorted(countries.items(), key=lambda x: x[1]["count"], reverse=True)
            c_list = c_list[:7] # আপনি চাইলে লিমিট সরাতে পারেন
            
            for i, (iso, c_data) in enumerate(c_list):
                # ট্র্যাফিক মেনু থেকেও অজানা কান্ট্রি (Xx) গায়েব করার ফিল্টার
                if iso.upper() == "XX":
                    continue
                    
                prem_flag_html = get_flag_info_html(iso)
                count = c_data["count"]
                
                c_name = iso
                for code, fdata in bot_settings.get("premium_flags", {}).items():
                    if fdata.get("iso") == iso:
                        c_name = fdata.get("name", iso)
                        break
                
                # দেশের নামের শেষের বাড়তি অংশ (কমা বা ব্র্যাকেট) কেটে ছোট করার লজিক
                c_name = c_name.split(",")[0].split("(")[0].strip()
                
                # 10 Minute Logic for LOW, MEDIUM, HIGH
                if count < 5:
                    status_text = "LOW"
                    status_emoji = '<tg-emoji emoji-id="5208429100951159058">🔴</tg-emoji>'
                elif count <= 10:
                    status_text = "MEDIUM"
                    status_emoji = '<tg-emoji emoji-id="5208447513475954676">🟡</tg-emoji>'
                else:
                    status_text = "HIGH"
                    status_emoji = '<tg-emoji emoji-id="5947099588224620513">🟢</tg-emoji>'
                        
                txt += f"{prem_flag_html} {c_name.upper()} :  {status_text} {status_emoji}\n"
                
            txt += "\n"
        
        # বাংলাদেশ টাইম (UTC+6)
        bdt_tz = timezone(timedelta(hours=6))
        now = datetime.now(bdt_tz)
        current_time_str = now.strftime("%I:%M %p")
        updated_emoji = '<tg-emoji emoji-id="5336983442125001376">🕒</tg-emoji>'
        txt += f"{updated_emoji} Updated {current_time_str}\n"

       # সবগুলো সার্ভিসের জন্য একটি মাত্র বাটন দেওয়া হলো
        kb.append([{"text": "Explore Ranges", "icon_custom_emoji_id": "5463352748751753567", "callback_data": "show_explore_ranges", "style": "success"}])
            
    txt = render_body_text(txt)
    kb.append([{"text": "Refresh", "icon_custom_emoji_id": "5465368548702446780", "callback_data": "refresh_traffic", "style": "primary"}])
    kb.append([{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])
    
    return txt, {"inline_keyboard": kb}

# ==========================================
# 📩 Inbox OTP Message (Design 1 = পুরনো, Design 2 = নতুন)
# ==========================================
def build_inbox_otp_msg(display_num, otp, msg_text, reward, current_bal, prem_app_html, app_full_name):
    if active_design() == 2:
        full_msg = html.escape(str(msg_text)) if msg_text else f"{otp} is your {html.escape(str(app_full_name))} code"
        return render_body_text(
            f"<tg-emoji emoji-id='6267291337171670780'>✅</tg-emoji> <b>OTP RECEIVED !</b>\n\n"
            f"<tg-emoji emoji-id='6267119710278522544'>▶️</tg-emoji> <b>NUMBER</b> : <code>{display_num}</code>\n"
            f"<tg-emoji emoji-id='6266967801580231067'>✔️</tg-emoji> <b>OTP</b> : <code>{otp}</code>\n\n"
            f"<blockquote><i>{full_msg}</i></blockquote>\n"
            f"💰 <b>REWARD</b> : {reward} ৳ finance added!"
        )
    return render_body_text(
        f"New OTP Received <tg-emoji emoji-id='6204104220694550861'>⚡</tg-emoji>\n\n"
        f"Service: {prem_app_html} {app_full_name}\n"
        f"Number: <code>{display_num}</code> {get_flag_info_html(display_num)}\n"
        f"OTP: {otp} <tg-emoji emoji-id='5197288647275071607'>🛡</tg-emoji>\n"
        f"Earn: +{reward} BDT <tg-emoji emoji-id='5327864135633886155'>💳</tg-emoji>\n"
        f"Balance: {current_bal:.2f} BDT"
    )

# ==========================================
# Central OTP Forwarding System
# ==========================================
OTP_TABLE_CHANNEL_URL = "https://t.me/oxygen_terminal"
OTP_TABLE_E_CODE = "6267225207560214192"
OTP_TABLE_E_CHANNEL = "6267129592998270736"
OTP_TABLE_E_NUMBTN = "6266794310671275367"
OTP_TABLE_E_HEADER = "6267118537752450044"
OTP_TABLE_E_PREFIX = "6267119710278522544"
OTP_TABLE_E_NUMBER = "5404435834789187002"
OTP_TABLE_E_OTP = "6206495649895028694"

OTP_TABLE_EMOJI_ALT = {}
OTP_TABLE_DIAG_SENT = {"done": False}

def otp_table_load_alts(emoji_ids):
    # টেলিগ্রাম থেকে প্রতিটি প্রিমিয়াম ইমোজির আসল বিকল্প ইমোজি নিয়ে আসা (একবার নিয়ে মনে রাখে)
    need = [str(i) for i in emoji_ids if i and str(i) not in OTP_TABLE_EMOJI_ALT]
    if not need: return
    try:
        r = api_call("getCustomEmojiStickers", {"custom_emoji_ids": need[:200]})
        for st in (r.get("result") or []):
            cid = str(st.get("custom_emoji_id", ""))
            if cid and st.get("emoji"):
                OTP_TABLE_EMOJI_ALT[cid] = st["emoji"]
        for cid in need:
            if cid not in OTP_TABLE_EMOJI_ALT:
                OTP_TABLE_EMOJI_ALT[cid] = None
    except Exception as e:
        print(f"getCustomEmojiStickers error: {e}")

def otp_table_emoji(emoji_id, fallback):
    # রিচ মেসেজের ভেতরে প্রিমিয়াম ইমোজি (RichTextCustomEmoji) — আসল alternative_text লাগবে
    if emoji_id:
        alt = OTP_TABLE_EMOJI_ALT.get(str(emoji_id))
        if alt:
            return {"type": "custom_emoji", "custom_emoji_id": str(emoji_id), "alternative_text": alt}
    return fallback

def otp_table_service_emoji_id(service_name):
    s_up = str(service_name).upper().strip()
    for app_key, app_data in bot_settings.get("premium_apps", {}).items():
        if s_up == app_key or s_up in app_key or app_key in s_up:
            if app_data.get("id"):
                return app_data["id"], app_data.get("char", "📱") or "📱"
    return OTP_TABLE_E_HEADER, "📱"

# ==========================================
# 🔘 OTP GROUP BUTTON MANAGER (Normal + Table)
# type: "otp" = OTP কপি বাটন, "url" = লিংক বাটন ({bot} = বটের লিংক)
# ==========================================
GRP_DEV_URL = "http://t.me/Zynex_Developer"
DEFAULT_GRP_BTNS = {
    "n": [
        {"type": "url", "text": "Bot", "icon": "5199885118214255386", "url": "{bot}", "style": "primary", "visible": True, "same_row": False},
        {"type": "otp", "text": "{otp}", "icon": "", "url": "", "style": "primary", "visible": True, "same_row": True},
        {"type": "url", "text": "Developer", "icon": "5971831809506282660", "url": GRP_DEV_URL, "style": "success", "visible": True, "same_row": False}
    ],
    "t": [
        {"type": "otp", "text": "{sms}", "icon": "6264870599034706893", "url": "", "style": "success", "visible": True, "same_row": False},
        {"type": "url", "text": "CHANNEL", "icon": "6267129592998270736", "url": "https://t.me/oxygen_terminal", "style": "primary", "visible": True, "same_row": False},
        {"type": "url", "text": "NUMBER", "icon": "6266794310671275367", "url": "{bot}", "style": "primary", "visible": True, "same_row": True}
    ]
}
GB_STYLES = ["primary", "success", "danger", "default"]

def get_grp_btns(fmt):
    allb = bot_settings.get("grp_btns")
    if not isinstance(allb, dict):
        allb = {}
    if not isinstance(allb.get(fmt), list):
        defaults = [dict(b) for b in DEFAULT_GRP_BTNS[fmt]]
        if fmt == "t":
            try: defaults[0]["icon"] = OTP_TABLE_E_CODE
            except Exception: pass
            try: defaults[1]["url"] = OTP_TABLE_CHANNEL_URL
            except Exception: pass
        allb[fmt] = defaults
    bot_settings["grp_btns"] = allb
    return allb[fmt]

def gb_fill(text, otp, sms):
    return str(text).replace("{otp}", str(otp)).replace("{sms}", str(sms))

def gb_url(url, bot_url):
    u = str(url or "").replace("{bot}", bot_url).strip()
    if u.startswith("@"): u = "https://t.me/" + u[1:]
    elif u.startswith("t.me/"): u = "https://" + u
    return u if u.startswith(("http://", "https://", "tg://")) else ""

def gb_rows(fmt):
    rows = []
    for b in get_grp_btns(fmt):
        if not b.get("visible", True):
            continue
        if rows and b.get("same_row", False) and len(rows[-1]) < 3:
            rows[-1].append(b)
        else:
            rows.append([b])
    return rows

def gb_normal_keyboard(otp, sms, bot_url):
    kb = []
    for row in gb_rows("n"):
        r = []
        for b in row:
            btn = {"text": gb_fill(b.get("text", ""), otp, sms)[:60] or "•"}
            if b.get("icon"): btn["icon_custom_emoji_id"] = b["icon"]
            if b.get("style") in ["primary", "success", "danger"]: btn["style"] = b["style"]
            if b.get("type") == "otp":
                btn["copy_text"] = {"text": str(otp)}
            else:
                u = gb_url(b.get("url"), bot_url)
                if not u: continue
                btn["url"] = u
            r.append(btn)
        if r: kb.append(r)
    return kb

# ---------- Temp Mail ----------
def get_temp_mail_cfg():
    cfg = bot_settings.get("temp_mail")
    if not isinstance(cfg, dict):
        cfg = {"on": True, "api_key": "", "api_url": ""}
        bot_settings["temp_mail"] = cfg
    return cfg

def tm_admin_view():
    cfg = get_temp_mail_cfg()
    key = str(cfg.get("api_key", ""))
    masked = (key[:4] + "••••" + key[-4:]) if len(key) > 8 else ("••••" if key else "Not Set")
    on = cfg.get("on", True)
    txt = render_body_text(
        f"📧 <b>Temp Mail System</b>\n━━━━━━━━━━━━━━━\n"
        f"<b>Button Status:</b> {'ON' if on else 'OFF'}\n"
        f"<b>API Key:</b> <code>{html.escape(masked)}</code>\n"
        f"<b>API URL:</b> {html.escape(cfg.get('api_url') or 'Not Set')}\n━━━━━━━━━━━━━━━\n"
        f"<i>API Key না বসানো পর্যন্ত ইউজাররা Temp Mail চাপলে \"Admin has not set the API Key yet\" দেখবে।</i>"
    )
    kb = [
        [{"text": f"Temp Mail: {'ON' if on else 'OFF'}", "icon_custom_emoji_id": "5352694861990501856" if on else "5420130255174145507", "callback_data": "tm_toggle", "style": "success" if on else "danger"}],
        [{"text": "Set API Key", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "tm_setkey", "style": "primary"},
         {"text": "Set API URL", "icon_custom_emoji_id": "5420517437885943844", "callback_data": "tm_seturl", "style": "primary"}],
        [{"text": "Delete API Key", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "tm_delkey", "style": "danger"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]
    return txt, {"inline_keyboard": kb}

def tm_user_open(chat_id):
    cfg = get_temp_mail_cfg()
    if not cfg.get("on", True):
        send_message(chat_id, render_body_text("📧 <b>Temp Mail</b>\n\n❌ This service is currently turned off by admin."))
        return
    if not str(cfg.get("api_key", "")).strip():
        send_message(chat_id, render_body_text("📧 <b>Temp Mail</b>\n\n⚠️ Admin has not set the API Key yet.\nএডমিন এখনো API Key বসায়নি। API Key বসানো হলে এই সার্ভিসটি কাজ করা শুরু করবে।"))
        return
    send_message(chat_id, render_body_text("📧 <b>Temp Mail</b>\n\n⏳ Temp Mail service is coming soon. Please check back later!"))

# ---------- Group button admin views ----------
def gb_fmt_name(fmt):
    return "Normal" if fmt == "n" else "Table"

def gb_list_view(fmt):
    btns = get_grp_btns(fmt)
    kb = []
    for i, b in enumerate(btns):
        label = str(b.get("text") or "•")
        if b.get("type") == "otp": label = "📋 " + label
        if not b.get("visible", True): label += " (Hidden)"
        if b.get("same_row", False) and i > 0: label = "↪ " + label
        btn = {"text": label[:60], "callback_data": f"gb_e_{fmt}_{i}"}
        if b.get("icon"): btn["icon_custom_emoji_id"] = b["icon"]
        if b.get("style") in ["primary", "success", "danger"]: btn["style"] = b["style"]
        kb.append([btn])
    kb.append([{"text": "Add Button", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"gb_add_{fmt}", "style": "success"},
               {"text": "Preview", "icon_custom_emoji_id": "5190645917711114179", "callback_data": f"gb_prev_{fmt}", "style": "primary"}])
    kb.append([{"text": "Reset Default", "icon_custom_emoji_id": "5192812028632274956", "callback_data": f"gb_rst_{fmt}", "style": "danger"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_otp_groups", "style": "primary"}])
    txt = render_body_text(
        f"🔘 <b>OTP Group Buttons ({gb_fmt_name(fmt)} Format)</b>\n\n"
        f"যে বাটন এডিট করতে চান সেটাতে চাপ দিন।\n"
        f"📋 = OTP কপি বাটন | ↪ = আগের বাটনের পাশে (একই লাইনে)\n\n"
        f"<i>লেখায় {{otp}} দিলে OTP কোড, {{sms}} দিলে পুরো মেসেজ বসবে। লিংকে {{bot}} দিলে বটের লিংক বসবে।</i>"
    )
    return txt, {"inline_keyboard": kb}

def gb_edit_view(fmt, i):
    b = get_grp_btns(fmt)[i]
    style = b.get("style", "default") or "default"
    vis = b.get("visible", True)
    same = b.get("same_row", False)
    is_url = b.get("type") != "otp"
    emo = f'<tg-emoji emoji-id="{b["icon"]}">⭐</tg-emoji>' if b.get("icon") else "None"
    txt = render_body_text(
        f"🔘 <b>Edit Group Button ({gb_fmt_name(fmt)})</b>\n━━━━━━━━━━━━━━━\n"
        f"<b>Name:</b> {html.escape(str(b.get('text', '')))}\n"
        f"<b>Type:</b> {'Link Button' if is_url else 'OTP Copy Button'}\n"
        + (f"<b>Link:</b> {html.escape(str(b.get('url', '')))}\n" if is_url else "")
        + f"<b>Emoji:</b> {emo}\n<b>Style:</b> {style}\n"
        f"<b>Visible:</b> {'YES' if vis else 'NO'}\n"
        f"<b>Position:</b> {'Same row as previous' if same else 'New row'}\n━━━━━━━━━━━━━━━"
    )
    kb = [
        [{"text": "Rename", "icon_custom_emoji_id": "5395444784611480792", "callback_data": f"gb_ren_{fmt}_{i}", "style": "primary"}]
    ]
    if is_url:
        kb[0].append({"text": "Change Link", "icon_custom_emoji_id": "5420517437885943844", "callback_data": f"gb_url_{fmt}_{i}", "style": "primary"})
    kb += [
        [{"text": "Set Emoji", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"gb_emo_{fmt}_{i}", "style": "success"},
         {"text": "Remove Emoji", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"gb_remo_{fmt}_{i}", "style": "danger"}],
        [{"text": f"Style: {style}", "icon_custom_emoji_id": "5190751148704833975", "callback_data": f"gb_sty_{fmt}_{i}", "style": style if style in ["primary", "success", "danger"] else "primary"},
         {"text": "Visible" if vis else "Hidden", "icon_custom_emoji_id": "5352694861990501856" if vis else "5334807341109908955", "callback_data": f"gb_vis_{fmt}_{i}", "style": "success" if vis else "danger"}],
        [{"text": "Same Row: YES" if same else "Same Row: NO", "icon_custom_emoji_id": "5352638632278660622", "callback_data": f"gb_row_{fmt}_{i}", "style": "primary"}],
        [{"text": "Move Up", "icon_custom_emoji_id": "5420618897898381296", "callback_data": f"gb_up_{fmt}_{i}", "style": "primary"},
         {"text": "Move Down", "icon_custom_emoji_id": "5420618897898381296", "callback_data": f"gb_dn_{fmt}_{i}", "style": "primary"}],
        [{"text": "Delete Button", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"gb_del_{fmt}_{i}", "style": "danger"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"gb_list_{fmt}", "style": "danger"}]
    ]
    return txt, {"inline_keyboard": kb}

def gb_cancel_kb(fmt, i=None):
    cb = f"gb_e_{fmt}_{i}" if i is not None else f"gb_list_{fmt}"
    return {"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": cb, "style": "danger"}]]}

def gb_extract_emoji(msg):
    text = msg.get("text", "") or ""
    for ent in msg.get("entities", []) or []:
        if ent.get("type") == "custom_emoji":
            b_text = text.encode('utf-16-le')
            ch = b_text[ent["offset"]*2:(ent["offset"]+ent["length"])*2].decode('utf-16-le')
            return ent.get("custom_emoji_id"), ch
    return None, ""

def build_otp_table_rich(num, otp, msg_text, iso, flag_char, service_name, lang_name, bot_url, copy_btn=True, premium=True, rich_btn=True):
    clean = str(num).replace("+", "").replace(" ", "").replace("-", "")
    prefix = clean[:6]
    last2 = clean[-2:] if len(clean) >= 2 else clean
    one_line = " ".join(str(msg_text).split())
    if len(one_line) > 40: one_line = one_line[:40]
    if not one_line: one_line = f"{otp} is your code"

    def cell(icon, text, is_faded=False, icon_id=None):
        if icon and premium and icon_id:
            cell_text = [otp_table_emoji(icon_id, icon), f" {text}"]
        else:
            cell_text = f"{icon} {text}" if icon else text
        cell_data = {"text": cell_text, "align": "left", "valign": "middle"}
        if is_faded: cell_data["is_header"] = True
        return cell_data

    def btn_label(icon_id, icon_char, label):
        # রিচ মেসেজের বাটনে প্রিমিয়াম ইমোজি লেবেলের ভেতরে বসাতে হয়
        if premium and rich_btn:
            em = otp_table_emoji(icon_id, None)
            if isinstance(em, dict):
                return [em, f" {label}"]
        return label

    if premium:
        try:
            _, _, flag_eid = get_flag_info_from_num(str(num))
        except Exception:
            flag_eid = None
        srv_eid, srv_char = otp_table_service_emoji_id(service_name)
        otp_table_load_alts([flag_eid, srv_eid, OTP_TABLE_E_PREFIX, OTP_TABLE_E_NUMBER, OTP_TABLE_E_OTP, OTP_TABLE_E_CHANNEL, OTP_TABLE_E_NUMBTN] + [b.get("icon") for b in get_grp_btns("t") if b.get("icon")])
        heading_text = [
            otp_table_emoji(flag_eid, flag_char or "🌍"),
            f" {iso} · ",
            otp_table_emoji(srv_eid, srv_char),
            f" {str(service_name).upper()} · {str(lang_name).upper()}"
        ]
    else:
        heading_text = f"{flag_char} {iso} · {str(service_name).upper()} · {str(lang_name).upper()}"

    # 🔘 অ্যাডমিন প্যানেল থেকে কন্ট্রোল করা বাটন
    btn_blocks = []
    for row in gb_rows("t"):
        r_btns = []
        for b in row:
            label = gb_fill(b.get("text", ""), otp, one_line)[:60] or "•"
            icon = b.get("icon") or ""
            bt = {"text": btn_label(icon, "⭐", label) if icon else label}
            if icon: bt["icon_custom_emoji_id"] = icon
            if b.get("style") in ["primary", "success", "danger"]: bt["style"] = b["style"]
            if b.get("type") == "otp":
                if copy_btn: bt["copy_text"] = {"text": str(otp)}
                else: bt["callback_data"] = "ignore"
            else:
                u = gb_url(b.get("url"), bot_url)
                if not u: continue
                bt["url"] = u
            r_btns.append(bt)
        if r_btns:
            btn_blocks.append({"type": "buttons", "align": "center", "buttons": r_btns})

    # Medium-size heading; keep it readable without looking oversized.
    # Number display: first 5 real digits + mask + last 2 digits.
    number_preview = f"{clean[:5]}{html.escape(get_mask_text('•••••'))}{last2}" if len(clean) >= 8 else mask_number(clean)

    blocks = [
        {"type": "heading", "size": 4, "text": heading_text},
        {"type": "table", "is_bordered": True, "cells": [
            [cell("❯", "PREFIX", True, OTP_TABLE_E_PREFIX), cell(None, prefix)],
            [cell("📞", "NUMBER", True, OTP_TABLE_E_NUMBER), cell(None, f"+{number_preview}")],
            [cell("💬", "OTP", True, OTP_TABLE_E_OTP), cell(None, str(otp))],
        ]},
    ] + btn_blocks
    return {"blocks": blocks, "skip_entity_detection": True}

def send_otp_to_group(num, otp, msg_text, app_name="Service"):
    display_num = f"+{num}" if not str(num).startswith("+") else str(num)
    masked = mask_number(display_num)
    char, iso = get_flag_and_code(num)
    lang = detect_language(msg_text)
    lang_name = LANG_MAP.get(lang, "English") if 'LANG_MAP' in globals() else lang.replace("#", "")
    
    # 🌟 FIX: গ্রুপেও স্মার্ট ট্র্যাকিংয়ের জন্য num=num যুক্ত করা হলো
    app_full_name, prem_app_html = get_service_info_html(app_name, msg_text, num=num)
    
    bot_url = f"https://t.me/{BOT_USERNAME.replace('@', '')}" if BOT_USERNAME else "https://t.me/demo_nums_bot"
    dev_url = "http://t.me/Zynex_Developer" # এখানে তোমার নতুন লিংকটি বসিয়ে দাও
    
    # মেসেজ বাবলটি চওড়া করার জন্য একটি অদৃশ্য লাইন (Invisible Spacer)
    # মেসেজ বাবলটি চওড়া করার জন্য একটি দৃশ্যমান প্রিমিয়াম লাইন
    spacer = "━━━━━━━━━━━━━━━━━━━━━━"
    
    display_msg = render_body_text(
        f"{get_flag_info_html(display_num)} {iso} | {prem_app_html} {masked} | <tg-emoji emoji-id=\"5388632425314140043\">🔊</tg-emoji> {lang_name}\n"
        f"{spacer}\n"
        f"<tg-emoji emoji-id=\"5415873590396480966\">💬</tg-emoji> <code>{html.escape(msg_text)}</code>"
    )
    
    kb = gb_normal_keyboard(otp, msg_text, bot_url)  # 🔘 অ্যাডমিন প্যানেল থেকে কন্ট্রোল করা বাটন
    
    use_table = bot_settings.get("otp_format", "normal") == "table"
    rich_payloads = []
    if use_table:
        # ক্রম: প্রিমিয়াম+কপি → প্রিমিয়াম → সাধারণ ইমোজি+কপি → সাধারণ ইমোজি
        for prem, cp, rb in ((True, True, True), (True, True, False), (True, False, False), (False, True, False), (False, False, False)):
            try:
                rich_payloads.append(build_otp_table_rich(num, otp, msg_text, iso, char, app_full_name, lang_name, bot_url, copy_btn=cp, premium=prem, rich_btn=rb))
            except Exception as e:
                print(f"Table build error: {e}")

    for fw in bot_settings.get("fw_groups", []):
        sent_ok = False
        errors = []
        for v_idx, rp in enumerate(rich_payloads):
            try:
                r = api_call("sendRichMessage", {"chat_id": fw["chat_id"], "rich_message": rp})
                if r.get("ok"):
                    sent_ok = True
                    break
                errors.append(f"V{v_idx+1}: {r.get('description')}")
                print(f"Table send failed V{v_idx+1}: {r.get('description')}")
            except Exception as e:
                errors.append(f"V{v_idx+1}: {e}")
                print(f"Table send error: {e}")
        # প্রথমবার প্রিমিয়াম টেবিল ব্যর্থ হলে মালিককে একবার কারণ জানানো (ডিবাগের জন্য)
        if errors and not OTP_TABLE_DIAG_SENT["done"]:
            OTP_TABLE_DIAG_SENT["done"] = True
            try:
                send_message(OWNER_ID, "⚠️ <b>OTP Table debug</b>\n" + html.escape("\n".join(errors))[:3500])
            except Exception:
                pass
        if not sent_ok:
            send_message(fw["chat_id"], display_msg, reply_markup={"inline_keyboard": kb} if kb else None)

# ==========================================
# 🎧 LIVE SUPPORT SYSTEM (Normal Support ↔ Live Support)
# ==========================================
LS_MSG_MAP = {}        # (admin_chat_id, admin_msg_id) -> user_id  (অ্যাডমিন রিপ্লাই করলে কাকে যাবে)
LS_USER_MSG_MAP = {}   # (user_id, user_msg_id) -> True  (ইউজারের কাছে যাওয়া রিপ্লাই মেসেজ)
LS_RATE = {}           # user_id -> [timestamps]  (স্প্যাম আটকানোর জন্য)
LS_ACTIVE = {}         # user_id -> last message time

def is_live_support():
    return bot_settings.get("support_mode", "normal") == "live"

def ls_enabled():
    # লাইভ চ্যাট চালু আছে কি না (LIVE বা BOTH মোডে)
    return bot_settings.get("support_mode", "normal") in ["live", "both"]

def ls_both_mode():
    return bot_settings.get("support_mode", "normal") == "both"

LS_CHAT_BTN = {"text": "Live Chat", "icon_custom_emoji_id": "5395444784611480792", "callback_data": "ls_open", "style": "success"}

def ls_admin_ids():
    ids = [OWNER_ID]
    for a in bot_settings.get("admins", []):
        try:
            a = int(a)
            if a not in ids: ids.append(a)
        except Exception:
            pass
    return ids

def ls_admin_view():
    live = is_live_support()
    mode = bot_settings.get("support_mode", "normal")
    mode_name = {"normal": "NORMAL SUPPORT", "live": "LIVE SUPPORT", "both": "BOTH (Live Chat + Support)"}.get(mode, "NORMAL SUPPORT")
    now_t = time.time()
    active = len([u for u, t in LS_ACTIVE.items() if now_t - t < 3600])
    txt = render_body_text(
        f"🎧 <b>Support System</b>\n━━━━━━━━━━━━━━━\n"
        f"<b>Mode:</b> {mode_name}\n"
        f"<b>Active chats (last 1h):</b> {active}\n━━━━━━━━━━━━━━━\n"
        f"<b>Normal:</b> ইউজার Support চাপলে Contact Support লিংক পাবে।\n"
        f"<b>Live:</b> ইউজার বটের ভেতরেই মেসেজ লিখবে, সব অ্যাডমিন বটে নোটিফিকেশন পাবে এবং বট থেকেই রিপ্লাই দিতে পারবে।\n"
        f"<b>Both:</b> ইউজার Support চাপলে দুইটা বাটনই পাবে — <b>Live Chat</b> (বটের ভেতরে মেসেজ) আর <b>Contact Support</b> (অ্যাডমিনের আইডিতে নিয়ে যাবে)।\n\n"
        f"<i>রিপ্লাই দিতে: ইউজারের মেসেজের নিচের Reply বাটন চাপুন, অথবা মেসেজটিতে টেলিগ্রামের Reply (সোয়াইপ) করে লিখুন।</i>"
    )
    def _mb(code, label):
        on = (mode == code)
        return {"text": label + (" ✓" if on else ""), "callback_data": f"ls_mode_{code}", "style": "success" if on else "primary"}
    kb = [
        [_mb("normal", "Normal"), _mb("live", "Live"), _mb("both", "Both")],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]
    return txt, {"inline_keyboard": kb}

def ls_user_open(chat_id):
    user_states[chat_id] = "live_support"
    LS_ACTIVE[str(chat_id)] = time.time()
    txt = render_body_text(
        "🎧 <b>Live Support</b>\n━━━━━━━━━━━━━━━\n"
        "আপনার সমস্যাটি এখানে লিখে পাঠান। চাইলে ছবি, ভয়েস বা ফাইলও পাঠাতে পারেন।\n"
        "Admin এই চ্যাটেই আপনাকে রিপ্লাই দিবে।\n\n"
        "<i>Please type your message below. Our admin will reply here.</i>"
    )
    kb = {"inline_keyboard": [[{"text": "End Chat", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "ls_uend", "style": "danger"}]]}
    send_message(chat_id, txt, reply_markup=kb)

def ls_user_header(msg):
    fr = msg.get("from", {}) or {}
    uid = fr.get("id", msg["chat"]["id"])
    name = html.escape(str(fr.get("first_name", "") + (" " + fr.get("last_name", "") if fr.get("last_name") else "")).strip() or "User")
    uname = f"@{fr['username']}" if fr.get("username") else "No Username"
    return uid, f"📩 <b>New Support Message</b>\n👤 <b>{name}</b> | {html.escape(uname)}\n🆔 <code>{uid}</code>"

def ls_forward_to_admins(msg):
    uid, header = ls_user_header(msg)
    LS_ACTIVE[str(uid)] = time.time()
    kb = {"inline_keyboard": [[
        {"text": "Reply", "icon_custom_emoji_id": "5395444784611480792", "callback_data": f"ls_r_{uid}", "style": "success"},
        {"text": "End Chat", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"ls_end_{uid}", "style": "danger"}
    ]]}
    sent_any = False
    for aid in ls_admin_ids():
        try:
            if msg.get("text"):
                r = send_message(aid, f"{header}\n━━━━━━━━━━━━━━━\n💬 {html.escape(msg['text'])}", reply_markup=kb)
            else:
                cap = msg.get("caption", "")
                r = api_call("copyMessage", {"chat_id": aid, "from_chat_id": msg["chat"]["id"], "message_id": msg["message_id"],
                                             "caption": (f"{header}\n━━━━━━━━━━━━━━━\n💬 {html.escape(cap)}" if cap else header)[:1000],
                                             "parse_mode": "HTML", "reply_markup": kb})
                if not r.get("ok"):
                    send_message(aid, header, reply_markup=kb)
                    r = api_call("copyMessage", {"chat_id": aid, "from_chat_id": msg["chat"]["id"], "message_id": msg["message_id"]})
            mid = (r.get("result") or {}).get("message_id") if r else None
            if mid:
                LS_MSG_MAP[(aid, mid)] = uid
                sent_any = True
        except Exception as e:
            print(f"Live support forward error: {e}")
    if len(LS_MSG_MAP) > 5000:
        for k in list(LS_MSG_MAP.keys())[:1000]: LS_MSG_MAP.pop(k, None)
    return sent_any

def ls_send_reply(admin_id, msg, uid):
    kb = {"inline_keyboard": [[{"text": "Reply to Support", "icon_custom_emoji_id": "5395444784611480792", "callback_data": "ls_open", "style": "success"}]]}
    head = "🎧 <b>Support Reply</b>\n━━━━━━━━━━━━━━━\n"
    if msg.get("text"):
        r = send_message(int(uid), head + html.escape(msg["text"]), reply_markup=kb)
    else:
        cap = msg.get("caption", "")
        r = api_call("copyMessage", {"chat_id": int(uid), "from_chat_id": admin_id, "message_id": msg["message_id"],
                                     "caption": (head + html.escape(cap))[:1000], "parse_mode": "HTML", "reply_markup": kb})
    ok = bool(r and r.get("ok"))
    if ok:
        LS_ACTIVE[str(uid)] = time.time()
        # অন্য অ্যাডমিনদের জানানো যে রিপ্লাই দেওয়া হয়েছে
        who = html.escape(str((msg.get("from") or {}).get("first_name", "Admin")))
        for aid in ls_admin_ids():
            if aid != admin_id:
                try: send_message(aid, render_body_text(f"✅ <b>{who}</b> replied to <code>{uid}</code>"))
                except Exception: pass
    return ok

def ls_rate_ok(uid):
    now_t = time.time()
    arr = [t for t in LS_RATE.get(uid, []) if now_t - t < 60]
    arr.append(now_t)
    LS_RATE[uid] = arr
    return len(arr) <= 10

# ==========================================
# 💾 BACKUP / RESTORE SYSTEM
# ==========================================
BACKUP_TYPE = "zynex_otp_bot_backup"

def _bk_encode(v):
    if isinstance(v, datetime):
        return {"__ts__": v.isoformat()}
    if isinstance(v, dict):
        return {str(k): _bk_encode(x) for k, x in v.items()}
    if isinstance(v, (list, tuple, set)):
        return [_bk_encode(x) for x in v]
    if isinstance(v, (str, int, float, bool)) or v is None:
        return v
    return str(v)

def _bk_decode(v):
    if isinstance(v, dict):
        if set(v.keys()) == {"__ts__"}:
            try: return datetime.fromisoformat(v["__ts__"])
            except Exception: return v["__ts__"]
        return {k: _bk_decode(x) for k, x in v.items()}
    if isinstance(v, list):
        return [_bk_decode(x) for x in v]
    return v

def bk_menu_view():
    txt = render_body_text(
        "💾 <b>Backup / Restore</b>\n━━━━━━━━━━━━━━━\n"
        "<b>📥 Backup:</b> বটের সব ডেটা (সেটিংস, প্যানেল, API Key, নাম্বার ফাইল, ইউজার, ব্যালেন্স, উইথড্র, লিডারবোর্ড) একটি ফাইলে ডাউনলোড হবে।\n\n"
        "<b>📤 Restore:</b> আগে ডাউনলোড করা Backup ফাইলটি পাঠালে সব ডেটা আবার বটে ফিরে আসবে।\n━━━━━━━━━━━━━━━\n"
        "<i>নিয়মিত Backup নিয়ে রাখুন, সার্ভার বদলালে বা ডেটা হারালে কাজে লাগবে।</i>"
    )
    kb = {"inline_keyboard": [
        [{"text": "Backup", "icon_custom_emoji_id": "6026239398650056451", "callback_data": "bk_do", "style": "success"},
         {"text": "Restore", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "bk_restore", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]
    ]}
    return txt, kb

def send_document_caption(chat_id, filename, content, caption=""):
    try:
        r = requests.post(f"{BASE_URL}/sendDocument", data={"chat_id": chat_id, "caption": caption[:1000], "parse_mode": "HTML"},
                          files={"document": (filename, content)}, timeout=120)
        return r.json()
    except Exception as e:
        return {"ok": False, "description": str(e)}

def create_backup(admin_id):
    status = send_message(admin_id, render_body_text("⏳ <b>Creating backup...</b>\nএকটু অপেক্ষা করুন।"))
    status_id = (status.get("result") or {}).get("message_id") if status else None
    data = {
        "type": BACKUP_TYPE,
        "version": 1,
        "created": datetime.now(timezone(timedelta(hours=6))).strftime("%Y-%m-%d %I:%M %p"),
        "bot_username": str(BOT_USERNAME),
        "local_db": {
            "bot_settings": bot_settings,
            "number_batches": number_batches,
            "used_numbers_list": used_numbers_list,
            "total_uploaded_stats": total_uploaded_stats,
            "total_assigned_stats": total_assigned_stats,
            "recent_traffic": recent_traffic,
            "stex_assigned_numbers": stex_assigned_numbers,
            "voltx_assigned_numbers": voltx_assigned_numbers,
            "zebrasms_assigned_numbers": zebrasms_assigned_numbers,
            "yesms_assigned_numbers": yesms_assigned_numbers,
            "zenex_assigned_numbers": globals().get("zenex_assigned_numbers", {}),
            "processed_otps": list(processed_otps)[-20000:],
            "assigned_number_rates": assigned_number_rates,
            "bulk_number_owners": _bulk_owners_snapshot()
        },
        "users_list": list(all_known_users),
        "firestore": {"users": {}, "withdrawals": {}, "lb_state": {}}
    }
    if db:
        try:
            for d in db.collection('users').stream():
                data["firestore"]["users"][d.id] = d.to_dict() or {}
        except Exception as e:
            print(f"Backup users error: {e}")
        try:
            for d in db.collection('withdrawals').stream():
                data["firestore"]["withdrawals"][d.id] = d.to_dict() or {}
        except Exception as e:
            print(f"Backup withdrawals error: {e}")
        try:
            d = db.collection('settings').document('lb_state').get()
            if d.exists: data["firestore"]["lb_state"] = d.to_dict() or {}
        except Exception as e:
            print(f"Backup lb error: {e}")
    # মেমোরিতে থাকা লেটেস্ট ইউজার ডেটা
    for uid, ud in list(user_cache.items()):
        if isinstance(ud, dict):
            data["firestore"]["users"][str(uid)] = ud
    content = json.dumps(_bk_encode(data), ensure_ascii=False).encode("utf-8")
    fname = f"Backup_{str(BOT_USERNAME).replace('@', '')}_{datetime.now(timezone(timedelta(hours=6))).strftime('%Y%m%d_%H%M')}.json"
    manual = (
        "📦 <b>ব্যাকআপ ফাইল তৈরি হয়েছে!</b>\n━━━━━━━━━━━━━━━\n"
        "📖 <b>ব্যবহারের নিয়ম:</b>\n"
        "১. নিচের ফাইলটি অবশ্যই <b>ডাউনলোড</b> করে ফোন/কম্পিউটারে নিরাপদ জায়গায় রেখে দিন।\n"
        "২. ফাইলের নাম বা ভেতরের লেখা কোনোভাবেই বদলাবেন না।\n"
        "৩. ডেটা ফিরিয়ে আনতে: Admin Panel → System Settings → Backup / Restore → <b>Restore</b> চাপুন, তারপর এই ফাইলটি পাঠিয়ে দিন।\n"
        "৪. এই ফাইলে API Key ও সব ইউজারের তথ্য আছে, তাই অন্য কাউকে দিবেন না।\n━━━━━━━━━━━━━━━\n"
        f"👥 Users: {len(data['firestore']['users']) or len(data['users_list'])} | 📂 Number Files: {len(number_batches)}\n"
        f"🕒 {data['created']}"
    )
    send_message(admin_id, render_body_text(manual))
    r = send_document_caption(admin_id, fname, content, caption="💾 Backup File — ডাউনলোড করে রাখুন")
    if status_id:
        try: delete_message(admin_id, status_id)
        except Exception: pass
    if not r.get("ok"):
        send_message(admin_id, render_body_text(f"❌ Backup পাঠানো যায়নি: {html.escape(str(r.get('description', '')))}"))

def restore_backup(admin_id, data):
    global bot_settings, number_batches, used_numbers_list, total_uploaded_stats, total_assigned_stats, recent_traffic
    global stex_assigned_numbers, voltx_assigned_numbers, processed_otps, assigned_number_rates
    status = send_message(admin_id, render_body_text("⏳ <b>Restoring data...</b>\nদয়া করে অপেক্ষা করুন, বট বন্ধ করবেন না।"))
    status_id = (status.get("result") or {}).get("message_id") if status else None
    try:
        ldb = data.get("local_db", {}) or {}
        saved = ldb.get("bot_settings", {}) or {}
        for k, v in saved.items():
            bot_settings[k] = v
        for m_key, m_val in DEFAULT_CUSTOM_MESSAGES.items():
            bot_settings.setdefault("custom_messages", {})
            if m_key not in bot_settings["custom_messages"]:
                bot_settings["custom_messages"][m_key] = json.loads(json.dumps(m_val))
        number_batches = ldb.get("number_batches", {}) or {}
        used_numbers_list = ldb.get("used_numbers_list", []) or []
        total_uploaded_stats = ldb.get("total_uploaded_stats", 0) or 0
        total_assigned_stats = ldb.get("total_assigned_stats", 0) or 0
        recent_traffic = ldb.get("recent_traffic", []) or []
        stex_assigned_numbers = ldb.get("stex_assigned_numbers", {}) or {}
        voltx_assigned_numbers = ldb.get("voltx_assigned_numbers", {}) or {}
        globals()["zenex_assigned_numbers"] = ldb.get("zenex_assigned_numbers", {}) or {}
        processed_otps = set(ldb.get("processed_otps", []) or [])
        assigned_number_rates = ldb.get("assigned_number_rates", {}) or {}
        with bulk_owner_lock:
            bulk_number_owners.clear()
            _rb = ldb.get("bulk_number_owners", {}) or {}
            if isinstance(_rb, dict):
                bulk_number_owners.update(_rb)
            _bulk_suffix["built"] = False
        save_db()

        for u in data.get("users_list", []) or []:
            all_known_users.add(str(u))
        fs = data.get("firestore", {}) or {}
        users = fs.get("users", {}) or {}
        for u in users.keys():
            all_known_users.add(str(u))
        _save_users_list()

        done = 0
        if db:
            for coll in ["users", "withdrawals"]:
                items = list((fs.get(coll, {}) or {}).items())
                for i in range(0, len(items), 400):
                    batch = db.batch()
                    for doc_id, doc_data in items[i:i+400]:
                        batch.set(db.collection(coll).document(str(doc_id)), doc_data)
                    batch.commit()
                    done += len(items[i:i+400])
                    if status_id and coll == "users":
                        try: edit_message(admin_id, status_id, render_body_text(f"⏳ <b>Restoring users...</b>\n📊 {min(i+400, len(items))} / {len(items)}"))
                        except Exception: pass
            lbs = fs.get("lb_state", {}) or {}
            if lbs:
                # অন্য দিনের লিডারবোর্ড কাউন্ট ফিরিয়ে আনা হবে না (যাতে রিওয়ার্ড দ্বিতীয়বার না যায়)
                if lbs.get("day") != lb_today():
                    lbs["counts"] = {}
                    lbs["day"] = lb_today()
                db.collection('settings').document('lb_state').set(lbs)
                try: lb_load()
                except Exception: pass
        # মেমোরির পুরনো ইউজার ডেটা মুছে নতুন ডেটা বসানো
        user_cache.clear()
        for uid, ud in users.items():
            if isinstance(ud, dict):
                user_cache[str(uid)] = ud
        save_db()
        if status_id:
            try: delete_message(admin_id, status_id)
            except Exception: pass
        send_message(admin_id, render_body_text(
            f"✅ <b>Restore Complete!</b>\n━━━━━━━━━━━━━━━\n"
            f"⚙️ Settings: Restored\n📂 Number Files: {len(number_batches)}\n"
            f"👥 Users: {len(users) or len(data.get('users_list', []))}\n"
            f"💸 Withdrawals: {len(fs.get('withdrawals', {}) or {})}\n━━━━━━━━━━━━━━━\n"
            f"<i>সব কিছু ঠিকমতো কাজ করার জন্য একবার বট Restart দিন।</i>"
        ), reply_markup=admin_panel_keyboard())
    except Exception as e:
        send_message(admin_id, render_body_text(f"❌ <b>Restore failed:</b> {html.escape(str(e))}"))

# ==========================================
# 📋 ALL USER INFO EXPORT (Admin)
# ==========================================
def export_all_users_info(admin_id):
    status = send_message(admin_id, render_body_text("⏳ <b>Collecting all user info...</b>"))
    status_id = status.get("result", {}).get("message_id") if status else None
    balances = {}
    # ১. Firestore থেকে সব ইউজারের ব্যালেন্স
    if db:
        try:
            for d in db.collection('users').stream():
                x = d.to_dict() or {}
                balances[str(d.id)] = float(x.get("balance", 0.0) or 0.0)
        except Exception as e:
            print(f"All user info error: {e}")
    # মেমোরিতে থাকা লেটেস্ট ব্যালেন্স দিয়ে আপডেট
    for uid, data in list(user_cache.items()):
        try: balances[str(uid)] = float(data.get("balance", 0.0) or 0.0)
        except Exception: pass

    all_ids = set(str(u) for u in all_known_users) | set(balances.keys())
    all_ids = sorted([u for u in all_ids if u.lstrip("-").isdigit()], key=lambda x: int(x))

    # ২. যাদের username জানা নেই, টেলিগ্রাম থেকে একবার এনে মনে রাখা
    missing = [u for u in all_ids if not lb_names.get(u)]
    for i, u in enumerate(missing, 1):
        try:
            r = api_call("getChat", {"chat_id": int(u)})
            uname = (r.get("result") or {}).get("username") or ""
            if uname: lb_names[u] = uname
        except Exception:
            pass
        if status_id and i % 100 == 0:
            try: edit_message(admin_id, status_id, render_body_text(f"⏳ <b>Fetching usernames...</b>\n📊 {i} / {len(missing)}"))
            except Exception: pass
        time.sleep(0.04)
    if missing:
        lb_flags["dirty"] = True  # নতুন পাওয়া username গুলো সেভ হবে

    # ৩. ফাইল তৈরি
    now_str = datetime.now(timezone(timedelta(hours=6))).strftime("%Y-%m-%d %I:%M %p")
    total_bal = sum(balances.get(u, 0.0) for u in all_ids)
    lines = [
        "ALL USER INFO",
        f"Total Users: {len(all_ids)}",
        f"Total Balance: {total_bal:.2f} TK",
        f"Generated: {now_str} (BD Time)",
        "=" * 50,
        ""
    ]
    for n, u in enumerate(all_ids, 1):
        uname = lb_names.get(u, "")
        uname_txt = f"@{uname}" if uname else "No Username"
        lines.append(f"{n}. Chat ID: {u} | Username: {uname_txt} | Balance: {balances.get(u, 0.0):.2f} TK")
    content = "\n".join(lines).encode("utf-8")
    send_document(admin_id, "All_Users_Info.txt", content)
    if status_id:
        try: edit_message(admin_id, status_id, render_body_text(f"✅ <b>All User Info Ready!</b>\n👥 Total Users: {len(all_ids)}"))
        except Exception: pass

# ==========================================
# Message Handler
# ==========================================
def handle_message(msg):
    global total_uploaded_stats
    chat_id = msg["chat"]["id"]
    chat_type = msg["chat"].get("type", "private")
    
    if chat_type != "private":
        return
        
    text = msg.get("text", "")
    register_user_local(chat_id) # 🌟 Save User locally for Free Broadcasts!
    lb_note_user(msg)

    if is_user_banned(chat_id):
        send_message(chat_id, render_body_text("🚫 <b>You are banned from using this bot!</b>\nIf you think this is a mistake, please contact support."))
        return
    
    # --- REFERRAL FIX: Save inviter BEFORE Force Join ---
    if text.startswith("/start"):
        parts = text.split()
        if len(parts) > 1 and parts[1].isdigit():
            inviter = int(parts[1])
            if inviter != chat_id:
                if db:
                    doc = db.collection('users').document(str(chat_id)).get()
                    if not doc.exists:
                        get_user(chat_id)
                        db.collection('users').document(str(chat_id)).update({"referred_by": inviter, "ref_paid": False})
                        
    if not check_force_join(chat_id):
        send_force_join_msg(chat_id)
        return
        
    # 🎛 রিনেম করা মেইন মেনু বাটনকে আসল কমান্ডে রূপান্তর
    if user_states.get(chat_id, "") not in ["wait_for_mmb_rename", "wait_for_mmb_emoji"]:
        text, mmb_status = mmb_resolve(chat_id, text)
        if mmb_status != "ok":
            if chat_id in user_states: del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
            note = "🔄 <b>Menu Updated!</b>\nনিচের নতুন মেনু ব্যবহার করুন।" if mmb_status == "old" else "❌ This option is not available right now."
            send_message(chat_id, render_body_text(note), reply_markup=main_menu(chat_id))
            return

    # 🎧 অ্যাডমিন টেলিগ্রামের Reply (সোয়াইপ) দিয়ে সাপোর্ট মেসেজের উত্তর দিলে
    rt = msg.get("reply_to_message")
    if rt and is_admin(chat_id) and (chat_id, rt.get("message_id")) in LS_MSG_MAP and chat_id not in user_states:
        target = LS_MSG_MAP[(chat_id, rt.get("message_id"))]
        ok = ls_send_reply(chat_id, msg, target)
        send_message(chat_id, render_body_text("✅ Reply sent!" if ok else "❌ Reply পাঠানো যায়নি (ইউজার হয়তো বট ব্লক করেছে)।"))
        return

    MAIN_MENU_CMDS = ["Get Number", "Bulk Number", "Search Number", "Traffic", "Refer", "WITHDRAWAL", "My Profile", "Support", "Admin Panel", "2FA Online", "Leaderboard System", "Leaderboard", "Leaderboard Management", "Upload Number", "Delete Files", "Broadcast Message", "System Settings", "Used Numbers", "Unused Numbers", "Back to Main Menu", "Live Feed", "Profile", "Balance", "Daily Mission", "My OTP", "All User Info", "Temp Mail"]
    
    is_main_cmd = False
    if text in MAIN_MENU_CMDS or text.startswith("/start") or text.startswith("Switch Design"):
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]
        is_main_cmd = True
    
    if chat_id in user_states and not is_main_cmd:
        state = user_states[chat_id]
        
        # ===== 📦 Bulk Number admin states =====
        if state == "wait_for_bulk_file_limit" and text:
            uid_s = str(temp_data.get(chat_id, {}).get("bulk_uid", ""))
            b_id = temp_data.get(chat_id, {}).get("bulk_fid")
            info = (bot_settings.get("bulk_users") or {}).get(uid_s)
            if info is None or b_id not in number_batches:
                send_message(chat_id, render_body_text("❌ User or file not found."))
                user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
                return
            if not text.strip().isdigit() or int(text.strip()) > 5000:
                send_message(chat_id, render_body_text("❌ Send a number from 0 to 5000 (0 = use the default)."), reply_markup=get_cancel_kb())
                return
            v = int(text.strip())
            fl = info.setdefault("file_limits", {})
            if v > 0:
                fl[b_id] = v
            else:
                fl.pop(b_id, None)
            save_db()
            log_admin_action(chat_id, "Bulk file limit set", f"User {uid_s} file {b_id} -> {v}")
            m_id = temp_data[chat_id].get("msg_id")
            delete_message(chat_id, msg["message_id"])
            if m_id:
                edit_message(chat_id, m_id, bulk_user_text(uid_s), reply_markup=bulk_user_keyboard(uid_s))
            user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
            return

        elif state == "wait_for_bulk_daily" and text:
            uid_s = str(temp_data.get(chat_id, {}).get("bulk_uid", ""))
            info = (bot_settings.get("bulk_users") or {}).get(uid_s)
            if info is None:
                send_message(chat_id, render_body_text("❌ User not found."))
                user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
                return
            if not text.strip().isdigit() or int(text.strip()) > 1000000:
                send_message(chat_id, render_body_text("❌ Send a whole number (0 = unlimited)."), reply_markup=get_cancel_kb())
                return
            info["daily_limit"] = int(text.strip())
            save_db()
            log_admin_action(chat_id, "Bulk daily limit set", f"User {uid_s} -> {info['daily_limit']}")
            m_id = temp_data[chat_id].get("msg_id")
            delete_message(chat_id, msg["message_id"])
            if m_id:
                edit_message(chat_id, m_id, bulk_user_text(uid_s), reply_markup=bulk_user_keyboard(uid_s))
            user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
            return

        elif state == "wait_for_bulk_uid" and text:
            if not text.strip().isdigit():
                send_message(chat_id, render_body_text("❌ Invalid ID! Send a numeric User ID."), reply_markup=get_cancel_kb())
                return
            temp_data.setdefault(chat_id, {})["bulk_uid"] = int(text.strip())
            user_states[chat_id] = "wait_for_bulk_limit"
            send_message(chat_id, render_body_text("📝 How many numbers should this user get <b>per request</b>? (e.g. 100)"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_bulk_limit" and text:
            if not text.strip().isdigit() or not (1 <= int(text.strip()) <= 5000):
                send_message(chat_id, render_body_text("❌ Send a number between 1 and 5000."), reply_markup=get_cancel_kb())
                return
            limit = int(text.strip())
            target_uid = temp_data[chat_id]["bulk_uid"]
            _prev_bulk = bot_settings.setdefault("bulk_users", {}).get(str(target_uid)) or {}
            bot_settings["bulk_users"][str(target_uid)] = {
                "limit": limit, "added_by": chat_id,
                "added_at": _prev_bulk.get("added_at", int(time.time())),
                "files": list(_prev_bulk.get("files") or []),
                "file_limits": dict(_prev_bulk.get("file_limits") or {}),
                "daily_limit": _prev_bulk.get("daily_limit", 0),
                "day": _prev_bulk.get("day"), "taken": _prev_bulk.get("taken", 0)
            }
            save_db()
            log_admin_action(chat_id, "Bulk access granted", f"User {target_uid} limit {limit}")
            try:
                edit_message(chat_id, temp_data[chat_id]["msg_id"], bulk_access_text(), reply_markup=bulk_access_keyboard())
            except Exception:
                send_message(chat_id, bulk_access_text(), reply_markup=bulk_access_keyboard())
            try:
                send_message(target_uid, render_body_text(
                    f"✅ <b>Bulk Number access enabled!</b>\n\nYou can now take <b>{limit}</b> numbers per request as a .txt file.\nTap <b>Bulk Number</b> in the menu."
                ), reply_markup=main_menu(target_uid))
            except Exception:
                pass
            user_states.pop(chat_id, None)
            temp_data.pop(chat_id, None)
            return

        # 🌟 Auto Captcha Panel Setup Flow 
        if state == "wait_for_cpanel_url" and text:
            temp_data[chat_id]["p_data"]["login_url"] = text.strip()
            user_states[chat_id] = "wait_for_cpanel_user"
            send_message(chat_id, render_body_text("2️⃣ <b>Username</b>\n➡️ Panel এর Username দিন:"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_cpanel_user" and text:
            temp_data[chat_id]["p_data"]["username"] = text.strip()
            user_states[chat_id] = "wait_for_cpanel_pass"
            send_message(chat_id, render_body_text("3️⃣ <b>Password</b>\n➡️ Panel এর Password দিন:"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_cpanel_pass" and text:
            temp_data[chat_id]["p_data"]["password"] = text.strip()
            user_states[chat_id] = "wait_for_cpanel_msg_link"
            send_message(chat_id, render_body_text("4️⃣ <b>Message Link</b>\n➡️ যেখান থেকে SMS/OTP ডাটা (JSON) আসবে সেই Link দিন:"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_cpanel_msg_link" and text:
            temp_data[chat_id]["p_data"]["msg_link"] = text.strip()
            user_states[chat_id] = "wait_for_cpanel_num_col_name"
            send_message(chat_id, render_body_text("5️⃣ <b>Number Column Name</b>\n➡️ Data তে Number column এর নাম কী? (যেমন: number, phone):"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_cpanel_num_col_name" and text:
            temp_data[chat_id]["p_data"]["num_col_name"] = text.strip()
            user_states[chat_id] = "wait_for_cpanel_num_col_idx"
            send_message(chat_id, render_body_text("6️⃣ <b>Number Column Serial</b>\n➡️ Number Column এর Serial Number কত? (যেমন: 3, 5):"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_cpanel_num_col_idx" and text:
            if text.isdigit():
                temp_data[chat_id]["p_data"]["num_col_idx"] = int(text)
                user_states[chat_id] = "wait_for_cpanel_msg_col_name"
                send_message(chat_id, render_body_text("7️⃣ <b>Message Column Name</b>\n➡️ Message/OTP column এর নাম কী? (যেমন: message, sms):"), reply_markup=get_cancel_kb())
            else:
                 send_message(chat_id, render_body_text("❌ Please enter a valid number serial!"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_cpanel_msg_col_name" and text:
            temp_data[chat_id]["p_data"]["msg_col_name"] = text.strip()
            user_states[chat_id] = "wait_for_cpanel_msg_col_idx"
            send_message(chat_id, render_body_text("8️⃣ <b>Message Column Serial</b>\n➡️ Message Column এর Serial Number কত? (যেমন: 5, 7):"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_cpanel_msg_col_idx" and text:
            if text.isdigit():
                temp_data[chat_id]["p_data"]["msg_col_idx"] = int(text)
                temp_data[chat_id]["p_data"]["login_status"] = "⏳ Pending Auto-Login..."
                
                # Save the panel configuration
                bot_settings["panels"].append(temp_data[chat_id]["p_data"])
                save_db()
                
                send_message(chat_id, render_body_text(f"{PEM['ok']} <b>Auto Captcha Panel Added Successfully!</b>\nবট এখন থেকে নিজেই ব্যাকগ্রাউন্ডে ক্যাপচা সলভ করে লগিন করে নিবে।"), reply_markup=main_menu(chat_id))
                
                msg_id = temp_data[chat_id]["msg_id"]
                handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_cpt_panels", "id": "internal"})
                
                del user_states[chat_id]
                del temp_data[chat_id]
            else:
                 send_message(chat_id, render_body_text("❌ Please enter a valid number serial!"), reply_markup=get_cancel_kb())
            return

        # --- User Management Flows ---
        elif state == "wait_for_um_bal_uid" and text:
            target_uid_str = text.strip()
            if not target_uid_str.isdigit():
                send_message(chat_id, render_body_text("❌ Invalid ID! Please send a numeric User ID."), reply_markup=get_cancel_kb())
                return
            target_uid = int(target_uid_str)
            
            u_data = get_user(target_uid)
            current_bal = u_data.get('balance', 0.0)
            
            temp_data[chat_id]["target_uid"] = target_uid
            user_states[chat_id] = "wait_for_um_bal_amt"
            send_message(chat_id, render_body_text(f"✅ User found!\n💰 Current Balance: {current_bal} ৳\n\n📝 Send the amount to ADD (e.g. 50) or REMOVE (e.g. -50):"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_um_bal_amt" and text:
            try:
                amt = float(text.strip())
                target_uid = temp_data[chat_id]["target_uid"]
                update_balance(target_uid, amt)
                send_message(chat_id, render_body_text(f"{PEM['ok']} Balance updated successfully for {target_uid}!"), reply_markup=main_menu(chat_id))
                send_message(target_uid, render_body_text(f"🔔 Your balance has been adjusted by <b>{amt} ৳</b> by an Admin."))
                del user_states[chat_id]
                del temp_data[chat_id]
            except ValueError:
                send_message(chat_id, render_body_text("❌ Invalid amount! Please send a number."), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_um_ban_uid" and text:
            target_uid_str = text.strip()
            if not target_uid_str.isdigit():
                send_message(chat_id, render_body_text("❌ Invalid ID!"), reply_markup=get_cancel_kb())
                return
            target_uid = int(target_uid_str)
            
            u_data = get_user(target_uid)
            current_status = u_data.get("banned", False)
            new_status = not current_status
            u_data["banned"] = new_status
            
            if db:
                try:
                    db.collection('users').document(str(target_uid)).update({"banned": new_status})
                except: pass
                
            user_banned_cache[target_uid] = {'banned': new_status, 'time': time.time()}
            
            status_text = "BANNED 🚫" if new_status else "UNBANNED ✅"
            send_message(chat_id, render_body_text(f"✅ User {target_uid} has been {status_text}!"), reply_markup=main_menu(chat_id))
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_um_prof_uid" and text:
            target_uid_str = text.strip()
            if not target_uid_str.isdigit():
                send_message(chat_id, render_body_text("❌ Invalid ID!"), reply_markup=get_cancel_kb())
                return
            target_uid = int(target_uid_str)
            
            data = get_user(target_uid)
            is_verified = True if data.get('total_otps', 0) > 0 else data.get('verified', False)
            prof_text = f"""➖➖➖➖➖➖➖➖
👤 <b>USER PROFILE</b>
➖➖➖➖➖➖➖➖
🆔 ID: <code>{target_uid}</code>
💰 Balance: {data.get('balance', 0.0)} ৳
🤝 Total Refers: {data.get('total_refers', 0)}
🔐 Total OTPs: {data.get('total_otps', 0)}
✅ Verified: {is_verified}
🚫 Banned: {data.get('banned', False)}
➖➖➖➖➖➖➖➖"""
            kb = {"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "user_management", "style": "primary"}]]}
            send_message(chat_id, render_body_text(prof_text), reply_markup=kb)
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        # --- Menu Design Flow ---
        elif state == "wait_for_menu_text" and text:
            try:
                menu_key = temp_data[chat_id]["menu_key"]
                formatted_html_text = extract_premium_html(msg)
                
                bot_settings["custom_messages"][menu_key]["text"] = formatted_html_text
                save_db()
                
                delete_message(chat_id, msg["message_id"])
                
                preview_text = render_body_text(formatted_html_text)
                success_text = f"{PEM['ok']} <b>Message Body Updated successfully!</b>\n\n🎨 <b>Editing: {menu_key.upper()}</b>\n\nPreview of current Text:\n{preview_text}"
                edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(success_text), reply_markup=menu_edit_options_keyboard(menu_key))
            except Exception as e:
                send_message(chat_id, f"❌ Error saving text: {e}")
            finally:
                if chat_id in user_states: del user_states[chat_id]
                if chat_id in temp_data: del temp_data[chat_id]
            return
            
        elif state == "wait_for_menu_btn" and text:
            try:
                menu_key = temp_data[chat_id]["menu_key"]
                if "-" in text:
                    parts = text.split("-", 1)
                    btn_text = parts[0].strip()
                    btn_url = parts[1].strip()
                    
                    emoji_id = None
                    emoji_char = ""
                    for ent in msg.get("entities", []):
                        if ent.get("type") == "custom_emoji":
                            emoji_id = ent.get("custom_emoji_id")
                            offset = ent.get("offset", 0)
                            length = ent.get("length", 0)
                            b_text = text.encode('utf-16-le')
                            emoji_char = b_text[offset*2:(offset+length)*2].decode('utf-16-le')
                            break
                            
                    if emoji_char:
                        btn_text = btn_text.replace(emoji_char, "").strip()
                        
                    btn_data = {"text": btn_text, "url": btn_url, "style": "primary"}
                    if emoji_id:
                        btn_data["icon_custom_emoji_id"] = emoji_id
                        
                    bot_settings["custom_messages"][menu_key]["buttons"].append(btn_data)
                    save_db()
                    delete_message(chat_id, msg["message_id"])
                    edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"{PEM['gear']} <b>Edit Inline Buttons: {menu_key.upper()}</b>"), reply_markup=menu_buttons_list_keyboard(menu_key))
                else:
                    send_message(chat_id, render_body_text(f"{PEM['no']} Invalid format. Use <code>Button Text - https://link.com</code>"))
            except Exception as e:
                 pass
            finally:
                if chat_id in user_states: del user_states[chat_id]
                if chat_id in temp_data: del temp_data[chat_id]
            return

        elif state == "wait_mask_text" and text:
            t = text.strip()
            if len(t) > 20 or "\n" in t:
                send_message(chat_id, render_body_text("❌ সর্বোচ্চ 20 অক্ষর, এক লাইনে লিখুন। আবার পাঠান:"),
                             reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "mask_menu", "style": "danger"}]]})
                return
            bot_settings["mask_text"] = t
            save_db()
            try: delete_message(chat_id, msg["message_id"])
            except: pass
            mid = temp_data[chat_id]["msg_id"]
            del user_states[chat_id]
            del temp_data[chat_id]
            send_message(chat_id, render_body_text(f"✅ <b>Number Mask updated!</b>\nএখন থেকে গ্রুপে দেখাবে: <code>880{html.escape(t)}678</code>"),
                         reply_markup={"inline_keyboard": [[{"text": "Back to OTP Group", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_otp_groups", "style": "primary"}]]})
            return

        elif state == "live_support":
            if not ls_enabled():
                del user_states[chat_id]
                send_message(chat_id, render_body_text("ℹ️ Live Support এখন বন্ধ আছে। Support বাটন চাপুন।"), reply_markup=main_menu(chat_id))
                return
            if not ls_rate_ok(str(chat_id)):
                send_message(chat_id, render_body_text("⏳ খুব দ্রুত মেসেজ পাঠাচ্ছেন! একটু অপেক্ষা করে আবার পাঠান।"))
                return
            if ls_forward_to_admins(msg):
                send_message(chat_id, render_body_text("✅ <b>Message sent to support!</b>\nAdmin শীঘ্রই এখানে রিপ্লাই দিবে। আরও কিছু বলার থাকলে লিখতে থাকুন।"),
                             reply_markup={"inline_keyboard": [[{"text": "End Chat", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "ls_uend", "style": "danger"}]]})
            else:
                send_message(chat_id, render_body_text("❌ মেসেজ পাঠানো যায়নি, একটু পরে আবার চেষ্টা করুন।"))
            return

        elif state == "ls_reply":
            target = temp_data.get(chat_id, {}).get("ls_uid")
            del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
            if target:
                ok = ls_send_reply(chat_id, msg, target)
                send_message(chat_id, render_body_text(f"✅ Reply sent to <code>{target}</code>!" if ok else "❌ Reply পাঠানো যায়নি (ইউজার হয়তো বট ব্লক করেছে)।"))
            return

        elif state == "wait_restore_file":
            if "document" not in msg:
                send_message(chat_id, render_body_text("❌ দয়া করে Backup <b>ফাইলটি</b> (.json) পাঠান।"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "bk_menu", "style": "danger"}]]})
                return
            doc = msg["document"]
            if int(doc.get("file_size", 0) or 0) > 20 * 1024 * 1024:
                send_message(chat_id, render_body_text("❌ ফাইলটি 20MB এর বেশি, টেলিগ্রাম বট এত বড় ফাইল ডাউনলোড করতে পারে না।"))
                return
            try:
                finfo = requests.get(f"{BASE_URL}/getFile?file_id={doc['file_id']}", timeout=30).json()
                fpath = finfo["result"]["file_path"]
                raw = requests.get(f"https://api.telegram.org/file/bot{TOKEN}/{fpath}", timeout=120).content
                bdata = _bk_decode(json.loads(raw.decode("utf-8")))
            except Exception as e:
                send_message(chat_id, render_body_text(f"❌ ফাইলটি পড়া যায়নি। সঠিক Backup ফাইল পাঠান।\n<code>{html.escape(str(e))[:200]}</code>"))
                return
            if not isinstance(bdata, dict) or bdata.get("type") != BACKUP_TYPE:
                send_message(chat_id, render_body_text("❌ এটি এই বটের Backup ফাইল নয়! সঠিক ফাইলটি পাঠান।"))
                return
            temp_data[chat_id] = {"bk_data": bdata}
            user_states[chat_id] = "wait_restore_confirm"
            fs_u = len((bdata.get("firestore", {}) or {}).get("users", {}) or {}) or len(bdata.get("users_list", []) or [])
            nb = len(((bdata.get("local_db", {}) or {}).get("number_batches", {})) or {})
            kb = {"inline_keyboard": [
                [{"text": "Yes, Restore Now", "icon_custom_emoji_id": "5352694861990501856", "callback_data": "bk_yes", "style": "success"}],
                [{"text": "Cancel", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "bk_menu", "style": "danger"}]
            ]}
            send_message(chat_id, render_body_text(
                f"📦 <b>Backup File Found!</b>\n━━━━━━━━━━━━━━━\n"
                f"🤖 Bot: {html.escape(str(bdata.get('bot_username', '')))}\n🕒 Created: {html.escape(str(bdata.get('created', '')))}\n"
                f"👥 Users: {fs_u}\n📂 Number Files: {nb}\n━━━━━━━━━━━━━━━\n"
                f"⚠️ Restore করলে বর্তমান সেটিংস ও ডেটা এই ব্যাকআপের ডেটা দিয়ে বদলে যাবে। নিশ্চিত?"
            ), reply_markup=kb)
            return

        elif state == "wait_tm_key" and text:
            get_temp_mail_cfg()["api_key"] = text.strip()
            save_db()
            try: delete_message(chat_id, msg["message_id"])
            except: pass
            t, k = tm_admin_view()
            edit_message(chat_id, temp_data[chat_id]["msg_id"], t, reply_markup=k)
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_tm_url" and text:
            get_temp_mail_cfg()["api_url"] = text.strip()
            save_db()
            try: delete_message(chat_id, msg["message_id"])
            except: pass
            t, k = tm_admin_view()
            edit_message(chat_id, temp_data[chat_id]["msg_id"], t, reply_markup=k)
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state in ["wait_gb_text", "wait_gb_newtext", "wait_gb_emoji", "wait_gb_url", "wait_gb_newurl"]:
            td = temp_data.get(chat_id, {})
            fmt, i = td.get("gb_fmt", "n"), td.get("gb_idx")
            btns = get_grp_btns(fmt)
            icon, ch = gb_extract_emoji(msg)
            raw = (text or "").strip()
            clean = raw.replace(ch, "").strip() if ch else raw
            if state in ["wait_gb_text", "wait_gb_newtext"]:
                if not clean or len(clean) > 60:
                    send_message(chat_id, render_body_text("❌ Invalid name! (Max 60 characters) Try again:"), reply_markup=gb_cancel_kb(fmt, i))
                    return
                if state == "wait_gb_text":
                    btns[i]["text"] = clean
                    if icon: btns[i]["icon"] = icon
                else:
                    nb = {"type": td.get("gb_type", "url"), "text": clean, "icon": icon or "", "url": "", "style": "primary", "visible": True, "same_row": False}
                    if nb["type"] == "url":
                        temp_data[chat_id]["gb_new"] = nb
                        user_states[chat_id] = "wait_gb_newurl"
                        try: delete_message(chat_id, msg["message_id"])
                        except: pass
                        edit_message(chat_id, td["msg_id"], render_body_text("🔗 Now send the <b>link</b> for this button:\n\n<i>যেমন: https://t.me/yourchannel অথবা @yourchannel\n{bot} লিখলে বটের লিংক বসবে।</i>"), reply_markup=gb_cancel_kb(fmt))
                        return
                    btns.append(nb)
                    i = len(btns) - 1
            elif state == "wait_gb_emoji":
                if not icon:
                    send_message(chat_id, render_body_text("❌ No Premium Emoji found! Please send a Premium (Custom) Emoji:"), reply_markup=gb_cancel_kb(fmt, i))
                    return
                btns[i]["icon"] = icon
            else:
                u = raw if raw == "{bot}" else gb_url(raw, "https://t.me/bot")
                if not u:
                    send_message(chat_id, render_body_text("❌ Invalid link! Link must start with https:// or @ . Try again:"), reply_markup=gb_cancel_kb(fmt, i))
                    return
                u = raw if raw == "{bot}" else (("https://t.me/" + raw[1:]) if raw.startswith("@") else (("https://" + raw) if raw.startswith("t.me/") else raw))
                if state == "wait_gb_url":
                    btns[i]["url"] = u
                else:
                    nb = td.get("gb_new", {})
                    nb["url"] = u
                    btns.append(nb)
                    i = len(btns) - 1
            save_db()
            try: delete_message(chat_id, msg["message_id"])
            except: pass
            t, k = gb_edit_view(fmt, i)
            edit_message(chat_id, td["msg_id"], t, reply_markup=k)
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_mmb_rename" and text:
            i = temp_data[chat_id]["mmb_idx"]
            btns = get_main_menu_btns()
            new_icon, new_char = None, ""
            for ent in msg.get("entities", []):
                if ent.get("type") == "custom_emoji":
                    new_icon = ent.get("custom_emoji_id")
                    b_text = text.encode('utf-16-le')
                    new_char = b_text[ent["offset"]*2:(ent["offset"]+ent["length"])*2].decode('utf-16-le')
                    break
            new_name = text.replace(new_char, "").strip() if new_char else text.strip()
            other_names = [str(x.get("text", "")).strip().lower() for j, x in enumerate(btns) if j != i] + [x["key"].lower() for j, x in enumerate(btns) if j != i]
            reserved = ["admin panel", "leaderboard system", "leaderboard management", "upload number", "delete files", "broadcast message", "system settings", "used numbers", "unused numbers", "back to main menu", "withdrawal", "live feed", "profile", "balance", "my profile", "support", "get number", "search number", "traffic", "refer", "leaderboard", "2fa online", "all user info", "temp mail"]
            if not new_name or len(new_name) > 30 or new_name.lower() in other_names or (new_name.lower() in reserved and new_name.lower() != btns[i]["key"].lower()) or new_name.lower().startswith("switch design") or new_name.startswith("/"):
                send_message(chat_id, render_body_text("❌ Invalid or duplicate name! (Max 30 characters) Try again:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"mmb_edit_{i}", "style": "danger"}]]})
                return
            btns[i]["text"] = new_name
            if new_icon:
                btns[i]["icon"] = new_icon
                btns[i]["char"] = new_char
            save_db()
            try: delete_message(chat_id, msg["message_id"])
            except: pass
            txt, kb = mmb_edit_view(i)
            edit_message(chat_id, temp_data[chat_id]["msg_id"], txt, reply_markup=kb)
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_mmb_emoji":
            i = temp_data[chat_id]["mmb_idx"]
            new_icon, new_char = None, ""
            for ent in msg.get("entities", []):
                if ent.get("type") == "custom_emoji":
                    new_icon = ent.get("custom_emoji_id")
                    b_text = msg.get("text", "").encode('utf-16-le')
                    new_char = b_text[ent["offset"]*2:(ent["offset"]+ent["length"])*2].decode('utf-16-le')
                    break
            if not new_icon:
                send_message(chat_id, render_body_text("❌ No Premium Emoji found! Please send a Premium (Custom) Emoji:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"mmb_edit_{i}", "style": "danger"}]]})
                return
            btns = get_main_menu_btns()
            btns[i]["icon"] = new_icon
            btns[i]["char"] = new_char
            save_db()
            try: delete_message(chat_id, msg["message_id"])
            except: pass
            txt, kb = mmb_edit_view(i)
            edit_message(chat_id, temp_data[chat_id]["msg_id"], txt, reply_markup=kb)
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_test_service" and text:
            temp_data[chat_id]["service"] = text.strip()
            user_states[chat_id] = "wait_for_test_number"
            send_message(chat_id, render_body_text("📝 Send the Number (e.g. +8801712345678):"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_test_number" and text:
            temp_data[chat_id]["number"] = text.strip()
            user_states[chat_id] = "wait_for_test_otp"
            send_message(chat_id, render_body_text("📝 Send the OTP (e.g. 556677):"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_test_otp" and text:
            temp_data[chat_id]["otp"] = text.strip()
            user_states[chat_id] = "wait_for_test_lang"
            send_message(chat_id, render_body_text("📝 Send the Language (e.g. EN, AR):"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_test_lang" and text:
            lang = text.strip().upper()
            if not lang.startswith("#"):
                lang = "#" + lang
                
            srv = temp_data[chat_id]["service"]
            num = temp_data[chat_id]["number"]
            otp = temp_data[chat_id]["otp"]
            
            masked = mask_number(num)
            prem_flag_html = get_flag_info_html(num)
            char, iso = get_flag_and_code(num)
            app_full_name, prem_app_html = get_service_info_html(srv)
            
            # ফেক Test SMS তৈরি করা
            test_raw_msg = f"{otp} is your {srv.title()} verification code. Don't share it."
            
            # নতুন OTP Group Forwarding System
            send_otp_to_group(num, otp, test_raw_msg, srv)
                
            send_message(chat_id, render_body_text(f"{PEM['ok']} Test message formatted and sent to all Forward Groups!"), reply_markup=main_menu(chat_id))
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state.startswith("wait_for_lb_") and text:
            lb_handle_text(chat_id, text, msg)
            return

        elif state == "wait_for_fotp_interval" and text:
            if text.isdigit():
                bot_settings["fake_otp_interval"] = int(text)
                save_db()
                delete_message(chat_id, msg["message_id"])
                edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("<tg-emoji emoji-id='5190781475468915802'>🧪</tg-emoji> <b>Fake OTP Settings</b>\n\nManage Fake SMS Generator system below:"), reply_markup=fake_otp_keyboard())
            else:
                send_message(chat_id, render_body_text("❌ Please enter a valid number!"), reply_markup=get_cancel_kb())
            
            if text.isdigit():
                del user_states[chat_id]
                del temp_data[chat_id]
            return

        elif state == "wait_for_fotp_srv" and text:
            srv = text.strip().upper()
            if srv not in bot_settings.get("fake_otp_services", []):
                bot_settings["fake_otp_services"].append(srv)
                save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "fotp_services", "id": "internal"})
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_fotp_pfx" and text:
            prefix = text.strip().replace("+", "")
            if prefix not in bot_settings.get("fake_otp_prefixes", []):
                bot_settings["fake_otp_prefixes"].append(prefix)
                save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "fotp_prefixes", "id": "internal"})
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_fotp_template" and text:
            if "{otp}" not in text:
                send_message(chat_id, render_body_text("❌ Template must contain `{otp}`! (Example: Your code is {otp})"), reply_markup=get_cancel_kb())
                return
            if "fake_otp_templates" not in bot_settings:
                bot_settings["fake_otp_templates"] = []
            bot_settings["fake_otp_templates"].append(text.strip())
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "fotp_templates", "id": "internal"})
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_fotp_len" and text:
            if text.isdigit() and int(text) > 0:
                length = int(text)
                if "fake_otp_lengths" not in bot_settings: bot_settings["fake_otp_lengths"] = [6]
                if length not in bot_settings["fake_otp_lengths"]:
                    bot_settings["fake_otp_lengths"].append(length)
                    save_db()
                delete_message(chat_id, msg["message_id"])
                handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "fotp_lengths", "id": "internal"})
            else:
                send_message(chat_id, render_body_text("❌ Please enter a valid number (e.g. 5)!"), reply_markup=get_cancel_kb())
            
            if text.isdigit():
                del user_states[chat_id]
                del temp_data[chat_id]
            return

        elif state == "wait_for_emoji_extract":
            entities = msg.get("entities", [])
            custom_emoji_id = None
            emoji_text = ""
            for ent in entities:
                if ent.get("type") == "custom_emoji":
                    custom_emoji_id = ent.get("custom_emoji_id")
                    offset = ent.get("offset", 0)
                    length = ent.get("length", 0)
                    b_text = msg.get("text", "").encode('utf-16-le')
                    emoji_text = b_text[offset*2:(offset+length)*2].decode('utf-16-le')
                    break
            
            if custom_emoji_id:
                temp_data[chat_id] = {"id": custom_emoji_id, "char": emoji_text}
                user_states[chat_id] = "wait_for_emoji_details"
                send_message(chat_id, render_body_text(f"{PEM['ok']} Emoji ID পাওয়া গেছে: <code>{custom_emoji_id}</code>\n\n📌 এখন এটি সেভ করার জন্য টাইপ এবং নাম লিখুন।\n\n<b>ফরমেট:</b>\n`FLAG | 880 | BD | Bangladesh`\nঅথবা\n`APP | WhatsApp`"), reply_markup=get_cancel_kb())
            else:
                send_message(chat_id, render_body_text(f"{PEM['no']} কোনো Premium Emoji পাওয়া যায়নি! দয়া করে Custom Emoji সেন্ড করুন।"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_emoji_details" and text:
            parts = [p.strip() for p in text.split("|")]
            mode = parts[0].upper()
            eid = temp_data[chat_id]["id"]
            char = temp_data[chat_id]["char"]
            
            if mode == "FLAG" and len(parts) == 4:
                code, iso, name = parts[1], parts[2], parts[3]
                bot_settings["premium_flags"][code] = {"char": char, "iso": iso.upper(), "name": name, "id": eid}
                save_db()
                send_message(chat_id, render_body_text(f"{PEM['ok']} Flag Emoji সেভ হয়েছে!\nCode: {code} | Name: {name}"), reply_markup=emoji_settings_keyboard())
            elif mode == "APP" and len(parts) == 2:
                name = parts[1]
                bot_settings["premium_apps"][name.upper()] = {"char": char, "id": eid, "name": name.title()}
                save_db()
                send_message(chat_id, render_body_text(f"{PEM['ok']} App Emoji সেভ হয়েছে!\nName: {name}"), reply_markup=emoji_settings_keyboard())
            else:
                send_message(chat_id, render_body_text(f"{PEM['no']} ফরম্যাট ভুল!\n\nসঠিক ফরম্যাট:\n`FLAG | 880 | BD | Bangladesh`\n`APP | WhatsApp`"))
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state in ["wait_for_flag_txt", "wait_for_app_txt"] and "document" in msg:
            doc = msg["document"]
            if not doc["file_name"].endswith(".txt"):
                send_message(chat_id, render_body_text(f"{PEM['no']} Please upload a .txt file only."))
                return
            file_id = doc["file_id"]
            file_info = requests.get(f"{BASE_URL}/getFile?file_id={file_id}").json()
            file_path = file_info["result"]["file_path"]
            content = requests.get(f"{FILE_URL}{file_path}").text
            
            mode = "flags" if state == "wait_for_flag_txt" else "apps"
            count = 0
            
            if mode == "flags":
                for line in content.splitlines():
                    json_match = re.search(r'(\{.*\})', line)
                    if json_match:
                        try:
                            data = json.loads(json_match.group(1))
                            char = data.get("emoji")
                            eid = data.get("id")
                            
                            prefix_str = line[:json_match.start()].strip()
                            code_match = re.search(r'\((\d+)\)', prefix_str)
                            iso_match = re.search(r'\(([A-Za-z]+)\)', prefix_str)
                            
                            if code_match and iso_match and char and eid:
                                code = code_match.group(1)
                                iso = iso_match.group(1).upper()
                                name = prefix_str.replace(f"({code})", "").replace(f"({iso_match.group(1)})", "").replace(char, "").strip()
                                bot_settings["premium_flags"][code] = {"char": char, "iso": iso, "name": name, "id": eid}
                                count += 1
                        except: pass
            else:
                for line in content.splitlines():
                    json_match = re.search(r'(\{.*\})', line)
                    if json_match:
                        try:
                            data = json.loads(json_match.group(1))
                            char = data.get("emoji")
                            eid = data.get("id")
                            
                            name_part = line[:json_match.start()].strip()
                            name = name_part.replace(char, '').strip() if char else name_part
                            
                            if char and eid and name:
                                bot_settings["premium_apps"][name.upper()] = {"char": char, "id": eid, "name": name}
                                count += 1
                        except: pass
            
            save_db()
            send_message(chat_id, render_body_text(f"{PEM['ok']} Successfully loaded {count} Emojis!"), reply_markup=emoji_settings_keyboard())
            del user_states[chat_id]
            return

        elif state == "wait_for_broadcast":
            msg_id = msg["message_id"]
            send_message(chat_id, render_body_text(f"{PEM['ok']} Broadcast started..."))
            threading.Thread(target=broadcast_copymessage, args=(chat_id, msg_id)).start()
            del user_states[chat_id]
            return

        elif state == "wait_for_txt" and "document" in msg:
            doc = msg["document"]
            if not doc["file_name"].endswith(".txt"):
                send_message(chat_id, render_body_text(f"{PEM['no']} Please upload a .txt file only."))
                return
            file_id = doc["file_id"]
            file_info = requests.get(f"{BASE_URL}/getFile?file_id={file_id}").json()
            file_path = file_info["result"]["file_path"]
            file_content = requests.get(f"{FILE_URL}{file_path}").text
            
            temp_data[chat_id] = {"numbers": file_content.splitlines(), "filename": doc["file_name"]}
            user_states[chat_id] = "wait_for_service"
            send_message(chat_id, render_body_text(f"{PEM['ok']} File received.\n\n📌 Enter the service name (e.g., WHATSAPP):"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_service" and text:
            temp_data[chat_id]["service"] = text.upper()
            user_states[chat_id] = "wait_for_country"
            send_message(chat_id, render_body_text(f"{PEM['ok']} Service set.\n\n🌍 Enter the country name (e.g., YEMEN):"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_country" and text:
            country = text.upper()
            temp_data[chat_id]["country"] = country
            user_states[chat_id] = "wait_for_file_rate"
            send_message(chat_id, render_body_text(f"{PEM['ok']} Country set.\n\n💰 Enter the OTP reward rate for this file (e.g. 5.0):"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_file_rate" and text:
            try:
                rate = float(text.strip())
            except ValueError:
                send_message(chat_id, render_body_text("❌ Invalid rate! Please enter a number (e.g. 5.0):"), reply_markup=get_cancel_kb())
                return
                
            service = temp_data[chat_id]["service"]
            country = resolve_upload_country(service, temp_data[chat_id]["country"])
            raw_numbers = temp_data[chat_id]["numbers"]
            
            clean_nums = []
            for num in raw_numbers:
                num = num.strip()
                if num:
                    if not num.startswith('+'): num = '+' + num
                    clean_nums.append(num)
            
            batch_id = str(uuid.uuid4())[:8]
            number_batches[batch_id] = {
                "filename": temp_data[chat_id]["filename"], 
                "service": service, 
                "country": country, 
                "rate": rate,
                "numbers": [{"num": n, "shares": 0, "used_by": []} for n in clean_nums]
            }
            total_uploaded_stats += len(clean_nums)
            save_db()
            
            aapp_full_name, prem_app_html = get_service_info_html(service)
            prem_flag_html = get_flag_info_html(clean_nums[0]) if clean_nums else f"{PEM['world']} "
            
            # --- New Premium Broadcast Design ---
            broadcast_txt = (
                f"<tg-emoji emoji-id=\"6271473763439612077\">✨</tg-emoji> <b>New Stock Added</b> <tg-emoji emoji-id=\"6206375377925839184\">✨</tg-emoji>\n\n"
                f"{prem_flag_html} <b>{country.title()}</b> | {prem_app_html} <b>{service.title()}</b>\n"
                f"<tg-emoji emoji-id=\"5203993413346680064\">📊</tg-emoji> <b>TOTALL : {len(clean_nums)} Numbers</b>\n"
                f"<tg-emoji emoji-id=\"6206155797722830770\">💲</tg-emoji> <b>OTP Price : {rate} TK</b>"
            )
            broadcast_txt = render_body_text(broadcast_txt)
            
            send_message(chat_id, render_body_text(f"{PEM['ok']} Numbers added! Starting broadcast...\n\n📌 <b>{service}</b> → <b>{country}</b> ({len(clean_nums)})"))
            
            def simple_broadcast(txt, admin_chat_id, bot_user):
                users = list(all_known_users); total = len(users); success = 0; failed = 0
                status_msg = send_message(admin_chat_id, render_body_text(f"📤 <b>File Broadcast Started...</b>\n⏳ Progress: 0 / {total}"))
                status_msg_id = status_msg.get("result", {}).get("message_id") if status_msg else None
                b_session = requests.Session()
                
                # --- Get Number Button ---
                btn_url = f"https://t.me/{bot_user.replace('@', '')}?start=getnum"
                kb = {"inline_keyboard": [[{"text": "Get Number", "icon_custom_emoji_id": "6204108584381322968", "url": btn_url}]]}
                
                for i, u_id in enumerate(users, 1):
                    try:
                        res = b_session.post(f"{BASE_URL}/sendMessage", json={"chat_id": u_id, "text": txt, "parse_mode": "HTML", "reply_markup": kb}, timeout=5).json()
                        if res.get("ok"): success += 1
                        else: failed += 1
                    except: failed += 1
                    
                    if status_msg_id and i % 15 == 0:
                        try: edit_message(admin_chat_id, status_msg_id, render_body_text(f"📤 <b>Live...</b>\n✅ {success} | ❌ {failed} | 📊 {i} / {total}"))
                        except: pass
                    time.sleep(0.035)
                    
                final_text = f"📤 <b>Broadcast Completed!</b>\n✅ Success: {success}\n❌ Failed: {failed}"
                try: edit_message(admin_chat_id, status_msg_id, render_body_text(final_text))
                except: send_message(admin_chat_id, render_body_text(final_text))
                
            threading.Thread(target=simple_broadcast, args=(broadcast_txt, chat_id, BOT_USERNAME)).start()
            
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_stex_key" and text:
            bot_settings["stex_keys"].append(text.strip())
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ StexSMS API Key Added! Total Keys: {len(bot_settings.get('stex_keys', []))}"), reply_markup=stex_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_voltx_key" and text:
            bot_settings["voltx_keys"].append(text.strip())
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ Voltx API Key Added! Total Keys: {len(bot_settings.get('voltx_keys', []))}"), reply_markup=voltx_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_sc" and text:
            code = text.strip().replace("+", "")
            if "search_countries" not in bot_settings: bot_settings["search_countries"] = []
            bot_settings["search_countries"].append(code)
            save_db()
            delete_message(chat_id, msg["message_id"])
            kb = []
            for idx, c in enumerate(bot_settings.get("search_countries", [])):
                kb.append([{"text": f"Delete {c}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_sc_{idx}", "style": "danger"}])
            kb.append([{"text": "Add Country Code", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_search_country", "style": "success"}])
            kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "stex_control", "style": "primary"}])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("🌍 <b>Allowed Search Countries:</b>\nOnly these country codes will be allowed in Search Number."), reply_markup={"inline_keyboard": kb})
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_vsc" and text:
            code = text.strip().replace("+", "")
            if "voltx_search_countries" not in bot_settings: bot_settings["voltx_search_countries"] = []
            bot_settings["voltx_search_countries"].append(code)
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "voltx_search_country", "id": "internal"})
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_nx_srv_name" and text:
            srv = text.strip().upper()
            if "stex_services" not in bot_settings: bot_settings["stex_services"] = {}
            if srv not in bot_settings["stex_services"]: bot_settings["stex_services"][srv] = {}
            if "banned_services" in bot_settings and srv in bot_settings["banned_services"]:
                bot_settings["banned_services"].remove(srv)
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "manage_stex_srv", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_nx_cnt_name" and text:
            cnt = text.strip()
            srv = temp_data[chat_id]["srv"]
            if cnt not in bot_settings["stex_services"][srv]: bot_settings["stex_services"][srv][cnt] = []
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"nx_srv_{srv}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_nx_addr" and text:
            srv, cnt = temp_data[chat_id]["srv"], temp_data[chat_id]["cnt"]
            new_range = text.strip().replace("+", "")
            
            if new_range not in bot_settings["stex_services"][srv][cnt]:
                bot_settings["stex_services"][srv][cnt].append(new_range)
                
                if "search_countries" not in bot_settings:
                    bot_settings["search_countries"] = []
                if new_range not in bot_settings["search_countries"]:
                    bot_settings["search_countries"].append(new_range)
                    
                save_db()
                
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"nx_cnt_{srv}_{cnt}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_vx_srv_name" and text:
            srv = text.strip().upper()
            if "voltx_services" not in bot_settings: bot_settings["voltx_services"] = {}
            if srv not in bot_settings["voltx_services"]: bot_settings["voltx_services"][srv] = {}
            if "banned_services" in bot_settings and srv in bot_settings["banned_services"]:
                bot_settings["banned_services"].remove(srv)
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "manage_voltx_srv", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_vx_cnt_name" and text:
            cnt = text.strip()
            srv = temp_data[chat_id]["srv"]
            if cnt not in bot_settings["voltx_services"][srv]: bot_settings["voltx_services"][srv][cnt] = []
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"vx_srv_{srv}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_vx_addr" and text:
            srv, cnt = temp_data[chat_id]["srv"], temp_data[chat_id]["cnt"]
            new_range = text.strip().replace("+", "")
            
            if new_range not in bot_settings["voltx_services"][srv][cnt]:
                bot_settings["voltx_services"][srv][cnt].append(new_range)
                
                if "voltx_search_countries" not in bot_settings:
                    bot_settings["voltx_search_countries"] = []
                if new_range not in bot_settings["voltx_search_countries"]:
                    bot_settings["voltx_search_countries"].append(new_range)
                    
                save_db()
                
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"vx_cnt_{srv}_{cnt}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_for_add_zenex_key" and text:
            bot_settings["zenex_keys"].append(text.strip())
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ Zenex API Key Added! Total Keys: {len(bot_settings.get('zenex_keys', []))}"), reply_markup=zenex_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_zsc" and text:
            code = text.strip().replace("+", "")
            if "zenex_search_countries" not in bot_settings: bot_settings["zenex_search_countries"] = []
            bot_settings["zenex_search_countries"].append(code)
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "zenex_search_country", "id": "internal"})
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_zx_srv_name" and text:
            srv = text.strip().upper()
            if "zenex_services" not in bot_settings: bot_settings["zenex_services"] = {}
            if srv not in bot_settings["zenex_services"]: bot_settings["zenex_services"][srv] = {}
            if "banned_services" in bot_settings and srv in bot_settings["banned_services"]:
                bot_settings["banned_services"].remove(srv)
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "manage_zenex_srv", "id": "internal"})
            del user_states[chat_id]
            return
        elif state == "wait_zx_cnt_name" and text:
            cnt = text.strip()
            srv = temp_data[chat_id]["srv"]
            if cnt not in bot_settings["zenex_services"][srv]: bot_settings["zenex_services"][srv][cnt] = []
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"zx_srv_{srv}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_zx_addr" and text:
            srv, cnt = temp_data[chat_id]["srv"], temp_data[chat_id]["cnt"]
            new_range = text.strip().replace("+", "")
            if new_range not in bot_settings["zenex_services"][srv][cnt]:
                bot_settings["zenex_services"][srv][cnt].append(new_range)
                if "zenex_search_countries" not in bot_settings: bot_settings["zenex_search_countries"] = []
                if new_range not in bot_settings["zenex_search_countries"]: bot_settings["zenex_search_countries"].append(new_range)
                save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"zx_cnt_{srv}_{cnt}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_for_add_zebrasms_key" and text:
            bot_settings["zebrasms_keys"].append(text.strip())
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ Zebra API Key Added! Total Keys: {len(bot_settings.get('zebrasms_keys', []))}"), reply_markup=zebrasms_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_zb_srv_name" and text:
            srv = text.strip().upper()
            if "zebrasms_services" not in bot_settings: bot_settings["zebrasms_services"] = {}
            if srv not in bot_settings["zebrasms_services"]: bot_settings["zebrasms_services"][srv] = {}
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "manage_zebrasms_srv", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_zb_cnt_name" and text:
            cnt = country_display_name(text)
            srv = temp_data[chat_id]["srv"]
            if cnt not in bot_settings["zebrasms_services"][srv]: bot_settings["zebrasms_services"][srv][cnt] = []
            save_db()
            delete_message(chat_id, msg["message_id"])
            wait_msg_id = temp_data[chat_id]["msg_id"]
            user_states[chat_id] = "wait_zb_cnt_rate"
            temp_data[chat_id] = {"msg_id": wait_msg_id, "srv": srv, "cnt": cnt}
            edit_message(chat_id, wait_msg_id, render_body_text(f"{PEM['money']} Enter OTP Rate for <b>{cnt}</b> (e.g. 0.5):"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_zb_cnt_rate" and text:
            srv, cnt = temp_data[chat_id]["srv"], temp_data[chat_id]["cnt"]
            try:
                rate = float(text.strip())
            except ValueError:
                send_message(chat_id, render_body_text("❌ Invalid rate! Please enter a number (e.g. 0.5):"), reply_markup=get_cancel_kb())
                return
            if "zebrasms_service_rates" not in bot_settings: bot_settings["zebrasms_service_rates"] = {}
            if srv not in bot_settings["zebrasms_service_rates"]: bot_settings["zebrasms_service_rates"][srv] = {}
            bot_settings["zebrasms_service_rates"][srv][cnt] = rate
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"zb_cnt_{srv}_{cnt}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_zb_addr" and text:
            srv, cnt = temp_data[chat_id]["srv"], temp_data[chat_id]["cnt"]
            new_range = text.strip().replace("+", "")
            if new_range not in bot_settings["zebrasms_services"][srv][cnt]:
                bot_settings["zebrasms_services"][srv][cnt].append(new_range)
                save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"zb_cnt_{srv}_{cnt}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_for_add_slvn_key" and text:
            key = text.strip()
            if key and key not in bot_settings.setdefault("slvn_keys", []):
                bot_settings["slvn_keys"].append(key)
                save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"],
                         render_body_text(f"SLVN API key saved. Total keys: {len(bot_settings['slvn_keys'])}"),
                         reply_markup=slvn_control_keyboard())
            user_states.pop(chat_id, None)
            temp_data.pop(chat_id, None)
            return

        elif state == "wait_slvn_service_name" and text:
            srv = text.strip().upper()
            if srv:
                bot_settings.setdefault("slvn_services", {}).setdefault(srv, {})
                save_db()
            delete_message(chat_id, msg["message_id"])
            user_states.pop(chat_id, None)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "slvn_manage_services", "id": "internal"})
            temp_data.pop(chat_id, None)
            return

        elif state == "wait_slvn_country_name" and text:
            srv = temp_data[chat_id]["srv"]
            country = country_display_name(text.strip())
            bot_settings.setdefault("slvn_services", {}).setdefault(srv, {}).setdefault(country, [])
            save_db()
            delete_message(chat_id, msg["message_id"])
            user_states.pop(chat_id, None)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"slvn_srv|{srv}", "id": "internal"})
            temp_data.pop(chat_id, None)
            return

        elif state == "wait_slvn_tag_value" and text:
            srv, country = temp_data[chat_id]["srv"], temp_data[chat_id]["country"]
            tag = text.strip()
            if tag:
                tags = bot_settings.setdefault("slvn_services", {}).setdefault(srv, {}).setdefault(country, [])
                if tag not in tags: tags.append(tag)
                bot_settings.setdefault("slvn_service_rates", {}).setdefault(srv, {}).setdefault(country, bot_settings.get("otp_reward", 0.0))
                save_db()
            delete_message(chat_id, msg["message_id"])
            user_states.pop(chat_id, None)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"slvn_country|{srv}|{country}", "id": "internal"})
            temp_data.pop(chat_id, None)
            return

        elif state == "wait_for_add_yesms_key" and text:
            bot_settings["yesms_keys"].append(text.strip())
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"✅ Yesms API Key Added! Total Keys: {len(bot_settings.get('yesms_keys', []))}"), reply_markup=yesms_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_ym_srv_name" and text:
            srv = text.strip().upper()
            if "yesms_services" not in bot_settings: bot_settings["yesms_services"] = {}
            if srv not in bot_settings["yesms_services"]: bot_settings["yesms_services"][srv] = {}
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": "manage_yesms_srv", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_ym_cnt_name" and text:
            cnt = country_display_name(text)
            srv = temp_data[chat_id]["srv"]
            if cnt not in bot_settings["yesms_services"][srv]: bot_settings["yesms_services"][srv][cnt] = []
            save_db()
            delete_message(chat_id, msg["message_id"])
            wait_msg_id = temp_data[chat_id]["msg_id"]
            user_states[chat_id] = "wait_ym_cnt_rate"
            temp_data[chat_id] = {"msg_id": wait_msg_id, "srv": srv, "cnt": cnt}
            edit_message(chat_id, wait_msg_id, render_body_text(f"{PEM['money']} Enter OTP Rate for <b>{cnt}</b> (e.g. 0.5):"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_ym_cnt_rate" and text:
            srv, cnt = temp_data[chat_id]["srv"], temp_data[chat_id]["cnt"]
            try:
                rate = float(text.strip())
            except ValueError:
                send_message(chat_id, render_body_text("❌ Invalid rate! Please enter a number (e.g. 0.5):"), reply_markup=get_cancel_kb())
                return
            if "yesms_service_rates" not in bot_settings: bot_settings["yesms_service_rates"] = {}
            if srv not in bot_settings["yesms_service_rates"]: bot_settings["yesms_service_rates"][srv] = {}
            bot_settings["yesms_service_rates"][srv][cnt] = rate
            save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"ym_cnt_{srv}_{cnt}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_ym_addr" and text:
            srv, cnt = temp_data[chat_id]["srv"], temp_data[chat_id]["cnt"]
            new_range = text.strip().replace("+", "")
            if new_range not in bot_settings["yesms_services"][srv][cnt]:
                bot_settings["yesms_services"][srv][cnt].append(new_range)
                save_db()
            delete_message(chat_id, msg["message_id"])
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": temp_data[chat_id]["msg_id"]}, "data": f"ym_cnt_{srv}_{cnt}", "id": "internal"})
            del user_states[chat_id]
            return

        elif state == "wait_for_add_wm" and text:
            bot_settings["w_methods"].append(text.strip())
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("💳 <b>WITHDRAWAL METHODS</b>\n\nManage your withdrawal methods below:"), reply_markup=w_methods_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_fj" and text:
            bot_settings["fj_channels"].append(parse_chat_id(text))
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("🔗 <b>FORCE JOIN SYSTEM</b>\nManage channels below:\n<i>(Note: For private links, use numeric IDs like -100...)</i>"), reply_markup=fj_settings_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return
            
        elif state == "wait_for_add_adm" and text:
            if text.isdigit():
                bot_settings["admins"].append(int(text))
                save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("👥 <b>ADMIN MANAGEMENT</b>\nManage your bot admins below:"), reply_markup=admin_settings_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_fw_id" and text:
            bot_settings["fw_groups"].append({"chat_id": text.strip(), "buttons": []})
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("🛡 <b>OTP GROUP MANAGEMENT</b>\nManage settings below:"), reply_markup=otp_groups_list_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return
            
        elif state == "wait_for_add_fw_btn" and text:
            fw_idx = temp_data[chat_id]["fw_idx"]
            if "-" in text:
                parts = text.split("-", 1)
                btn_text = parts[0].strip()
                btn_url = parts[1].strip()
                
                emoji_id = None
                emoji_char = ""
                for ent in msg.get("entities", []):
                    if ent.get("type") == "custom_emoji":
                        emoji_id = ent.get("custom_emoji_id")
                        offset = ent.get("offset", 0)
                        length = ent.get("length", 0)
                        b_text = text.encode('utf-16-le')
                        emoji_char = b_text[offset*2:(offset+length)*2].decode('utf-16-le')
                        break
                
                if emoji_char:
                    btn_text = btn_text.replace(emoji_char, "").strip()
                    
                btn_data = {"text": btn_text, "url": btn_url}
                if emoji_id:
                    btn_data["icon_custom_emoji_id"] = emoji_id
                    
                bot_settings["fw_groups"][fw_idx]["buttons"].append(btn_data)
                save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"🛡 <b>Manage Group:</b> {bot_settings['fw_groups'][fw_idx]['chat_id']}"), reply_markup=specific_fw_group_keyboard(fw_idx))
            del user_states[chat_id]
            del temp_data[chat_id]
            return
            
        elif state == "wait_for_otp_link" and text:
            bot_settings["otp_link"] = text.strip()
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("🛡 <b>OTP GROUP MANAGEMENT</b>\nManage settings below:"), reply_markup=otp_groups_list_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_panel_name" and text:
            p_name = text.strip()
            t_key = temp_data[chat_id].get("add_type", "api")
            msg_id = temp_data[chat_id]["msg_id"]
            delete_message(chat_id, msg["message_id"])
            
            if t_key == "logc":
                user_states[chat_id] = "wait_for_cpanel_url"
                temp_data[chat_id] = {"msg_id": msg_id, "p_data": {
                    "name": p_name, "type": "Auto Captcha Panel", "status": "ON", "records": 0, "login_status": "⏳ Pending First Login"
                }}
                edit_message(chat_id, msg_id, render_body_text("1️⃣ <b>Login URL</b>\n➡️ Panel এর Login Link দিন:"), reply_markup=get_cancel_kb())
                return
            else:
                bot_settings["panels"].append({
                    "name": p_name, "type": "API Panel", "status": "OFF", "api_url": "", "token": "", "records": 0
                })
                save_db()
                handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_api_panels", "id": "internal"})
                if chat_id in user_states: del user_states[chat_id]
                if chat_id in temp_data: del temp_data[chat_id]
                return

        elif state == "wait_for_p_api" and text:
            idx = temp_data[chat_id]["p_idx"]
            bot_settings["panels"][idx]["api_url"] = text.strip()
            save_db()
            delete_message(chat_id, msg["message_id"])
            p = bot_settings["panels"][idx]
            ui_text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>API URL:</b> <code>{p.get('api_url', 'None')}</code>\n<b>Token:</b> <code>{p.get('token', 'None')}</code>"
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(ui_text), reply_markup=panel_config_keyboard(idx))
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_p_tok" and text:
            idx = temp_data[chat_id]["p_idx"]
            bot_settings["panels"][idx]["token"] = text.strip()
            save_db()
            delete_message(chat_id, msg["message_id"])
            p = bot_settings["panels"][idx]
            ui_text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>API URL:</b> <code>{p.get('api_url', 'None')}</code>\n<b>Token:</b> <code>{p.get('token', 'None')}</code>"
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(ui_text), reply_markup=panel_config_keyboard(idx))
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_p_fapi" and text:
            idx = temp_data[chat_id]["p_idx"]
            bot_settings["panels"][idx]["full_api_url"] = text.strip()
            save_db()
            delete_message(chat_id, msg["message_id"])
            p = bot_settings["panels"][idx]
            ui_text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>API URL:</b> <code>{p.get('api_url', 'None')}</code>\n<b>Full API URL:</b> <code>{p.get('full_api_url', 'None')}</code>"
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(ui_text), reply_markup=panel_config_keyboard(idx))
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_p_rec" and text:
            if text.isdigit():
                idx = temp_data[chat_id]["p_idx"]
                bot_settings["panels"][idx]["records"] = int(text)
                save_db()
                delete_message(chat_id, msg["message_id"])
                p = bot_settings["panels"][idx]
                
                ui_text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>API URL:</b> <code>{p.get('api_url', 'None')}</code>\n<b>Token:</b> <code>{p.get('token', 'None')}</code>"
                edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(ui_text), reply_markup=panel_config_keyboard(idx))
            else:
                send_message(chat_id, render_body_text("❌ Please enter a valid number! Try again."), reply_markup=get_cancel_kb())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "set_zynex":
            msg_id = temp_data[chat_id]["msg_id"]
            key = temp_data[chat_id]["key"]
            try:
                if key in ["min_withdraw", "otp_reward", "refer_reward"]: bot_settings[key] = float(text)
                elif key in ["cooldown", "num_req", "num_share"]: bot_settings[key] = int(text)
                else: bot_settings[key] = text
                save_db()
                delete_message(chat_id, msg["message_id"])
                edit_message(chat_id, msg_id, render_body_text("🕹 <b>ZYNEX CONTROL PANEL</b>"), reply_markup=zynex_control_keyboard())
            except:
                delete_message(chat_id, msg["message_id"])
                edit_message(chat_id, msg_id, render_body_text("🕹 <b>ZYNEX CONTROL PANEL</b>\n\n❌ Invalid value!"), reply_markup=zynex_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_search" and text:
            query = text.strip().replace("+", "")
            if not query.isdigit() or len(query) < 3 or len(query) > 9:
                send_message(chat_id, render_body_text("❌ Please enter a valid 3 to 9 digit number!"))
                return
                
            wait_msg = send_message(chat_id, render_body_text("⌛ <i>Processing... Finding Number...</i>"))
            wait_msg_id = wait_msg.get("result", {}).get("message_id")
            
            # 🌟 ১. প্রথমে Local থেকে নাম্বার খুঁজবে (যে কোনো দেশের জন্য)
            found_indices = []
            for b_id, b_data in number_batches.items():
                for idx, n_obj in enumerate(b_data["numbers"]):
                    if n_obj["num"].replace("+", "").startswith(query) and chat_id not in n_obj.get("used_by", []):
                        found_indices.append((b_id, idx))
            
            fetched_nums = []
            if not found_indices:
                # 🌟 ২. যদি Local এ না পায়, তখন চেক করবে Voltx বা StexSMS থেকে আনা যাবে কি না
                stex_allowed = bot_settings.get("search_countries", [])
                voltx_allowed = bot_settings.get("voltx_search_countries", [])
                
                # ফিক্স: অ্যাডমিন প্যানেলে দেশ এড না থাকলে অটোমেটিক Block করে দেবে
                is_stex_allowed = any(query.startswith(c) for c in stex_allowed) if stex_allowed else False
                is_voltx_allowed = any(query.startswith(c) for c in voltx_allowed) if voltx_allowed else False
                
                if not is_stex_allowed and not is_voltx_allowed:
                    if wait_msg_id: delete_message(chat_id, wait_msg_id)
                    send_message(chat_id, render_body_text("❌ This country code is not allowed!"), reply_markup=main_menu(chat_id))
                    del user_states[chat_id]
                    return
                    
                if wait_msg_id: edit_message(chat_id, wait_msg_id, render_body_text("⌛ <i>Processing... Finding Number via API...</i>"))
                
                is_voltx_used = False
                req_count = bot_settings.get("num_req", 1)
                
                # 🌟 প্রথমে Voltx চেক করবে
                if is_voltx_allowed:
                    voltx_keys = bot_settings.get("voltx_keys", [])
                    for _ in range(req_count):
                        if len(fetched_nums) >= req_count: break
                        for api_key in voltx_keys:
                            try:
                                headers = {"mauthapi": api_key}
                                res = requests.post(f"{VOLTX_BASE_URL}/getnum", json={"rid": query}, headers=headers, timeout=10)
                                resp_data = res.json()
                                if resp_data.get("meta", {}).get("code") == 200 and resp_data.get("data"):
                                    num_str = str(resp_data["data"].get("no_plus_number", "")).replace("+", "")
                                    if not num_str: num_str = str(resp_data["data"].get("national_number", ""))
                                    fetched_nums.append(num_str)
                                    voltx_assigned_numbers[num_str] = chat_id 
                                    is_voltx_used = True
                                    global total_assigned_stats
                                    total_assigned_stats += 1
                                    break # শুধু api_key লুপ ব্রেক করবে, যাতে পরের নাম্বার আনতে পারে
                            except: continue

                # 🌟 Voltx এ না পেলে বা আরও নাম্বার লাগলে StexSMS তে চেক করবে
                if len(fetched_nums) < req_count and is_stex_allowed:
                    stex_keys = bot_settings.get("stex_keys", [])
                    
                    for _ in range(req_count - len(fetched_nums)): 
                        for api_key in stex_keys:
                            try:
                                headers = {"mauthapi": api_key}
                                res = requests.post(f"{STEX_BASE_URL}/getnum", json={"rid": query}, headers=headers, timeout=10)
                                data = res.json()
                                if data.get("meta", {}).get("code") == 200 and data.get("data"):
                                    num_str = str(data["data"].get("no_plus_number", "")).replace("+", "")
                                    if not num_str: num_str = str(data["data"].get("national_number", ""))
                                    fetched_nums.append(num_str)
                                    stex_assigned_numbers[num_str] = chat_id 
                                    total_assigned_stats += 1
                                    break 
                            except: continue
                        
                if not fetched_nums:
                    if wait_msg_id: delete_message(chat_id, wait_msg_id)
                    send_message(chat_id, render_body_text("❌ Number out of stock!"), reply_markup=main_menu(chat_id))
                    del user_states[chat_id]
                    return
                save_db()
            else:
                random.shuffle(found_indices)
                for b_id, idx in found_indices:
                    if len(fetched_nums) >= bot_settings.get("num_req", 1): break
                    n_obj = number_batches[b_id]["numbers"][idx]
                    num_str = n_obj["num"]
                    
                    fetched_nums.append(num_str)
                    
                    n_obj["shares"] += 1
                    n_obj["used_by"].append(chat_id)
                    total_assigned_stats += 1
                    
                    if n_obj["shares"] >= bot_settings.get("num_share", 1):
                        n_obj["to_remove"] = True
                        used_numbers_list.append(num_str)
                
                for b_id in number_batches:
                    number_batches[b_id]["numbers"] = [n for n in number_batches[b_id]["numbers"] if not n.get("to_remove")]
                save_db()
                
            kb = []
            flags_db = bot_settings.get("premium_flags", {})
            country_emoji_html = ""
            c_name = "Unknown"
            hide_cc = user_active_sessions.get(chat_id, {}).get("hide_cc", False)
            for num in fetched_nums:
                country_emoji_html = ""
                c_name = "Unknown"
                char_flag, iso = get_flag_and_code(num)
                clean_num_for_cc = str(num).replace("+", "").replace(" ", "")
                code_prefix = ""
                sorted_codes = sorted(bot_settings.get("premium_flags", {}).keys(), key=len, reverse=True)
                for code in sorted_codes:
                    if clean_num_for_cc.startswith(code):
                        code_prefix = code
                        break

                display_num_full = f"+{num}" if not str(num).startswith("+") else str(num)
                if hide_cc and code_prefix:
                    display_num = clean_num_for_cc[len(code_prefix):]
                else:
                    display_num = display_num_full

                flag_emoji_id = "5780471598922337683"
                for flag_code, flag_data in flags_db.items():
                    if iso == flag_data.get("iso"):
                        if "id" in flag_data:
                            flag_emoji_id = flag_data["id"]
                            country_emoji_html = f'<tg-emoji emoji-id="{flag_emoji_id}">{flag_data["char"]}</tg-emoji>'
                        c_name = flag_data.get("name", iso).split(",")[0].split("(")[0].strip()
                        break
                if not country_emoji_html: country_emoji_html = char_flag; c_name = iso
                kb.append([{"text": f"{display_num}", "icon_custom_emoji_id": flag_emoji_id, "copy_text": {"text": display_num}, "style": "success"}])
            
            vtx_ext = "_vtx" if 'is_voltx_used' in locals() and is_voltx_used else ""
            cc_text = "Add CC" if hide_cc else "Remove CC"
            cc_icon = "5420323438508155202" if hide_cc else "6264989883241076562"
            cc_action = "tog_cc_show" if hide_cc else "tog_cc_hide"
            
            kb.append([
                {"text": cc_text, "icon_custom_emoji_id": cc_icon, "callback_data": cc_action, "style": "primary"},
                {"text": "Change Number", "icon_custom_emoji_id": "5465368548702446780", "callback_data": f"c_n_s_{query}{vtx_ext}", "style": "danger"}
            ])
            
            c_btns = bot_settings["custom_messages"].get("search_number", {}).get("buttons", [])
            for c_b in c_btns: 
                b_copy = c_b.copy()
                if "style" not in b_copy: b_copy["style"] = "primary"
                kb.append([b_copy])
                
            kb.append([{"text": "OTP Group", "icon_custom_emoji_id": "5190447043545438788", "url": bot_settings["otp_link"], "style": "primary"}])
            
            srv_name = service_from_cb if service_from_cb else "Search Number"
            app_full_name, prem_app_html = get_service_info_html(srv_name)
            
            text_numbers = render_body_text(f"{prem_app_html} <b>{app_full_name.title()} :</b> {country_emoji_html} <b>{c_name.upper()}</b>\n<tg-emoji emoji-id=\"5350710934992069206\">⭕</tg-emoji> <b><i>Wait Here Your OTP Coming Soon</i></b> <tg-emoji emoji-id=\"6032629094510760660\">🔔</tg-emoji>")
            
            if wait_msg_id:
                edit_message(chat_id, wait_msg_id, text_numbers, reply_markup={"inline_keyboard": kb})
                user_active_sessions[chat_id] = {"msg_id": wait_msg_id, "nums": fetched_nums, "service": service_from_cb or "Search Number", "hide_cc": hide_cc}
            else:
                msg_res = send_message(chat_id, text_numbers, reply_markup={"inline_keyboard": kb})
                if msg_res and "result" in msg_res:
                    user_active_sessions[chat_id] = {"msg_id": msg_res["result"]["message_id"], "nums": fetched_nums, "service": service_from_cb or "Search Number", "hide_cc": hide_cc}
            return
            
        elif state == "wait_for_withdraw_amount" and text:
            msg_id_to_edit = temp_data[chat_id].get("msg_id")
            try:
                amount = float(text.strip())
                bal = temp_data[chat_id]["balance"]
                min_w = bot_settings['min_withdraw']
                
                if amount < min_w:
                    if msg_id_to_edit: edit_message(chat_id, msg_id_to_edit, render_body_text(f"❌ Minimum withdrawal is {min_w} ৳!\n💰 Balance: {bal} ৳\n\n📝 Enter again:"), reply_markup=get_cancel_kb())
                    return
                if amount > bal:
                    if msg_id_to_edit: edit_message(chat_id, msg_id_to_edit, render_body_text(f"❌ You don't have enough balance!\n💰 Balance: {bal} ৳\n\n📝 Enter again:"), reply_markup=get_cancel_kb())
                    return
                    
                temp_data[chat_id]["amount"] = amount
                user_states[chat_id] = "wait_for_withdraw_number"
                if msg_id_to_edit:
                    edit_message(chat_id, msg_id_to_edit, render_body_text(f"✅ Amount: {amount} ৳\n\n📱 Now send your <b>{temp_data[chat_id]['method']}</b> account number:"), reply_markup=get_cancel_kb())
            except ValueError:
                if msg_id_to_edit: edit_message(chat_id, msg_id_to_edit, render_body_text("❌ Invalid amount!\n\n📝 Please send a valid number:"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_2fa_key" and text:
            msg_id_to_edit = temp_data.get(chat_id, {}).get("msg_id")
            delete_message(chat_id, msg.get("message_id")) # ইউজারের মেসেজ ডিলিট

            if not msg_id_to_edit:
                send_message(chat_id, render_body_text("❌ Error: Message not found. Try again."))
                del user_states[chat_id]
                return

            try:
                if pyotp is None:
                    raise RuntimeError("2FA feature needs pyotp. Install it with: pip install pyotp")
                secret = text.strip().replace(" ", "")
                totp = pyotp.TOTP(secret)
                code = totp.now()
                remaining_time = 30 - (int(time.time()) % 30)
                
                success_txt = (
                    f"━━━━━━━━━━━━━━━\n"
                    f"《 🔐 <b>2FA CODE</b> 》\n"
                    f"━━━━━━━━━━━━━━━\n"
                    f"🔐 <b>CODE:</b> <code>{code}</code>\n"
                    f"━━━━━━━━━━━━━━━\n"
                    f"🕓 <b>EXPIRES IN:</b> {remaining_time}s\n"
                    f"━━━━━━━━━━━━━━━"
                )
                kb = [[{"text": f"Click to copy {code}", "icon_custom_emoji_id": "5353022963132174959", "copy_text": {"text": code}, "style": "success"}],
                      [{"text": "Refresh", "icon_custom_emoji_id": "5420155432272438703", "callback_data": f"ref_2fa_{secret}", "style": "primary"},
                       {"text": "New Code", "icon_custom_emoji_id": "5352552689983067014", "callback_data": "gen_2fa", "style": "danger"}],
                      [{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]]
                
                edit_message(chat_id, msg_id_to_edit, render_body_text(success_txt), reply_markup={"inline_keyboard": kb})
                del user_states[chat_id]
                if chat_id in temp_data: del temp_data[chat_id]
            except Exception:
                error_txt = (
                    "🔐 <b>2FA Authenticator</b>\n"
                    "━━━━━━━━━━━━━━━━━━\n"
                    "❌ <b>Invalid Secret Key!</b>\n"
                    "Please check your key and send a valid one.\n\n"
                    "💡 <i>Example:</i> <code>JBSWY3DPEHPK3PXP</code>"
                )
                cancel_kb = {"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "cancel_state", "style": "danger"}]]}
                edit_message(chat_id, msg_id_to_edit, render_body_text(error_txt), reply_markup=cancel_kb)
            return

        elif state == "wait_for_withdraw_number":
            msg_id_to_edit = temp_data[chat_id].get("msg_id")
            
            method = temp_data[chat_id]["method"]
            amount = temp_data[chat_id]["amount"]
            number = text
            req_id = f"W_{str(uuid.uuid4())[:6].upper()}"
            
            first_name = msg.get("from", {}).get("first_name", "User")
            last_name = msg.get("from", {}).get("last_name", "")
            full_name = f"{first_name} {last_name}".strip()
            
            update_balance(chat_id, -amount)
            pending_withdrawals[req_id] = {"user_id": chat_id, "amount": amount, "method": method, "number": number, "full_name": full_name}
            
            # Save to Firestore for History
            if db:
                try:
                    db.collection('withdrawals').document(req_id).set({
                        "user_id": str(chat_id),
                        "amount": amount,
                        "method": method,
                        "status": "pending",
                        "timestamp": firestore.SERVER_TIMESTAMP
                    })
                except: pass
                
            if bot_settings["w_group"]:
                admin_msg = f"🎙 <b>NEW WITHDRAWAL REQUEST</b>\n\n👤 <b>USER:</b> <a href='tg://user?id={chat_id}'>{full_name}</a>\n💳 <b>WITHDRAWAL:</b> {amount} TK\n🍏 <b>NUMBER:</b> <code>{number}</code>\n🏦 <b>METHOD:</b> {method}\n\n🧾 <b>REQ ID:</b> {req_id}\n👨‍⚖️ <b>PROCESSED BY ADMIN</b>"
                kb = {"inline_keyboard": [[{"text": "APPROVE", "icon_custom_emoji_id": "5352694861990501856", "callback_data": f"wapp_{req_id}", "style": "success"}, {"text": "REJECT", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"wrej_{req_id}", "style": "danger"}]]}
                send_message(bot_settings["w_group"], render_body_text(admin_msg), reply_markup=kb)
            
            kb = {"inline_keyboard": [[{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]]}
            success_text = f"{PEM['ok']} Your withdrawal request has been submitted!\n\n🧾 <b>Req ID:</b> {req_id}\n💰 <b>Amount:</b> {amount} ৳\n🏦 <b>Method:</b> {method}\n📱 <b>Number:</b> <code>{number}</code>"
            
            if msg_id_to_edit:
                edit_message(chat_id, msg_id_to_edit, render_body_text(success_text), reply_markup=kb)
            else:
                send_message(chat_id, render_body_text(success_text), reply_markup=kb)
                
            del user_states[chat_id]
            del temp_data[chat_id]
            return

    # --- Regular Commands ---
    if text.startswith("/start"):
        get_user(chat_id)
        
        # --- PROCESS PENDING REFERRAL ---
        if db:
            doc = db.collection('users').document(str(chat_id)).get()
            if doc.exists:
                u_data = doc.to_dict()
                if u_data.get("referred_by") and not u_data.get("ref_paid"):
                    inviter = u_data["referred_by"]
                    db.collection('users').document(str(chat_id)).update({"ref_paid": True})
                    reward = bot_settings.get("refer_reward", 0.2)
                    update_balance(inviter, reward)
                    db.collection('users').document(str(inviter)).update({"total_refers": firestore.Increment(1)})
                    if inviter in user_cache:
                        user_cache[inviter]["total_refers"] = user_cache[inviter].get("total_refers", 0) + 1
                    ref_msg = (
                        f"{PEM['gift']} <b>New Referral !</b>\n"
                        f"------------------\n"
                        f"🔥 <b>You Received {reward} TK</b>\n"
                        f"------------------\n"
                        f"{PEM['user']} <b>From User ID:</b> <code>{chat_id}</code>"
                    )
                    send_message(inviter, render_body_text(ref_msg))
                        
            c_msg = bot_settings["custom_messages"].get("start", {})
        first_name = msg.get("from", {}).get("first_name", "User")
        raw_text = c_msg.get("text", f"{PEM['hi']} Welcome!").replace("{name}", first_name)
        if active_design() == 2:
            raw_text = d2_start_text(first_name)
        txt = render_body_text(raw_text)
        
        kb = []
        for b in c_msg.get("buttons", []):
            b_copy = b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])
        
        if kb:
            send_message(chat_id, txt, reply_markup={"inline_keyboard": kb})
            send_message(chat_id, render_body_text(f"{PEM['gear']} Navigation Menu:"), reply_markup=main_menu(chat_id))
        else:
            send_message(chat_id, txt, reply_markup=main_menu(chat_id))
            
    elif text == "Traffic":
        txt, markup = build_traffic_ui()
        send_message(chat_id, txt, reply_markup=markup)
        
    elif text == "Refer":
        u_data = get_user(chat_id)
        ref_link = f"https://t.me/{BOT_USERNAME}?start={chat_id}"
        c_msg = bot_settings["custom_messages"].get("refer", {})
        
        # Earning ক্যালকুলেশন
        total_ref = u_data.get('total_refers', 0)
        ref_reward = float(bot_settings.get('refer_reward', 0.2))
        total_earn = f"{total_ref * ref_reward:.2f}"
        
        raw_txt = c_msg.get("text", "Refer").replace("{ref_link}", ref_link).replace("{total_ref}", str(total_ref)).replace("{ref_reward}", str(ref_reward)).replace("{total_earn}", str(total_earn))
        txt = render_body_text(raw_txt)
        
        # Share Link বাটন
        share_url = f"https://t.me/share/url?url={ref_link}&text=Join%20this%20awesome%20bot!"
        kb = [[{"text": "Share Link", "icon_custom_emoji_id": "5352980533150259581", "url": share_url, "style": "primary"}]]
        
        for b in c_msg.get("buttons", []): 
            b_copy = b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])
            
        kb.append([{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])
        
        send_message(chat_id, txt, reply_markup={"inline_keyboard": kb})

    elif text == "My Profile" or text == "WITHDRAWAL":
        u_data = get_user(chat_id)
        bal = u_data.get('balance', 0.0)
        usdt_bal = bal / 118.0 # USDT কনভার্ট করার হিসাব (1 USDT = 118 TK)
        total_otps = u_data.get('total_otps', 0)
        otp_reward = bot_settings.get("otp_reward", 0.0)
        
        txt = (
            f'<tg-emoji emoji-id="5244725650526329029">👤</tg-emoji> <b>My Profile</b>\n'
            f'━━━━━━━━━━━━━━━\n'
            f'<blockquote><tg-emoji emoji-id="5978776771623914876">⭐</tg-emoji> <b>User ID:</b> <code>{chat_id}</code>\n'
            f'<tg-emoji emoji-id="6206344711859345194">📅</tg-emoji> <b>Today\'s OTPs:</b> <code>{total_otps}</code>\n'
            f'<tg-emoji emoji-id="6206155797722830770">💲</tg-emoji> <b>Earn Per OTP :</b> <code>{otp_reward} TK</code>\n'
            f'<tg-emoji emoji-id="5327864135633886155">💳</tg-emoji> <b>Balance:</b> <code>{usdt_bal:.2f} USDT / {bal:.2f} TK</code></blockquote>'
        )
        
        kb = [[{"text": "Withdraw", "icon_custom_emoji_id": "5190576863226933563", "callback_data": "show_withdraw_methods", "style": "primary"}]]
        
        send_message(chat_id, txt, reply_markup={"inline_keyboard": kb})

    elif text == "Daily Mission":
        send_daily_mission(chat_id)

    elif text == "My OTP":
        u_data = get_user(chat_id)
        total_otps = int(u_data.get("total_otps", 0) or 0)
        txt = (
            "📩 <b>MY OTP</b>\n"
            "━━━━━━━━━━━━━━━\n"
            f"<blockquote>Stored OTP Count: <code>{total_otps}</code>\n"
            "Detailed OTP codes are not stored in the bot data.</blockquote>"
        )
        send_message(chat_id, render_body_text(txt), reply_markup={"inline_keyboard": [[{"text": "Back", "callback_data": "close_msg", "style": "danger"}]]})

    elif text == "Admin Panel" and is_admin(chat_id):
        send_message(chat_id, get_admin_text(), reply_markup=admin_panel_keyboard())

    elif text == "Back to Main Menu":
        send_message(chat_id, render_body_text(f"{PEM['gear']} Navigation Menu:"), reply_markup=main_menu(chat_id))

    elif text == "Leaderboard System" and is_admin(chat_id):
        txt = f"━━━━━━━━━━━━━━━\n《 {PEM['admin']} <b>LEADER BOARD MENU</b> 》\n━━━━━━━━━━━━━━━\n<i>Select a category to view the top performers or history.</i>\n━━━━━━━━━━━━━━━"
        kb = [
            [{"text": "Top Referrers", "icon_custom_emoji_id": "5420145051336485498", "callback_data": "lb_top_refs", "style": "primary"}],
            [{"text": "Top OTP Receivers", "icon_custom_emoji_id": "5353001161878182134", "callback_data": "lb_top_otps", "style": "primary"}],
            [{"text": "Withdrawal History", "icon_custom_emoji_id": "5348469219761626211", "callback_data": "lb_w_history", "style": "success"}],
            [{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]
        ]
        send_message(chat_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif text == "Leaderboard":
        lb_user_open(chat_id)

    elif text == "Leaderboard Management" and is_admin(chat_id):
        lb_admin_menu(chat_id)

    elif text == "Upload Number" and is_admin(chat_id):
        user_states[chat_id] = "wait_for_txt"
        send_message(chat_id, render_body_text("📂 Please upload the numbers in a <b>.txt</b> file."), reply_markup={"inline_keyboard": [[{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]]})

    elif text == "Delete Files" and is_admin(chat_id):
        kb = []
        for b_id, b_data in number_batches.items():
            kb.append([{"text": f"{b_data['filename']} ({len(b_data['numbers'])})", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"del_b_{b_id}", "style": "danger"}])
        kb.append([{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])
        txt = "🗑 Select a file to delete:" if len(kb) > 1 else f"{PEM['no']} No files found."
        send_message(chat_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif text == "Broadcast Message" and is_admin(chat_id):
        user_states[chat_id] = "wait_for_broadcast"
        send_message(chat_id, render_body_text("📢 <b>Broadcast Mode</b>\n\nSend the message you want to broadcast (Text, Photo, Video, File etc)."), reply_markup={"inline_keyboard": [[{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]]})

    elif text == "System Settings" and is_admin(chat_id):
        send_message(chat_id, render_body_text(f"{PEM['gear']} <b>System Settings</b>\nManage advanced bot configurations below:"), reply_markup=system_settings_keyboard())

    elif text == "Used Numbers" and is_admin(chat_id):
        kb = {"inline_keyboard": [[{"text": "Download TXT", "icon_custom_emoji_id": "5257969839313526622", "callback_data": "dl_used", "style": "primary"}], [{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]]}
        send_message(chat_id, render_body_text(f"{PEM['ok']} <b>Total Used Numbers:</b> {len(used_numbers_list)}"), reply_markup=kb)

    elif text == "Unused Numbers" and is_admin(chat_id):
        unused_count = sum(len(b["numbers"]) for b in number_batches.values())
        kb = {"inline_keyboard": [[{"text": "Download TXT", "icon_custom_emoji_id": "5257969839313526622", "callback_data": "dl_unused", "style": "primary"}], [{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]]}
        send_message(chat_id, render_body_text(f"{PEM['rocket']} <b>Total Unused Numbers:</b> {unused_count}"), reply_markup=kb)

    elif text == "Bulk Number":
        if not is_bulk_allowed(chat_id):
            send_message(chat_id, render_body_text(f"{PEM['no']} <b>You don't have access to Bulk Numbers.</b>\nPlease contact an Admin."), reply_markup=main_menu(chat_id))
        else:
            b_txt, b_kb = bulk_home(chat_id)
            send_message(chat_id, b_txt, reply_markup=b_kb)

    elif text == "Get Number":
        local_srvs = set([b["service"] for b in number_batches.values() if b["numbers"]])
        stex_srvs = set(bot_settings.get("stex_services", {}).keys())
        voltx_srvs = set(bot_settings.get("voltx_services", {}).keys())
        zebrasms_srvs = set(bot_settings.get("zebrasms_services", {}).keys())
        yesms_srvs = set(bot_settings.get("yesms_services", {}).keys())
        slvn_srvs = set(bot_settings.get("slvn_services", {}).keys())
        zenex_srvs = set(bot_settings.get("zenex_services", {}).keys())
        all_services = local_srvs.union(stex_srvs).union(voltx_srvs).union(zebrasms_srvs).union(yesms_srvs).union(slvn_srvs).union(zenex_srvs)
        
        if not all_services:
            send_message(chat_id, render_body_text(f"{PEM['no']} No numbers or services available!"))
        else:
            # --- SERVICE SORTING BY TRAFFIC ---
            service_hits = {s: 0 for s in all_services}
            for t in recent_traffic:
                srv = t.get("service", "").upper()
                for s in all_services:
                    if s.upper() == srv or s.upper() in srv or srv in s.upper():
                        service_hits[s] += 1
                        break
            sorted_services = sorted(all_services, key=lambda x: service_hits[x], reverse=True)
            # ----------------------------------

            c_msg = bot_settings["custom_messages"].get("get_number", {})
            txt = get_number_header_text(c_msg)
            
            apps_db = bot_settings.get("premium_apps", {})
            kb = []
            for s in sorted_services:
                emoji_id = "5352694861990501856" # Default icon
                for app_key, app_data in apps_db.items():
                    if s.upper() == app_key or s.upper() in app_key or app_key in s.upper():
                        if "id" in app_data:
                            emoji_id = app_data["id"]
                            break
                kb.append([{"text": f"{s}", "icon_custom_emoji_id": emoji_id, "callback_data": f"g_s_{s}", "style": "primary"}])
            
            for b in c_msg.get("buttons", []): 
                b_copy = b.copy()
                if "style" not in b_copy: b_copy["style"] = "primary"
                kb.append([b_copy])
            kb.append([{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])
            
            send_message(chat_id, txt, reply_markup={"inline_keyboard": kb})

    elif text == "Search Number":
        user_states[chat_id] = "wait_for_search"
        c_msg = bot_settings["custom_messages"].get("search_number", {})
        txt = render_body_text(c_msg.get("text", f"{PEM['num']} Search Number"))
        kb = [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "cancel_state", "style": "danger"}]]
        for b in c_msg.get("buttons", []): 
            b_copy = b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])
        send_message(chat_id, txt, reply_markup={"inline_keyboard": kb})

    elif text == "2FA Online" or text == "🔐 2FA Online":
        user_states[chat_id] = "wait_for_2fa_key"
        txt = (
            "🔐 <b>2FA Authenticator</b>\n"
            "━━━━━━━━━━━━━━━━━━\n"
            "Please send your <b>2FA Secret Key</b> below.\n\n"
            "💡 <i>Example:</i> <code>JBSWY3DPEHPK3PXP</code>"
        )
        kb = {"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "cancel_state", "style": "danger"}]]}
        msg_res = send_message(chat_id, render_body_text(txt), reply_markup=kb)
        if msg_res and "result" in msg_res:
            temp_data[chat_id] = {"msg_id": msg_res["result"]["message_id"]}

    elif text == "All User Info" and is_admin(chat_id):
        threading.Thread(target=export_all_users_info, args=(chat_id,)).start()

    elif text == "Temp Mail":
        tm_user_open(chat_id)

    elif text == "Live Feed":
        d2_live_feed(chat_id)

    elif text == "Profile":
        d2_profile(chat_id, msg.get("from", {}).get("first_name", "User"))

    elif text == "Balance":
        d2_balance(chat_id)

    elif text.startswith("Switch Design") and is_admin(chat_id):
        bot_settings["ui_design"] = 1 if active_design() == 2 else 2
        save_db()
        d = active_design()
        send_message(chat_id, render_body_text(f"✅ <b>Design {d} is now active!</b>\nইউজাররা /start দিলে বা মেনুর কোনো বাটন চাপলে নতুন ডিজাইন পাবে।"), reply_markup=admin_panel_keyboard())
        kb = {"inline_keyboard": [[{"text": "Send New Menu To All Users", "icon_custom_emoji_id": "6267129592998270736", "callback_data": "d2_bc_menu", "style": "success"}],
                                  [{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]]}
        send_message(chat_id, render_body_text("📢 এখনই সব ইউজারকে নতুন মেনু পাঠাতে চাইলে নিচের বাটনে চাপ দিন:"), reply_markup=kb)

    elif text == "Support" and is_live_support():
        ls_user_open(chat_id)

    elif text == "Support" and active_design() == 2:
        d2_support(chat_id)

    elif text == "Support":
        c_msg = bot_settings["custom_messages"].get("support", {})
        txt = render_body_text(c_msg.get("text", f"{PEM['msg']} Support"))
        if not txt.strip(): txt = render_body_text(f"{PEM['msg']} Support")
        kb = []
        for b in c_msg.get("buttons", []):
            b_copy = b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])
            
        sup_link = bot_settings.get("support_link", "")
        if sup_link:
            kb.insert(0, [{"text": "Contact Support", "icon_custom_emoji_id": "6039398100408209720", "url": sup_link, "style": "success"}])
        if ls_both_mode():
            kb.insert(0, [dict(LS_CHAT_BTN)])
            
        send_message(chat_id, txt, reply_markup={"inline_keyboard": kb} if kb else None)

def expire_previous_number(chat_id):
    if chat_id in user_active_sessions:
        prev_data = user_active_sessions[chat_id]
        prev_msg_id = prev_data["msg_id"]
        nums = prev_data["nums"]
        
        # API সিস্টেম থেকে রিমুভ করা যাতে ইনবক্সে আর মেসেজ না যায়
        for num in nums:
            if num in stex_assigned_numbers: del stex_assigned_numbers[num]
            if num in voltx_assigned_numbers: del voltx_assigned_numbers[num]
            if num in zenex_assigned_numbers: del zenex_assigned_numbers[num]
        save_db()
        
        # আগের মেসেজ ইডিট করে Expired বাটন বসানো
        kb = [[{"text": "Number Expired", "icon_custom_emoji_id": "5336997731481193790", "callback_data": "ignore", "style": "danger"}]]
        try:
            edit_message(chat_id, prev_msg_id, "NEW NUMBER\n", reply_markup={"inline_keyboard": kb})
        except:
            pass
        del user_active_sessions[chat_id]

# ==========================================
# Callback Query Handler
# ==========================================
def handle_callback(call):
    global total_assigned_stats
    chat_id = call["message"]["chat"]["id"]
    chat_type = call["message"]["chat"].get("type", "private")
    data = call.get("data", "")
    if data.startswith("lcb_"):
        data = LONG_CB_MAP.get(data, "ignore")
        call["data"] = data

    # 🌟 Button Loading Fix: বাটন চাপার সাথে সাথেই টেলিগ্রামকে Response দিয়ে দেওয়া, যাতে বাটন আটকে না থাকে!
    if not data.startswith("test_p_conn_") and not data.startswith("c_n_") and not data.startswith("g_c_") and data != "d2_refhist":
        try: threading.Thread(target=answer_callback, args=(call["id"],)).start()
        except: pass

    if chat_type != "private" and not (data.startswith("wapp_") or data.startswith("wrej_")):
        return

    msg_id = call["message"]["message_id"]

    if chat_type == "private":
        if is_user_banned(chat_id):
            answer_callback(call["id"], "🚫 You are banned from using this bot!", show_alert=True)
            return

        if not check_force_join(chat_id) and data != "check_fj":
            send_force_join_msg(chat_id)
            return

    if data == "check_fj":
        if check_force_join(chat_id):
            delete_message(chat_id, msg_id)
            send_message(chat_id, render_body_text(f"{PEM['ok']} Thanks for joining! You can now use the bot."), reply_markup=main_menu(chat_id))
            
            # --- PROCESS PENDING REFERRAL ---
            if db:
                doc = db.collection('users').document(str(chat_id)).get()
                if doc.exists:
                    u_data = doc.to_dict()
                    if u_data.get("referred_by") and not u_data.get("ref_paid"):
                        inviter = u_data["referred_by"]
                        db.collection('users').document(str(chat_id)).update({"ref_paid": True})
                        reward = bot_settings.get("refer_reward", 0.2)
                        update_balance(inviter, reward)
                        db.collection('users').document(str(inviter)).update({"total_refers": firestore.Increment(1)})
                        if inviter in user_cache:
                            user_cache[inviter]["total_refers"] = user_cache[inviter].get("total_refers", 0) + 1
                        ref_msg = (
                            f"{PEM['gift']} <b>New Referral !</b>\n"
                            f"------------------\n"
                            f"🔥 <b>You Received {reward} TK</b>\n"
                            f"------------------\n"
                            f"{PEM['user']} <b>From User ID:</b> <code>{chat_id}</code>"
                        )
                        send_message(inviter, render_body_text(ref_msg))
        else:
            answer_callback(call["id"], "❌ You haven't joined all channels yet!", show_alert=True)
        return

    if data == "close_msg":
        delete_message(chat_id, msg_id)

    elif data.startswith("dm_claim_"):
        try:
            level = int(data.rsplit("_", 1)[1])
        except Exception:
            answer_callback(call["id"], "Invalid mission level.", show_alert=True)
            return
        mission = next((item for item in DAILY_MISSION_LEVELS if item["level"] == level), None)
        if not mission:
            answer_callback(call["id"], "Invalid mission level.", show_alert=True)
            return
        progress, u_data = daily_mission_progress(chat_id)
        claimed = [int(x) for x in (u_data.get("mission_claimed") or [])]
        if progress < mission["target"]:
            answer_callback(call["id"], "Mission target is not completed yet.", show_alert=True)
            return
        if level in claimed:
            answer_callback(call["id"], "This mission reward has already been claimed.", show_alert=True)
            return
        claimed.append(level)
        u_data["mission_claimed"] = claimed
        update_balance(chat_id, mission["reward"])
        if db:
            try:
                db.collection("users").document(str(chat_id)).set({"mission_claimed": claimed}, merge=True)
            except Exception as exc:
                print(f"Mission claim save error: {exc}")
        answer_callback(call["id"], f"Reward claimed: {mission['reward']:g} TK")
        send_daily_mission(chat_id)
        
    # ================= 📦 BULK NUMBER (user side) =================
    elif data == "bkn_back":
        if not is_bulk_allowed(chat_id):
            answer_callback(call["id"], "🚫 You don't have Bulk access.", show_alert=True)
            return
        b_txt, b_kb = bulk_home(chat_id)
        edit_message(chat_id, msg_id, b_txt, reply_markup=b_kb)

    elif data.startswith("bkn_s_"):
        if not is_bulk_allowed(chat_id):
            answer_callback(call["id"], "🚫 You don't have Bulk access.", show_alert=True)
            return
        service = data[len("bkn_s_"):]
        countries = sorted({b.get("country") for _, b in bulk_visible_batches(chat_id, service=service)})
        if not countries:
            answer_callback(call["id"], "❌ Out of stock!", show_alert=True)
            return
        kb = []
        for country in countries:
            live = sum(len(b.get("numbers", [])) for _, b in bulk_visible_batches(chat_id, service=service, country=country))
            _fc, _fid = get_country_flag_info(country)
            kb.append([{"text": _bulk_country_btn_text(country, live), "icon_custom_emoji_id": _fid or "5780471598922337683",
                        "callback_data": f"bkn_c_{service}_{country}", "style": "primary"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "bkn_back", "style": "danger"}])
        edit_message(chat_id, msg_id, render_body_text(f"📦 <b>BULK NUMBER</b>\n📌 Select a country for {html.escape(service)}:"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("bkn_c_"):
        if not is_bulk_allowed(chat_id):
            answer_callback(call["id"], "🚫 You don't have Bulk access.", show_alert=True)
            return
        payload = data[len("bkn_c_"):]
        matches = [s_ for s_ in {b.get("service") for _, b in bulk_visible_batches(chat_id)} if s_ and payload.startswith(str(s_) + "_")]
        if not matches:
            answer_callback(call["id"], "❌ Invalid selection.", show_alert=True)
            return
        service = max(matches, key=len)
        country = payload[len(str(service)) + 1:]
        files = bulk_visible_batches(chat_id, service=service, country=country)
        if not files:
            answer_callback(call["id"], "❌ Out of stock!", show_alert=True)
            return
        kb = []
        for idx, (b_id, batch) in enumerate(files, 1):
            suffix = f" {idx}" if len(files) > 1 else ""
            kb.append([{
                "text": f"{bulk_public_name(batch)}{suffix} • {_batch_rate(batch)} TK • 🔢 {get_bulk_file_limit(chat_id, b_id)} • {len(batch.get('numbers', []))} left",
                "callback_data": f"bkn_f_{b_id}", "style": "success"
            }])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"bkn_s_{service}", "style": "danger"}])
        edit_message(chat_id, msg_id, render_body_text(
            f"📦 <b>BULK NUMBER</b>\n{html.escape(country_display_name(country))} • {html.escape(str(service))}\n━━━━━━━━━━━━━━━━━━\n"
            "📌 Select a range (the number in 🔢 is how many numbers you get):"),
            reply_markup={"inline_keyboard": kb})

    elif data.startswith("bkn_f_"):
        if is_user_banned(chat_id) or not is_bulk_allowed(chat_id):
            answer_callback(call["id"], "🚫 You don't have Bulk access or your access is blocked.", show_alert=True)
            return
        b_id = data[len("bkn_f_"):]
        batch = number_batches.get(b_id)
        allowed = bulk_allowed_files(chat_id)
        if (not batch) or not batch.get("numbers") or (allowed and b_id not in allowed):
            answer_callback(call["id"], "❌ This range is not available.", show_alert=True)
            return
        service, country = batch.get("service", ""), batch.get("country", "")
        label = bulk_public_name(batch)
        limit = get_bulk_file_limit(chat_id, b_id)
        with bulk_request_lock:
            # Re-check access, quota, stock and cooldown inside the same lock so two rapid taps
            # can neither exceed the daily limit nor reserve numbers twice concurrently.
            info = (bot_settings.get("bulk_users") or {}).get(str(chat_id))
            current_batch = number_batches.get(b_id)
            current_allowed = list((info or {}).get("files") or [])
            if info is None or current_batch is None or not current_batch.get("numbers") or (current_allowed and b_id not in current_allowed):
                answer_callback(call["id"], "❌ This range is no longer available.", show_alert=True)
                return
            limit = get_bulk_file_limit(chat_id, b_id)
            d_limit, _taken, remaining = bulk_daily_status(chat_id)
            if d_limit and remaining <= 0:
                answer_callback(call["id"], f"⛔ Daily limit reached ({d_limit}/day). Try again tomorrow.", show_alert=True)
                return
            if d_limit:
                limit = min(limit, remaining)
            now = time.time()
            wait = BULK_COOLDOWN_SECONDS - (now - bulk_cooldowns.get(chat_id, 0))
            if wait > 0:
                answer_callback(call["id"], f"⌛ Please wait {int(wait) + 1}s.", show_alert=True)
                return
            bulk_cooldowns[chat_id] = now
            answer_callback(call["id"], "⌛ Preparing your file...")
            with number_assignment_lock:
                fetched_nums = assign_bulk_numbers(chat_id, limit, b_id)
                if fetched_nums:
                    info = (bot_settings.get("bulk_users") or {}).get(str(chat_id))
                    if info is not None:
                        bulk_daily_status(chat_id)
                        info["taken"] = int(info.get("taken", 0) or 0) + len(fetched_nums)
                    save_db()
        if not fetched_nums:
            bulk_cooldowns.pop(chat_id, None)
            edit_message(chat_id, msg_id, render_body_text(
                f"{PEM['no']} <b>Out of stock</b>, or you already took every number in this range.\nTry another range."
            ), reply_markup={"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "bkn_back", "style": "danger"}]]})
            return
        lines = [_bulk_clean(n) for n in fetched_nums]
        fname = _bulk_filename(len(lines))
        caption = (
            f"📦 {html.escape(str(label))} • {html.escape(str(service))} • {html.escape(country_display_name(country))}\n"
            f"🔢 <b>{len(lines)}</b> numbers • 💰 {_batch_rate(batch)} TK / OTP"
        )
        sent = _send_bulk_file(chat_id, fname, "\n".join(lines) + "\n", caption)
        if not sent:
            for i in range(0, len(lines), 150):
                send_message(chat_id, "\n".join(lines[i:i + 150]))
        short = f"\n⚠️ Only <b>{len(lines)}</b> of {limit} were available in this range." if len(lines) < limit else ""
        daily_limit, taken, rem = bulk_daily_status(chat_id)
        if daily_limit:
            short += f"\n📅 Today: <b>{taken}/{daily_limit}</b> used • <b>{rem}</b> left"
        edit_message(chat_id, msg_id, render_body_text(
            f"{PEM['ok']} <b>{len(lines)} numbers sent as a .txt file.</b>\n📂 Range: <b>{html.escape(str(label))}</b>{short}\n\n"
            "📩 OTPs will arrive here in the bot and your balance will be added automatically.\n"
            f"⏳ Valid for {BULK_ASSIGNMENT_TTL_SECONDS // 86400} days."
        ), reply_markup={"inline_keyboard": [
            [{"text": "Take More", "icon_custom_emoji_id": "5352862640592949843", "callback_data": "bkn_back", "style": "primary"}],
            [{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]
        ]})
        print(f"📦 Bulk assigned: user={chat_id}, file={b_id}, service={service}, country={country}, count={len(lines)}")

    # ================= 📦 BULK NUMBER (admin side) =================
    elif data.startswith("bulk_") and not is_admin(chat_id):
        answer_callback(call["id"], "❌ Unauthorized — Admins only!", show_alert=True)

    elif data == "bulk_access":
        user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
        edit_message(chat_id, msg_id, bulk_access_text(), reply_markup=bulk_access_keyboard())

    elif data == "bulk_add":
        user_states[chat_id] = "wait_for_bulk_uid"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text(
            "📝 Send the <b>User ID</b> to give Bulk Number access\n(send an existing ID to change its limit):"
        ), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "bulk_access", "style": "danger"}]]})

    elif data.startswith("bulk_del_"):
        uid_s = data[len("bulk_del_"):]
        if (bot_settings.get("bulk_users") or {}).pop(uid_s, None) is not None:
            save_db()
            log_admin_action(chat_id, "Bulk access removed", f"User {uid_s}")
            try:
                send_message(int(uid_s), render_body_text("🚫 <b>Your Bulk Number access has been removed by an Admin.</b>"), reply_markup=main_menu(int(uid_s)))
            except Exception:
                pass
        edit_message(chat_id, msg_id, bulk_access_text(), reply_markup=bulk_access_keyboard())

    elif data.startswith("bulk_u_"):
        uid_s = data[len("bulk_u_"):]
        user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
        if uid_s not in (bot_settings.get("bulk_users") or {}):
            answer_callback(call["id"], "❌ User not found.", show_alert=True)
            return
        edit_message(chat_id, msg_id, bulk_user_text(uid_s), reply_markup=bulk_user_keyboard(uid_s))

    elif data.startswith("bulk_t_"):
        rest = data[len("bulk_t_"):]
        uid_s, _, b_id = rest.partition("_")
        info = (bot_settings.get("bulk_users") or {}).get(uid_s)
        if info is None or b_id not in number_batches:
            answer_callback(call["id"], "❌ Not found.", show_alert=True)
            return
        files = list(info.get("files") or [])
        if b_id in files:
            files.remove(b_id)
        else:
            files.append(b_id)
        info["files"] = files
        save_db()
        log_admin_action(chat_id, "Bulk range toggled", f"User {uid_s} file {b_id}")
        edit_message(chat_id, msg_id, bulk_user_text(uid_s), reply_markup=bulk_user_keyboard(uid_s))

    elif data.startswith("bulk_fl_"):
        rest = data[len("bulk_fl_"):]
        uid_s, _, b_id = rest.partition("_")
        info = (bot_settings.get("bulk_users") or {}).get(uid_s)
        if info is None or b_id not in number_batches:
            answer_callback(call["id"], "❌ Not found.", show_alert=True)
            return
        cur = int((info.get("file_limits") or {}).get(b_id, 0) or 0)
        user_states[chat_id] = "wait_for_bulk_file_limit"
        temp_data[chat_id] = {"msg_id": msg_id, "bulk_uid": uid_s, "bulk_fid": b_id}
        edit_message(chat_id, msg_id, render_body_text(
            f"🔢 <b>{html.escape(batch_label(number_batches[b_id]))}</b> — user <code>{uid_s}</code>\n"
            f"Current: <b>{cur if cur else 'Default (' + str(info.get('limit', 0)) + ')'}</b>\n\n"
            "Send how many numbers this user gets <b>per request</b> from this file.\nSend <code>0</code> to use the default:"
        ), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"bulk_u_{uid_s}", "style": "danger"}]]})

    elif data.startswith("bulk_d_"):
        uid_s = data[len("bulk_d_"):]
        if uid_s not in (bot_settings.get("bulk_users") or {}):
            answer_callback(call["id"], "❌ User not found.", show_alert=True)
            return
        user_states[chat_id] = "wait_for_bulk_daily"
        temp_data[chat_id] = {"msg_id": msg_id, "bulk_uid": uid_s}
        edit_message(chat_id, msg_id, render_body_text(
            f"📅 <b>Daily limit for</b> <code>{uid_s}</code>\nCurrent: <b>{_dl_txt(uid_s)}</b>\n\n"
            "Send how many numbers this user may take <b>per day</b> (resets at midnight Dhaka time).\nSend <code>0</code> for unlimited:"
        ), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"bulk_u_{uid_s}", "style": "danger"}]]})

    elif data.startswith("bulk_r_"):
        uid_s = data[len("bulk_r_"):]
        info = (bot_settings.get("bulk_users") or {}).get(uid_s)
        if info is not None:
            info["day"] = _dhaka_today().isoformat()
            info["taken"] = 0
            save_db()
            log_admin_action(chat_id, "Bulk daily count reset", f"User {uid_s}")
            answer_callback(call["id"], "✅ Today's count reset.")
            edit_message(chat_id, msg_id, bulk_user_text(uid_s), reply_markup=bulk_user_keyboard(uid_s))

    elif data.startswith("bulk_all_"):
        uid_s = data[len("bulk_all_"):]
        info = (bot_settings.get("bulk_users") or {}).get(uid_s)
        if info is not None:
            info["files"] = []
            save_db()
            edit_message(chat_id, msg_id, bulk_user_text(uid_s), reply_markup=bulk_user_keyboard(uid_s))

    elif data == "cancel_state":
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]
        delete_message(chat_id, msg_id)

    elif data.startswith("tog_cc_"):
        action = data.split("_")[2]
        hide_cc = (action == "hide")
        if chat_id in user_active_sessions:
            user_active_sessions[chat_id]["hide_cc"] = hide_cc

            current_kb = call["message"].get("reply_markup", {}).get("inline_keyboard", [])
            nums = user_active_sessions[chat_id].get("nums", [])
            flags_db = bot_settings.get("premium_flags", {})

            num_rows = []
            for num in nums:
                char_flag, iso = get_flag_and_code(num)
                code_prefix = ""
                clean_num_for_cc = str(num).replace("+", "").replace(" ", "")
                sorted_codes = sorted(bot_settings.get("premium_flags", {}).keys(), key=len, reverse=True)
                for code in sorted_codes:
                    if clean_num_for_cc.startswith(code):
                        code_prefix = code
                        break

                display_num_full = f"+{num}" if not str(num).startswith("+") else str(num)
                if hide_cc and code_prefix:
                    display_num = clean_num_for_cc[len(code_prefix):]
                else:
                    display_num = display_num_full

                flag_emoji_id = "5780471598922337683"
                for flag_code, flag_data in flags_db.items():
                    if iso == flag_data.get("iso"):
                        if "id" in flag_data: flag_emoji_id = flag_data["id"]
                        break

                num_rows.append([{"text": display_num, "icon_custom_emoji_id": flag_emoji_id, "copy_text": {"text": display_num}, "style": "success"}])

            final_kb = []
            added_nums = False
            for row in current_kb:
                is_num_row = False
                for btn in row:
                    if "copy_text" in btn and btn.get("style") == "success":
                        is_num_row = True
                        break
                if is_num_row:
                    if not added_nums:
                        final_kb.extend(num_rows)
                        added_nums = True
                else:
                    new_row = []
                    for btn in row:
                        new_btn = btn.copy()
                        if new_btn.get("callback_data", "").startswith("tog_cc_"):
                            new_btn["text"] = "Add CC" if hide_cc else "Remove CC"
                            new_btn["icon_custom_emoji_id"] = "5420323438508155202" if hide_cc else "6264989883241076562"
                            new_btn["callback_data"] = "tog_cc_show" if hide_cc else "tog_cc_hide"
                        new_row.append(new_btn)
                    final_kb.append(new_row)

            try:
                edit_message(chat_id, msg_id, call["message"].get("text", "NEW NUMBER\n"), reply_markup={"inline_keyboard": final_kb})
                answer_callback(call["id"], "✅ Country Code " + ("Removed" if hide_cc else "Added"), show_alert=False)
            except Exception as e:
                answer_callback(call["id"], "✅ Updated", show_alert=False)
        return

    elif data == "cancel_2fa":
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]
        delete_message(chat_id, msg_id)
        answer_callback(call["id"], "Cancelled", show_alert=False)

    elif data == "gen_2fa":
        user_states[chat_id] = "wait_for_2fa_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        txt = (
            "🔐 <b>2FA Authenticator</b>\n"
            "━━━━━━━━━━━━━━━━━━\n"
            "Please send your <b>2FA Secret Key</b> below.\n\n"
            "💡 <i>Example:</i> <code>JBSWY3DPEHPK3PXP</code>"
        )
        kb = {"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "cancel_state", "style": "danger"}]]}
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup=kb)
        answer_callback(call["id"])

    elif data.startswith("ref_2fa_"):
        secret = data.replace("ref_2fa_", "")
        try:
            if pyotp is None:
                raise RuntimeError("2FA feature needs pyotp. Install it with: pip install pyotp")
            totp = pyotp.TOTP(secret)
            code = totp.now()
            remaining_time = 30 - (int(time.time()) % 30)
            
            success_txt = (
                f"━━━━━━━━━━━━━━━\n"
                f"《 🔐 <b>2FA CODE</b> 》\n"
                f"━━━━━━━━━━━━━━━\n"
                f"🔐 <b>CODE:</b> <code>{code}</code>\n"
                f"━━━━━━━━━━━━━━━\n"
                f"🕓 <b>EXPIRES IN:</b> {remaining_time}s\n"
                f"━━━━━━━━━━━━━━━"
            )
            kb = [[{"text": f"Click to copy {code}", "icon_custom_emoji_id": "5353022963132174959", "copy_text": {"text": code}, "style": "success"}],
                  [{"text": "Refresh", "icon_custom_emoji_id": "5420155432272438703", "callback_data": f"ref_2fa_{secret}", "style": "primary"},
                   {"text": "New Code", "icon_custom_emoji_id": "5352552689983067014", "callback_data": "gen_2fa", "style": "danger"}],
                  [{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]]
            
            edit_message(chat_id, msg_id, render_body_text(success_txt), reply_markup={"inline_keyboard": kb})
        except:
            answer_callback(call["id"], "❌ Error refreshing code!", show_alert=True)

    elif data == "cancel_zynex_edit":
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]
        edit_message(chat_id, msg_id, render_body_text("🕹 <b>ZYNEX CONTROL PANEL</b>"), reply_markup=zynex_control_keyboard())

    elif data == "show_withdraw_methods":
        if not bot_settings.get("withdraw_on", True):
            answer_callback(call["id"], "❌ Withdrawals are currently disabled.", show_alert=True)
            return
            
        u_data = get_user(chat_id)
        bal = u_data.get('balance', 0.0)
        usdt_bal = bal / 118.0
        total_otps = u_data.get('total_otps', 0)
        otp_reward = bot_settings.get("otp_reward", 0.0)
        
        txt = (
            f'<tg-emoji emoji-id="5244725650526329029">👤</tg-emoji> <b>My Profile</b>\n\n'
            f'<tg-emoji emoji-id="5978776771623914876">⭐</tg-emoji> <b>User ID:</b> <code>{chat_id}</code>\n'
            f'<tg-emoji emoji-id="6206344711859345194">📅</tg-emoji> <b>Today\'s OTPs:</b> {total_otps}\n'
            f'<tg-emoji emoji-id="6206155797722830770">💲</tg-emoji> <b>Earn Per OTP :</b> {otp_reward} TK\n'
            f'<tg-emoji emoji-id="5327864135633886155">💳</tg-emoji> <b>Balance:</b> {usdt_bal:.2f} USDT / {bal:.2f} TK'
        )
        
        kb = []
        method_emojis = {
            "bkash": "6089033864922011301",
            "nagad": "6086699962513495516",
            "rocket": "6086803441160558654",
            "binance": "6087120955207851591"
        }
        
        for m in bot_settings.get("w_methods", []):
            m_clean = m.strip()
            e_id = "5190899075968441286" # ডিফল্ট ওয়ালেট ইমোজি
            for key, val in method_emojis.items():
                if key.lower() in m_clean.lower():
                    e_id = val
                    break
            
            kb.append([{"text": m_clean, "icon_custom_emoji_id": e_id, "callback_data": f"sel_wm_{m_clean}", "style": "primary"}])
            
        kb.append([{"text": "Cancel", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])
        
        edit_message(chat_id, msg_id, txt, reply_markup={"inline_keyboard": kb})
        answer_callback(call["id"])
        
    elif data == "dummy_alert":
        answer_callback(call["id"], "This feature will be added later!", show_alert=True)
        
    elif data == "refresh_traffic":
        txt, markup = build_traffic_ui()
        edit_message(chat_id, msg_id, txt, reply_markup=markup)
        answer_callback(call["id"], "✅ Traffic Refreshed!", show_alert=False)

    elif data == "show_explore_ranges":
        current_time = time.time()
        
        # --- GET NUMBER মেনুর সার্ভিসগুলো ফিল্টার করার লজিক ---
        local_srvs = {str(b.get("service", "")).upper() for b in number_batches.values() if b.get("numbers")}
        stex_srvs = {str(k).upper() for k in bot_settings.get("stex_services", {}).keys()}
        voltx_srvs = {str(k).upper() for k in bot_settings.get("voltx_services", {}).keys()}
        zebrasms_srvs = {str(k).upper() for k in bot_settings.get("zebrasms_services", {}).keys()}
        yesms_srvs = {str(k).upper() for k in bot_settings.get("yesms_services", {}).keys()}
        slvn_srvs = {str(k).upper() for k in bot_settings.get("slvn_services", {}).keys()}
        zenex_srvs = {str(k).upper() for k in bot_settings.get("zenex_services", {}).keys()}
        all_allowed_services = local_srvs.union(stex_srvs).union(voltx_srvs).union(zebrasms_srvs).union(yesms_srvs).union(slvn_srvs).union(zenex_srvs)
        
        services = set()
        for t in recent_traffic:
            if current_time - t.get("time", 0) <= 600: # ১০ মিনিটের ট্রাফিক
                srv = t.get("service", "Unknown")
                srv_upper = srv.upper()
                is_allowed = False
                for allowed in all_allowed_services:
                    if allowed in srv_upper or srv_upper in allowed:
                        is_allowed = True
                        break
                if is_allowed:
                    services.add(srv)
        
        if not services:
            answer_callback(call["id"], "❌ No recent traffic found to explore!", show_alert=True)
            return
            
        kb = []
        for srv in sorted(services):
            safe_srv = srv[:20] 
            app_full_name, _ = get_service_info_html(safe_srv, safe_srv)
            kb.append([{"text": f"Explore {app_full_name} Range", "icon_custom_emoji_id": "5190645917711114179", "callback_data": f"exp_rng_{safe_srv}", "style": "success"}])
            
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "refresh_traffic", "style": "danger"}])
        
        edit_message(chat_id, msg_id, render_body_text("🔍 <b>Explore Service Ranges</b>\n\nSelect a service below to explore its active ranges:"), reply_markup={"inline_keyboard": kb})
        answer_callback(call["id"])

    elif data.startswith("exp_rng_"):
        srv_query = data.replace("exp_rng_", "")
        
        country_stats = {}
        current_time = time.time()
        for t in recent_traffic:
            if current_time - t.get("time", 0) <= 3600:
                if t.get("service", "").startswith(srv_query):
                    iso = t.get("iso", "XX")
                    flag = t.get("flag", "🌍")
                    if iso not in country_stats:
                        country_stats[iso] = {"count": 0, "flag": flag}
                    country_stats[iso]["count"] += 1
        
        if not country_stats:
            answer_callback(call["id"], "❌ No recent traffic found for this service!", show_alert=True)
            return
            
        kb = []
        for iso, c_data in sorted(country_stats.items(), key=lambda x: x[1]["count"], reverse=True):
            count = c_data["count"]
            c_name = iso
            emoji_id = "5780471598922337683"
            for code, fdata in bot_settings.get("premium_flags", {}).items():
                if fdata.get("iso") == iso:
                    c_name = fdata.get("name", iso)
                    if "id" in fdata: emoji_id = fdata["id"]
                    break
            
            btn_text = f"{c_name} ({iso}) - {count} OTP"
            kb.append([{"text": btn_text, "icon_custom_emoji_id": emoji_id, "callback_data": f"exp_c_{srv_query}_{iso}", "style": "primary"}])
            
        # ব্যাক বাটনটি মেইন ট্রাফিকের বদলে নতুন Explore Ranges পেজে নেওয়া হলো
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "show_explore_ranges", "style": "danger"}])
        
        app_full_name, prem_app_html = get_service_info_html(srv_query)
        edit_message(chat_id, msg_id, render_body_text(f"📊 <b>Explore Service: {prem_app_html} {app_full_name}</b>\n\nSelect a country to view available ranges:"), reply_markup={"inline_keyboard": kb})
        answer_callback(call["id"])

    elif data.startswith("exp_c_"):
        parts = data.split("_")
        srv_query = parts[2]
        iso_query = parts[3]
        
        nums = []
        current_time = time.time()
        for t in recent_traffic:
            if current_time - t.get("time", 0) <= 3600:
                if t.get("service", "").startswith(srv_query) and t.get("iso") == iso_query:
                    # 🌟 X রিমুভ করে ক্লিন রেঞ্জ নেওয়া হলো
                    num = t.get("real_range", t.get("number", "").replace("X", "").replace("x", "")).replace("+", "").strip()
                    if num: nums.append(num)
        
        if not nums:
            answer_callback(call["id"], "❌ No recent numbers found for this country!", show_alert=True)
            return
            
        # শুধুমাত্র StexSMS Services থেকে রেঞ্জ নিবো (Search Countries নিবো না, কারণ ওগুলোতে শুধু দেশের কোড থাকে)
        known_ranges = set()
        for s_name, c_dict in bot_settings.get("stex_services", {}).items():
            for c_name, r_list in c_dict.items():
                for r in r_list:
                    # 🌟 এখানেও সেভ করা রেঞ্জ থেকে X সরিয়ে নিচ্ছি
                    known_ranges.add(r.replace("X", "").replace("x", ""))
                    
        sorted_known = sorted(list(known_ranges), key=len, reverse=True)
        
        r_counts = Counter()
        for num in nums:
            matched = False
            for r in sorted_known:
                if num.startswith(r):
                    r_counts[r] += 1
                    matched = True
                    break
            if not matched:
                if len(num) >= 7:
                    r_counts[num[:7]] += 1
                else:
                    r_counts[num] += 1
                    
        r_list = r_counts.most_common(12)
        
        kb = []
        temp_row = []
        for r, count in r_list:
            # 🌟 বাটনে এবং কলব্যাকে যাতে কোনো X না থাকে তা নিশ্চিত করা হলো
            clean_r = str(r).replace("X", "").replace("x", "")
            temp_row.append({"text": f"{clean_r} ({count})", "icon_custom_emoji_id": "5352862640592949843", "callback_data": f"c_n_s_{clean_r}_{srv_query}", "style": "primary"})
            if len(temp_row) == 2:
                kb.append(temp_row)
                temp_row = []
        if temp_row:
            kb.append(temp_row)
            
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"exp_rng_{srv_query}", "style": "danger"}])
        
        app_full_name, prem_app_html = get_service_info_html(srv_query)
        prem_flag_html = get_flag_info_html(iso_query)
        
        edit_message(chat_id, msg_id, render_body_text(f"📊 <b>Ranges for {prem_app_html} {app_full_name} - {prem_flag_html} {iso_query}</b>\n\nClick on any range to copy it."), reply_markup={"inline_keyboard": kb})
        answer_callback(call["id"])

    # --- User Management Flows Integration ---
    elif data == "user_management":
        edit_message(chat_id, msg_id, get_user_management_text(), reply_markup=user_management_keyboard())

    elif data == "um_manage_balance":
        user_states[chat_id] = "wait_for_um_bal_uid"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the User ID to Manage Balance:"), reply_markup=get_cancel_kb())
        
    elif data == "um_ban_unban":
        user_states[chat_id] = "wait_for_um_ban_uid"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the User ID to Ban or Unban:"), reply_markup=get_cancel_kb())

    elif data == "um_user_profile":
        user_states[chat_id] = "wait_for_um_prof_uid"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the User ID to View Profile:"), reply_markup=get_cancel_kb())

    # --- Menu Design Integration ---
    elif data == "menu_design_list":
        edit_message(chat_id, msg_id, render_body_text(f"🎨 <b>Menu Design Editor</b>\n\nSelect a menu block to edit its Body Text and Inline Buttons. You can use Premium Emojis too!"), reply_markup=menu_design_list_keyboard())

    elif data in ["ls_uend", "ls_open"]:
        if data == "ls_uend":
            if user_states.get(chat_id) == "live_support":
                del user_states[chat_id]
            edit_message(chat_id, msg_id, render_body_text("✅ <b>Support chat ended.</b>\nআবার দরকার হলে Support বাটন চাপুন।"))
        else:
            if ls_enabled():
                ls_user_open(chat_id)
            else:
                send_message(chat_id, render_body_text("ℹ️ Live Support এখন বন্ধ আছে। মেইন মেনুর Support বাটন চাপুন।"))

    elif data.startswith("ls_"):
        if not is_admin(chat_id):
            return
        if data == "ls_toggle" or data.startswith("ls_mode_"):
            if data.startswith("ls_mode_") and data[8:] in ["normal", "live", "both"]:
                bot_settings["support_mode"] = data[8:]
            elif data == "ls_toggle":
                bot_settings["support_mode"] = "normal" if is_live_support() else "live"
            save_db()
            t, k = ls_admin_view()
            edit_message(chat_id, msg_id, t, reply_markup=k)
        elif data == "ls_menu":
            t, k = ls_admin_view()
            edit_message(chat_id, msg_id, t, reply_markup=k)
        elif data.startswith("ls_r_"):
            uid = data[5:]
            user_states[chat_id] = "ls_reply"
            temp_data[chat_id] = {"ls_uid": uid}
            send_message(chat_id, render_body_text(f"✏️ <code>{uid}</code> কে রিপ্লাই লিখুন (টেক্সট/ছবি/ফাইল সব পাঠানো যাবে):"),
                         reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "ls_cancel", "style": "danger"}]]})
        elif data == "ls_cancel":
            if chat_id in user_states: del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
            edit_message(chat_id, msg_id, render_body_text("❌ Reply cancelled."))
        elif data.startswith("ls_end_"):
            uid = data[7:]
            try:
                if user_states.get(int(uid)) == "live_support":
                    del user_states[int(uid)]
            except Exception:
                pass
            LS_ACTIVE.pop(str(uid), None)
            try: send_message(int(uid), render_body_text("✅ <b>Support chat closed by admin.</b>\nআবার দরকার হলে Support বাটন চাপুন।"))
            except Exception: pass
            send_message(chat_id, render_body_text(f"✅ Chat with <code>{uid}</code> ended."))

    elif data.startswith("bk_"):
        if not is_admin(chat_id):
            return
        if data == "bk_menu":
            if chat_id in user_states: del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
            t, k = bk_menu_view()
            edit_message(chat_id, msg_id, t, reply_markup=k)
        elif data == "bk_do":
            threading.Thread(target=create_backup, args=(chat_id,)).start()
        elif data == "bk_restore":
            user_states[chat_id] = "wait_restore_file"
            temp_data[chat_id] = {"msg_id": msg_id}
            edit_message(chat_id, msg_id, render_body_text(
                "📤 <b>Restore Data</b>\n━━━━━━━━━━━━━━━\n"
                "আগে ডাউনলোড করা <b>Backup ফাইলটি (.json)</b> এখন এখানে পাঠান।\n\n"
                "<i>ফাইল পাঠানোর পর একবার নিশ্চিত করতে বলা হবে।</i>"
            ), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "bk_menu", "style": "danger"}]]})
        elif data == "bk_yes":
            bdata = (temp_data.get(chat_id) or {}).get("bk_data")
            if chat_id in user_states: del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
            if not bdata:
                edit_message(chat_id, msg_id, render_body_text("❌ Backup ডেটা পাওয়া যায়নি, আবার ফাইলটি পাঠান।"))
                return
            edit_message(chat_id, msg_id, render_body_text("⏳ Restore শুরু হয়েছে..."))
            threading.Thread(target=restore_backup, args=(chat_id, bdata)).start()

    elif data in ["mask_menu", "mask_set", "mask_reset"]:
        if not is_admin(chat_id):
            return
        if data == "mask_set":
            user_states[chat_id] = "wait_mask_text"
            temp_data[chat_id] = {"msg_id": msg_id}
            edit_message(chat_id, msg_id, render_body_text("✏️ নাম্বারের মাঝে •••• এর জায়গায় কী দেখাবে সেটা লিখে পাঠান:\n\n<i>যেমন: ZYNEX অথবা XXXX অথবা ***\n(সর্বোচ্চ 20 অক্ষর)</i>"),
                         reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "mask_menu", "style": "danger"}]]})
            return
        if data == "mask_reset":
            bot_settings["mask_text"] = ""
            save_db()
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]
        cur = get_mask_text("•••")
        edit_message(chat_id, msg_id, render_body_text(
            f"🔢 <b>Number Mask</b>\n━━━━━━━━━━━━━━━\n"
            f"OTP গ্রুপে নাম্বারের মাঝের অংশ এভাবে দেখাবে:\n\n"
            f"<b>Normal:</b> <code>880{html.escape(cur)}678</code>\n"
            f"<b>Table:</b> <code>+{html.escape(get_mask_text('•••••'))}78</code>\n━━━━━━━━━━━━━━━\n"
            f"<i>Reset দিলে আবার ডিফল্ট •••• ফিরে আসবে।</i>"
        ), reply_markup={"inline_keyboard": [
            [{"text": "Change Text", "icon_custom_emoji_id": "5395444784611480792", "callback_data": "mask_set", "style": "success"},
             {"text": "Reset Default", "icon_custom_emoji_id": "5192812028632274956", "callback_data": "mask_reset", "style": "danger"}],
            [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_otp_groups", "style": "primary"}]
        ]})

    elif data.startswith("cl_"):
        if not is_admin(chat_id):
            return
        parts = data.split("_")
        if len(parts) == 3 and parts[2].isdigit():
            v = int(parts[2])
            if parts[1] == "col" and v in [1, 2, 3]:
                bot_settings["country_cols"] = v
                save_db()
            elif parts[1] == "pp" and 1 <= v <= 15:
                bot_settings["country_per_page"] = v
                save_db()
        t, k = cl_admin_view()
        edit_message(chat_id, msg_id, t, reply_markup=k)

    elif data.startswith("tm_"):
        if not is_admin(chat_id):
            return
        cfg = get_temp_mail_cfg()
        if data == "tm_toggle":
            cfg["on"] = not cfg.get("on", True)
            save_db()
        elif data == "tm_delkey":
            cfg["api_key"] = ""
            save_db()
        elif data in ["tm_setkey", "tm_seturl"]:
            user_states[chat_id] = "wait_tm_key" if data == "tm_setkey" else "wait_tm_url"
            temp_data[chat_id] = {"msg_id": msg_id}
            ask = "🔑 Send the <b>Temp Mail API Key</b>:" if data == "tm_setkey" else "🌐 Send the <b>Temp Mail API URL</b> (Base URL):"
            edit_message(chat_id, msg_id, render_body_text(ask), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "tm_menu", "style": "danger"}]]})
            return
        else:
            if chat_id in user_states: del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
        t, k = tm_admin_view()
        edit_message(chat_id, msg_id, t, reply_markup=k)

    elif data.startswith("gb_"):
        if not is_admin(chat_id):
            return
        parts = data.split("_")
        action = parts[1] if len(parts) > 1 else ""
        fmt = parts[2] if len(parts) > 2 else "n"
        if fmt not in ["n", "t"]:
            return
        btns = get_grp_btns(fmt)
        if action == "list":
            if chat_id in user_states: del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
            t, k = gb_list_view(fmt)
            edit_message(chat_id, msg_id, t, reply_markup=k)
            return
        if action == "rst":
            bot_settings.setdefault("grp_btns", {}).pop(fmt, None)
            get_grp_btns(fmt)
            save_db()
            t, k = gb_list_view(fmt)
            edit_message(chat_id, msg_id, render_body_text("✅ <b>Reset to default!</b>\n\n") + t, reply_markup=k)
            return
        if action == "add":
            kb = {"inline_keyboard": [
                [{"text": "Link Button", "icon_custom_emoji_id": "5420517437885943844", "callback_data": f"gb_addt_{fmt}_url", "style": "primary"},
                 {"text": "OTP Copy Button", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"gb_addt_{fmt}_otp", "style": "success"}],
                [{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"gb_list_{fmt}", "style": "danger"}]
            ]}
            edit_message(chat_id, msg_id, render_body_text("➕ <b>Add New Button</b>\n\nকোন ধরনের বাটন যোগ করবেন?"), reply_markup=kb)
            return
        if action == "addt":
            btype = parts[3] if len(parts) > 3 else "url"
            user_states[chat_id] = "wait_gb_newtext"
            temp_data[chat_id] = {"msg_id": msg_id, "gb_fmt": fmt, "gb_type": "otp" if btype == "otp" else "url"}
            hint = "\n\n<i>{otp} লিখলে OTP কোড, {sms} লিখলে পুরো মেসেজ বসবে।</i>" if btype == "otp" else ""
            edit_message(chat_id, msg_id, render_body_text("✏️ Send the <b>button name</b>:\n<i>(নামের সাথে Premium Emoji দিলে সেটা আইকন হবে)</i>" + hint), reply_markup=gb_cancel_kb(fmt))
            return
        if action == "prev":
            sample_bot = f"https://t.me/{BOT_USERNAME.replace('@', '')}" if BOT_USERNAME else "https://t.me/demo_nums_bot"
            if fmt == "t":
                ok = False
                try:
                    rp = build_otp_table_rich("8801712345678", "123456", "Your code is 123456", "BD", "🇧🇩", "Facebook", "English", sample_bot)
                    ok = api_call("sendRichMessage", {"chat_id": chat_id, "rich_message": rp}).get("ok")
                except Exception:
                    ok = False
                if not ok:
                    send_message(chat_id, render_body_text("⚠️ Table preview এখানে দেখানো যায়নি। গ্রুপে OTP এলে বাটনগুলো দেখা যাবে।"))
            else:
                kbp = gb_normal_keyboard("123456", "Your code is 123456", sample_bot)
                send_message(chat_id, render_body_text("👁 <b>Normal Format Preview</b>\n━━━━━━━━━━━━━━━\n💬 <code>Your code is 123456</code>"), reply_markup={"inline_keyboard": kbp} if kbp else None)
            return
        if len(parts) < 4 or not parts[3].isdigit():
            return
        i = int(parts[3])
        if not (0 <= i < len(btns)):
            t, k = gb_list_view(fmt)
            edit_message(chat_id, msg_id, t, reply_markup=k)
            return
        if action == "e":
            if chat_id in user_states: del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
        elif action in ["ren", "url", "emo"]:
            if action == "url" and btns[i].get("type") == "otp":
                return
            user_states[chat_id] = {"ren": "wait_gb_text", "url": "wait_gb_url", "emo": "wait_gb_emoji"}[action]
            temp_data[chat_id] = {"msg_id": msg_id, "gb_fmt": fmt, "gb_idx": i}
            ask = {"ren": "✏️ Send the new <b>button name</b>:\n<i>({otp} = OTP কোড, {sms} = পুরো মেসেজ)</i>",
                   "url": "🔗 Send the new <b>link</b>:\n<i>যেমন: https://t.me/yourchannel অথবা @yourchannel ({bot} = বটের লিংক)</i>",
                   "emo": "✨ Send one <b>Premium (Custom) Emoji</b> for this button:"}[action]
            edit_message(chat_id, msg_id, render_body_text(ask), reply_markup=gb_cancel_kb(fmt, i))
            return
        elif action == "remo":
            btns[i]["icon"] = ""
            save_db()
        elif action == "sty":
            cur = btns[i].get("style", "default") or "default"
            ix = GB_STYLES.index(cur) if cur in GB_STYLES else -1
            btns[i]["style"] = GB_STYLES[(ix + 1) % len(GB_STYLES)]
            save_db()
        elif action == "vis":
            btns[i]["visible"] = not btns[i].get("visible", True)
            save_db()
        elif action == "row":
            btns[i]["same_row"] = not btns[i].get("same_row", False)
            save_db()
        elif action == "up":
            if i > 0:
                btns[i-1], btns[i] = btns[i], btns[i-1]
                i -= 1
                save_db()
        elif action == "dn":
            if i < len(btns) - 1:
                btns[i+1], btns[i] = btns[i], btns[i+1]
                i += 1
                save_db()
        elif action == "del":
            btns.pop(i)
            save_db()
            t, k = gb_list_view(fmt)
            edit_message(chat_id, msg_id, render_body_text("🗑 <b>Button deleted!</b>\n\n") + t, reply_markup=k)
            return
        else:
            return
        t, k = gb_edit_view(fmt, i)
        edit_message(chat_id, msg_id, t, reply_markup=k)

    elif data == "d2_lb":
        lb_user_open(chat_id)

    elif data == "d2_traffic":
        txt, markup = build_traffic_ui()
        send_message(chat_id, txt, reply_markup=markup)

    elif data == "d2_refhist":
        u_data = get_user(chat_id)
        total_ref = u_data.get("total_refers", 0)
        ref_reward = float(bot_settings.get("refer_reward", 0.2))
        answer_callback(call["id"], f"👥 Total Referred: {total_ref}\n🎁 Reward Per Refer: {ref_reward} ৳\n💸 Total Earned: {total_ref * ref_reward:.2f} ৳", show_alert=True)

    elif data == "d2_wstatus":
        d2_withdraw_status(chat_id)

    elif data == "d2_bc_menu":
        if not is_admin(chat_id):
            return
        edit_message(chat_id, msg_id, render_body_text("📢 <b>Sending new menu to all users...</b>"))
        threading.Thread(target=d2_broadcast_menu, args=(chat_id,)).start()

    elif data.startswith("mmb_"):
        if not is_admin(chat_id):
            return
        btns = get_main_menu_btns()
        if data == "mmb_list":
            if chat_id in user_states: del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
            txt, kb = mmb_list_view()
            edit_message(chat_id, msg_id, txt, reply_markup=kb)
            return
        if data == "mmb_preview":
            send_message(chat_id, render_body_text("🎛 <b>Updated Main Menu</b> (keyboard refreshed)"), reply_markup=main_menu(chat_id))
            return
        if data == "mmb_reset":
            bot_settings[mmb_store_key()] = [dict(d) for d in mmb_defaults()]
            save_db()
            answer_callback(call["id"], "✅ Main menu reset to default!", show_alert=True)
            txt, kb = mmb_list_view()
            edit_message(chat_id, msg_id, txt, reply_markup=kb)
            return
        parts = data.split("_")
        if len(parts) != 3 or not parts[2].isdigit():
            return
        action, i = parts[1], int(parts[2])
        if not (0 <= i < len(btns)):
            return
        if action == "edit":
            if chat_id in user_states: del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
        elif action == "ren":
            user_states[chat_id] = "wait_for_mmb_rename"
            temp_data[chat_id] = {"msg_id": msg_id, "mmb_idx": i}
            edit_message(chat_id, msg_id, render_body_text(f"✏️ Send the new name for <b>{html.escape(str(btns[i].get('text') or btns[i]['key']))}</b>\n\n<i>(Max 30 characters. Premium Emoji দিলে সেটা বাটনের আইকন হয়ে যাবে)</i>"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"mmb_edit_{i}", "style": "danger"}]]})
            return
        elif action == "emo":
            user_states[chat_id] = "wait_for_mmb_emoji"
            temp_data[chat_id] = {"msg_id": msg_id, "mmb_idx": i}
            edit_message(chat_id, msg_id, render_body_text("✨ Send one <b>Premium (Custom) Emoji</b> for this button:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"mmb_edit_{i}", "style": "danger"}]]})
            return
        elif action == "remo":
            btns[i]["icon"] = ""
            btns[i]["char"] = ""
            save_db()
        elif action == "sty":
            cur = btns[i].get("style", "default") or "default"
            idx_s = MMB_STYLES.index(cur) if cur in MMB_STYLES else -1
            btns[i]["style"] = MMB_STYLES[(idx_s + 1) % len(MMB_STYLES)]
            save_db()
        elif action == "vis":
            btns[i]["visible"] = not btns[i].get("visible", True)
            save_db()
        elif action == "adm":
            btns[i]["admin_only"] = not btns[i].get("admin_only", False)
            save_db()
        elif action == "wide":
            btns[i]["wide"] = not btns[i].get("wide", False)
            save_db()
        elif action == "up":
            if i > 0:
                btns[i-1], btns[i] = btns[i], btns[i-1]
                save_db()
                i -= 1
        elif action == "dn":
            if i < len(btns) - 1:
                btns[i+1], btns[i] = btns[i], btns[i+1]
                save_db()
                i += 1
        elif action == "rst":
            for d in mmb_defaults():
                if d["key"] == btns[i]["key"]:
                    btns[i] = dict(d)
                    bot_settings[mmb_store_key()] = btns
                    break
            save_db()
        else:
            return
        txt, kb = mmb_edit_view(i)
        try: edit_message(chat_id, msg_id, txt, reply_markup=kb)
        except: pass

    elif data == "md_reset_defaults":
        kb = {"inline_keyboard": [
            [{"text": "Yes, Reset Everything", "icon_custom_emoji_id": "5192812028632274956", "callback_data": "md_reset_yes", "style": "danger"}],
            [{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "menu_design_list", "style": "primary"}]
        ]}
        edit_message(chat_id, msg_id, render_body_text("⚠️ <b>Reset Everything?</b>\n\nMenu Design-এর সব কিছু ডিফল্ট হয়ে যাবে:\n• সব মেনুর লেখা (Body Text)\n• সব মেনুর Inline Buttons\n• Design 1 ও Design 2-এর Main Menu Buttons (নাম, ইমোজি, কালার, সিরিয়াল)"), reply_markup=kb)

    elif data == "md_reset_yes":
        if not is_admin(chat_id):
            return
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]
        bot_settings["custom_messages"] = json.loads(json.dumps(DEFAULT_CUSTOM_MESSAGES))
        bot_settings["main_menu_btns"] = [dict(d) for d in DEFAULT_MAIN_MENU_BTNS]
        bot_settings["main_menu_btns_d2"] = [dict(d) for d in DEFAULT_MAIN_MENU_BTNS_D2]
        bot_settings["country_cols"] = 2
        bot_settings["country_per_page"] = 10
        save_db()
        edit_message(chat_id, msg_id, render_body_text("✅ <b>Everything reset to default!</b>\n\n🎨 <b>Menu Design Editor</b>\n\nSelect a menu block to edit its Body Text and Inline Buttons. You can use Premium Emojis too!"), reply_markup=menu_design_list_keyboard())
        send_message(chat_id, render_body_text("🔄 <b>Main Menu reset!</b>"), reply_markup=main_menu(chat_id))

    elif data.startswith("md_edit_"):
        answer_callback(call["id"])
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]
        key = data.replace("md_edit_", "")
        cm_text = render_body_text(bot_settings["custom_messages"].get(key, {}).get("text", "..."))
        try:
            edit_message(chat_id, msg_id, render_body_text(f"🎨 <b>Editing: {key.upper()}</b>\n\nPreview of current Text:\n{cm_text}"), reply_markup=menu_edit_options_keyboard(key))
        except: pass

    elif data.startswith("md_text_"):
        key = data.replace("md_text_", "")
        user_states[chat_id] = "wait_for_menu_text"
        temp_data[chat_id] = {"msg_id": msg_id, "menu_key": key}
        edit_message(chat_id, msg_id, render_body_text(f"📝 <b>Edit Body: {key.upper()}</b>\n\nSend the new text. You can use Premium Emojis directly here.\n(Use standard HTML like <b>bold</b>, <i>italic</i> for formatting)"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"md_edit_{key}", "style": "danger"}]]})

    elif data.startswith("md_btns_"):
        answer_callback(call["id"]) 
        if chat_id in user_states: del user_states[chat_id] 
        if chat_id in temp_data: del temp_data[chat_id]
        key = data.replace("md_btns_", "")
        try:
            edit_message(chat_id, msg_id, render_body_text(f"⚙️ <b>Edit Inline Buttons: {key.upper()}</b>"), reply_markup=menu_buttons_list_keyboard(key))
        except: pass

    elif data.startswith("md_addbtn_"):
        key = data.replace("md_addbtn_", "")
        user_states[chat_id] = "wait_for_menu_btn"
        temp_data[chat_id] = {"msg_id": msg_id, "menu_key": key}
        edit_message(chat_id, msg_id, render_body_text(f"➕ <b>Add Button: {key.upper()}</b>\n\nSend custom button in this format:\n<code>Button Text - https://link.com</code>\n\n<i>(Only normal Emojis supported here!)</i>"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"md_btns_{key}", "style": "danger"}]]})

    elif data.startswith("md_delbtn_"):
        parts = data.split("_")
        key = parts[2]
        b_idx = int(parts[3])
        if b_idx < len(bot_settings["custom_messages"][key]["buttons"]):
            del bot_settings["custom_messages"][key]["buttons"][b_idx]
            save_db()
            answer_callback(call["id"], "✅ Button Deleted!", show_alert=True)
            edit_message(chat_id, msg_id, render_body_text(f"⚙️ <b>Edit Inline Buttons: {key.upper()}</b>"), reply_markup=menu_buttons_list_keyboard(key))

    elif data.startswith("sel_wm_"):
        method = data.replace("sel_wm_", "")
        bal = get_user(chat_id).get('balance', 0.0)
        min_w = bot_settings['min_withdraw']
        
        if bal < min_w:
            answer_callback(call["id"], f"❌ আপনার ব্যালেন্স অপর্যাপ্ত! মিনিমাম {min_w} ৳ প্রয়োজন।", show_alert=True)
            return
            
        temp_data[chat_id] = {"method": method, "balance": bal, "msg_id": msg_id}
        user_states[chat_id] = "wait_for_withdraw_amount"
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['ok']} Method: {method}\n💰 Available Balance: {bal} ৳\n\n📝 Enter the amount you want to withdraw (Min: {min_w} ৳):"), reply_markup=get_cancel_kb())
        answer_callback(call["id"])

    elif data == "test_message_flow":
        user_states[chat_id] = "wait_for_test_service"
        temp_data[chat_id] = {}
        edit_message(chat_id, msg_id, render_body_text("🧪 <b>Test Mode</b>\n\n📝 Send the Service Name (e.g., IG):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]]})

    elif data == "fake_otp_menu":
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]
        edit_message(chat_id, msg_id, render_body_text("<tg-emoji emoji-id='5190781475468915802'>🧪</tg-emoji> <b>Fake OTP Settings</b>\n\nManage Fake SMS Generator system below:"), reply_markup=fake_otp_keyboard())

    elif data.startswith("lbm_"):
        lb_handle_callback(chat_id, msg_id, data, call)

    elif data == "fotp_toggle":
        bot_settings["fake_otp_on"] = not bot_settings.get("fake_otp_on", False)
        save_db()
        edit_message(chat_id, msg_id, render_body_text("<tg-emoji emoji-id='5190781475468915802'>🧪</tg-emoji> <b>Fake OTP Settings</b>\n\nManage Fake SMS Generator system below:"), reply_markup=fake_otp_keyboard())

    elif data == "test_inbox_otp":
        otp = "63492"
        reward = bot_settings.get("otp_reward", 0.5)
        current_bal = get_user(chat_id).get('balance', 0.0)
        t_name, t_html = get_service_info_html("FACEBOOK")
        inbox_msg = build_inbox_otp_msg("+4915182382777", otp, f"FB-{otp} is your Facebook confirmation code", reward, current_bal, t_html, t_name)
        inbox_kb = [[{"text": f"{otp}", "copy_text": {"text": otp}, "style": "success"}]]
        send_message(chat_id, inbox_msg, reply_markup={"inline_keyboard": inbox_kb})
        answer_callback(call["id"], "✅ Test Message Sent to Inbox!", show_alert=False)

    elif data == "fotp_interval":
        user_states[chat_id] = "wait_for_fotp_interval"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new Timer Interval in seconds (e.g. 45):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "fake_otp_menu", "style": "danger"}]]})

    elif data == "fotp_services":
        kb = []
        for idx, srv in enumerate(bot_settings.get("fake_otp_services", [])):
            kb.append([{"text": f"Delete {srv}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_fsrv_{idx}", "style": "danger"}])
        kb.append([{"text": "Add Service", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_fsrv", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "fake_otp_menu", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("📁 <b>Fake OTP Services:</b>\nOnly these services will be sent to the channel automatically."), reply_markup={"inline_keyboard": kb})

    elif data == "add_fsrv":
        user_states[chat_id] = "wait_for_fotp_srv"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the Service Name (e.g. FACEBOOK):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "fotp_services", "style": "danger"}]]})

    elif data.startswith("del_fsrv_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("fake_otp_services", [])):
            del bot_settings["fake_otp_services"][idx]
            save_db()
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "fotp_services", "id": call["id"]})

    elif data == "fotp_prefixes":
        kb = []
        row = []
        for idx, pfx in enumerate(bot_settings.get("fake_otp_prefixes", [])):
            row.append({"text": f"Del: {pfx}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_fpfx_{idx}", "style": "danger"})
            if len(row) == 2:
                kb.append(row)
                row = []
        if row: kb.append(row)
        kb.append([{"text": "Add Country Prefix", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_fpfx", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "fake_otp_menu", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🌍 <b>Fake OTP Prefixes/Countries:</b>\nDefine fake country codes here (e.g. 880, 447)."), reply_markup={"inline_keyboard": kb})

    elif data == "add_fpfx":
        user_states[chat_id] = "wait_for_fotp_pfx"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the Prefix (e.g. 88017, 447):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "fotp_prefixes", "style": "danger"}]]})

    elif data.startswith("del_fpfx_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("fake_otp_prefixes", [])):
            del bot_settings["fake_otp_prefixes"][idx]
            save_db()
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "fotp_prefixes", "id": call["id"]})

    elif data == "fotp_templates":
        kb = []
        for idx, tpl in enumerate(bot_settings.get("fake_otp_templates", [])):
            display_tpl = tpl[:25] + "..." if len(tpl) > 25 else tpl
            kb.append([{"text": f"Del: {display_tpl}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_ftpl_{idx}", "style": "danger"}])
        kb.append([{"text": "Add Template", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_ftpl", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "fake_otp_menu", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("📝 <b>Fake SMS Templates:</b>\nUse <code>{otp}</code> for the code and <code>{service}</code> for the app name.\n\nEx: <code>Your {service} code is {otp}</code>"), reply_markup={"inline_keyboard": kb})
        
    elif data == "add_ftpl":
        user_states[chat_id] = "wait_for_fotp_template"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the SMS Template.\n\n<b>Must include:</b>\n<code>{otp}</code> (for the code)\n<code>{service}</code> (for the app name, optional)\n\n<b>Example:</b>\n<code>{otp} is your {service} verification code. Don't share it.</code>"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "fotp_templates", "style": "danger"}]]})

    elif data.startswith("del_ftpl_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("fake_otp_templates", [])):
            del bot_settings["fake_otp_templates"][idx]
            save_db()
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "fotp_templates", "id": call["id"]})

    elif data == "fotp_lengths":
        kb = []
        row = []
        for idx, ln in enumerate(bot_settings.get("fake_otp_lengths", [6])):
            row.append({"text": f"Del: {ln} Digits", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_flen_{idx}", "style": "danger"})
            if len(row) == 2:
                kb.append(row)
                row = []
        if row: kb.append(row)
        kb.append([{"text": "Add OTP Length", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_flen", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "fake_otp_menu", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🔢 <b>OTP Code Lengths:</b>\nDefine how many digits the fake OTP should have (e.g. 5, 6). The bot will pick randomly from this list."), reply_markup={"inline_keyboard": kb})

    elif data == "add_flen":
        user_states[chat_id] = "wait_for_fotp_len"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the number of digits for OTP (e.g. 5 or 6):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "fotp_lengths", "style": "danger"}]]})

    elif data.startswith("del_flen_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("fake_otp_lengths", [])):
            del bot_settings["fake_otp_lengths"][idx]
            save_db()
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "fotp_lengths", "id": call["id"]})

    elif data == "manage_emojis":
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['star']} <b>Premium Emoji Management</b>\n\nUpload your TXT files or manually add them below:"), reply_markup=emoji_settings_keyboard())

    elif data == "up_flags_txt":
        user_states[chat_id] = "wait_for_flag_txt"
        edit_message(chat_id, msg_id, render_body_text("📂 Please upload the <b>Flag Emojis</b> <code>.txt</code> file."), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_emojis", "style": "danger"}]]})

    elif data == "up_apps_txt":
        user_states[chat_id] = "wait_for_app_txt"
        edit_message(chat_id, msg_id, render_body_text("📂 Please upload the <b>Service Apps</b> <code>.txt</code> file."), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_emojis", "style": "danger"}]]})

    elif data == "add_single_emoji":
        user_states[chat_id] = "wait_for_emoji_extract"
        edit_message(chat_id, msg_id, render_body_text("📝 যেকোনো একটি Premium Emoji সেন্ড করুন (যেমন: 🇧🇩 বা 🚫):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_emojis", "style": "danger"}]]})

    elif data == "dl_flags_txt":
        content = generate_emoji_txt("flags")
        if content:
            send_document(chat_id, "Flag_Emojis.txt", content)
            answer_callback(call["id"], "✅ Downloaded!")
        else:
            answer_callback(call["id"], "❌ No Flag Emojis found!", show_alert=True)

    elif data == "dl_apps_txt":
        content = generate_emoji_txt("apps")
        if content:
            send_document(chat_id, "Service_Apps.txt", content)
            answer_callback(call["id"], "✅ Downloaded!")
        else:
            answer_callback(call["id"], "❌ No App Emojis found!", show_alert=True)

    elif data == "del_all_flags":
        bot_settings["premium_flags"] = {}
        save_db()
        answer_callback(call["id"], "✅ All Premium Flags Deleted Successfully!", show_alert=True)

    elif data == "broadcast_msg":
        user_states[chat_id] = "wait_for_broadcast"
        edit_message(chat_id, msg_id, render_body_text("📢 <b>Broadcast Mode</b>\n\nSend the message you want to broadcast (Text, Photo, Video, File etc)."), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]]})

    elif data == "upload_num":
        user_states[chat_id] = "wait_for_txt"
        edit_message(chat_id, msg_id, render_body_text("📂 Please upload the numbers in a <b>.txt</b> file."), reply_markup={"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]]})

    elif data == "delete_files":
        kb = []
        for b_id, b_data in number_batches.items():
            kb.append([{"text": f"{b_data['filename']} ({len(b_data['numbers'])})", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"del_b_{b_id}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "primary"}])
        txt = "🗑 Select a file to delete:" if len(kb) > 1 else f"{PEM['no']} No files found."
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif data.startswith("del_b_"):
        b_id = data.split("del_b_")[1]
        if b_id in number_batches:
            del number_batches[b_id]
            save_db()
            answer_callback(call["id"], "✅ File deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "delete_files", "id": call["id"]})

    elif data == "show_used":
        kb = {"inline_keyboard": [[{"text": "Download TXT", "icon_custom_emoji_id": "5257969839313526622", "callback_data": "dl_used", "style": "primary"}], [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]]}
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['ok']} <b>Total Used Numbers:</b> {len(used_numbers_list)}"), reply_markup=kb)

    elif data == "show_unused":
        unused_count = sum(len(b["numbers"]) for b in number_batches.values())
        kb = {"inline_keyboard": [[{"text": "Download TXT", "icon_custom_emoji_id": "5257969839313526622", "callback_data": "dl_unused", "style": "primary"}], [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]]}
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['rocket']} <b>Total Unused Numbers:</b> {unused_count}"), reply_markup=kb)

    elif data == "dl_used":
        if not used_numbers_list:
            answer_callback(call["id"], "❌ No used numbers found!", show_alert=True)
            return
        content = "\n".join(used_numbers_list).encode('utf-8')
        send_document(chat_id, "used_numbers.txt", content)
        answer_callback(call["id"])

    elif data == "dl_unused":
        unused_list = [n["num"] for b in number_batches.values() for n in b["numbers"]]
        if not unused_list:
            answer_callback(call["id"], "❌ No unused numbers found!", show_alert=True)
            return
        content = "\n".join(unused_list).encode('utf-8')
        send_document(chat_id, "unused_numbers.txt", content)
        answer_callback(call["id"])

    elif data == "lb_main":
        txt = f"━━━━━━━━━━━━━━━\n《 {PEM['admin']} <b>LEADER BOARD MENU</b> 》\n━━━━━━━━━━━━━━━\n<i>Select a category to view the top performers or history.</i>\n━━━━━━━━━━━━━━━"
        kb = [
            [{"text": "Top Referrers", "icon_custom_emoji_id": "5420145051336485498", "callback_data": "lb_top_refs", "style": "primary"}],
            [{"text": "Top OTP Receivers", "icon_custom_emoji_id": "5353001161878182134", "callback_data": "lb_top_otps", "style": "primary"}],
            [{"text": "Withdrawal History", "icon_custom_emoji_id": "5348469219761626211", "callback_data": "lb_w_history", "style": "success"}],
            [{"text": "Back to Admin", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]
        ]
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif data.startswith("lb_"):
        sub = data.replace("lb_", "")
        edit_message(chat_id, msg_id, render_body_text("⌛ <i>Fetching Data...</i>"))
        
        num_map = {"1": "1️⃣", "2": "2️⃣", "3": "3️⃣", "4": "4️⃣", "5": "5️⃣", "6": "6️⃣", "7": "7️⃣", "8": "8️⃣", "9": "9️⃣", "0": "0️⃣"}
        def get_p_num(n): return "".join([num_map.get(c, c) for c in str(n)])
        
        try:
            if not db:
                raise Exception("Database is not connected!")
            
            # ভেরিয়েবলগুলো আগেই ডিফাইন করে দেওয়া হলো যাতে স্কোপ এরর না আসে
            title, field, limit, icon = "", "", 5, ""
            
            if sub == "top_refs":
                title, field, limit, icon = "TOP 5 REFERRERS", "total_refers", 5, PEM.get('user', '👥')
            elif sub == "top_otps":
                title, field, limit, icon = "TOP 5 OTP RECEIVERS", "total_otps", 5, PEM.get('msg', '📩')
            elif sub == "w_history":
                title, limit, icon = "LAST 10 WITHDRAWALS", 10, PEM.get('money', '💸')

            res_txt = ""
            if sub in ["top_refs", "top_otps"]:
                users = db.collection('users').order_by(field, direction="DESCENDING").limit(limit).stream()
                count = 1
                for u in users:
                    d = u.to_dict()
                    if d.get(field, 0) > 0:
                        p = "└" if count == limit else "├"
                        res_txt += f"{p} {get_p_num(count)} <a href='tg://user?id={u.id}'>{u.id}</a> ➔ <b>{d.get(field,0)}</b>\n"
                        count += 1
                if not res_txt: res_txt = "└ <i>No data found.</i>\n"
            elif sub == "w_history":
                ws = db.collection('withdrawals').order_by('timestamp', direction="DESCENDING").limit(limit).stream()
                count = 1
                for w in ws:
                    d = w.to_dict()
                    s = str(d.get('status','Pending')).lower()
                    stat_icon = PEM.get('ok','✅') if s in ["approved","success"] else PEM.get('no','❌') if s=="rejected" else "⏳"
                    uid = d.get('user_id','User')
                    p = "└" if count == limit else "├"
                    res_txt += f"{p} {get_p_num(count)} <a href='tg://user?id={uid}'>{uid}</a> ➔ <b>{d.get('amount',0)}৳</b> {stat_icon}\n"
                    count += 1
                if not res_txt: res_txt = "└ <i>No history found.</i>\n"

            final_msg = f"━━━━━━━━━━━━━━━\n{icon} <b>{title}</b>\n━━━━━━━━━━━━━━━\n{res_txt}━━━━━━━━━━━━━━━"
            kb = [[{"text": "Refresh", "icon_custom_emoji_id": "5420155432272438703", "callback_data": data, "style": "success"}, {"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "lb_main", "style": "danger"}]]
            edit_message(chat_id, msg_id, render_body_text(final_msg), reply_markup={"inline_keyboard": kb})

        except Exception as e:
            edit_message(chat_id, msg_id, render_body_text(f"❌ Error: {e}"), reply_markup={"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "lb_main", "style": "danger"}]]})

    elif data == "lb_main":
        txt = f"━━━━━━━━━━━━━━━\n《 {PEM['admin']} <b>LEADER BOARD MENU</b> 》\n━━━━━━━━━━━━━━━\n<i>Select a category to view the top performers or history.</i>\n━━━━━━━━━━━━━━━"
        kb = [
            [{"text": "Top Referrers", "icon_custom_emoji_id": "5420145051336485498", "callback_data": "lb_top_refs", "style": "primary"}],
            [{"text": "Top OTP Receivers", "icon_custom_emoji_id": "5353001161878182134", "callback_data": "lb_top_otps", "style": "primary"}],
            [{"text": "Withdrawal History", "icon_custom_emoji_id": "5348469219761626211", "callback_data": "lb_w_history", "style": "success"}],
            [{"text": "Back to Admin", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]
        ]
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif data.startswith("lb_"):
        sub = data.replace("lb_", "")
        edit_message(chat_id, msg_id, render_body_text("⌛ <i>Fetching Data...</i>"))
        
        num_map = {"1": "1️⃣", "2": "2️⃣", "3": "3️⃣", "4": "4️⃣", "5": "5️⃣", "6": "6️⃣", "7": "7️⃣", "8": "8️⃣", "9": "9️⃣", "0": "0️⃣"}
        def get_p_num(n): return "".join([num_map.get(c, c) for c in str(n)])
        
        try:
            # এই দুই লাইন সব জায়গায় বসিয়ে দাও
            if not db:
                raise Exception("Database is not connected!")
                
            if sub == "top_refs":
                users = db.collection('users').order_by(field, direction="DESCENDING").limit(limit).stream()
                res_txt = ""
                count = 1
                for u in users:
                    d = u.to_dict()
                    if d.get(field, 0) > 0:
                        p = "└" if count == limit else "├"
                        res_txt += f"{p} {get_p_num(count)} <a href='tg://user?id={u.id}'>{u.id}</a> ➔ <b>{d.get(field,0)}</b>\n"
                        count += 1
                if not res_txt: res_txt = "└ <i>No data found.</i>\n"

            elif sub == "top_otps":
                title, field, limit, icon = "TOP 5 OTP RECEIVERS", "total_otps", 5, PEM.get('msg', '📩')
                users = db.collection('users').order_by(field, direction="DESCENDING").limit(limit).stream()
                res_txt = ""
                count = 1
                for u in users:
                    d = u.to_dict()
                    if d.get(field, 0) > 0:
                        p = "└" if count == limit else "├"
                        res_txt += f"{p} {get_p_num(count)} <a href='tg://user?id={u.id}'>{u.id}</a> ➔ <b>{d.get(field,0)}</b>\n"
                        count += 1
                if not res_txt: res_txt = "└ <i>No data found.</i>\n"

            elif sub == "w_history":
                title, limit, icon = "LAST 10 WITHDRAWALS", 10, PEM.get('money', '💸')
                ws = db.collection('withdrawals').order_by('timestamp', direction="DESCENDING").limit(limit).stream()
                res_txt = ""
                count = 1
                for w in ws:
                    d = w.to_dict()
                    s = str(d.get('status','Pending')).lower()
                    stat_icon = PEM.get('ok','✅') if s in ["approved","success"] else PEM.get('no','❌') if s=="rejected" else "⏳"
                    uid = d.get('user_id','User')
                    p = "└" if count == limit else "├"
                    res_txt += f"{p} {get_p_num(count)} <a href='tg://user?id={uid}'>{uid}</a> ➔ <b>{d.get('amount',0)}৳</b> {stat_icon}\n"
                    count += 1
                if not res_txt: res_txt = "└ <i>No history found.</i>\n"

            final_msg = f"━━━━━━━━━━━━━━━\n{icon} <b>{title}</b>\n━━━━━━━━━━━━━━━\n{res_txt}━━━━━━━━━━━━━━━"
            kb = [[{"text": "Refresh", "icon_custom_emoji_id": "5420155432272438703", "callback_data": data, "style": "success"}, {"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "lb_main", "style": "danger"}]]
            edit_message(chat_id, msg_id, render_body_text(final_msg), reply_markup={"inline_keyboard": kb})

        except Exception as e:
            edit_message(chat_id, msg_id, render_body_text(f"❌ Error: {e}"), reply_markup={"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "lb_main", "style": "danger"}]]})

    elif data == "back_to_admin":
        if chat_id in user_states: del user_states[chat_id]
        delete_message(chat_id, msg_id)
        send_message(chat_id, get_admin_text(), reply_markup=admin_panel_keyboard())
        
    elif data == "system_settings":
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['gear']} <b>System Settings</b>\nManage advanced bot configurations below:"), reply_markup=system_settings_keyboard())

    elif data == "stex_control":
        edit_message(chat_id, msg_id, render_body_text(f"🌐 <b>StexSMS Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('stex_keys', []))}\nManage your StexSMS API Keys below:"), reply_markup=stex_control_keyboard())

    elif data == "toggle_stex_auto":
        bot_settings["stex_auto"] = not bot_settings.get("stex_auto", False)
        save_db()
        edit_message(chat_id, msg_id, render_body_text(f"🌐 <b>StexSMS Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('stex_keys', []))}\nManage your StexSMS API Keys below:"), reply_markup=stex_control_keyboard())
        answer_callback(call["id"], f"✅ Stex Auto Range is now {'ON' if bot_settings['stex_auto'] else 'OFF'}!", show_alert=False)

    elif data == "add_stex_key":
        user_states[chat_id] = "wait_for_add_stex_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new StexSMS API Key (e.g. nxa_...):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "stex_control", "style": "danger"}]]})

    elif data == "view_stex_keys":
        kb = []
        for idx, key in enumerate(bot_settings.get("stex_keys", [])):
            safe_name = key[:10] + "..." if len(key)>10 else key
            kb.append([{"text": f"Delete {safe_name}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_nxa_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "stex_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 <b>Select StexSMS Key to Delete:</b>"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("del_nxa_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("stex_keys", [])):
            del bot_settings["stex_keys"][idx]
            save_db()
            answer_callback(call["id"], "✅ StexSMS Key Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "view_stex_keys", "id": call["id"]})

    elif data == "stex_search_country":
        kb = []
        for idx, c in enumerate(bot_settings.get("search_countries", [])):
            kb.append([{"text": f"Delete {c}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_sc_{idx}", "style": "danger"}])
        kb.append([{"text": "Add Country Code", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_search_country", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "stex_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🌍 <b>Allowed Search Countries:</b>\nOnly these country codes will be allowed in Search Number."), reply_markup={"inline_keyboard": kb})

    elif data == "add_search_country":
        user_states[chat_id] = "wait_for_add_sc"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the Country Code (e.g. 880 or 92):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "stex_search_country", "style": "danger"}]]})

    elif data.startswith("del_sc_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("search_countries", [])):
            del bot_settings["search_countries"][idx]
            save_db()
            answer_callback(call["id"], "✅ Country Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "stex_search_country", "id": call["id"]})

    elif data == "manage_stex_srv":
        kb = []
        srvs = bot_settings.get("stex_services", {})
        apps_db = bot_settings.get("premium_apps", {})
        for srv in srvs:
            emoji_id = "5257969839313526622"
            for app_key, app_data in apps_db.items():
                if srv.upper() == app_key or srv.upper() in app_key or app_key in srv.upper():
                    if "id" in app_data:
                        emoji_id = app_data["id"]
                        break
            kb.append([{"text": f"{srv}", "icon_custom_emoji_id": emoji_id, "callback_data": f"nx_srv_{srv}", "style": "primary"}])
        kb.append([{"text": "Add New Service", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "nx_add_srv", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "stex_control", "style": "danger"}])
        edit_message(chat_id, msg_id, render_body_text("📦 <b>StexSMS Services Manager</b>\nManage your API-based dynamic services below:"), reply_markup={"inline_keyboard": kb})

    elif data == "nx_add_srv":
        user_states[chat_id] = "wait_nx_srv_name"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Enter Service Name (e.g. TELEGRAM):"), reply_markup=get_cancel_kb())

    elif data.startswith("nx_srv_"):
        srv = data.replace("nx_srv_", "")
        kb = []
        countries = bot_settings["stex_services"].get(srv, {})
        flags_db = bot_settings.get("premium_flags", {})
        for c in countries:
            emoji_id = "5780471598922337683"
            for flag_code, flag_data in flags_db.items():
                iso = flag_data.get("iso", "").upper()
                name = flag_data.get("name", "").upper()
                if c.upper() == iso or c.upper() == name or c.upper() in name or name in c.upper():
                    if "id" in flag_data:
                        emoji_id = flag_data["id"]
                        break
            kb.append([{"text": f"{c} ({len(countries[c])} Ranges)", "icon_custom_emoji_id": emoji_id, "callback_data": f"nx_cnt_{srv}_{c}", "style": "primary"}])
        kb.append([{"text": "Add Country", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"nx_add_cnt_{srv}", "style": "success"}])
        kb.append([{"text": "Delete Service", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"nx_del_srv_{srv}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_stex_srv", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📂 <b>Service: {srv}</b>\nManage countries for this service:"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("nx_add_cnt_"):
        srv = data.replace("nx_add_cnt_", "")
        user_states[chat_id] = "wait_nx_cnt_name"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv}
        edit_message(chat_id, msg_id, render_body_text(f"🌍 Enter Country Name for <b>{srv}</b> (e.g. BD, INDIA):"), reply_markup=get_cancel_kb())

    elif data.startswith("nx_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        ranges = bot_settings["stex_services"][srv].get(cnt, [])
        
        kb = []
        row = []
        for r in ranges:
            row.append({"text": f"Delete {r}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"nx_dr_{srv}_{cnt}_{r}", "style": "danger"})
            if len(row) == 2:
                kb.append(row)
                row = []
        if row: kb.append(row)
        
        kb.append([{"text": "Add Range", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"nx_addr_{srv}_{cnt}", "style": "success"}])
        kb.append([{"text": "Delete Entire Country", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"nx_del_cnt_{srv}_{cnt}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"nx_srv_{srv}", "style": "primary"}])
        
        txt = f"📍 <b>Service: {srv} | Country: {cnt}</b>\n\n<b>Total Ranges:</b> {len(ranges)}\n<i>Click on a range below to delete it, or add a new one.</i>"
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif data.startswith("nx_addr_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        user_states[chat_id] = "wait_nx_addr"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Send the new Range for <b>{cnt}</b> (e.g. 88017):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"nx_cnt_{srv}_{cnt}", "style": "danger"}]]})

    elif data.startswith("nx_dr_"):
        parts = data.split("_")
        srv, cnt, rng = parts[2], parts[3], parts[4]
        if rng in bot_settings["stex_services"].get(srv, {}).get(cnt, []):
            bot_settings["stex_services"][srv][cnt].remove(rng)
            save_db()
            answer_callback(call["id"], f"✅ Range {rng} deleted!", show_alert=True)
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"nx_cnt_{srv}_{cnt}", "id": call["id"]})

    elif data.startswith("nx_del_srv_"):
        srv = data.replace("nx_del_srv_", "")
        if srv in bot_settings["stex_services"]: del bot_settings["stex_services"][srv]
        if "banned_services" not in bot_settings: bot_settings["banned_services"] = []
        if srv not in bot_settings["banned_services"]: bot_settings["banned_services"].append(srv)
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_stex_srv", "id": call["id"]})

    elif data.startswith("nx_del_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[3], parts[4]
        if cnt in bot_settings["stex_services"].get(srv, {}): del bot_settings["stex_services"][srv][cnt]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"nx_srv_{srv}", "id": call["id"]})

    elif data == "voltx_control":
        edit_message(chat_id, msg_id, render_body_text(f"⚡ <b>Voltx Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('voltx_keys', []))}\nManage your Voltx API Keys below:"), reply_markup=voltx_control_keyboard())

    elif data == "toggle_voltx_auto":
        bot_settings["voltx_auto"] = not bot_settings.get("voltx_auto", False)
        save_db()
        edit_message(chat_id, msg_id, render_body_text(f"⚡ <b>Voltx Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('voltx_keys', []))}\nManage your Voltx API Keys below:"), reply_markup=voltx_control_keyboard())
        answer_callback(call["id"], f"✅ Voltx Auto Range is now {'ON' if bot_settings['voltx_auto'] else 'OFF'}!", show_alert=False)

    elif data == "add_voltx_key":
        user_states[chat_id] = "wait_for_add_voltx_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new Voltx API Key:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "voltx_control", "style": "danger"}]]})

    elif data == "view_voltx_keys":
        kb = []
        for idx, key in enumerate(bot_settings.get("voltx_keys", [])):
            safe_name = key[:10] + "..." if len(key)>10 else key
            kb.append([{"text": f"Delete {safe_name}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_vtx_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "voltx_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 <b>Select Voltx Key to Delete:</b>"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("del_vtx_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("voltx_keys", [])):
            del bot_settings["voltx_keys"][idx]
            save_db()
            answer_callback(call["id"], "✅ Voltx Key Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "view_voltx_keys", "id": call["id"]})

    elif data == "voltx_search_country":
        kb = []
        for idx, c in enumerate(bot_settings.get("voltx_search_countries", [])):
            kb.append([{"text": f"Delete {c}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_vsc_{idx}", "style": "danger"}])
        kb.append([{"text": "Add Country Code", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_voltx_search_country", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "voltx_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🌍 <b>Voltx Allowed Ranges:</b>\nOnly these ranges/codes will be allowed in Voltx Search Number."), reply_markup={"inline_keyboard": kb})

    elif data == "add_voltx_search_country":
        user_states[chat_id] = "wait_for_add_vsc"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the Voltx Range Code (e.g. 26134):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "voltx_search_country", "style": "danger"}]]})

    elif data.startswith("del_vsc_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("voltx_search_countries", [])):
            del bot_settings["voltx_search_countries"][idx]
            save_db()
            answer_callback(call["id"], "✅ Voltx Range Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "voltx_search_country", "id": call["id"]})

    elif data == "manage_voltx_srv":
        kb = []
        srvs = bot_settings.get("voltx_services", {})
        apps_db = bot_settings.get("premium_apps", {})
        for srv in srvs:
            emoji_id = "5257969839313526622"
            for app_key, app_data in apps_db.items():
                if srv.upper() == app_key or srv.upper() in app_key or app_key in srv.upper():
                    if "id" in app_data: emoji_id = app_data["id"]; break
            kb.append([{"text": f"{srv}", "icon_custom_emoji_id": emoji_id, "callback_data": f"vx_srv_{srv}", "style": "primary"}])
        kb.append([{"text": "Add New Service", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "vx_add_srv", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "voltx_control", "style": "danger"}])
        edit_message(chat_id, msg_id, render_body_text("⚡ <b>Voltx Services Manager</b>\nManage your API-based dynamic services below:"), reply_markup={"inline_keyboard": kb})

    elif data == "vx_add_srv":
        user_states[chat_id] = "wait_vx_srv_name"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Enter Service Name (e.g. TELEGRAM):"), reply_markup=get_cancel_kb())

    elif data.startswith("vx_srv_"):
        srv = data.replace("vx_srv_", "")
        kb = []
        countries = bot_settings["voltx_services"].get(srv, {})
        flags_db = bot_settings.get("premium_flags", {})
        for c in countries:
            emoji_id = "5780471598922337683"
            for flag_code, flag_data in flags_db.items():
                iso = flag_data.get("iso", "").upper()
                name = flag_data.get("name", "").upper()
                if c.upper() == iso or c.upper() == name or c.upper() in name or name in c.upper():
                    if "id" in flag_data: emoji_id = flag_data["id"]; break
            kb.append([{"text": f"{c} ({len(countries[c])} Ranges)", "icon_custom_emoji_id": emoji_id, "callback_data": f"vx_cnt_{srv}_{c}", "style": "primary"}])
        kb.append([{"text": "Add Country", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"vx_add_cnt_{srv}", "style": "success"}])
        kb.append([{"text": "Delete Service", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"vx_del_srv_{srv}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_voltx_srv", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📂 <b>Service: {srv}</b>\nManage countries for this service:"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("vx_add_cnt_"):
        srv = data.replace("vx_add_cnt_", "")
        user_states[chat_id] = "wait_vx_cnt_name"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv}
        edit_message(chat_id, msg_id, render_body_text(f"🌍 Enter Country Name for <b>{srv}</b> (e.g. BD, INDIA):"), reply_markup=get_cancel_kb())

    elif data.startswith("vx_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        ranges = bot_settings["voltx_services"][srv].get(cnt, [])
        kb = []
        row = []
        for r in ranges:
            row.append({"text": f"Delete {r}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"vx_dr_{srv}_{cnt}_{r}", "style": "danger"})
            if len(row) == 2:
                kb.append(row)
                row = []
        if row: kb.append(row)
        kb.append([{"text": "Add Range", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"vx_addr_{srv}_{cnt}", "style": "success"}])
        kb.append([{"text": "Delete Entire Country", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"vx_del_cnt_{srv}_{cnt}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"vx_srv_{srv}", "style": "primary"}])
        txt = f"📍 <b>Service: {srv} | Country: {cnt}</b>\n\n<b>Total Ranges:</b> {len(ranges)}\n<i>Click on a range below to delete it, or add a new one.</i>"
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif data.startswith("vx_addr_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        user_states[chat_id] = "wait_vx_addr"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Send the new Range for <b>{cnt}</b> (e.g. 26134):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"vx_cnt_{srv}_{cnt}", "style": "danger"}]]})

    elif data.startswith("vx_dr_"):
        parts = data.split("_")
        srv, cnt, rng = parts[2], parts[3], parts[4]
        if rng in bot_settings["voltx_services"].get(srv, {}).get(cnt, []):
            bot_settings["voltx_services"][srv][cnt].remove(rng)
            save_db()
            answer_callback(call["id"], f"✅ Range {rng} deleted!", show_alert=True)
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"vx_cnt_{srv}_{cnt}", "id": call["id"]})

    elif data.startswith("vx_del_srv_"):
        srv = data.replace("vx_del_srv_", "")
        if srv in bot_settings["voltx_services"]: del bot_settings["voltx_services"][srv]
        if "banned_services" not in bot_settings: bot_settings["banned_services"] = []
        if srv not in bot_settings["banned_services"]: bot_settings["banned_services"].append(srv)
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_voltx_srv", "id": call["id"]})

    elif data.startswith("vx_del_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[3], parts[4]
        if cnt in bot_settings["voltx_services"].get(srv, {}): del bot_settings["voltx_services"][srv][cnt]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"vx_srv_{srv}", "id": call["id"]})

    # --- ZENEX CONTROL CALLBACKS ---
    elif data == "zenex_control":
        edit_message(chat_id, msg_id, render_body_text(f"💠 <b>Zenex Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('zenex_keys', []))}\nManage your Zenex API Keys below:"), reply_markup=zenex_control_keyboard())

    elif data == "toggle_zenex_auto":
        bot_settings["zenex_auto"] = not bot_settings.get("zenex_auto", False)
        save_db()
        edit_message(chat_id, msg_id, render_body_text(f"💠 <b>Zenex Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('zenex_keys', []))}\nManage your Zenex API Keys below:"), reply_markup=zenex_control_keyboard())
        answer_callback(call["id"], f"✅ Zenex Auto Range is now {'ON' if bot_settings['zenex_auto'] else 'OFF'}!", show_alert=False)

    elif data == "add_zenex_key":
        user_states[chat_id] = "wait_for_add_zenex_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new Zenex API Key:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "zenex_control", "style": "danger"}]]})

    elif data == "view_zenex_keys":
        kb = []
        for idx, key in enumerate(bot_settings.get("zenex_keys", [])):
            safe_name = key[:10] + "..." if len(key)>10 else key
            kb.append([{"text": f"Delete {safe_name}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_znx_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "zenex_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 <b>Select Zenex Key to Delete:</b>"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("del_znx_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("zenex_keys", [])):
            del bot_settings["zenex_keys"][idx]
            save_db()
            answer_callback(call["id"], "✅ Zenex Key Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "view_zenex_keys", "id": call["id"]})

    elif data == "zenex_search_country":
        kb = []
        for idx, c in enumerate(bot_settings.get("zenex_search_countries", [])):
            kb.append([{"text": f"Delete {c}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_zsc_{idx}", "style": "danger"}])
        kb.append([{"text": "Add Country Code", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_zenex_search_country", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "zenex_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🌍 <b>Zenex Allowed Ranges:</b>\nOnly these codes will be allowed in Zenex Search Number."), reply_markup={"inline_keyboard": kb})

    elif data == "add_zenex_search_country":
        user_states[chat_id] = "wait_for_add_zsc"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the Zenex Range Code (e.g. 447):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "zenex_search_country", "style": "danger"}]]})

    elif data.startswith("del_zsc_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("zenex_search_countries", [])):
            del bot_settings["zenex_search_countries"][idx]
            save_db()
            answer_callback(call["id"], "✅ Zenex Range Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "zenex_search_country", "id": call["id"]})

    elif data == "manage_zenex_srv":
        kb = []
        for srv in bot_settings.get("zenex_services", {}):
            kb.append([{"text": f"{srv}", "icon_custom_emoji_id": "5257969839313526622", "callback_data": f"zx_srv_{srv}", "style": "primary"}])
        kb.append([{"text": "Add New Service", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "zx_add_srv", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "zenex_control", "style": "danger"}])
        edit_message(chat_id, msg_id, render_body_text("💠 <b>Zenex Services Manager</b>\nManage your API-based manual services below:"), reply_markup={"inline_keyboard": kb})

    elif data == "zx_add_srv":
        user_states[chat_id] = "wait_zx_srv_name"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Enter Service Name (e.g. TELEGRAM):"), reply_markup=get_cancel_kb())

    elif data.startswith("zx_srv_"):
        srv = data.replace("zx_srv_", "")
        kb = []
        for c in bot_settings.get("zenex_services", {}).get(srv, {}):
            kb.append([{"text": f"{c} ({len(bot_settings['zenex_services'][srv][c])} Ranges)", "icon_custom_emoji_id": "5780471598922337683", "callback_data": f"zx_cnt_{srv}_{c}", "style": "primary"}])
        kb.append([{"text": "Add Country", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"zx_add_cnt_{srv}", "style": "success"}])
        kb.append([{"text": "Delete Service", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"zx_del_srv_{srv}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_zenex_srv", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📂 <b>Service: {srv}</b>\nManage countries for this service:"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("zx_add_cnt_"):
        srv = data.replace("zx_add_cnt_", "")
        user_states[chat_id] = "wait_zx_cnt_name"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv}
        edit_message(chat_id, msg_id, render_body_text(f"🌍 Enter Country Name for <b>{srv}</b> (e.g. UK, USA):"), reply_markup=get_cancel_kb())

    elif data.startswith("zx_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        ranges = bot_settings["zenex_services"][srv].get(cnt, [])
        kb, row = [], []
        for r in ranges:
            row.append({"text": f"Delete {r}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"zx_dr_{srv}_{cnt}_{r}", "style": "danger"})
            if len(row) == 2: kb.append(row); row = []
        if row: kb.append(row)
        kb.append([{"text": "Add Range", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"zx_addr_{srv}_{cnt}", "style": "success"}])
        kb.append([{"text": "Delete Entire Country", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"zx_del_cnt_{srv}_{cnt}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"zx_srv_{srv}", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📍 <b>Service: {srv} | Country: {cnt}</b>\n\n<b>Total Ranges:</b> {len(ranges)}"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("zx_addr_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        user_states[chat_id] = "wait_zx_addr"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Send the new Range for <b>{cnt}</b> (e.g. 4473845XXX):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"zx_cnt_{srv}_{cnt}", "style": "danger"}]]})

    elif data.startswith("zx_dr_"):
        parts = data.split("_")
        srv, cnt, rng = parts[2], parts[3], parts[4]
        if rng in bot_settings["zenex_services"].get(srv, {}).get(cnt, []):
            bot_settings["zenex_services"][srv][cnt].remove(rng)
            save_db()
            answer_callback(call["id"], f"✅ Range {rng} deleted!", show_alert=True)
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"zx_cnt_{srv}_{cnt}", "id": call["id"]})

    elif data.startswith("zx_del_srv_"):
        srv = data.replace("zx_del_srv_", "")
        if srv in bot_settings["zenex_services"]: del bot_settings["zenex_services"][srv]
        if "banned_services" not in bot_settings: bot_settings["banned_services"] = []
        if srv not in bot_settings["banned_services"]: bot_settings["banned_services"].append(srv)
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_zenex_srv", "id": call["id"]})

    elif data.startswith("zx_del_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[3], parts[4]
        if cnt in bot_settings["zenex_services"].get(srv, {}): del bot_settings["zenex_services"][srv][cnt]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"zx_srv_{srv}", "id": call["id"]})

    # --- ZEBRASMS CONTROL CALLBACKS ---
    elif data == "zebrasms_control":
        edit_message(chat_id, msg_id, render_body_text(f"💠 <b>Zebra Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('zebrasms_keys', []))}\nManage your Zebra API Keys below:"), reply_markup=zebrasms_control_keyboard())

    elif data == "add_zebrasms_key":
        user_states[chat_id] = "wait_for_add_zebrasms_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new Zebra API Key (MAuth):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "zebrasms_control", "style": "danger"}]]})

    elif data == "view_zebrasms_keys":
        kb = []
        for idx, key in enumerate(bot_settings.get("zebrasms_keys", [])):
            safe_name = key[:10] + "..." if len(key)>10 else key
            kb.append([{"text": f"Delete {safe_name}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_zbs_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "zebrasms_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 <b>Select Zebra Key to Delete:</b>"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("del_zbs_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("zebrasms_keys", [])):
            del bot_settings["zebrasms_keys"][idx]
            save_db()
            answer_callback(call["id"], "✅ Zebra Key Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "view_zebrasms_keys", "id": call["id"]})

    elif data == "manage_zebrasms_srv":
        kb = []
        for srv in bot_settings.get("zebrasms_services", {}):
            kb.append([{"text": f"{srv}", "icon_custom_emoji_id": "5257969839313526622", "callback_data": f"zb_srv_{srv}", "style": "primary"}])
        kb.append([{"text": "Add New Service", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "zb_add_srv", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "zebrasms_control", "style": "danger"}])
        edit_message(chat_id, msg_id, render_body_text("💠 <b>Zebra Services Manager</b>\nManage your API-based manual services below:"), reply_markup={"inline_keyboard": kb})

    elif data == "zb_add_srv":
        user_states[chat_id] = "wait_zb_srv_name"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Enter Service Name (e.g. TELEGRAM):"), reply_markup=get_cancel_kb())

    elif data.startswith("zb_srv_"):
        srv = data.replace("zb_srv_", "")
        kb = []
        for c in bot_settings.get("zebrasms_services", {}).get(srv, {}):
            _, emoji_id = get_country_flag_info(c)
            emoji_id = emoji_id or "5780471598922337683"
            kb.append([{"text": f"{c} ({len(bot_settings['zebrasms_services'][srv][c])} Ranges)", "icon_custom_emoji_id": emoji_id, "callback_data": f"zb_cnt_{srv}_{c}", "style": "primary"}])
        kb.append([{"text": "Add Country", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"zb_add_cnt_{srv}", "style": "success"}])
        kb.append([{"text": "Delete Service", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"zb_del_srv_{srv}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_zebrasms_srv", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📂 <b>Service: {srv}</b>\nManage countries for this service:"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("zb_add_cnt_"):
        srv = data.replace("zb_add_cnt_", "")
        user_states[chat_id] = "wait_zb_cnt_name"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv}
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['world']} Enter Country Name for <b>{srv}</b> (e.g. UK, USA):"), reply_markup=get_cancel_kb())

    elif data.startswith("zb_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        ranges = bot_settings["zebrasms_services"][srv].get(cnt, [])
        current_rate = bot_settings.get("zebrasms_service_rates", {}).get(srv, {}).get(cnt, bot_settings.get("otp_reward", 0.0))
        kb, row = [], []
        for r in ranges:
            row.append({"text": f"Delete {r}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"zb_dr_{srv}_{cnt}_{r}", "style": "danger"})
            if len(row) == 2: kb.append(row); row = []
        if row: kb.append(row)
        kb.append([{"text": "Add Range", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"zb_addr_{srv}_{cnt}", "style": "success"}])
        kb.append([{"text": f"Set Rate ({current_rate} TK/OTP)", "icon_custom_emoji_id": "5190576863226933563", "callback_data": f"zb_setrate_{srv}_{cnt}", "style": "primary"}])
        kb.append([{"text": "Delete Entire Country", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"zb_del_cnt_{srv}_{cnt}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"zb_srv_{srv}", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📍 <b>Service: {srv} | Country: {cnt}</b>\n\n<b>Total Ranges:</b> {len(ranges)}\n💰 <b>OTP Rate:</b> {current_rate} TK/OTP"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("zb_setrate_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        user_states[chat_id] = "wait_zb_cnt_rate"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['money']} Enter new OTP Rate for <b>{cnt}</b> (e.g. 0.5):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"zb_cnt_{srv}_{cnt}", "style": "danger"}]]})

    elif data.startswith("zb_addr_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        user_states[chat_id] = "wait_zb_addr"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Send the new Range for <b>{cnt}</b> (e.g. 22501XXX):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"zb_cnt_{srv}_{cnt}", "style": "danger"}]]})

    elif data.startswith("zb_dr_"):
        parts = data.split("_")
        srv, cnt, rng = parts[2], parts[3], parts[4]
        if rng in bot_settings["zebrasms_services"].get(srv, {}).get(cnt, []):
            bot_settings["zebrasms_services"][srv][cnt].remove(rng)
            save_db()
            answer_callback(call["id"], f"✅ Range {rng} deleted!", show_alert=True)
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"zb_cnt_{srv}_{cnt}", "id": call["id"]})

    elif data.startswith("zb_del_srv_"):
        srv = data.replace("zb_del_srv_", "")
        if srv in bot_settings["zebrasms_services"]: del bot_settings["zebrasms_services"][srv]
        if srv in bot_settings.get("zebrasms_service_rates", {}): del bot_settings["zebrasms_service_rates"][srv]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_zebrasms_srv", "id": call["id"]})

    elif data.startswith("zb_del_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[3], parts[4]
        if cnt in bot_settings["zebrasms_services"].get(srv, {}): del bot_settings["zebrasms_services"][srv][cnt]
        if cnt in bot_settings.get("zebrasms_service_rates", {}).get(srv, {}): del bot_settings["zebrasms_service_rates"][srv][cnt]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"zb_srv_{srv}", "id": call["id"]})

    # --- YESMS CONTROL CALLBACKS ---
    elif data == "slvn_control":
        keys = bot_settings.get("slvn_keys", [])
        edit_message(chat_id, msg_id, render_body_text(
            f"🌐 <b>SL Virtual Number Panel</b>\n\nAPI Keys: {len(keys)}\\n"
            f"Synced Services: {len(bot_settings.get('slvn_services', {}))}\n"
            "Manage API access and live service catalog below."
        ), reply_markup=slvn_control_keyboard())

    elif data == "slvn_manage_services":
        kb = []
        for srv in sorted(bot_settings.get("slvn_services", {})):
            kb.append([{"text": srv, "callback_data": f"slvn_srv|{srv}", "style": "primary"}])
        kb.append([{"text": "Add Service", "callback_data": "slvn_add_service", "style": "success"}])
        kb.append([{"text": "Back", "callback_data": "slvn_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("<b>SLVN Service Manager</b>\nAdd/edit services, countries and provider tags."), reply_markup={"inline_keyboard": kb})

    elif data == "slvn_add_service":
        user_states[chat_id] = "wait_slvn_service_name"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("Send service name (example: TELEGRAM):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "callback_data": "slvn_manage_services", "style": "danger"}]]})

    elif data.startswith("slvn_srv|"):
        srv = data.split("|", 1)[1]
        kb = []
        for country, tags in bot_settings.get("slvn_services", {}).get(srv, {}).items():
            kb.append([{"text": f"{country} ({len(tags)} tags)", "callback_data": f"slvn_country|{srv}|{country}", "style": "primary"}])
        kb.append([{"text": "Add Country", "callback_data": f"slvn_add_country|{srv}", "style": "success"}])
        kb.append([{"text": "Back", "callback_data": "slvn_manage_services", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"<b>SLVN: {html.escape(srv)}</b>\nManage countries:"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("slvn_add_country|"):
        srv = data.split("|", 1)[1]
        user_states[chat_id] = "wait_slvn_country_name"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv}
        edit_message(chat_id, msg_id, render_body_text("Send country name (example: United States):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "callback_data": f"slvn_srv|{srv}", "style": "danger"}]]})

    elif data.startswith("slvn_country|"):
        _, srv, country = data.split("|", 2)
        tags = bot_settings.get("slvn_services", {}).get(srv, {}).get(country, [])
        kb = [[{"text": str(tag), "callback_data": "ignore", "style": "primary"}] for tag in tags[:40]]
        kb.append([{"text": "Add Range / Tag", "callback_data": f"slvn_add_tag|{srv}|{country}", "style": "success"}])
        kb.append([{"text": "Back", "callback_data": f"slvn_srv|{srv}", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"<b>{html.escape(srv)} / {html.escape(country)}</b>\nProvider tags/ranges are sent to SLVN rent API:"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("slvn_add_tag|"):
        _, srv, country = data.split("|", 2)
        user_states[chat_id] = "wait_slvn_tag_value"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "country": country}
        edit_message(chat_id, msg_id, render_body_text("Send exact SLVN tag/range value from the provider catalog:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "callback_data": f"slvn_country|{srv}|{country}", "style": "danger"}]]})

    elif data == "slvn_add_key":
        user_states[chat_id] = "wait_for_add_slvn_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("Send the SL Virtual Number API key:"), reply_markup={
            "inline_keyboard": [[{"text": "Cancel", "callback_data": "slvn_control", "style": "danger"}]]
        })

    elif data == "slvn_view_keys":
        kb = []
        for idx, key in enumerate(bot_settings.get("slvn_keys", [])):
            masked = (key[:8] + "..." + key[-4:]) if len(key) > 16 else "••••••"
            kb.append([{"text": f"Delete {masked}", "callback_data": f"slvn_del_key_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "callback_data": "slvn_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("SLVN API Keys:"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("slvn_del_key_"):
        try:
            idx = int(data.rsplit("_", 1)[1])
            if 0 <= idx < len(bot_settings.get("slvn_keys", [])):
                del bot_settings["slvn_keys"][idx]
                save_db()
                answer_callback(call["id"], "API key deleted", show_alert=True)
        except Exception:
            pass
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "slvn_view_keys", "id": call["id"]})

    elif data == "slvn_sync_catalog":
        try:
            keys = bot_settings.get("slvn_keys", [])
            if not keys:
                raise Exception("Add an API key first")
            count, service_count = slvn_sync_catalog(keys[0])
            answer_callback(call["id"], f"Synced {service_count} services / {count} tags", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "slvn_control", "id": call["id"]})
        except Exception as exc:
            answer_callback(call["id"], f"Catalog sync failed: {str(exc)[:180]}", show_alert=True)

    elif data == "slvn_view_services":
        services = bot_settings.get("slvn_services", {})
        lines = ["<b>SLVN Synced Catalog</b>"]
        for service_name, countries in sorted(services.items()):
            total_tags = sum(len(v) for v in countries.values())
            lines.append(f"• {service_name}: {len(countries)} countries / {total_tags} tags")
        if len(lines) == 1:
            lines.append("No catalog synced yet. Tap Sync Services & Countries.")
        edit_message(chat_id, msg_id, render_body_text("\n".join(lines)), reply_markup={
            "inline_keyboard": [[{"text": "Back", "callback_data": "slvn_control", "style": "primary"}]]
        })

    elif data == "slvn_balance":
        try:
            keys = bot_settings.get("slvn_keys", [])
            if not keys:
                raise Exception("Add an API key first")
            payload = slvn_api_request(keys[0], "GET", "/balance")
            balance_data = payload.get("data") or {}
            amount = (balance_data.get("balanceUsd") or balance_data.get("balance") or
                      balance_data.get("availableBalance") or payload.get("balanceUsd") or "N/A")
            answer_callback(call["id"], f"SLVN balance: ${amount} USD", show_alert=True)
        except Exception as exc:
            answer_callback(call["id"], f"Balance error: {str(exc)[:180]}", show_alert=True)

    elif data == "slvn_test_api":
        try:
            keys = bot_settings.get("slvn_keys", [])
            if not keys:
                raise Exception("Add an API key first")
            slvn_api_request(keys[0], "GET", "/balance")
            answer_callback(call["id"], "SLVN API connection successful", show_alert=True)
        except Exception as exc:
            answer_callback(call["id"], f"API test failed: {str(exc)[:180]}", show_alert=True)

    elif data == "yesms_control":
        edit_message(chat_id, msg_id, render_body_text(f"📮 <b>Yesms Control Panel</b>\n\nTotal API Keys: {len(bot_settings.get('yesms_keys', []))}\nManage your Yesms API Keys below:"), reply_markup=yesms_control_keyboard())

    elif data == "add_yesms_key":
        user_states[chat_id] = "wait_for_add_yesms_key"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new Yesms API Key:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "yesms_control", "style": "danger"}]]})

    elif data == "view_yesms_keys":
        kb = []
        for idx, key in enumerate(bot_settings.get("yesms_keys", [])):
            safe_name = key[:10] + "..." if len(key)>10 else key
            kb.append([{"text": f"Delete {safe_name}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_ysm_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "yesms_control", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text("🗑 <b>Select Yesms Key to Delete:</b>"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("del_ysm_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings.get("yesms_keys", [])):
            del bot_settings["yesms_keys"][idx]
            save_db()
            answer_callback(call["id"], "✅ Yesms Key Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "view_yesms_keys", "id": call["id"]})

    elif data == "manage_yesms_srv":
        kb = []
        for srv in bot_settings.get("yesms_services", {}):
            kb.append([{"text": f"{srv}", "icon_custom_emoji_id": "5257969839313526622", "callback_data": f"ym_srv_{srv}", "style": "primary"}])
        kb.append([{"text": "Add New Service", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "ym_add_srv", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "yesms_control", "style": "danger"}])
        edit_message(chat_id, msg_id, render_body_text("📮 <b>Yesms Services Manager</b>\nManage your API-based manual services below:"), reply_markup={"inline_keyboard": kb})

    elif data == "ym_add_srv":
        user_states[chat_id] = "wait_ym_srv_name"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Enter Service Name (e.g. TELEGRAM):"), reply_markup=get_cancel_kb())

    elif data.startswith("ym_srv_"):
        srv = data.replace("ym_srv_", "")
        kb = []
        for c in bot_settings.get("yesms_services", {}).get(srv, {}):
            flag_char, flag_id = get_country_flag_info(c)
            flag_id = flag_id or "5780471598922337683"
            kb.append([{"text": f"{c} ({len(bot_settings['yesms_services'][srv][c])} Ranges)", "icon_custom_emoji_id": flag_id, "callback_data": f"ym_cnt_{srv}_{c}", "style": "primary"}])
        kb.append([{"text": "Add Country", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"ym_add_cnt_{srv}", "style": "success"}])
        kb.append([{"text": "Delete Service", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"ym_del_srv_{srv}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_yesms_srv", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📂 <b>Service: {srv}</b>\nManage countries for this service:"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("ym_add_cnt_"):
        srv = data.replace("ym_add_cnt_", "")
        user_states[chat_id] = "wait_ym_cnt_name"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv}
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['world']} Enter Country Name for <b>{srv}</b> (e.g. BD, USA):"), reply_markup=get_cancel_kb())

    elif data.startswith("ym_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        ranges = bot_settings["yesms_services"][srv].get(cnt, [])
        current_rate = bot_settings.get("yesms_service_rates", {}).get(srv, {}).get(cnt, bot_settings.get("otp_reward", 0.0))
        kb, row = [], []
        for r in ranges:
            row.append({"text": f"Delete {r}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"ym_dr_{srv}_{cnt}_{r}", "style": "danger"})
            if len(row) == 2: kb.append(row); row = []
        if row: kb.append(row)
        kb.append([{"text": "Add Range", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"ym_addr_{srv}_{cnt}", "style": "success"}])
        kb.append([{"text": f"Set Rate ({current_rate} TK/OTP)", "icon_custom_emoji_id": "5190576863226933563", "callback_data": f"ym_setrate_{srv}_{cnt}", "style": "primary"}])
        kb.append([{"text": "Delete Entire Country", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"ym_del_cnt_{srv}_{cnt}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"ym_srv_{srv}", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"📍 <b>Service: {srv} | Country: {cnt}</b>\n\n<b>Total Ranges:</b> {len(ranges)}\n💰 <b>OTP Rate:</b> {current_rate} TK/OTP"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("ym_setrate_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        user_states[chat_id] = "wait_ym_cnt_rate"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['money']} Enter new OTP Rate for <b>{cnt}</b> (e.g. 0.5):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"ym_cnt_{srv}_{cnt}", "style": "danger"}]]})

    elif data.startswith("ym_addr_"):
        parts = data.split("_")
        srv, cnt = parts[2], parts[3]
        user_states[chat_id] = "wait_ym_addr"
        temp_data[chat_id] = {"msg_id": msg_id, "srv": srv, "cnt": cnt}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Send the new Range ID for <b>{cnt}</b> (e.g. 880X01):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"ym_cnt_{srv}_{cnt}", "style": "danger"}]]})

    elif data.startswith("ym_dr_"):
        parts = data.split("_")
        srv, cnt, rng = parts[2], parts[3], parts[4]
        if rng in bot_settings["yesms_services"].get(srv, {}).get(cnt, []):
            bot_settings["yesms_services"][srv][cnt].remove(rng)
            save_db()
            answer_callback(call["id"], f"✅ Range {rng} deleted!", show_alert=True)
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"ym_cnt_{srv}_{cnt}", "id": call["id"]})

    elif data.startswith("ym_del_srv_"):
        srv = data.replace("ym_del_srv_", "")
        if srv in bot_settings["yesms_services"]: del bot_settings["yesms_services"][srv]
        if srv in bot_settings.get("yesms_service_rates", {}): del bot_settings["yesms_service_rates"][srv]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "manage_yesms_srv", "id": call["id"]})

    elif data.startswith("ym_del_cnt_"):
        parts = data.split("_")
        srv, cnt = parts[3], parts[4]
        if cnt in bot_settings["yesms_services"].get(srv, {}): del bot_settings["yesms_services"][srv][cnt]
        if cnt in bot_settings.get("yesms_service_rates", {}).get(srv, {}): del bot_settings["yesms_service_rates"][srv][cnt]
        save_db()
        handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"ym_srv_{srv}", "id": call["id"]})

    elif data == "manage_fj":
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['link']} <b>FORCE JOIN SYSTEM</b>\nManage channels below:"), reply_markup=fj_settings_keyboard())

    elif data == "toggle_fj":
        bot_settings["fj_on"] = not bot_settings["fj_on"]
        save_db()
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['link']} <b>FORCE JOIN SYSTEM</b>\nManage channels below:"), reply_markup=fj_settings_keyboard())

    elif data == "add_fj":
        user_states[chat_id] = "wait_for_add_fj"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send Channel Username or Invite Link:\n<i>(Note: For private channels, use the numeric ID like -100...)</i>"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_fj", "style": "danger"}]]})

    elif data.startswith("del_fj_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["fj_channels"]):
            del bot_settings["fj_channels"][idx]
            save_db()
            answer_callback(call["id"], "✅ Channel deleted!", show_alert=True)
            edit_message(chat_id, msg_id, render_body_text(f"{PEM['link']} <b>FORCE JOIN SYSTEM</b>\nManage channels below:"), reply_markup=fj_settings_keyboard())

    elif data == "manage_admins":
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['user']} <b>ADMIN MANAGEMENT</b>\nManage your bot admins below:"), reply_markup=admin_settings_keyboard())

    elif data == "add_adm":
        user_states[chat_id] = "wait_for_add_adm"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the User ID of the new Admin:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_admins", "style": "danger"}]]})

    elif data.startswith("del_adm_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["admins"]):
            del bot_settings["admins"][idx]
            save_db()
            answer_callback(call["id"], "✅ Admin deleted!", show_alert=True)
            edit_message(chat_id, msg_id, render_body_text(f"{PEM['user']} <b>ADMIN MANAGEMENT</b>\nManage your bot admins below:"), reply_markup=admin_settings_keyboard())

    elif data == "manage_otp_groups":
        edit_message(chat_id, msg_id, render_body_text("🛡 <b>OTP GROUP MANAGEMENT</b>\nManage settings below:"), reply_markup=otp_groups_list_keyboard())

    elif data == "otp_fmt_toggle":
        bot_settings["otp_format"] = "normal" if bot_settings.get("otp_format", "normal") == "table" else "table"
        save_db()
        answer_callback(call["id"], f"✅ OTP Group format: {bot_settings['otp_format'].upper()}")
        edit_message(chat_id, msg_id, render_body_text("🛡 <b>OTP GROUP MANAGEMENT</b>\nManage settings below:"), reply_markup=otp_groups_list_keyboard())

    elif data == "add_fw":
        user_states[chat_id] = "wait_for_add_fw_id"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the Group ID/Username to forward messages to:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_otp_groups", "style": "danger"}]]})

    elif data.startswith("manage_fw_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["fw_groups"]):
            grp_id = bot_settings["fw_groups"][idx]["chat_id"]
            edit_message(chat_id, msg_id, render_body_text(f"🛡 <b>Manage Group:</b> {grp_id}"), reply_markup=specific_fw_group_keyboard(idx))

    elif data.startswith("add_fwbtn_"):
        idx = int(data.split("_")[2])
        user_states[chat_id] = "wait_for_add_fw_btn"
        temp_data[chat_id] = {"msg_id": msg_id, "fw_idx": idx}
        edit_message(chat_id, msg_id, render_body_text("📝 Send Custom Inline Button format:\n<code>Button Text - https://link.com</code>"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"manage_fw_{idx}", "style": "danger"}]]})

    elif data.startswith("del_fwbtn_"):
        parts = data.split("_")
        idx, b_idx = int(parts[2]), int(parts[3])
        if 0 <= idx < len(bot_settings["fw_groups"]):
            if 0 <= b_idx < len(bot_settings["fw_groups"][idx]["buttons"]):
                del bot_settings["fw_groups"][idx]["buttons"][b_idx]
                save_db()
                answer_callback(call["id"], "✅ Button deleted!", show_alert=True)
                edit_message(chat_id, msg_id, render_body_text(f"🛡 <b>Manage Group:</b> {bot_settings['fw_groups'][idx]['chat_id']}"), reply_markup=specific_fw_group_keyboard(idx))

    elif data.startswith("del_fw_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["fw_groups"]):
            del bot_settings["fw_groups"][idx]
            save_db()
            answer_callback(call["id"], "✅ Group deleted!", show_alert=True)
            edit_message(chat_id, msg_id, render_body_text("🛡 <b>OTP GROUP MANAGEMENT</b>\nManage settings below:"), reply_markup=otp_groups_list_keyboard())

    elif data == "edit_otp_link":
        user_states[chat_id] = "wait_for_otp_link"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new OTP Group Link:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_otp_groups", "style": "danger"}]]})

    elif data == "manage_panels":
        api_count = len([p for p in bot_settings["panels"] if p.get("type") == "API Panel"])
        cpt_count = len([p for p in bot_settings["panels"] if p.get("type", "API Panel") == "Auto Captcha Panel"])
        text = f"{PEM['gear']} <b>Panel Management</b>\n\nSelect which type of panel system you want to manage:"
        kb = {"inline_keyboard": [
            [{"text": f"Manage API Panels ({api_count})", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "manage_api_panels", "style": "primary"}],
            [{"text": f"Manage Auto Captcha Panels ({cpt_count})", "icon_custom_emoji_id": "5353022963132174959", "callback_data": "manage_cpt_panels", "style": "primary"}],
            [{"text": "Bangladesh Panels", "icon_custom_emoji_id": "5911365056594973179", "callback_data": "bd_panels", "style": "success"}],
            [{"text": "Back to System", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]
        ]}
        edit_message(chat_id, msg_id, render_body_text(text), reply_markup=kb)

    elif data == "bd_panels":
        text = f'<tg-emoji emoji-id="5911365056594973179">🇧🇩</tg-emoji> <b>Bangladesh Panels</b>\n\nManage your local API providers below:'
        # Keep the new provider buttons plain and independent so unsupported
        # custom button metadata cannot cause Telegram to reject the keyboard.
        kb = {"inline_keyboard": [
            [{"text": "StexSMS Control", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "stex_control", "style": "success"},
             {"text": "Voltx Control", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "voltx_control", "style": "primary"}],
            [{"text": "Zenex Control", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "zenex_control", "style": "success"}],
            [{"text": "🦓 ZebraSMS Control", "callback_data": "zebrasms_control", "style": "success"}],
            [{"text": "📩 YesMS Control", "callback_data": "yesms_control", "style": "primary"}],
            [{"text": "🌐 SL Virtual Number", "callback_data": "slvn_control", "style": "success"}],
            [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_panels", "style": "danger"}]
        ]}
        edit_message(chat_id, msg_id, render_body_text(text), reply_markup=kb)

    elif data in ["manage_api_panels", "manage_cpt_panels"]:
        p_type = "API Panel" if data == "manage_api_panels" else "Auto Captcha Panel"
        p_list = [p for p in bot_settings["panels"] if p.get("type", "API Panel") == p_type]
        icon = f"{PEM['world']} API" if p_type == 'API Panel' else f"{PEM['lock']} Auto Captcha"
        
        text = f"{icon} <b>{p_type}s Management</b>\n\n👀 <b>Active Monitors:</b> {len(p_list)}\n\n🟢 <b>Available Providers:</b>\n"
        for p in p_list:
            status = "Monitoring" if p['status'] == 'ON' else "Stopped"
            login_state = p.get('login_status', '')
            if p['type'] == 'Auto Captcha Panel':
                conf = f" {login_state}" if login_state else f"{PEM['ok']} Configured"
            else:
                conf = f"{PEM['ok']} Configured" if p.get('api_url') else f"{PEM['no']} Not Configured"
            text += f"• {p['name']}: {PEM['ok'] if p['status']=='ON' else PEM['no']} {status} | {conf}\n"
        edit_message(chat_id, msg_id, render_body_text(text), reply_markup=typed_panels_list_keyboard(p_type))

    elif data in ["add_api_panel", "add_cpt_panel"]:
        user_states[chat_id] = "wait_for_panel_name"
        p_type = "api" if data == "add_api_panel" else "logc"
        temp_data[chat_id] = {"msg_id": msg_id, "add_type": p_type}
        edit_message(chat_id, msg_id, render_body_text("📝 Please send the name of the New Provider:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"manage_{'api' if p_type=='api' else 'cpt'}_panels", "style": "danger"}]]})

    elif data.startswith("add_ptype_"):
        pass

    elif data in ["list_del_api", "list_del_cpt"]:
        p_type = "API Panel" if data == "list_del_api" else "Auto Captcha Panel"
        kb = []
        for idx, p in enumerate(bot_settings["panels"]):
            if p.get("type", "API Panel") == p_type:
                kb.append([{"text": f"Delete {p['name']}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"do_del_pnl_{idx}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"manage_{'api' if p_type=='API Panel' else 'cpt'}_panels", "style": "primary"}])
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['trash']} <b>Select a Provider to Delete:</b>"), reply_markup={"inline_keyboard": kb})

    elif data.startswith("do_del_pnl_"):
        idx = int(data.split("_")[3])
        if 0 <= idx < len(bot_settings["panels"]):
            p_type = bot_settings["panels"][idx].get("type", "API Panel")
            del bot_settings["panels"][idx]
            save_db()
            answer_callback(call["id"], "✅ Provider Deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": f"manage_{'api' if p_type=='API Panel' else 'cpt'}_panels", "id": "internal"})

    elif data.startswith("tog_pnl_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["panels"]):
            p = bot_settings["panels"][idx]
            
            p["status"] = "ON" if p["status"] == "OFF" else "OFF"
            save_db()
            
            if p["type"] == "Auto Captcha Panel":
                text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>Login Status:</b> {p.get('login_status', 'Unknown')}\n<b>Login URL:</b> <code>{p.get('login_url', 'None')}</code>\n<b>User:</b> <code>{p.get('username', 'None')}</code>"
            else:
                text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>API URL:</b> <code>{p.get('api_url', 'None')}</code>\n<b>Token:</b> <code>{p.get('token', 'None')}</code>"
            edit_message(chat_id, msg_id, render_body_text(text), reply_markup=panel_config_keyboard(idx))

    elif data.startswith("conf_pnl_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["panels"]):
            p = bot_settings["panels"][idx]
            if p["type"] == "Auto Captcha Panel":
                text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>Login Status:</b> {p.get('login_status', 'Unknown')}\n<b>Login URL:</b> <code>{p.get('login_url', 'None')}</code>\n<b>User:</b> <code>{p.get('username', 'None')}</code>\n<b>Num Col:</b> {p.get('num_col_name')} (Idx: {p.get('num_col_idx')})\n<b>Msg Col:</b> {p.get('msg_col_name')} (Idx: {p.get('msg_col_idx')})"
            else:
                text = f"⚙️ <b>Configure {p['name']}</b>\n\n<b>Type:</b> {p['type']}\n<b>Status:</b> {'🟢 Monitoring' if p['status'] == 'ON' else '🔴 Stopped'}\n<b>API URL:</b> <code>{p.get('api_url', 'None')}</code>\n<b>Token:</b> <code>{p.get('token', 'None')}</code>\n<b>Full API URL:</b> <code>{p.get('full_api_url', 'None')}</code>"
            edit_message(chat_id, msg_id, render_body_text(text), reply_markup=panel_config_keyboard(idx))

    elif data.startswith("set_p_api_"):
        idx = int(data.split("_")[3])
        user_states[chat_id] = "wait_for_p_api"
        temp_data[chat_id] = {"msg_id": msg_id, "p_idx": idx}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the API URL for this provider:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"conf_pnl_{idx}", "style": "danger"}]]})

    elif data.startswith("set_p_tok_"):
        idx = int(data.split("_")[3])
        user_states[chat_id] = "wait_for_p_tok"
        temp_data[chat_id] = {"msg_id": msg_id, "p_idx": idx}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the Token for this provider:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"conf_pnl_{idx}", "style": "danger"}]]})

    elif data.startswith("set_p_fapi_"):
        idx = int(data.split("_")[3])
        user_states[chat_id] = "wait_for_p_fapi"
        temp_data[chat_id] = {"msg_id": msg_id, "p_idx": idx}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the FULL API URL (Example: http://api.com/get?key=YOUR_TOKEN&start=0):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"conf_pnl_{idx}", "style": "danger"}]]})

    elif data.startswith("set_p_rec_"):
        idx = int(data.split("_")[3])
        user_states[chat_id] = "wait_for_p_rec"
        temp_data[chat_id] = {"msg_id": msg_id, "p_idx": idx}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the number of records to fetch (e.g. 10).\nType <code>0</code> for Unlimited:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"conf_pnl_{idx}", "style": "danger"}]]})

    elif data.startswith("test_p_conn_"):
        idx = int(data.split("_")[3])
        p = bot_settings["panels"][idx]
        wait_msg = send_message(chat_id, render_body_text("⏳ Testing connection. Please wait..."))
        wait_msg_id = wait_msg.get("result", {}).get("message_id") if wait_msg else None
        answer_callback(call["id"])
        
        try:
            parsed = []
            raw_text = ""
            
            if p["type"] == "Auto Captcha Panel":
                sess = panel_sessions.get(idx)
                if not sess:
                    success = attempt_auto_login(p, idx)
                    if not success:
                        if wait_msg_id: delete_message(chat_id, wait_msg_id)
                        send_message(chat_id, render_body_text(f"❌ <b>Auto Login Failed!</b>\nReason: {html.escape(str(p.get('login_status', 'Unknown')))}"))
                        return
                    sess = panel_sessions.get(idx)
                    
                login_url = p.get("login_url", "").strip()
                if not login_url.startswith("http"): login_url = "http://" + login_url
                msg_link = p.get("msg_link", "").strip()
                if not msg_link.startswith("http") and msg_link != "": msg_link = "http://" + msg_link
                check_url = msg_link if msg_link else f"{login_url.split('/login')[0]}/client/SMSCDRStats"
                
                # 🌟 test connection supports sAjaxSource & HTML table parser
                parsed, raw_text = fetch_cpt_panel_cdrs(p, sess, check_url)
                
            else:
                full_url = p.get("full_api_url", "").strip()
                url = p.get("api_url", "").strip()
                token = p.get("token", "").strip()
                if not full_url and not url:
                    if wait_msg_id: delete_message(chat_id, wait_msg_id)
                    send_message(chat_id, render_body_text("❌ Please Set API URL or Full API URL first!"))
                    return
                
                urls_to_try = []
                if full_url:
                    urls_to_try.append(full_url)
                else:
                    if "{token}" in url or "{key}" in url:
                        urls_to_try.append(url.replace("{token}", token).replace("{key}", token))
                    elif "token=" in url or "key=" in url:
                        urls_to_try.append(url)
                    else:
                        sep = '&' if '?' in url else '?'
                        urls_to_try.append(f"{url}{sep}token={token}")
                        urls_to_try.append(f"{url}{sep}key={token}&start=0")
                        urls_to_try.append(f"{url}{sep}key={token}")
                    
                parsed = []
                raw_text = ""
                headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
                for try_url in urls_to_try:
                    try:
                        res = requests.get(try_url, headers=headers, timeout=10)
                        raw_text = res.text
                        parsed = parse_panel_response(raw_text, p)
                        if parsed:
                            if not full_url and try_url != url and token:
                                p["api_url"] = try_url.replace(token, "{token}")
                                save_db()
                            break
                    except: pass
                 
            if wait_msg_id: delete_message(chat_id, wait_msg_id)
                 
            if parsed:
                txt = f"✅ <b>Connection Successful!</b>\n\n🎯 <b>Parsed Data Sample (Max 3):</b>\n\n"
                
                for i, sample in enumerate(parsed[:3]):
                    num = sample['number']
                    msg = sample['message']
                    otp = sample['otp']
                    
                    detected_app = detect_service(msg)
                    app_name = detected_app if detected_app else p.get("name", "Unknown")
                    app_full_name, prem_app_html = get_service_info_html(app_name, msg)
                    
                    txt += f"<b>{i+1}.</b> {prem_app_html} <b>{app_full_name}</b>\n"
                    txt += f"📱 Number: <code>{num}</code>\n"
                    txt += f"📝 Full Msg: <code>{html.escape(msg)}</code>\n"
                    txt += f"🔐 OTP: <code>{otp}</code>\n"
                    txt += "➖" * 12 + "\n"
                    
                send_message(chat_id, render_body_text(txt))
            else:
                if p["type"] == "Auto Captcha Panel":
                    try:
                        soup = BeautifulSoup(raw_text, 'html.parser')
                        tables = soup.find_all('table')
                        if tables:
                            full_table_data = "🔍 FULL TABLE DATA (A-Z)\n" + "="*50 + "\n\n"
                            for t_idx, table in enumerate(tables):
                                full_table_data += f"--- Table {t_idx+1} ---\n"
                                rows = table.find_all('tr')
                                for r_idx, row in enumerate(rows):
                                    cols = row.find_all(['th', 'td'])
                                    col_texts = [f"[{c_idx+1}] {c.get_text(separator=' ', strip=True)}" for c_idx, c in enumerate(cols)]
                                    full_table_data += f"Row {r_idx+1}: {' | '.join(col_texts)}\n"
                                full_table_data += "\n" + "="*50 + "\n"
                            
                            send_document(chat_id, f"Full_Panel_Data_{idx}.txt", full_table_data.encode('utf-8'))
                            fail_txt = f"⚠️ <b>Connected, but couldn't parse OTP data!</b>\n\n<i>আমি ওই লিংকের সম্পূর্ণ (A-Z) ডাটা একটি Text File এ পাঠিয়েছি। ফাইলটি ওপেন করে সঠিক Column Number (যেমন: [1], [3]) চেক করে প্যানেলে আপডেট করে নাও।</i>"
                            send_message(chat_id, render_body_text(fail_txt))
                        else:
                            send_message(chat_id, render_body_text(f"⚠️ <b>Connected, but no HTML Table found!</b>\nMake sure the message link is correct."))
                    except Exception as e:
                        send_message(chat_id, render_body_text(f"❌ <b>Error parsing HTML:</b> {html.escape(str(e))}"))
                else:
                    safe_html = html.escape(str(raw_text)[:300])
                    send_message(chat_id, render_body_text(f"⚠️ <b>Connected, but couldn't find/parse OTP data.</b>\n\n<i>Make sure your API config is correct.</i>\n\nRaw HTML/Data (excerpt):\n<code>{safe_html}...</code>"))
        except Exception as e:
            if wait_msg_id: delete_message(chat_id, wait_msg_id)
            send_message(chat_id, render_body_text(f"❌ <b>Connection Failed!</b>\nError: {html.escape(str(e))}"))

    elif data == "zynex_control":
        if chat_id in user_states: del user_states[chat_id]
        edit_message(chat_id, msg_id, render_body_text("🕹 <b>ZYNEX CONTROL PANEL</b>"), reply_markup=zynex_control_keyboard())

    elif data == "zynex_toggle_w":
        bot_settings["withdraw_on"] = not bot_settings["withdraw_on"]
        save_db()
        edit_message(chat_id, msg_id, render_body_text("🕹 <b>ZYNEX CONTROL PANEL</b>"), reply_markup=zynex_control_keyboard())

    elif data == "manage_w_methods":
        edit_message(chat_id, msg_id, render_body_text("💳 <b>WITHDRAWAL METHODS</b>\n\nManage your withdrawal methods below:"), reply_markup=w_methods_keyboard())

    elif data == "add_wm":
        user_states[chat_id] = "wait_for_add_wm"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the name of the new Withdrawal Method:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_w_methods", "style": "danger"}]]})

    elif data.startswith("del_wm_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["w_methods"]):
            del bot_settings["w_methods"][idx]
            save_db()
            answer_callback(call["id"], "✅ Method deleted!", show_alert=True)
            edit_message(chat_id, msg_id, render_body_text("💳 <b>WITHDRAWAL METHODS</b>\n\nManage your withdrawal methods below:"), reply_markup=w_methods_keyboard())

    elif data.startswith("zynex_"):
        key = data.replace("zynex_", "")
        key_map = {"min_w": "min_withdraw", "otp_r": "otp_reward", "ref_r": "refer_reward", "cool": "cooldown", "num_req": "num_req", "num_share": "num_share", "sup_link": "support_link", "w_group": "w_group"}
        if key in key_map:
            temp_data[chat_id] = {"msg_id": msg_id, "key": key_map[key]}
            user_states[chat_id] = "set_zynex"
            cancel_kb = {"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "cancel_zynex_edit", "style": "danger"}]]}
            edit_message(chat_id, msg_id, render_body_text(f"📝 Please send the new value for <code>{key_map[key]}</code>:"), reply_markup=cancel_kb)
            answer_callback(call["id"])

    elif data == "back_to_services":
        local_srvs = set([b["service"] for b in number_batches.values() if b["numbers"]])
        stex_srvs = set(bot_settings.get("stex_services", {}).keys())
        voltx_srvs = set(bot_settings.get("voltx_services", {}).keys())
        zebrasms_srvs = set(bot_settings.get("zebrasms_services", {}).keys())
        yesms_srvs = set(bot_settings.get("yesms_services", {}).keys())
        slvn_srvs = set(bot_settings.get("slvn_services", {}).keys())
        zenex_srvs = set(bot_settings.get("zenex_services", {}).keys())
        all_services = local_srvs.union(stex_srvs).union(voltx_srvs).union(zebrasms_srvs).union(yesms_srvs).union(slvn_srvs).union(zenex_srvs)

        if not all_services:
            answer_callback(call["id"], "❌ No numbers or services available!", show_alert=True)
            return

        # --- SERVICE SORTING BY TRAFFIC ---
        service_hits = {s: 0 for s in all_services}
        for t in recent_traffic:
            srv = t.get("service", "").upper()
            for s in all_services:
                if s.upper() == srv or s.upper() in srv or srv in s.upper():
                    service_hits[s] += 1
                    break
        sorted_services = sorted(all_services, key=lambda x: service_hits[x], reverse=True)
        # ----------------------------------

        c_msg = bot_settings["custom_messages"].get("get_number", {})
        txt = get_number_header_text(c_msg)

        apps_db = bot_settings.get("premium_apps", {})
        kb = []
        for s in sorted_services:
            emoji_id = "5352694861990501856"
            for app_key, app_data in apps_db.items():
                if s.upper() == app_key or s.upper() in app_key or app_key in s.upper():
                    if "id" in app_data:
                        emoji_id = app_data["id"]
                        break
            kb.append([{"text": f"{s}", "icon_custom_emoji_id": emoji_id, "callback_data": f"g_s_{s}", "style": "primary"}])

        for b in c_msg.get("buttons", []):
            b_copy = b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])
        kb.append([{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])

        edit_message(chat_id, msg_id, txt, reply_markup={"inline_keyboard": kb})
   
    elif data.startswith("g_s_"): 
        raw_srv = data.replace("g_s_", "")
        
        # পেজ নাম্বার বের করার লজিক (যেমন: FACEBOOK_pg2)
        import re
        match = re.search(r'^(.*?)_pg(\d+)$', raw_srv)
        if match:
            service = match.group(1)
            page = int(match.group(2))
        else:
            service = raw_srv
            page = 1
            
        local_cnts = set([b["country"] for b in number_batches.values() if b["service"] == service and b["numbers"]])
        stex_cnts = set(bot_settings.get("stex_services", {}).get(service, {}).keys())
        voltx_cnts = set(bot_settings.get("voltx_services", {}).get(service, {}).keys())
        zebrasms_cnts = set(bot_settings.get("zebrasms_services", {}).get(service, {}).keys())
        yesms_cnts = set(bot_settings.get("yesms_services", {}).get(service, {}).keys())
        slvn_cnts = set(bot_settings.get("slvn_services", {}).get(service, {}).keys())
        zenex_cnts = set(bot_settings.get("zenex_services", {}).get(service, {}).keys())
        all_countries = local_cnts.union(stex_cnts).union(voltx_cnts).union(zebrasms_cnts).union(yesms_cnts).union(slvn_cnts).union(zenex_cnts)
        
        # --- LOCAL STOCK COUNT LOGIC (ফাইল থেকে আপলোড করা নাম্বারের কাউন্ট) ---
        local_stock_counts = {}
        for b in number_batches.values():
            if b.get("service", "").upper() == service.upper():
                c_name = b.get("country", "").upper()
                valid_nums = [n for n in b.get("numbers", []) if not n.get("to_remove")]
                local_stock_counts[c_name] = local_stock_counts.get(c_name, 0) + len(valid_nums)
        # ----------------------------------------------------------------------
        
        # --- COUNTRY SORTING BY TRAFFIC ---
        country_hits = {c: 0 for c in all_countries}
        current_time = time.time()
        for t in recent_traffic:
            # ১৫ মিনিটের (৯০০ সেকেন্ড) ট্রাফিক কাউন্ট করার ফিল্টার
            if current_time - t.get("time", 0) <= 900:
                if t.get("service", "").upper() == service.upper():
                    iso = t.get("iso", "XX")
                    full_name = get_flag_info_html(iso, return_full_name=True).title()
                    for c in all_countries:
                        if c.upper() == iso.upper() or c.upper() == full_name.upper():
                            country_hits[c] += 1
                            break
        sorted_countries = sorted(all_countries, key=lambda x: country_hits[x], reverse=True)
        # ----------------------------------
        
        # "Xx" কান্ট্রি ফিল্টার করে বাদ দেওয়া
        filtered_countries = [c for c in sorted_countries if c.upper() != "XX" and c.title() != "Xx"]
        
        # --- ইউনিক পেজিনেশন (Pagination) লজিক ---
        # 🌟 অ্যাডমিন প্যানেল থেকে সেট করা লেআউট (কলাম: 1/2/3, প্রতি পেজে সর্বোচ্চ 15টি)
        c_cols, items_per_page = get_country_layout()
        total_pages = (len(filtered_countries) + items_per_page - 1) // items_per_page if filtered_countries else 1
        
        if page > total_pages: page = total_pages
        if page < 1: page = 1
        
        start_idx = (page - 1) * items_per_page
        end_idx = start_idx + items_per_page
        page_countries = filtered_countries[start_idx:end_idx] # শুধুমাত্র ওই পেজের কান্ট্রিগুলো নেবে
        
        c_msg = bot_settings["custom_messages"].get("select_country", {})
        raw_txt = c_msg.get("text", "📌 Select a country for {service}:").replace("{service}", service)
        txt = render_body_text(raw_txt)
        
        flags_db = bot_settings.get("premium_flags", {})
        kb = []
        temp_row = []
        
        # ২ কলামে সাজানো
        for c in page_countries:
            emoji_id = "5780471598922337683" # Default flag
            for flag_code, flag_data in flags_db.items():
                iso = flag_data.get("iso", "").upper()
                name = flag_data.get("name", "").upper()
                if c.upper() == iso or c.upper() == name or c.upper() in name or name in c.upper():
                    if "id" in flag_data:
                        emoji_id = flag_data["id"]
                        break
            
            c_upper = c.upper()
            local_count = local_stock_counts.get(c_upper, 0)
            
            # --- STOCK OR TRAFFIC TEXT LOGIC ---
            if local_count > 0:
                # যদি ফাইল থেকে নাম্বার আপলোড করা থাকে, তবে এক্সাক্ট লাইভ স্টক দেখাবে
                btn_text = f"{c} ({local_count})"
            else:
                # প্যানেল/এপিআই এর জন্য শুধু ট্রাফিক হিট কাউন্ট দেখাবে
                hit_count = country_hits.get(c, 0)
                btn_text = f"{c} ({hit_count})" if hit_count > 0 else f"{c} (0)"
            
            temp_row.append({"text": btn_text, "icon_custom_emoji_id": emoji_id, "callback_data": f"g_c_{service}_{c}", "style": "primary"})
            
            if len(temp_row) == c_cols:
                kb.append(temp_row)
                temp_row = []
                
        if temp_row:
            kb.append(temp_row)
            
        # --- ইউনিক নেভিগেশন বার (শুধু একাধিক পেজ থাকলেই শো করবে) ---
        if total_pages > 1:
            nav_row = []
            if page > 1:
                # PREV এর বদলে PREVIOUS এবং আপনার দেওয়া ইমোজি বসানো হলো
                nav_row.append({"text": "PREVIOUS", "icon_custom_emoji_id": "5217847530439593648", "callback_data": f"g_s_{service}_pg{page-1}", "style": "success"})
            
            # আপনার দেওয়া Page ইমোজি বসানো হলো
            nav_row.append({"text": f"Page {page} / {total_pages}", "icon_custom_emoji_id": "5224450179368767019", "callback_data": "ignore", "style": "success"})
            
            if page < total_pages:
                nav_row.append({"text": "NEXT", "icon_custom_emoji_id": "5217665157538270880", "callback_data": f"g_s_{service}_pg{page+1}", "style": "success"})
            
            kb.append(nav_row)
        
        for b in c_msg.get("buttons", []): 
            b_copy = b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])
            
        # আপনার দেওয়া নতুন Back ইমোজি বসানো হলো
        kb.append([{"text": "Back To Services", "icon_custom_emoji_id": "6206505206197261313", "callback_data": "back_to_services", "style": "danger"}])
        edit_message(chat_id, msg_id, txt, reply_markup={"inline_keyboard": kb})

    elif data.startswith("g_c_") or data.startswith("c_n_"):
        # ১. গ্লোবাল কুলডাউন চেক (সকল নাম্বার মেথডের জন্য)
        now = time.time()
        if now - user_cooldowns.get(chat_id, 0) < bot_settings["cooldown"]:
            answer_callback(call["id"], f"⌛ Please wait {int(bot_settings['cooldown'] - (now - user_cooldowns.get(chat_id, 0)))}s.", show_alert=True)
            return
        
        # কুলডাউন আপডেট
        user_cooldowns[chat_id] = now
        
        # আগের নাম্বার এক্সপায়ার করা
        expire_previous_number(chat_id)

        # যদি সার্চ নাম্বার থেকে আসে
        if data.startswith("c_n_s_"):
            is_voltx_req = data.endswith("_vtx")
            is_zenex_req = data.endswith("_znx")
            is_zebrasms_req = data.endswith("_zbs")
            is_yesms_req = data.endswith("_ysm")
            is_slvn_req = data.endswith("_slv")
            clean_data = data[:-4] if (is_voltx_req or is_zenex_req or is_zebrasms_req or is_yesms_req or is_slvn_req) else data
            parts_s = clean_data.split("_", 4)
            
            query = parts_s[3] if len(parts_s) > 3 else ""
            service_from_cb = parts_s[4] if len(parts_s) > 4 else None
            
            allowed_countries = bot_settings.get("search_countries", [])
            voltx_allowed = bot_settings.get("voltx_search_countries", [])
            
            zenex_allowed = bot_settings.get("zenex_search_countries", [])
            
            is_stex_allowed = any(query.startswith(c) for c in allowed_countries) if allowed_countries else False
            is_voltx_allowed = any(query.startswith(c) for c in voltx_allowed) if voltx_allowed else False
            if is_zebrasms_req or is_yesms_req or is_slvn_req:
                is_stex_allowed = False
                is_voltx_allowed = False
            is_zenex_allowed = any(query.startswith(c) for c in zenex_allowed) if zenex_allowed else False
            if is_zebrasms_req or is_yesms_req or is_slvn_req:
                is_zenex_allowed = False
            is_zebrasms_allowed = is_zebrasms_req
            is_yesms_allowed = is_yesms_req
            is_slvn_allowed = is_slvn_req
            is_zenex_req = data.endswith("_znx")
            
            if not (is_voltx_req or is_zenex_req or is_zebrasms_req or is_yesms_req or is_slvn_req or is_stex_allowed or is_voltx_allowed or is_zenex_allowed or is_zebrasms_allowed or is_yesms_allowed or is_slvn_allowed):
                answer_callback(call["id"], "❌ This country code is not allowed for search!", show_alert=True)
                return
                
            edit_message(chat_id, msg_id, render_body_text("⌛ <i>Processing... Finding Number...</i>"))
            wait_msg_id = msg_id
            
            found_indices = []
            for b_id, b_data in number_batches.items():
                for idx, n_obj in enumerate(b_data["numbers"]):
                    if n_obj["num"].replace("+", "").startswith(query) and chat_id not in n_obj.get("used_by", []):
                        found_indices.append((b_id, idx))
            
            fetched_nums = []
            if not found_indices:
                api_found = False
                req_count = bot_settings.get("num_req", 1)
                
                # প্রথমে Zenex চেক করবে
                if is_zenex_allowed or is_zenex_req:
                    zenex_keys = bot_settings.get("zenex_keys", [])
                    for _ in range(req_count):
                        if len(fetched_nums) >= req_count: break
                        for api_key in zenex_keys:
                            try:
                                headers = {"mapikey": api_key}
                                payload = {"range": query, "is_national": False, "remove_plus": False}
                                res = requests.post(f"{ZENEX_BASE_URL}/v1/getnum", json=payload, headers=headers, timeout=10)
                                resp_data = res.json()
                                if resp_data.get("meta", {}).get("code") == 200 and resp_data.get("data"):
                                    num_str = str(resp_data["data"].get("full_number", "")).replace("+", "")
                                    if not num_str: num_str = str(resp_data["data"].get("number", "")).replace("+", "")
                                    fetched_nums.append(num_str)
                                    zenex_assigned_numbers[num_str] = chat_id 
                                    api_found = True
                                    total_assigned_stats += 1
                                    is_zenex_req = True 
                                    break
                            except: continue

                # তারপর Voltx চেক করবে
                if len(fetched_nums) < req_count and (is_voltx_allowed or is_voltx_req) and not is_zenex_req:
                    voltx_keys = bot_settings.get("voltx_keys", [])
                    for _ in range(req_count):
                        if len(fetched_nums) >= req_count: break
                        for api_key in voltx_keys:
                            try:
                                headers = {"mauthapi": api_key}
                                payload = {"rid": query}
                                res = requests.post(f"{VOLTX_BASE_URL}/getnum", json=payload, headers=headers, timeout=10)
                                resp_data = res.json()
                                if resp_data.get("meta", {}).get("code") == 200 and resp_data.get("data"):
                                    num_str = str(resp_data["data"].get("no_plus_number", "")).replace("+", "")
                                    if not num_str: num_str = str(resp_data["data"].get("national_number", ""))
                                    fetched_nums.append(num_str)
                                    voltx_assigned_numbers[num_str] = chat_id 
                                    api_found = True
                                    total_assigned_stats += 1
                                    is_voltx_req = True # মার্ক করে দিলাম যাতে পরবর্তীতে Voltx রিকোয়েস্ট হিসেবে কাজ করে
                                    break
                            except: continue

                # Voltx এ না পেলে বা আরও নাম্বার লাগলে StexSMS তে চেক করবে
                if len(fetched_nums) < req_count and (is_stex_allowed and not is_voltx_req and not is_zenex_req and not is_zebrasms_req and not is_yesms_req):
                    stex_keys = bot_settings.get("stex_keys", [])
                    for _ in range(req_count - len(fetched_nums)):
                        for api_key in stex_keys:
                            try:
                                headers = {"mauthapi": api_key}
                                res = requests.post(f"{STEX_BASE_URL}/getnum", json={"rid": query}, headers=headers, timeout=10)
                                resp_data = res.json()
                                if resp_data.get("meta", {}).get("code") == 200 and resp_data.get("data"):
                                    num_str = str(resp_data["data"].get("no_plus_number", "")).replace("+", "")
                                    if not num_str: num_str = str(resp_data["data"].get("national_number", ""))
                                    fetched_nums.append(num_str)
                                    stex_assigned_numbers[num_str] = chat_id 
                                    api_found = True
                                    total_assigned_stats += 1
                                    break
                            except: continue
                        
                # ZebraSMS number allocation
                if len(fetched_nums) < req_count and (is_zebrasms_allowed or is_zebrasms_req):
                    for api_key in bot_settings.get("zebrasms_keys", []):
                        if len(fetched_nums) >= req_count: break
                        try:
                            headers = {"MAuth": api_key}
                            response = requests.post(f"{ZEBRASMS_BASE_URL}/publicapi/getnum",
                                                     json={"range": query}, headers=headers, timeout=12)
                            payload = response.json()
                            rows = (payload.get("data") or {}).get("rows", [])
                            number = rows[0].get("number", "") if rows else ""
                            if payload.get("meta", {}).get("code") == 0 and number:
                                num = normalize_provider_number(number, provider_country("zebrasms", service_from_cb, query))
                                if num:
                                    fetched_nums.append(num)
                                    zebrasms_assigned_numbers[num] = chat_id
                                    assigned_number_rates[num] = resolve_manual_service_rate("zebrasms", service_from_cb, query)
                                    total_assigned_stats += 1
                                    api_found = True
                                    is_zebrasms_req = True
                        except Exception as exc:
                            print(f"ZebraSMS allocation error: {exc}")

                # YesMS number allocation
                if len(fetched_nums) < req_count and (is_yesms_allowed or is_yesms_req):
                    for api_key in bot_settings.get("yesms_keys", []):
                        if len(fetched_nums) >= req_count: break
                        try:
                            headers = {"authkey": api_key, "Content-Type": "application/json"}
                            response = requests.post(f"{YESMS_BASE_URL}/allocate_number",
                                                     json={"range_id": query}, headers=headers, timeout=12)
                            payload = response.json()
                            obj = payload.get("data") or {}
                            number = obj.get("full_number") or obj.get("national_number") if isinstance(obj, dict) else ""
                            if payload.get("success") and number:
                                num = normalize_provider_number(number, provider_country("yesms", service_from_cb, query))
                                if num:
                                    fetched_nums.append(num)
                                    yesms_assigned_numbers[num] = chat_id
                                    assigned_number_rates[num] = resolve_manual_service_rate("yesms", service_from_cb, query)
                                    total_assigned_stats += 1
                                    api_found = True
                                    is_yesms_req = True
                        except Exception as exc:
                            print(f"YesMS allocation error: {exc}")

                if len(fetched_nums) < req_count and is_slvn_req:
                    slvn_keys = bot_settings.get("slvn_keys", [])
                    for api_key in slvn_keys:
                        if len(fetched_nums) >= req_count:
                            break
                        try:
                            service_name = service_from_cb or "ANY"
                            country_meta = {}
                            for meta_key, meta_value in bot_settings.get("slvn_country_meta", {}).items():
                                meta_parts = meta_key.split("|", 2)
                                if len(meta_parts) == 3 and meta_parts[0].upper() == service_name.upper() and meta_parts[2] == query:
                                    country_meta = meta_value
                                    break
                            rent_body = {"service": service_name, "tag": query}
                            if country_meta.get("countryCode"):
                                rent_body["countryCode"] = country_meta["countryCode"]
                            payload = slvn_api_request(api_key, "POST", "/rent", json=rent_body)
                            obj = payload.get("data") or {}
                            number = str(obj.get("phoneNumber") or "").strip()
                            rental_id = str(obj.get("rentalId") or "").strip()
                            if number and rental_id:
                                clean_number = re.sub(r"\D", "", number)
                                fetched_nums.append(clean_number)
                                slvn_assigned_numbers[clean_number] = chat_id
                                slvn_rental_map[rental_id] = clean_number
                                assigned_number_rates[clean_number] = resolve_manual_service_rate("slvn", service_from_cb, query)
                                total_assigned_stats += 1
                                api_found = True
                        except Exception as exc:
                            print(f"SLVN number allocation error: {exc}")

                if not api_found:
                    answer_callback(call["id"], "❌ Number out of stock!", show_alert=True)
                    delete_message(chat_id, wait_msg_id)
                    return
                save_db()
            else:
                random.shuffle(found_indices)
                for b_id, idx in found_indices:
                    if len(fetched_nums) >= bot_settings.get("num_req", 1): break
                    n_obj = number_batches[b_id]["numbers"][idx]
                    num_str = n_obj["num"]
                    fetched_nums.append(num_str)
                    
                    # 🌟 Save File Specific Rate
                    assigned_number_rates[num_str.replace("+", "")] = float(number_batches[b_id].get("rate", bot_settings.get("otp_reward", 0.0)))
                    
                    n_obj["shares"] += 1
                    n_obj["used_by"].append(chat_id)
                    total_assigned_stats += 1
                    if n_obj["shares"] >= bot_settings.get("num_share", 1):
                        n_obj["to_remove"] = True
                        used_numbers_list.append(num_str)
                for b_id in number_batches:
                    number_batches[b_id]["numbers"] = [n for n in number_batches[b_id]["numbers"] if not n.get("to_remove")]
                save_db()
                
            kb = []
            if service_from_cb:
                app_full_name, _ = get_service_info_html(service_from_cb)
                emoji_id_srv = "5337302974806922068"
                for app_key, app_data in bot_settings.get("premium_apps", {}).items():
                    if service_from_cb.upper() == app_key or service_from_cb.upper() in app_key or app_key in service_from_cb.upper():
                        if "id" in app_data: emoji_id_srv = app_data["id"]; break
                kb.append([{"text": f"{app_full_name}", "icon_custom_emoji_id": emoji_id_srv, "callback_data": "ignore", "style": "primary"}])

            flags_db = bot_settings.get("premium_flags", {})
            country_emoji_html = ""
            c_name = "Unknown"
            hide_cc = user_active_sessions.get(chat_id, {}).get("hide_cc", False)
            for num in fetched_nums:
                country_emoji_html = ""
                c_name = "Unknown"
                char_flag, iso = get_flag_and_code(num)
                clean_num_for_cc = str(num).replace("+", "").replace(" ", "")
                code_prefix = ""
                sorted_codes = sorted(bot_settings.get("premium_flags", {}).keys(), key=len, reverse=True)
                for code in sorted_codes:
                    if clean_num_for_cc.startswith(code):
                        code_prefix = code
                        break

                display_num_full = f"+{num}" if not str(num).startswith("+") else str(num)
                if hide_cc and code_prefix:
                    display_num = clean_num_for_cc[len(code_prefix):]
                else:
                    display_num = display_num_full

                flag_emoji_id = "5780471598922337683"
                for flag_code, flag_data in flags_db.items():
                    if iso == flag_data.get("iso"):
                        if "id" in flag_data: 
                            flag_emoji_id = flag_data["id"]
                            country_emoji_html = f'<tg-emoji emoji-id="{flag_emoji_id}">{flag_data["char"]}</tg-emoji>'
                        c_name = flag_data.get("name", iso).split(",")[0].split("(")[0].strip()
                        break
                if not country_emoji_html: country_emoji_html = char_flag; c_name = iso
                kb.append([{"text": f"{display_num}", "icon_custom_emoji_id": flag_emoji_id, "copy_text": {"text": display_num}, "style": "success"}])
            
            vtx_ext = "_vtx" if is_voltx_req else "_znx" if is_zenex_req else "_zbs" if is_zebrasms_req else "_ysm" if is_yesms_req else "_slv" if is_slvn_req else ""
            srv_ext = f"_{service_from_cb}" if service_from_cb else ""
            
            cc_text = "Add CC" if hide_cc else "Remove CC"
            cc_icon = "5420323438508155202" if hide_cc else "6264989883241076562"
            cc_action = "tog_cc_show" if hide_cc else "tog_cc_hide"
            
            if service_from_cb:
                kb.append([
                    {"text": cc_text, "icon_custom_emoji_id": cc_icon, "callback_data": cc_action, "style": "primary"},
                    {"text": "Change Number", "icon_custom_emoji_id": "5465368548702446780", "callback_data": f"c_n_s_{query}{srv_ext}{vtx_ext}", "style": "danger"}
                ])
                kb.append([
                    {"text": "Change Country", "icon_custom_emoji_id": "5305517382138112561", "callback_data": f"g_s_{service_from_cb}", "style": "danger"},
                    {"text": "OTP Group", "icon_custom_emoji_id": "5190447043545438788", "url": bot_settings["otp_link"], "style": "primary"}
                ])
            else:
                kb.append([
                    {"text": cc_text, "icon_custom_emoji_id": cc_icon, "callback_data": cc_action, "style": "primary"},
                    {"text": "Change Number", "icon_custom_emoji_id": "5465368548702446780", "callback_data": f"c_n_s_{query}{srv_ext}{vtx_ext}", "style": "danger"}
                ])
                kb.append([{"text": "OTP Group", "icon_custom_emoji_id": "5190447043545438788", "url": bot_settings["otp_link"], "style": "primary"}])
            
            c_btns = bot_settings["custom_messages"].get("search_number", {}).get("buttons", [])
            for c_b in c_btns: 
                b_copy = c_b.copy()
                if "style" not in b_copy: b_copy["style"] = "primary"
                kb.append([b_copy])
            
            srv_name = service_from_cb if service_from_cb else "Search Number"
            app_full_name, prem_app_html = get_service_info_html(srv_name)
            
            text_numbers = render_body_text(f"{prem_app_html} <b>{app_full_name.title()} :</b> {country_emoji_html} <b>{c_name.upper()}</b>\n<tg-emoji emoji-id=\"5350710934992069206\">⭕</tg-emoji> <b><i>Wait Here Your OTP Coming Soon</i></b> <tg-emoji emoji-id=\"6032629094510760660\">🔔</tg-emoji>")
            edit_message(chat_id, wait_msg_id, text_numbers, reply_markup={"inline_keyboard": kb})
            user_active_sessions[chat_id] = {"msg_id": wait_msg_id, "nums": fetched_nums, "hide_cc": hide_cc}
            return

        # যদি আপলোড করা বা সার্ভিস থেকে আসে
        parts = data.split("_")
        service = parts[2]
        country = parts[3]

        available_indices = []
        # Check Local Stock First
        for b_id, b_data in number_batches.items():
            if b_data["service"] == service and b_data["country"] == country:
                for idx, n_obj in enumerate(b_data["numbers"]):
                    if chat_id not in n_obj.get("used_by", []):
                        available_indices.append((b_id, idx))

        # IF NO LOCAL STOCK, Check StexSMS, Voltx & Zenex Services
        if not available_indices:
            stex_srv_data = bot_settings.get("stex_services", {}).get(service, {}).get(country, [])
            voltx_srv_data = bot_settings.get("voltx_services", {}).get(service, {}).get(country, [])
            zenex_srv_data = bot_settings.get("zenex_services", {}).get(service, {}).get(country, [])
            zebrasms_srv_data = bot_settings.get("zebrasms_services", {}).get(service, {}).get(country, [])
            yesms_srv_data = bot_settings.get("yesms_services", {}).get(service, {}).get(country, [])
            slvn_srv_data = bot_settings.get("slvn_services", {}).get(service, {}).get(country, [])
            
            target_range = None
            is_voltx = False
            is_zenex = False
            is_zebrasms = False
            is_yesms = False
            is_slvn = False
            
            all_available_ranges = []
            if stex_srv_data:
                for r in stex_srv_data: all_available_ranges.append((r, "stex"))
            if voltx_srv_data:
                for r in voltx_srv_data: all_available_ranges.append((r, "voltx"))
            if zenex_srv_data:
                for r in zenex_srv_data: all_available_ranges.append((r, "zenex"))
            if zebrasms_srv_data:
                for r in zebrasms_srv_data: all_available_ranges.append((r, "zebrasms"))
            if yesms_srv_data:
                for r in yesms_srv_data: all_available_ranges.append((r, "yesms"))
            if slvn_srv_data:
                for r in slvn_srv_data: all_available_ranges.append((r, "slvn"))
                
            if all_available_ranges:
                current_time = time.time()
                range_hits = {}
                
                for r, p_type in all_available_ranges:
                    clean_r = str(r).replace("X", "").replace("x", "")
                    # গত ১০ মিনিটের ট্রাফিক (৬০০ সেকেন্ড) থেকে এই রেঞ্জের হিট কাউন্ট বের করা
                    hits = sum(1 for t in recent_traffic if t.get("service", "").upper() == service.upper() and t.get("real_range", "").replace("X", "").replace("x", "") == clean_r and current_time - t.get("time", 0) <= 600)
                    range_hits[(r, p_type)] = hits
                
                # সবচেয়ে বেশি হিট হওয়া (হাইয়েস্ট ট্রাফিক) রেঞ্জটি সর্ট করে বের করা
                sorted_ranges = sorted(range_hits.items(), key=lambda x: x[1], reverse=True)
                best_range_tuple = sorted_ranges[0][0]
                
                target_range = best_range_tuple[0]
                if best_range_tuple[1] == "voltx": is_voltx = True
                elif best_range_tuple[1] == "zenex": is_zenex = True
                elif best_range_tuple[1] == "zebrasms": is_zebrasms = True
                elif best_range_tuple[1] == "yesms": is_yesms = True
                elif best_range_tuple[1] == "slvn": is_slvn = True
                
            if target_range:
                user_cooldowns[chat_id] = 0
                vtx_flag = "_vtx" if is_voltx else "_znx" if is_zenex else "_zbs" if is_zebrasms else "_ysm" if is_yesms else "_slv" if is_slvn else ""
                handle_callback({"message": call["message"], "data": f"c_n_s_{target_range}_{service}{vtx_flag}", "id": call["id"]})
                return
            else:
                answer_callback(call["id"], "❌ Number out of stock or range missing!", show_alert=True)
                if data.startswith("c_n_"): delete_message(chat_id, msg_id)
                return

        random.shuffle(available_indices)
        
        fetched_nums = []
        for b_id, idx in available_indices:
            if len(fetched_nums) >= bot_settings["num_req"]: break
            n_obj = number_batches[b_id]["numbers"][idx]
            
            fetched_nums.append(n_obj["num"])
            
            # 🌟 Save File Specific Rate
            assigned_number_rates[n_obj["num"].replace("+", "")] = float(number_batches[b_id].get("rate", bot_settings.get("otp_reward", 0.0)))
            
            n_obj["shares"] += 1
            n_obj["used_by"].append(chat_id)
            total_assigned_stats += 1
            
            if n_obj["shares"] >= bot_settings.get("num_share", 1):
                n_obj["to_remove"] = True
                used_numbers_list.append(n_obj["num"])

        for b_id in number_batches:
            number_batches[b_id]["numbers"] = [n for n in number_batches[b_id]["numbers"] if not n.get("to_remove")]
        save_db()

        if not fetched_nums:
            answer_callback(call["id"], "❌ You have already taken all numbers or stock is empty!", show_alert=True)
            if data.startswith("c_n_"): delete_message(chat_id, msg_id)
            return

        app_full_name, _ = get_service_info_html(service)
        emoji_id = "5337302974806922068"
        apps_db = bot_settings.get("premium_apps", {})
        for app_key, app_data in apps_db.items():
            if service.upper() == app_key or service.upper() in app_key or app_key in service.upper():
                if "id" in app_data:
                    emoji_id = app_data["id"]
                    break
        kb = [[{"text": f"{app_full_name}", "icon_custom_emoji_id": emoji_id, "callback_data": "ignore", "style": "primary"}]]
        
        flags_db = bot_settings.get("premium_flags", {})
        country_emoji_html = ""
        c_name = "Unknown"
        hide_cc = user_active_sessions.get(chat_id, {}).get("hide_cc", False)
        for num in fetched_nums:
            char_flag, iso = get_flag_and_code(num)
            clean_num_for_cc = str(num).replace("+", "").replace(" ", "")
            code_prefix = ""
            sorted_codes = sorted(bot_settings.get("premium_flags", {}).keys(), key=len, reverse=True)
            for code in sorted_codes:
                if clean_num_for_cc.startswith(code):
                    code_prefix = code
                    break

            display_num_full = f"+{num}" if not num.startswith("+") else num
            if hide_cc and code_prefix:
                display_num = clean_num_for_cc[len(code_prefix):]
            else:
                display_num = display_num_full
            
            flag_emoji_id = "5780471598922337683" # Default Flag
            for flag_code, flag_data in flags_db.items():
                if iso == flag_data.get("iso"):
                    if "id" in flag_data: 
                        flag_emoji_id = flag_data["id"]
                        country_emoji_html = f'<tg-emoji emoji-id="{flag_emoji_id}">{flag_data["char"]}</tg-emoji>'
                    c_name = flag_data.get("name", iso).split(",")[0].split("(")[0].strip()
                    break
            
            if not country_emoji_html: country_emoji_html = char_flag; c_name = iso
            kb.append([{"text": f"{display_num}", "icon_custom_emoji_id": flag_emoji_id, "copy_text": {"text": display_num}, "style": "success"}])
            
        cc_text = "Add CC" if hide_cc else "Remove CC"
        cc_icon = "5420323438508155202" if hide_cc else "6264989883241076562"
        cc_action = "tog_cc_show" if hide_cc else "tog_cc_hide"
            
        kb.append([
            {"text": cc_text, "icon_custom_emoji_id": cc_icon, "callback_data": cc_action, "style": "primary"},
            {"text": "Change Number", "icon_custom_emoji_id": "5465368548702446780", "callback_data": f"c_n_{service}_{country}", "style": "danger"}
        ])
        kb.append([
            {"text": "Change Country", "icon_custom_emoji_id": "5305517382138112561", "callback_data": f"g_s_{service}", "style": "danger"},
            {"text": "OTP Group", "icon_custom_emoji_id": "5190447043545438788", "url": bot_settings["otp_link"], "style": "primary"}
        ])
                   
        c_btns = bot_settings["custom_messages"].get("get_number", {}).get("buttons", [])
        for c_b in c_btns: 
            b_copy = c_b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])
        
        app_full_name, prem_app_html = get_service_info_html(service)
        text_numbers = render_body_text(f"{prem_app_html} <b>{app_full_name.title()} :</b> {country_emoji_html} <b>{c_name.upper()}</b>\n<tg-emoji emoji-id=\"5350710934992069206\">⭕</tg-emoji> <b><i>Wait Here Your OTP Coming Soon</i></b> <tg-emoji emoji-id=\"6032629094510760660\">🔔</tg-emoji>")
        
        # সবসময় মেসেজ ইডিট করবে (Change Number করলেও নতুন মেসেজ আসবে না)
        try:
            edit_message(chat_id, msg_id, text_numbers, reply_markup={"inline_keyboard": kb})
            user_active_sessions[chat_id] = {"msg_id": msg_id, "nums": fetched_nums, "service": service, "hide_cc": hide_cc}
        except:
            # যদি মেসেজ ইডিট করা সম্ভব না হয় (যেমন অনেক আগের মেসেজ), তবে নতুন মেসেজ দিবে
            msg_res = send_message(chat_id, text_numbers, reply_markup={"inline_keyboard": kb})
            if msg_res and "result" in msg_res:
                user_active_sessions[chat_id] = {"msg_id": msg_res["result"]["message_id"], "nums": fetched_nums, "service": service, "hide_cc": hide_cc}

    elif data.startswith("wapp_") or data.startswith("wrej_"):
        # অ্যাডমিন চেক (User ID চেক করতে হবে)
        user_id_clicked = call["from"]["id"]
        if not is_admin(user_id_clicked):
            answer_callback(call["id"], "🚫 Only Bot Admins can process withdrawals!", show_alert=True)
            return
            
        action = "APPROVE" if data.startswith("wapp_") else "REJECT"
        req_id = data.replace("wapp_", "").replace("wrej_", "")
        
        if req_id in pending_withdrawals:
            req_data = pending_withdrawals[req_id]
            u_id, amt = req_data["user_id"], req_data["amount"]
            num = req_data["number"]
            full_name = req_data.get("full_name", u_id)
            
            if action == "APPROVE" and len(num) >= 7:
                masked_num = f"{num[:4]}•••{num[-3:]}"
            else:
                masked_num = num
            
            status_text = "APPROVED" if action == "APPROVE" else "REJECTED"
            emoji_icon_id = "5352694861990501856" if action == "APPROVE" else "5420130255174145507"
            new_text = f"🎙 <b>WITHDRAWAL {status_text}</b>\n\n👤 <b>USER:</b> <a href='tg://user?id={u_id}'>{full_name}</a>\n💳 <b>WITHDRAWAL:</b> {amt} TK\n🍏 <b>NUMBER:</b> <code>{masked_num}</code>\n🏦 <b>METHOD:</b> {req_data['method']}\n\n🧾 <b>REQ ID:</b> {req_id}\n👨‍⚖️ <b>PROCESSED BY ADMIN</b>"
            
            kb = {"inline_keyboard": [[{"text": status_text, "icon_custom_emoji_id": emoji_icon_id, "callback_data": "ignore", "style": "success" if action == "APPROVE" else "danger"}]]}
            edit_message(chat_id, msg_id, render_body_text(new_text), reply_markup=kb)
            
            if action == "REJECT":
                update_balance(u_id, amt) 
                send_message(u_id, render_body_text(f"❌ Your {amt} TK withdrawal request was rejected. Balance refunded."))
            else:
                send_message(u_id, render_body_text(f"{PEM['ok']} Your {amt} TK withdrawal request has been paid successfully!"))
            
            if db:
                try: db.collection('withdrawals').document(req_id).update({"status": "approved" if action == "APPROVE" else "rejected"})
                except: pass
                
            del pending_withdrawals[req_id]
        else:
            answer_callback(call["id"], "❌ Request already processed!", show_alert=True)

# ==========================================
# Polling Loop
# ==========================================
def poll_otp_with_status(number_id, num_str, owner_id, api_key):
    headers = {"X-API-Key": api_key}
    for _ in range(150): # 150 * 4 seconds = 10 Minutes Polling
        try:
            res = requests.get(f"{STEX_BASE_URL}/api/v1/numbers/{number_id}/sms", headers=headers, timeout=10)
            data = res.json()
            if data.get("success") and data.get("otp"):
                otp = str(data["otp"])
                msg_text = data.get("message", f"Your code is {otp}")
                
                # 🌟 সম্পূর্ণ মেসেজ থেকে ড্যাশসহ বা বড় OTP খোঁজার ফিক্স
                extracted_otp = extract_otp_code(msg_text)
                if extracted_otp and len(extracted_otp) > len(otp):
                    otp = extracted_otp
                    
                # 🌟 সম্পূর্ণ মেসেজ থেকে সার্ভিস/অ্যাপ চেনার ফিক্স
                app_name = data.get("service", "StexSMS Service")
                detected_app = detect_service(msg_text)
                if detected_app:
                    app_name = detected_app
                
                unique_id = f"POLL_{number_id}_{otp}"
                if unique_id not in processed_otps:
                    processed_otps.add(unique_id)
                    
                    char, iso = get_flag_and_code(num_str)
                    app_full_name, prem_app_html = get_service_info_html(app_name, msg_text, num=num_str)
                    
                    global recent_traffic
                    current_time = time.time()
                    recent_traffic = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                    recent_traffic.append({"service": app_full_name, "iso": iso, "flag": char, "number": num_str, "time": current_time})
                    save_local_db()
                    
                    display_num = f"+{num_str}" if not str(num_str).startswith("+") else str(num_str)
                    display_num = f"+{num_str}" if not str(num_str).startswith("+") else str(num_str)
                    reward = float(assigned_number_rates.get(num_str, bot_settings.get("otp_reward", 0.0)))
                    if reward > 0:
                        update_balance(owner_id, reward)
                        
                    u_data = get_user(owner_id)
                    current_bal = u_data.get('balance', 0.0)
                    
                    inbox_msg = build_inbox_otp_msg(display_num, otp, msg_text, reward, current_bal, prem_app_html, app_full_name)
                    
                    inbox_kb = [[{"text": f"{otp}", "copy_text": {"text": otp}, "style": "success"}]]
                    
                    # 🌟 FAST DELIVERY: Threading for user inbox
                    threading.Thread(target=send_message, args=(owner_id, inbox_msg), kwargs={"reply_markup": {"inline_keyboard": inbox_kb}}).start()
                    
                    add_otp_count(owner_id)
                    
                    # 🌟 Group Delivery (After Bot Inbox)
                    threading.Thread(target=send_otp_to_group, args=(num_str, otp, msg_text, app_name)).start()
                break
        except: pass
        time.sleep(4)

def stex_console_listener():
    global recent_traffic, bot_settings
    seen_console_hits = set()
    last_auto_update = time.time()
    
    while True:
        try:
            stex_keys = bot_settings.get("stex_keys", [])
            if stex_keys:
                api_key = stex_keys[0]
                headers = {"mauthapi": api_key}
                res = requests.get(f"{STEX_BASE_URL}/console", headers=headers, timeout=10)
                data = res.json()
                
                if data.get("meta", {}).get("code") == 200 and data.get("data", {}).get("hits"):
                    current_time = time.time()
                    new_hits = False
                    
                    for hit in data["data"]["hits"]:
                        range_str = str(hit.get("range", "")).replace("X", "").replace("x", "").strip()
                        # ৩, ৪ বা ৫ এর কম ডিজিটের যেকোনো ফাউ রেঞ্জ বা কান্ট্রি কোড শক্তভাবে ব্লক
                        if len(range_str) < 5 or not range_str.isdigit():
                            continue
                        range_str = range_str[:5]
                        sid = str(hit.get("sid", "Unknown"))
                        msg = str(hit.get("message", ""))
                        hit_time = hit.get("time", current_time * 1000) / 1000.0
                        
                        unique_hit = f"STEX_{range_str}_{sid}_{hit.get('time', 0)}"
                        if unique_hit not in seen_console_hits and range_str:
                            seen_console_hits.add(unique_hit)
                            if len(seen_console_hits) > 2000: seen_console_hits.clear()
                            
                            char, iso = get_flag_and_code(range_str)
                            app_full_name, _ = get_service_info_html(sid, msg)
                            
                            recent_traffic.append({
                                "service": app_full_name,
                                "iso": iso,
                                "flag": char,
                                "number": f"{range_str}XXX", 
                                "time": hit_time,
                                "real_range": range_str
                            })
                            new_hits = True
                            
                    if new_hits:
                        recent_traffic = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                        save_local_db()
                        
                    # 🌟 Auto ADD and DELETE logic for Stex every 2 minutes
                    if bot_settings.get("stex_auto", False) and current_time - last_auto_update > 120:
                        last_auto_update = current_time
                        changed = False
                        
                        if "stex_services" not in bot_settings: bot_settings["stex_services"] = {}
                        if "search_countries" not in bot_settings: bot_settings["search_countries"] = []
                        
                        srv_counts = Counter(t["service"].upper() for t in recent_traffic if "real_range" in t)
                        
                        for srv in srv_counts.keys():
                            if srv in bot_settings.get("banned_services", []):
                                continue
                            if srv not in bot_settings["stex_services"]:
                                bot_settings["stex_services"][srv] = {}
                                
                            iso_counts = Counter(t["iso"] for t in recent_traffic if t.get("service", "").upper() == srv and "real_range" in t)
                            
                            for iso in iso_counts.keys():
                                full_country_name = get_flag_info_html(iso, return_full_name=True).title()
                                if full_country_name not in bot_settings["stex_services"][srv]:
                                    bot_settings["stex_services"][srv][full_country_name] = []
                                    changed = True
                                    
                                rng_counts = Counter(t["real_range"] for t in recent_traffic if t.get("service", "").upper() == srv and t.get("iso") == iso and "real_range" in t)
                                
                                for rng in rng_counts.keys():
                                    clean_rng = str(rng).replace("X", "").replace("x", "").strip()
                                    if len(clean_rng) < 5 or not clean_rng.isdigit():
                                        continue
                                        
                                    if clean_rng not in bot_settings["stex_services"][srv][full_country_name]:
                                        bot_settings["stex_services"][srv][full_country_name].append(clean_rng)
                                        changed = True
                                        
                                    country_code = rng[:3]
                                    if country_code not in bot_settings["search_countries"]:
                                        bot_settings["search_countries"].append(country_code)
                                        changed = True

                        services_to_remove = []
                        for srv, countries in list(bot_settings["stex_services"].items()):
                            srv_hit = sum(1 for t in recent_traffic if t.get("service", "").upper() == srv.upper() and "real_range" in t and current_time - t.get("time", 0) <= 900)
                            if srv_hit < 1:
                                services_to_remove.append(srv)
                                continue
                            
                            countries_to_remove = []
                            for country, ranges in list(countries.items()):
                                c_hit = sum(1 for t in recent_traffic if t.get("service", "").upper() == srv.upper() and get_flag_info_html(t.get("iso"), return_full_name=True).title() == country and "real_range" in t and current_time - t.get("time", 0) <= 900)
                                if c_hit < 1:
                                    countries_to_remove.append(country)
                                    continue
                                
                                ranges_to_remove = []
                                for rng in ranges:
                                    r_hit = sum(1 for t in recent_traffic if t.get("service", "").upper() == srv.upper() and t.get("real_range") == rng and current_time - t.get("time", 0) <= 900)
                                    if r_hit < 1: 
                                        ranges_to_remove.append(rng)
                                
                                for r in ranges_to_remove:
                                    ranges.remove(r)
                                    changed = True
                                    
                            for c in countries_to_remove:
                                del bot_settings["stex_services"][srv][c]
                                changed = True
                                
                        for s in services_to_remove:
                            del bot_settings["stex_services"][s]
                            changed = True
                            
                        if changed:
                            save_db()
                            
        except Exception as e:
            pass
        time.sleep(10)

def voltx_console_listener():
    global recent_traffic, bot_settings
    seen_console_hits = set()
    last_auto_update = time.time()
    vtx_console_session = requests.Session() # 🔥 Strong System: Live traffic দ্রুত ধরবে!
    
    while True:
        try:
            if not bot_settings.get("voltx_on", True):
                time.sleep(5)
                continue
            voltx_keys = bot_settings.get("voltx_keys", [])
            if voltx_keys:
                api_key = voltx_keys[0]
                headers = {"mauthapi": api_key}
                res = vtx_console_session.get(f"{VOLTX_BASE_URL}/console", headers=headers, timeout=10)
                data = res.json()
                
                if data.get("meta", {}).get("code") == 200 and data.get("data", {}).get("hits"):
                    current_time = time.time()
                    new_hits = False
                    
                    for hit in data["data"]["hits"]:
                        range_str = str(hit.get("range", "")).replace("X", "").replace("x", "").strip()
                        # ৩, ৪ বা ৫ এর কম ডিজিটের যেকোনো ফাউ রেঞ্জ শক্তভাবে ব্লক
                        if len(range_str) < 5 or not range_str.isdigit():
                            continue
                        range_str = range_str[:5]
                        sid = str(hit.get("sid", "Unknown"))
                        msg = str(hit.get("message", ""))
                        hit_time = hit.get("time", current_time * 1000) / 1000.0
                        
                        unique_hit = f"{range_str}_{sid}_{hit.get('time', 0)}"
                        if unique_hit not in seen_console_hits and range_str:
                            seen_console_hits.add(unique_hit)
                            if len(seen_console_hits) > 2000: seen_console_hits.clear()
                            
                            char, iso = get_flag_and_code(range_str)
                            app_full_name, _ = get_service_info_html(sid, msg)
                            
                            recent_traffic.append({
                                "service": app_full_name,
                                "iso": iso,
                                "flag": char,
                                "number": f"{range_str}XXX", 
                                "time": hit_time,
                                "real_range": range_str
                            })
                            new_hits = True
                            
                    if new_hits:
                        recent_traffic = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                        save_local_db()
                        
                    # 🌟 Auto ADD and DELETE logic every 2 minutes (120 seconds)
                    if bot_settings.get("voltx_auto", False) and current_time - last_auto_update > 120:
                        last_auto_update = current_time
                        changed = False
                        
                        if "voltx_services" not in bot_settings: bot_settings["voltx_services"] = {}
                        if "voltx_search_countries" not in bot_settings: bot_settings["voltx_search_countries"] = []
                        
                        # --- ১. Auto ADD Logic ---
                        srv_counts = Counter(t["service"].upper() for t in recent_traffic if "real_range" in t)
                        # --- ১. Auto ADD Logic ---
                        srv_counts = Counter(t["service"].upper() for t in recent_traffic if "real_range" in t)
                        
                        for srv in srv_counts.keys():
                            if srv in bot_settings.get("banned_services", []):
                                continue
                            if srv not in bot_settings["voltx_services"]:
                                bot_settings["voltx_services"][srv] = {}
                                changed = True
                                
                            iso_counts = Counter(t["iso"] for t in recent_traffic if t.get("service", "").upper() == srv and "real_range" in t)
                            
                            for iso in iso_counts.keys():
                                full_country_name = get_flag_info_html(iso, return_full_name=True).title()
                                if full_country_name not in bot_settings["voltx_services"][srv]:
                                    bot_settings["voltx_services"][srv][full_country_name] = []
                                    changed = True
                                    
                                rng_counts = Counter(t["real_range"] for t in recent_traffic if t.get("service", "").upper() == srv and t.get("iso") == iso and "real_range" in t)
                                
                                for rng in rng_counts.keys():
                                    clean_rng = str(rng).replace("X", "").replace("x", "").strip()
                                    if len(clean_rng) < 5 or not clean_rng.isdigit():
                                        continue
                                        
                                    if clean_rng not in bot_settings["voltx_services"][srv][full_country_name]:
                                        bot_settings["voltx_services"][srv][full_country_name].append(clean_rng)
                                        changed = True
                                        
                                    # 🌟 শুধুমাত্র ৩ ডিজিট কান্ট্রি কোড অ্যাড করবে
                                    country_code = rng[:3]
                                    if country_code not in bot_settings["voltx_search_countries"]:
                                        bot_settings["voltx_search_countries"].append(country_code)
                                        changed = True

                        # --- ২. Auto DELETE Logic (15 Mins / 900 Seconds) ---
                        services_to_remove = []
                        for srv, countries in list(bot_settings["voltx_services"].items()):
                            srv_hit = sum(1 for t in recent_traffic if t.get("service", "").upper() == srv.upper() and "real_range" in t and current_time - t.get("time", 0) <= 900)
                            if srv_hit < 1:
                                services_to_remove.append(srv)
                                continue
                            
                            countries_to_remove = []
                            for country, ranges in list(countries.items()):
                                c_hit = sum(1 for t in recent_traffic if t.get("service", "").upper() == srv.upper() and get_flag_info_html(t.get("iso"), return_full_name=True).title() == country and "real_range" in t and current_time - t.get("time", 0) <= 900)
                                if c_hit < 1:
                                    countries_to_remove.append(country)
                                    continue
                                
                                ranges_to_remove = []
                                for rng in ranges:
                                    r_hit = sum(1 for t in recent_traffic if t.get("service", "").upper() == srv.upper() and t.get("real_range") == rng and current_time - t.get("time", 0) <= 900)
                                    if r_hit < 1: 
                                        ranges_to_remove.append(rng)
                                
                                for r in ranges_to_remove:
                                    ranges.remove(r)
                                    changed = True
                                    
                            for c in countries_to_remove:
                                del bot_settings["voltx_services"][srv][c]
                                changed = True
                                
                        for s in services_to_remove:
                            del bot_settings["voltx_services"][s]
                            changed = True
                            
                        if changed:
                            save_db()
                            
        except Exception as e:
            pass
        time.sleep(10)

def voltx_sms_listener():
    global processed_otps, recent_traffic, voltx_assigned_numbers
    vtx_session = requests.Session() # 🔥 Strong System: Connection open রাখবে, OTP ফাস্ট আসবে!
    while True:
        try:
            voltx_keys = bot_settings.get("voltx_keys", [])
            for api_key in voltx_keys:
                try:
                    headers = {"mauthapi": api_key}
                    res = vtx_session.get(f"{VOLTX_BASE_URL}/success-otp", headers=headers, timeout=10)
                    resp_data = res.json()
                    
                    if resp_data.get("meta", {}).get("code") == 200 and "data" in resp_data and "otps" in resp_data["data"]:
                        for item in resp_data["data"]["otps"]:
                            num = str(item.get("number", "")).replace("+", "")
                            msg_text = str(item.get("message", ""))
                            otp = extract_otp_code(msg_text) or "CODE"
                            otp_id = str(item.get("otp_id", otp))
                            
                            app_name = "Voltx Service"
                            detected_app = detect_service(msg_text)
                            if detected_app: app_name = detected_app
                                
                            unique_id = f"VOLTX_{num}_{otp_id}"
                            
                            if unique_id not in processed_otps and num:
                                processed_otps.add(unique_id)
                                if len(processed_otps) > 5000: processed_otps.clear()
                                
                                char, iso = get_flag_and_code(num)
                                app_full_name, prem_app_html = get_service_info_html(app_name, msg_text, num=num)
                                current_time = time.time()
                                
                                recent_traffic = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                                recent_traffic.append({"service": app_full_name, "iso": iso, "flag": char, "number": num, "time": current_time})
                                save_local_db()
                                
                                owner_id = None
                                clean_api_num = str(num).replace("+", "").replace(" ", "").replace("-", "").strip()
                                
                                for uid, session_data in list(user_active_sessions.items()):
                                    for act_num in session_data.get("nums", []):
                                        act_clean = str(act_num).replace("+", "").replace(" ", "").replace("-", "").strip()
                                        if act_clean == clean_api_num or (len(act_clean) >= 8 and act_clean.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(act_clean[-8:])):
                                            owner_id = uid
                                            break
                                    if owner_id: break
                                    
                                if not owner_id:
                                    for vtx_n, n_owner in voltx_assigned_numbers.items():
                                        clean_vtx = str(vtx_n).replace("+", "").replace(" ", "").replace("-", "").strip()
                                        if clean_vtx == clean_api_num or (len(clean_vtx) >= 8 and clean_vtx.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(clean_vtx[-8:])):
                                            owner_id = n_owner
                                            break
                                        
                                if owner_id:
                                    reward = float(assigned_number_rates.get(num, bot_settings.get("otp_reward", 0.0)))
                                    if reward > 0:
                                        update_balance(owner_id, reward)
                                        
                                    u_data = get_user(owner_id)
                                    current_bal = u_data.get('balance', 0.0)
                                    
                                    display_num = f"+{num}" if not str(num).startswith("+") else str(num)
                                    inbox_msg = build_inbox_otp_msg(display_num, otp, msg_text, reward, current_bal, prem_app_html, app_full_name)
                                    
                                    inbox_kb = [[{"text": f"{otp}", "copy_text": {"text": otp}, "style": "success"}]]
                                    
                                    # 🌟 FAST DELIVERY: Threading for user inbox
                                    threading.Thread(target=send_message, args=(owner_id, inbox_msg), kwargs={"reply_markup": {"inline_keyboard": inbox_kb}}).start()
                                    
                                    add_otp_count(owner_id)

                                deliver_otp_to_bulk_owners(num, otp, msg_text, prem_app_html, app_full_name, exclude=owner_id)
                                # 🌟 Group Delivery (After Bot Inbox)
                                threading.Thread(target=send_otp_to_group, args=(num, otp, msg_text, app_name)).start()
                except: pass
        except: pass
        time.sleep(5)


def _provider_sms_delivery(provider_name, num, msg_text, otp, assigned_map):
    """Common delivery path for ZebraSMS/YesMS OTP messages."""
    num = re.sub(r"\D", "", str(num or ""))
    if not num:
        return
    unique_id = f"{provider_name.upper()}_{num}_{str(otp).strip()}"
    if unique_id in processed_otps:
        return
    processed_otps.add(unique_id)
    if len(processed_otps) > 10000:
        processed_otps.pop()

    app_name = f"{provider_name} Service"
    detected_app = detect_service(msg_text)
    if detected_app:
        app_name = detected_app
    char, iso = get_flag_and_code(num)
    app_full_name, prem_app_html = get_service_info_html(app_name, msg_text, num=num)
    current_time = time.time()
    recent_traffic[:] = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
    recent_traffic.append({"service": app_full_name, "iso": iso, "flag": char,
                           "number": num, "time": current_time})
    save_db()

    clean_api_num = num
    owner_id = None
    for uid, session_data in list(user_active_sessions.items()):
        for active_num in session_data.get("nums", []):
            clean_active = re.sub(r"\D", "", str(active_num))
            if clean_active == clean_api_num or (len(clean_active) >= 8 and clean_active.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(clean_active[-8:])):
                owner_id = uid
                break
        if owner_id:
            break
    if not owner_id:
        for assigned_num, assigned_owner in assigned_map.items():
            clean_assigned = re.sub(r"\D", "", str(assigned_num))
            if clean_assigned == clean_api_num or (len(clean_assigned) >= 8 and clean_assigned.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(clean_assigned[-8:])):
                owner_id = assigned_owner
                break

    if owner_id:
        reward = float(assigned_number_rates.get(num, bot_settings.get("otp_reward", 0.0)))
        if reward > 0:
            update_balance(owner_id, reward)
        user_data = get_user(owner_id)
        current_balance = user_data.get("balance", 0.0)
        display_num = f"+{num}"
        inbox_msg = build_inbox_otp_msg(display_num, otp, msg_text, reward, current_balance,
                                        prem_app_html, app_full_name)
        inbox_kb = [[{"text": str(otp), "copy_text": {"text": str(otp)}, "style": "success"}]]
        threading.Thread(target=send_message, args=(owner_id, inbox_msg),
                         kwargs={"reply_markup": {"inline_keyboard": inbox_kb}},
                         daemon=True).start()
        add_otp_count(owner_id)

    deliver_otp_to_bulk_owners(num, otp, msg_text, prem_app_html, app_full_name, exclude=owner_id)
    threading.Thread(target=send_otp_to_group, args=(num, otp, msg_text, app_name),
                     daemon=True).start()


def zebrasms_sms_listener():
    session = requests.Session()
    while True:
        try:
            for api_key in bot_settings.get("zebrasms_keys", []):
                try:
                    response = session.get(f"{ZEBRASMS_BASE_URL}/publicapi/getupdate",
                                           headers={"MAuth": api_key}, timeout=12)
                    payload = response.json()
                    data_obj = payload.get("data") or {}
                    if payload.get("meta", {}).get("code") == 0:
                        for item in data_obj.get("rows", []):
                            number = item.get("number", "")
                            message = str(item.get("message", ""))
                            otp = extract_otp_code(message) or "CODE"
                            _provider_sms_delivery("ZebraSMS", number, message, otp,
                                                   zebrasms_assigned_numbers)
                except Exception as exc:
                    print(f"ZebraSMS listener error: {exc}")
        except Exception as exc:
            print(f"ZebraSMS polling error: {exc}")
        time.sleep(5)


def yesms_sms_listener():
    session = requests.Session()
    while True:
        try:
            for api_key in bot_settings.get("yesms_keys", []):
                try:
                    response = session.get(f"{YESMS_BASE_URL}/user_numbers",
                                           headers={"authkey": api_key}, timeout=12)
                    payload = response.json()
                    if payload.get("success") and isinstance(payload.get("logs"), list):
                        for item in payload["logs"]:
                            number = item.get("number", "")
                            message = str(item.get("full_message", ""))
                            otp = str(item.get("otp_code", "")) or extract_otp_code(message) or "CODE"
                            _provider_sms_delivery("YesMS", number, message, otp,
                                                   yesms_assigned_numbers)
                except Exception as exc:
                    print(f"YesMS listener error: {exc}")
        except Exception as exc:
            print(f"YesMS polling error: {exc}")
        time.sleep(5)

def slvn_sms_listener():
    """Poll SL Virtual Number bulk OTP monitor and deliver only OTPs for numbers rented by this bot."""
    session = requests.Session()
    while True:
        try:
            for api_key in list(bot_settings.get("slvn_keys", [])):
                try:
                    response = session.get(
                        f"{SLVN_BASE_URL}/otp-monitor",
                        headers={"x-api-key": api_key},
                        params={"limit": 100},
                        timeout=15
                    )
                    response.raise_for_status()
                    payload = response.json()
                    if payload.get("status") != "success":
                        continue
                    for item in payload.get("data", []) or []:
                        rental_id = str(item.get("rentalId") or "")
                        number = re.sub(r"\D", "", str(item.get("phoneNumber") or ""))
                        if not number or number not in slvn_assigned_numbers:
                            continue
                        message = str(item.get("fullSms") or "")
                        otp = str(item.get("otpCode") or "").strip() or extract_otp_code(message) or "CODE"
                        _provider_sms_delivery("SL Virtual Number", number, message, otp, slvn_assigned_numbers)
                except Exception as exc:
                    print(f"SLVN OTP monitor error: {exc}")
        except Exception as exc:
            print(f"SLVN polling error: {exc}")
        time.sleep(5)

def zenex_sms_listener():
    global processed_otps, recent_traffic, zenex_assigned_numbers
    while True:
        try:
            zenex_keys = bot_settings.get("zenex_keys", [])
            for api_key in zenex_keys:
                try:
                    headers = {"mapikey": api_key}
                    res = requests.get(f"{ZENEX_BASE_URL}/v1/numsuccess/info", headers=headers, timeout=10)
                    resp_data = res.json()
                    
                    if resp_data.get("meta", {}).get("code") == 200 and "data" in resp_data and "otps" in resp_data["data"]:
                        for item in resp_data["data"]["otps"]:
                            num = str(item.get("number", "")).replace("+", "")
                            msg_text = str(item.get("otp", ""))
                            otp = extract_otp_code(msg_text) or "CODE"
                            otp_id = str(item.get("nid", otp))
                            
                            app_name = "Zenex Service"
                            detected_app = detect_service(msg_text)
                            if detected_app: app_name = detected_app
                                
                            unique_id = f"ZENEX_{num}_{otp_id}"
                            
                            if unique_id not in processed_otps and num:
                                processed_otps.add(unique_id)
                                if len(processed_otps) > 5000: processed_otps.clear()
                                
                                char, iso = get_flag_and_code(num)
                                app_full_name, prem_app_html = get_service_info_html(app_name, msg_text, num=num)
                                current_time = time.time()
                                
                                recent_traffic = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                                recent_traffic.append({"service": app_full_name, "iso": iso, "flag": char, "number": num, "time": current_time})
                                save_local_db()
                                
                                owner_id = None
                                clean_api_num = str(num).replace("+", "").replace(" ", "").replace("-", "").strip()
                                
                                for uid, session_data in list(user_active_sessions.items()):
                                    for act_num in session_data.get("nums", []):
                                        act_clean = str(act_num).replace("+", "").replace(" ", "").replace("-", "").strip()
                                        if act_clean == clean_api_num or (len(act_clean) >= 8 and act_clean.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(act_clean[-8:])):
                                            owner_id = uid
                                            break
                                    if owner_id: break
                                    
                                if not owner_id:
                                    for znx_n, n_owner in zenex_assigned_numbers.items():
                                        clean_znx = str(znx_n).replace("+", "").replace(" ", "").replace("-", "").strip()
                                        if clean_znx == clean_api_num or (len(clean_znx) >= 8 and clean_znx.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(clean_znx[-8:])):
                                            owner_id = n_owner
                                            break
                                        
                                if owner_id:
                                    reward = float(assigned_number_rates.get(num, bot_settings.get("otp_reward", 0.0)))
                                    if reward > 0:
                                        update_balance(owner_id, reward)
                                        
                                    u_data = get_user(owner_id)
                                    current_bal = u_data.get('balance', 0.0)
                                    
                                    display_num = f"+{num}" if not str(num).startswith("+") else str(num)
                                    inbox_msg = build_inbox_otp_msg(display_num, otp, msg_text, reward, current_bal, prem_app_html, app_full_name)
                                    
                                    inbox_kb = [[{"text": f"{otp}", "copy_text": {"text": otp}, "style": "success"}]]
                                    
                                    # 🌟 FAST DELIVERY: Threading for user inbox
                                    threading.Thread(target=send_message, args=(owner_id, inbox_msg), kwargs={"reply_markup": {"inline_keyboard": inbox_kb}}).start()
                                    
                                    add_otp_count(owner_id)

                                deliver_otp_to_bulk_owners(num, otp, msg_text, prem_app_html, app_full_name, exclude=owner_id)
                                # 🌟 Group Delivery (After Bot Inbox)
                                threading.Thread(target=send_otp_to_group, args=(num, otp, msg_text, app_name)).start()
                except: pass
        except: pass
        time.sleep(5)

def global_sms_listener():
    global processed_otps, recent_traffic, stex_assigned_numbers
    while True:
        try:
            stex_keys = bot_settings.get("stex_keys", [])
            for api_key in stex_keys:
                try:
                    headers = {"mauthapi": api_key}
                    res = requests.get(f"{STEX_BASE_URL}/success-otp", headers=headers, timeout=10)
                    resp_data = res.json()
                    
                    if resp_data.get("meta", {}).get("code") == 200 and "data" in resp_data and "otps" in resp_data["data"]:
                        for item in resp_data["data"]["otps"]:
                            num = str(item.get("number", "")).replace("+", "")
                            msg_text = str(item.get("message", ""))
                            otp = extract_otp_code(msg_text) or "CODE"
                            otp_id = str(item.get("otp_id", otp))
                            
                            app_name = "Stex Service"
                            detected_app = detect_service(msg_text)
                            if detected_app: app_name = detected_app
                                
                            unique_id = f"STEX_{num}_{otp_id}"
                            
                            if unique_id not in processed_otps and num:
                                processed_otps.add(unique_id)
                                if len(processed_otps) > 5000: processed_otps.clear()
                                
                                char, iso = get_flag_and_code(num)
                                app_full_name, prem_app_html = get_service_info_html(app_name, msg_text, num=num)
                                current_time = time.time()
                                
                                recent_traffic = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                                recent_traffic.append({"service": app_full_name, "iso": iso, "flag": char, "number": num, "time": current_time})
                                save_local_db()
                                
                                owner_id = None
                                clean_api_num = str(num).replace("+", "").replace(" ", "").replace("-", "").strip()
                                
                                for uid, session_data in list(user_active_sessions.items()):
                                    for act_num in session_data.get("nums", []):
                                        act_clean = str(act_num).replace("+", "").replace(" ", "").replace("-", "").strip()
                                        if act_clean == clean_api_num or (len(act_clean) >= 8 and act_clean.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(act_clean[-8:])):
                                            owner_id = uid
                                            break
                                    if owner_id: break
                                    
                                if not owner_id:
                                    for stex_n, n_owner in stex_assigned_numbers.items():
                                        clean_stex = str(stex_n).replace("+", "").replace(" ", "").replace("-", "").strip()
                                        if clean_stex == clean_api_num or (len(clean_stex) >= 8 and clean_stex.endswith(clean_api_num[-8:])) or (len(clean_api_num) >= 8 and clean_api_num.endswith(clean_stex[-8:])):
                                            owner_id = n_owner
                                            break
                                        
                                if owner_id:
                                    reward = float(assigned_number_rates.get(num, bot_settings.get("otp_reward", 0.0)))
                                    if reward > 0:
                                        update_balance(owner_id, reward)
                                        
                                    u_data = get_user(owner_id)
                                    current_bal = u_data.get('balance', 0.0)
                                    
                                    display_num = f"+{num}" if not str(num).startswith("+") else str(num)
                                    inbox_msg = build_inbox_otp_msg(display_num, otp, msg_text, reward, current_bal, prem_app_html, app_full_name)
                                    
                                    inbox_kb = [[{"text": f"{otp}", "copy_text": {"text": otp}, "style": "success"}]]
                                    
                                    # 🌟 FAST DELIVERY: Threading for user inbox
                                    threading.Thread(target=send_message, args=(owner_id, inbox_msg), kwargs={"reply_markup": {"inline_keyboard": inbox_kb}}).start()
                                    
                                    add_otp_count(owner_id)

                                deliver_otp_to_bulk_owners(num, otp, msg_text, prem_app_html, app_full_name, exclude=owner_id)
                                # 🌟 Group Delivery (After Bot Inbox)
                                threading.Thread(target=send_otp_to_group, args=(num, otp, msg_text, app_name)).start()
                except: pass
        except: pass
        time.sleep(5)

def zenex_console_listener():
    global recent_traffic, bot_settings
    last_auto_update = time.time()
    zenex_last_hits = {} 
    
    while True:
        try:
            zenex_keys = bot_settings.get("zenex_keys", [])
            if zenex_keys:
                api_key = zenex_keys[0]
                headers = {"mapikey": api_key}
                res = requests.get(f"{ZENEX_BASE_URL}/v1/active-ranges", headers=headers, timeout=10)
                data = res.json()
                
                if data.get("success") and "data" in data and "active_ranges" in data["data"]:
                    current_time = time.time()
                    new_hits_added = False
                    
                    for hit in data["data"]["active_ranges"]:
                        range_str = str(hit.get("range", "")).replace("X", "").replace("x", "").strip()
                        # ৩, ৪ বা ৫ এর কম ডিজিটের যেকোনো ফাউ রেঞ্জ শক্তভাবে ব্লক
                        if len(range_str) < 5 or not range_str.isdigit():
                            continue
                        range_str = range_str[:5]
                        sid = str(hit.get("service", "Unknown")).upper()
                        
                        if range_str:
                            char, iso = get_flag_and_code(range_str)
                            app_full_name, _ = get_service_info_html(sid, "")
                            
                            range_key = f"{range_str}_{app_full_name}"
                            prev_hits = zenex_last_hits.get(range_key, 0)
                            hits_count = hit.get("count", 1) # এই লাইনটি মিসিং ছিল
                            
                            if hits_count > prev_hits:
                                new_hits = hits_count - prev_hits
                            else:
                                new_hits = hits_count
                                
                            zenex_last_hits[range_key] = hits_count
                            if new_hits > 150: new_hits = 150
                            
                            for _ in range(new_hits):
                                recent_traffic.append({
                                    "service": app_full_name,
                                    "iso": iso,
                                    "flag": char,
                                    "number": f"{range_str}XXX", 
                                    "time": current_time,
                                    "real_range": range_str,
                                    "source": "zenex"
                                })
                                new_hits_added = True
                            
                    if new_hits_added:
                        recent_traffic = [t for t in recent_traffic if current_time - t.get("time", 0) <= 3600]
                        save_local_db()
                        
                    if bot_settings.get("zenex_auto", False) and current_time - last_auto_update > 120:
                        last_auto_update = current_time
                        changed = False
                        
                        if "zenex_services" not in bot_settings: bot_settings["zenex_services"] = {}
                        if "zenex_search_countries" not in bot_settings: bot_settings["zenex_search_countries"] = []
                        
                        srv_counts = Counter(t["service"].upper() for t in recent_traffic if t.get("source") == "zenex" and "real_range" in t)
                        
                        for srv in srv_counts.keys():
                            if srv in bot_settings.get("banned_services", []):
                                continue
                            if srv not in bot_settings["zenex_services"]:
                                bot_settings["zenex_services"][srv] = {}
                                changed = True
                                
                            iso_counts = Counter(t["iso"] for t in recent_traffic if t.get("service", "").upper() == srv and t.get("source") == "zenex" and "real_range" in t)
                            
                            for iso in iso_counts.keys():
                                full_country_name = get_flag_info_html(iso, return_full_name=True).title()
                                if full_country_name not in bot_settings["zenex_services"][srv]:
                                    bot_settings["zenex_services"][srv][full_country_name] = []
                                    changed = True
                                    
                                rng_counts = Counter(t["real_range"] for t in recent_traffic if t.get("service", "").upper() == srv and t.get("iso") == iso and t.get("source") == "zenex" and "real_range" in t)
                                
                                for rng in rng_counts.keys():
                                    if rng not in bot_settings["zenex_services"][srv][full_country_name]:
                                        bot_settings["zenex_services"][srv][full_country_name].append(rng)
                                        changed = True
                                        
                                    country_code = rng[:3]
                                    if country_code not in bot_settings["zenex_search_countries"]:
                                        bot_settings["zenex_search_countries"].append(country_code)
                                        changed = True

                        services_to_remove = []
                        for srv, countries in list(bot_settings["zenex_services"].items()):
                            srv_hit = sum(1 for t in recent_traffic if t.get("service", "").upper() == srv.upper() and t.get("source") == "zenex" and "real_range" in t and current_time - t.get("time", 0) <= 900)
                            if srv_hit < 1:
                                services_to_remove.append(srv)
                                continue
                            
                            countries_to_remove = []
                            for country, ranges in list(countries.items()):
                                c_hit = sum(1 for t in recent_traffic if t.get("service", "").upper() == srv.upper() and get_flag_info_html(t.get("iso"), return_full_name=True).title() == country and t.get("source") == "zenex" and "real_range" in t and current_time - t.get("time", 0) <= 900)
                                if c_hit < 1:
                                    countries_to_remove.append(country)
                                    continue
                                
                                ranges_to_remove = []
                                for rng in ranges:
                                    r_hit = sum(1 for t in recent_traffic if t.get("service", "").upper() == srv.upper() and t.get("real_range") == rng and current_time - t.get("time", 0) <= 900)
                                    if r_hit < 1: 
                                        ranges_to_remove.append(rng)
                                
                                for r in ranges_to_remove:
                                    ranges.remove(r)
                                    changed = True
                                    
                            for c in countries_to_remove:
                                del bot_settings["zenex_services"][srv][c]
                                changed = True
                                
                        for s in services_to_remove:
                            del bot_settings["zenex_services"][s]
                            changed = True
                            
                        if changed:
                            save_db()
                            
        except Exception as e:
            pass
        time.sleep(10)

# 🌟 ৩ ও ৪ ডিজিটের ফাউ রেঞ্জ একবারে ডিলিট করার ক্লিনআপ ফাংশন
def clean_invalid_ranges():
    global bot_settings
    for panel_key in ["stex_services", "voltx_services", "zenex_services"]:
        if panel_key in bot_settings:
            for srv, countries in list(bot_settings[panel_key].items()):
                for country, ranges in list(countries.items()):
                    # ৫ ডিজিটের কম যেগুলো, সেগুলোকে ফিল্টার করে বাদ দিয়ে দিলাম
                    valid_ranges = [r for r in ranges if len(str(r).replace("X", "").replace("x", "")) >= 5]
                    bot_settings[panel_key][srv][country] = valid_ranges
    
    # সার্চ কান্ট্রি থেকেও ছোট কোডগুলো বাদ দেওয়া
    for s_key in ["search_countries", "voltx_search_countries", "zenex_search_countries"]:
        if s_key in bot_settings:
            bot_settings[s_key] = [c for c in bot_settings[s_key] if len(str(c)) >= 5]
            
    save_db()


# ==========================================
# 🌐 PUBLIC READ-ONLY DASHBOARD API
# GitHub Pages reads this API; it never connects to SQLite directly.
# Only aggregated statistics and masked leaderboard labels are exposed.
# ==========================================
def dashboard_public_payload():
    """Public, read-only dashboard payload. Never exposes raw Telegram IDs or OTP contents."""
    now = time.time()
    user_rows = []
    if db:
        try:
            user_rows = [(str(d.id), d.to_dict() or {}) for d in db.collection("users").stream()]
        except Exception as e:
            print(f"Dashboard users read error: {e}")

    total_users = len(user_rows)
    total_otps = 0
    total_referrals = 0
    otp_rows = []
    referral_rows = []

    def public_user_label(uid):
        return lb_mask_name(str(uid))

    for doc_id, u in user_rows:
        uid = str(u.get("user_id") or doc_id)
        otp_count = max(0, int(u.get("total_otps", 0) or 0))
        ref_count = max(0, int(u.get("total_refers", 0) or 0))
        total_otps += otp_count
        total_referrals += ref_count
        if otp_count:
            otp_rows.append({"name": public_user_label(uid), "count": otp_count})
        if ref_count:
            referral_rows.append({"name": public_user_label(uid), "count": ref_count})

    otp_rows.sort(key=lambda x: (-x["count"], x["name"]))
    referral_rows.sort(key=lambda x: (-x["count"], x["name"]))
    for i, row in enumerate(otp_rows, 1):
        row["rank"] = i
    for i, row in enumerate(referral_rows, 1):
        row["rank"] = i

    live = []
    recent = [
        x for x in recent_traffic
        if now - float(x.get("time", 0) or 0) <= 600
    ]
    for item in sorted(recent, key=lambda x: float(x.get("time", 0) or 0), reverse=True)[:30]:
        live.append({
            "service": str(item.get("service", "Unknown"))[:40],
            "flag": str(item.get("flag", "🌍"))[:8],
            "country": str(item.get("iso", ""))[:3],
            "time": int(float(item.get("time", 0) or 0))
        })

    ranking = lb_ranking() if lb_cfg.get("enabled", True) else []
    daily = []
    for rank, (uid, count) in enumerate(ranking[:100], start=1):
        tier = lb_tier_for_rank(rank) or {}
        daily.append({
            "rank": rank,
            "name": public_user_label(uid),
            "count": int(count),
            "initial": lb_initial(uid),
            "minimum": int(tier.get("min", 0) or 0),
            "reward": float(tier.get("reward", 0) or 0)
        })

    yday = []
    if lb_cfg.get("show_yday", True):
        yday = (lb_yday.get("entries") or [])[:int(lb_cfg.get("top_n", 10) or 10)]

    return {
        "ok": True,
        "updated": datetime.now(timezone.utc).isoformat(),
        "timezone": "Asia/Dhaka",
        "stats": {
            "total_users": total_users,
            "total_otps": total_otps,
            "total_referrals": total_referrals,
            "live_events_10m": len(live),
            "daily_players": len(ranking),
            "daily_otps": sum(int(c) for _, c in ranking)
        },
        "daily": {
            "day": lb_day or lb_today(),
            "title": lb_cfg.get("title", "TODAY LEADERBOARD"),
            "enabled": bool(lb_cfg.get("enabled", True)),
            "top": daily,
            "tiers": lb_cfg.get("tiers", []),
            "top_n": int(lb_cfg.get("top_n", 10) or 10),
            "closes_at": lb_next_midnight_iso(),
            "rules": str(lb_cfg.get("rules", ""))[:1200]
        },
        "yesterday": {
            "day": str(lb_yday.get("day", "")),
            "top": yday
        },
        "top_otp": otp_rows[:50],
        "top_referrals": referral_rows[:50],
        "live": live
    }

class DashboardRequestHandler(__import__("http.server").server.BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        if self.path.split("?", 1)[0] not in ("/", "/health", "/api/dashboard"):
            self.send_error(404)
            return
        if self.path.split("?", 1)[0] == "/":
            payload = {"ok": True, "service": "Bot Dashboard API"}
        elif self.path.split("?", 1)[0] == "/health":
            payload = {"ok": True, "service": "Bot Dashboard API"}
        else:
            try:
                payload = dashboard_public_payload()
            except Exception as e:
                print(f"Dashboard API error: {e}")
                payload = {"ok": False, "error": "Dashboard data temporarily unavailable"}
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store, max-age=0")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        # Keep polling logs readable.
        return


def start_dashboard_api():
    import http.server
    port = int(os.environ.get("PORT", "8080"))
    server = http.server.ThreadingHTTPServer(("0.0.0.0", port), DashboardRequestHandler)
    threading.Thread(target=server.serve_forever, daemon=True, name="dashboard-api").start()
    print(f"🌐 Dashboard API listening on 0.0.0.0:{port}")
    return server


def main():
    global BOT_USERNAME, BASE_URL, FILE_URL
    if not TOKEN:
        raise SystemExit(
            "TELEGRAM_BOT_TOKEN is not set. Set your NEW Telegram bot token first, "
            "then run this file. Do not reuse the previously exposed token."
        )
    BASE_URL = f"https://api.telegram.org/bot{TOKEN}"
    FILE_URL = f"https://api.telegram.org/file/bot{TOKEN}/"
    res = api_call("getMe")
    if not res.get("ok"):
        raise SystemExit(
            "Telegram getMe failed. Check that TELEGRAM_BOT_TOKEN is valid, "
            "the token has not been revoked, and Telegram API is reachable. "
            f"Response: {res}"
        )
    if res.get("ok"): BOT_USERNAME = res["result"]["username"]
    start_dashboard_api()
    # 🌟 বাম পাশের নিচে Menu বাটনে /start কমান্ড দেখানোর জন্য
    try:
        api_call("setMyCommands", {"commands": [{"command": "start", "description": "Start Bot"}]})
        api_call("setChatMenuButton", {"menu_button": {"type": "commands"}})
    except Exception:
        pass
    print(f"🤖 Bot is starting... @{BOT_USERNAME}")
    
    # বট স্টার্ট হওয়ার সাথে সাথেই ফাউ রেঞ্জগুলো মুছে ফেলবে
    clean_invalid_ranges()
    
    threading.Thread(target=panel_monitor_thread, daemon=True).start()
    threading.Thread(target=global_sms_listener, daemon=True).start()
    threading.Thread(target=stex_console_listener, daemon=True).start()
    threading.Thread(target=voltx_sms_listener, daemon=True).start()
    threading.Thread(target=zebrasms_sms_listener, daemon=True).start()
    threading.Thread(target=yesms_sms_listener, daemon=True).start()
    threading.Thread(target=slvn_sms_listener, daemon=True).start()
    threading.Thread(target=voltx_console_listener, daemon=True).start()
    threading.Thread(target=zenex_sms_listener, daemon=True).start()
    threading.Thread(target=zenex_console_listener, daemon=True).start()
    threading.Thread(target=fake_otp_generator_thread, daemon=True).start()
    lb_load()
    threading.Thread(target=lb_background_thread, daemon=True).start()
    threading.Thread(target=bulk_cleanup_thread, daemon=True).start()
    print("📡 Background APIs & Global SMS Listener Started!")
    
    # 🌟 PRO-LEVEL FAST SYSTEM: 500 Workers Pool
    executor = ThreadPoolExecutor(max_workers=500)
    
    offset = None
    while True:
        try:
            updates = api_call(f"getUpdates?timeout=50&offset={offset}")
            if updates and "result" in updates:
                for update in updates["result"]:
                    offset = update["update_id"] + 1
                    if "message" in update: 
                        executor.submit(handle_message, update["message"])
                    elif "callback_query" in update: 
                        executor.submit(handle_callback, update["callback_query"])
        except Exception as e:
            time.sleep(2)

if __name__ == "__main__":
    main()