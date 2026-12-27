import html, unicodedata
from html.parser import HTMLParser
from piazza_api.rpc import PiazzaRPC
from piazza_api import Piazza


class Plain(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, d):
        self.parts.append(d)

    def handle_starttag(self, t, a):
        if t in ("br", "p", "div", "li", "tr"):
            self.parts.append("\n")
        if t == "img":
            self.parts.append("[Image, see original post]")


def plain(s):
    p = Plain()
    p.feed(s or "")
    return "".join(p.parts).strip()


def thread(item, depth=0):
    h = (item.get("history") or [{}])[0]
    kind = {
        "i_answer": "Instructor answer",
        "s_answer": "Student answer",
        "followup": "Follow-up",
        "feedback": "Reply",
    }.get(item.get("type"), "Discussion")
    body = plain(h.get("content") or item.get("subject"))
    return (
        ("\n\n" + "  " * depth + kind + "\n" if depth else "")
        + body
        + "".join(
            thread(c, depth + 1)
            for c in item.get("children", [])
            if not c.get("deleted")
        )
    )


def courses(s):
    result = []
    for c in s["networks"]:
        fs = c.get("folders") or []
        if isinstance(fs, str):
            fs = fs.split(",")
        fs = [
            f if isinstance(f, str) else f.get("name", "")
            for f in fs
            if isinstance(f, (str, dict))
        ]
        result.append(
            dict(
                id=c["id"],
                name=" · ".join(
                    str(c[k]) for k in ("course_number", "name", "term") if c.get(k)
                )
                or c["id"],
                folders=[f for f in fs if f],
            )
        )
    return result


def valid(d, c):
    for key, n in [("title", 150), ("body", 5000)]:
        v = d[key]
        if not isinstance(v, str) or not 0 < len(v.strip()) <= len(v) <= n:
            return False
        if any(
            unicodedata.category(x) in ("Cc", "Cf", "Zl", "Zp")
            and not (key == "body" and x == "\n")
            for x in v
        ):
            return False
    return (
        d["folder"] in c["folders"]
        and d["course"] == c["id"]
        and "<" not in d["title"]
        and ">" not in d["title"]
    )


def execute(q):
    r = PiazzaRPC()
    r.session.trust_env = False
    request = r.session.request

    def bounded(*args, **kw):
        kw.update(timeout=(6, 18), allow_redirects=False)
        return request(*args, **kw)

    r.session.request = bounded
    if "password" in q:
        if not q["email"] or not q["password"]:
            raise ValueError()
        r.user_login(q["email"], q["password"])
    else:
        r.set_cookies(q["cookies"])
    return action(Piazza(r), q, r)


def action(p, q, r):
    op = q["op"]
    s = p.get_user_status()
    cs = courses(s)
    uid = s.get("id") or s.get("user_id")
    if not uid:
        raise ValueError()
    if op == "login":
        return dict(
            cookies=r.get_cookies(), uid=uid, name=s.get("name") or uid, courses=cs
        )
    if uid != q["uid"]:
        raise ValueError()
    if op == "list_courses":
        return dict(courses=cs)
    c = next(c for c in cs if c["id"] == q["course"])
    net = p.network(c["id"])
    if op == "list_posts":
        query = q.get("query", "").strip()
        items = net.search_feed(query) if query else net.get_feed(limit=40, offset=0)
        if isinstance(items, dict):
            items = items["feed"]
        return dict(
            posts=[
                dict(
                    id=int(i["nr"]), title=plain(i.get("subject")) or "@" + str(i["nr"])
                )
                for i in items[:40]
                if i.get("nr")
            ]
        )
    if op == "get_post":
        nr = int(q["number"])
        if nr <= 0:
            raise ValueError()
        item = net.get_post(nr)
        return dict(
            text=thread(item)[:60000],
            url=f"https://piazza.com/class/{c['id']}/post/{nr}",
        )
    if op == "publish" and valid(q, c) and q["label"] == c["name"]:
        result = net.create_post(
            "question",
            [q["folder"]],
            q["title"],
            "<p>" + html.escape(q["body"]).replace("\n", "<br>") + "</p>",
            anonymous=False,
            is_private=False,
        )
        if not isinstance(result, dict) or not (
            result.get("nr") or result.get("cid") or result.get("id")
        ):
            raise ValueError()
        return dict(receipt=str(result.get("nr") or result.get("cid") or result["id"]))
    raise ValueError()
