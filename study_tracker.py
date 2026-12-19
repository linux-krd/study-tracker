#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Time — کات — زمان
Kurdish / Persian / English study tracker for Debian & Ubuntu (GTK3, Bootstrap-like style,
top-bar indicator)."""
import json
import math
import os
import sqlite3
import subprocess
import time
import datetime as dt

if (os.environ.get("XDG_SESSION_TYPE") == "wayland" and os.environ.get("DISPLAY")
        and "GDK_BACKEND" not in os.environ):
    os.environ["GDK_BACKEND"] = "x11"  # lets the quick panel open right under the tray icon

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("Pango", "1.0")
gi.require_version("PangoCairo", "1.0")
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import Gtk, Gdk, GdkPixbuf, Gio, GLib, Pango, PangoCairo  # noqa: E402

AppIndicator = None
IND_ERR = ""
try:
    gi.require_version("AyatanaAppIndicator3", "0.1")
    from gi.repository import AyatanaAppIndicator3 as AppIndicator  # noqa: E402
except (ValueError, ImportError) as e1:
    try:
        gi.require_version("AppIndicator3", "0.1")
        from gi.repository import AppIndicator3 as AppIndicator  # noqa: E402
    except (ValueError, ImportError) as e2:
        AppIndicator = None
        IND_ERR = "%s | %s" % (e1, e2)

# ------------------------------------------------------------------ state
S = {"lang": "ku", "cal": "gregorian", "theme": "white", "mode": "day"}
FONT = "Vazirmatn,Noto Sans Arabic,Noto Naskh Arabic,Sans"
PAL = {}  # current palette (filled by App.apply_css)
WIN_W, WIN_H = 440, 680  # main pane size (fixed)
SIDE_W = 420  # side pane that slides out next to the main pane
HEADER_H = 76  # same header height in the main pane and in the side pane
PANEL_MARGIN = 12  # transparent margin around the quick panel (room for the rounded shadow)
DLG_W = WIN_W  # every dialog uses the same width as the main pane
PANEL_W = 400  # width of the top-bar quick panel


def rtl():
    return S["lang"] in ("ku", "fa")


# ------------------------------------------------------------------ translations (ku, fa, en)
T = {
    "app_title": ("کات", "زمان", "Time"),
    "goal_today": ("ئامانجی ئەمڕۆ", "هدف امروز", "Today's goal"),
    "goal": ("ئامانج", "هدف", "Goal"),
    "done": ("ئەنجامدراو", "انجام‌شده", "Done"),
    "of_goal": ("لە ئامانج", "از هدف", "of goal"),
    "subject": ("بابەت:", "درس:", "Subject:"),
    "start": ("دەستپێکردن", "شروع", "Start"),
    "resume": ("درێژەدان", "ادامه", "Resume"),
    "pause": ("وەستاندن", "توقف", "Pause"),
    "settings_btn": ("ڕێکخستنەکان – کرۆنۆمەتر", "تنظیمات – کرونومتر", "Settings – Timer"),
    "reports": ("ڕاپۆرت", "گزارش", "Reports"),
    "subjects": ("بابەتەکان", "درس‌ها", "Subjects"),
    "add_time": ("زیادکردنی کات", "افزودن زمان", "Add time"),
    "now": ("ئێستا:", "اکنون:", "Now:"),
    "left": ("ماوە:", "باقی‌مانده:", "Left:"),
    "timer_done": ("کاتی تایمەر تەواو بوو", "زمان تایمر تمام شد", "Timer finished"),
    "settings": ("ڕێکخستنەکان", "تنظیمات", "Settings"),
    "tab_study": ("خوێندن", "مطالعه", "Study"),
    "tab_look": ("ڕووکار", "ظاهر", "Appearance"),
    "daily_goal": ("ئامانجی ڕۆژانە:", "هدف روزانه:", "Daily goal:"),
    "hours": ("کاتژمێر", "ساعت", "hours"),
    "minutes": ("خولەک", "دقیقه", "min"),
    "stopwatch_opt": ("کرۆنۆمەتر (بەردەوام دەژمێرێت)", "کرونومتر (شمارش رو به جلو)", "Stopwatch (counts up)"),
    "timer_opt": ("تایمەر (دواکەوتنەوە)", "تایمر (شمارش معکوس)", "Timer (countdown)"),
    "timer_len": ("ماوەی تایمەر:", "مدت تایمر:", "Timer length:"),
    "language": ("زمان", "زبان", "Language"),
    "calendar": ("ڕۆژژمێر", "تقویم", "Calendar"),
    "cal_gregorian": ("زایینی", "میلادی", "Gregorian"),
    "cal_hatawi": ("هەتاوی", "هتاوی (کردی)", "Hatawi (Kurdish solar)"),
    "cal_jalali": ("جەلالی", "جلالی", "Jalali (Persian)"),
    "theme": ("ڕەنگ", "رنگ", "Color"),
    "th_white": ("سپی", "سفید", "White"),
    "th_lavender": ("بنەوشەیی", "بنفش", "Lavender"),
    "th_sunrise": ("بەرەبەیان", "طلوع", "Sunrise"),
    "th_spring": ("بەهار", "بهار", "Spring"),
    "th_sky": ("ئاسمان", "آسمان", "Sky"),
    "mode": ("دۆخ", "حالت", "Mode"),
    "day": ("ڕۆژ", "روز", "Day"),
    "night": ("شەو", "شب", "Night"),
    "week": ("هەفتە", "هفته", "Week"),
    "month": ("مانگ", "ماه", "Month"),
    "year": ("ساڵ", "سال", "Year"),
    "cancel": ("پاشگەزبوونەوە", "انصراف", "Cancel"),
    "save": ("پاشەکەوتکردن", "ذخیره", "Save"),
    "ok": ("تەواو", "تمام", "Done"),
    "add": ("زیادکردن", "افزودن", "Add"),
    "new_subject": ("ناوی بابەتی نوێ", "نام درس جدید", "New subject name"),
    "duration": ("ماوە:", "مدت:", "Duration:"),
    "date": ("بەروار:", "تاریخ:", "Date:"),
    "start_time": ("کاتی دەستپێک:", "ساعت شروع:", "Start time:"),
    "unit_h": ("(کاتژمێر)", "(ساعت)", "(hours)"),
    "st_total": ("کۆی کات", "مجموع زمان", "Total time"),
    "st_sessions": ("ژمارەی کاتەکان", "تعداد جلسه‌ها", "Sessions"),
    "st_active": ("ڕۆژی چالاک", "روزهای فعال", "Active days"),
    "st_avg": ("تێکڕای ڕۆژانە", "میانگین روزانه", "Daily average"),
    "st_best": ("باشترین ڕۆژ", "بهترین روز", "Best day"),
    "st_goaldays": ("ڕۆژی گەیشتن بە ئامانج", "روزهای رسیدن به هدف", "Goal days"),
    "this_day": ("ئەمڕۆ", "امروز", "Today"),
    "this_week": ("ئەم هەفتەیە", "این هفته", "This week"),
    "this_month": ("ئەم مانگە", "این ماه", "This month"),
    "this_year": ("ئەمساڵ", "امسال", "This year"),
    "by_subject": ("بەپێی بابەت", "به تفکیک درس", "By subject"),
    "no_records": ("هیچ تۆمارێک نییە", "موردی ثبت نشده", "No records"),
    "today": ("ئەمڕۆ", "امروز", "Today"),
    "show_window": ("پیشاندانی پەنجەرە", "نمایش پنجره", "Show window"),
    "quit": ("دەرچوون", "خروج", "Quit"),
    "general": ("گشتی", "عمومی", "General"),
    "tab_about": ("دەربارە", "درباره", "About"),
    "reset_today": ("↺  ڕیسێتی ئەمڕۆ", "↺  ریست امروز", "↺  Reset today"),
    "reset_all": ("↺  ڕیسێتی هەموو داتا", "↺  ریست همه‌ی داده‌ها", "↺  Reset all data"),
    "reset_today_q": ("ئایا دڵنیایت کە کاتی خوێندنی ئەمڕۆ بسڕدرێتەوە؟",
                      "آیا مطمئن هستید که زمان مطالعه‌ی امروز پاک شود؟",
                      "Delete today's study time?"),
    "reset_all_q": ("ئایا دڵنیایت کە هەموو تۆمارەکان بسڕدرێنەوە؟ ئەم کارە ناگەڕێتەوە.",
                    "آیا مطمئن هستید که همه‌ی سوابق پاک شود؟ این کار قابل بازگشت نیست.",
                    "Delete ALL records? This cannot be undone."),
    "yes": ("بەڵێ", "بله", "Yes"),
    "no": ("نەخێر", "خیر", "No"),
    "about_text": (
        "کات: بەرنامەی کاتی خوێندن، دروستکراوی کورد لینوکس؛ سەرچاوە کراوە و ژێر مۆڵەتی (GPL 3.0)، "
        "بۆ بەڕێوەبردنی کاتی خوێندنی ڕۆژانەی وانەکان.",
        "اپ زمان مطالعه ساخته شده توسط کورد لینوکس، منبع باز تحت مجوز (GPL 3.0) "
        "برای مدیریت زمان مطالعه روزانه درس خواندن.",
        "Time — a study-time app made by Kurd Linux, open source under the GPL 3.0 license, "
        "for managing your daily study time."),
    "added": ("زیادکرا", "اضافه شد", "Added"),
    "and": (" و ", " و ", " "),
}


def t(key):
    return T[key][("ku", "fa", "en").index(S["lang"])]


WEEKDAYS = {  # Monday = 0
    "ku": ["دووشەمە", "سێشەمە", "چوارشەمە", "پێنجشەمە", "هەینی", "شەممە", "یەکشەمە"],
    "fa": ["دوشنبه", "سه‌شنبه", "چهارشنبه", "پنجشنبه", "جمعه", "شنبه", "یکشنبه"],
    "en": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
}
WEEK_SHORT = {  # Saturday first
    "ku": ["شەم", "یەک", "دوو", "سێ", "چوار", "پێنج", "هەینی"],
    "fa": ["ش", "ی", "د", "س", "چ", "پ", "ج"],
    "en": ["Sat", "Sun", "Mon", "Tue", "Wed", "Thu", "Fri"],
}
_MG_KU = ["کانوونی دووەم", "شوبات", "ئازار", "نیسان", "ئایار", "حوزەیران",
          "تەمموز", "ئاب", "ئەیلوول", "تشرینی یەکەم", "تشرینی دووەم", "کانوونی یەکەم"]
_MG_FA = ["ژانویه", "فوریه", "مارس", "آوریل", "مه", "ژوئن",
          "ژوئیه", "اوت", "سپتامبر", "اکتبر", "نوامبر", "دسامبر"]
_MG_EN = ["January", "February", "March", "April", "May", "June",
          "July", "August", "September", "October", "November", "December"]
_MJ_FA = ["فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
          "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند"]
_MJ_EN = ["Farvardin", "Ordibehesht", "Khordad", "Tir", "Mordad", "Shahrivar",
          "Mehr", "Aban", "Azar", "Dey", "Bahman", "Esfand"]
_MH_KU = ["خاکەلێوە", "گوڵان", "جۆزەردان", "پووشپەڕ", "گەلاوێژ", "خەرمانان",
          "ڕەزبەر", "گەڵاڕێزان", "سەرماوەز", "بەفرانبار", "ڕێبەندان", "ڕەشەمە"]
_MH_EN = ["Xakelêwe", "Gullan", "Cozerdan", "Pûşper", "Gelawêj", "Xermanan",
          "Rezber", "Gelarêzan", "Sermawez", "Befranbar", "Rêbendan", "Reşeme"]
MONTHS = {
    "gregorian": {"ku": _MG_KU, "fa": _MG_FA, "en": _MG_EN},
    "jalali": {"ku": _MJ_FA, "fa": _MJ_FA, "en": _MJ_EN},
    "hatawi": {"ku": _MH_KU, "fa": _MH_KU, "en": _MH_EN},
}


# ------------------------------------------------------------------ calendars
def g2j(gy, gm, gd):
    g_d_m = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    gy2 = gy + 1 if gm > 2 else gy
    days = 355666 + 365 * gy + (gy2 + 3) // 4 - (gy2 + 99) // 100 + (gy2 + 399) // 400 + gd + g_d_m[gm - 1]
    jy = -1595 + 33 * (days // 12053)
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365
    if days < 186:
        jm, jd = 1 + days // 31, 1 + days % 31
    else:
        jm, jd = 7 + (days - 186) // 30, 1 + (days - 186) % 30
    return jy, jm, jd


def j2g(jy, jm, jd):
    jy += 1595
    days = -355668 + 365 * jy + (jy // 33) * 8 + ((jy % 33) + 3) // 4 + jd
    days += (jm - 1) * 31 if jm < 7 else (jm - 7) * 30 + 186
    gy = 400 * (days // 146097)
    days %= 146097
    if days > 36524:
        days -= 1
        gy += 100 * (days // 36524)
        days %= 36524
        if days >= 365:
            days += 1
    gy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        gy += (days - 1) // 365
        days = (days - 1) % 365
    gd = days + 1
    leap = (gy % 4 == 0 and gy % 100 != 0) or gy % 400 == 0
    sal = [0, 31, 29 if leap else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    gm = 0
    while gm < 13 and gd > sal[gm]:
        gd -= sal[gm]
        gm += 1
    return gy, gm, gd


def cal_ymd(d):
    if S["cal"] == "gregorian":
        return d.year, d.month, d.day
    return g2j(d.year, d.month, d.day)


def cal_to_greg(y, m, d):
    if S["cal"] == "gregorian":
        return dt.date(y, m, d)
    return dt.date(*j2g(y, m, d))


def month_len(y, m):
    ny, nm = (y + 1, 1) if m == 12 else (y, m + 1)
    return (cal_to_greg(ny, nm, 1) - cal_to_greg(y, m, 1)).days


# ------------------------------------------------------------------ formatting
def kd(s):
    s = str(s)
    if S["lang"] == "ku":
        return s.translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))
    if S["lang"] == "fa":
        return s.translate(str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹"))
    return s


def hm(sec):
    sec = int(sec)
    return kd("%02d:%02d" % (sec // 3600, sec % 3600 // 60))


def hms(sec):
    sec = int(sec)
    return kd("%02d:%02d:%02d" % (sec // 3600, sec % 3600 // 60, sec % 60))


def dur(sec):
    sec = int(sec)
    h, m = sec // 3600, sec % 3600 // 60
    if S["lang"] == "en":
        return "%dh %dm" % (h, m) if h else "%dm" % m
    if h and m:
        return kd("%d %s%s%d %s" % (h, t("hours"), t("and"), m, t("minutes")))
    if h:
        return kd("%d %s" % (h, t("hours")))
    return kd("%d %s" % (m, t("minutes")))


def month_names():
    return MONTHS[S["cal"]][S["lang"]]


def fmt_date(d):
    y, m, dd = cal_ymd(d)
    return "%s %s %s %s" % (WEEKDAYS[S["lang"]][d.weekday()], kd(dd), month_names()[m - 1], kd(y))


def fmt_short(d):
    y, m, dd = cal_ymd(d)
    return "%s %s" % (kd(dd), month_names()[m - 1])


# ------------------------------------------------------------------ themes (Bootstrap-like palettes)
THEMES = {
    "white": dict(prim_d="#0d6efd", prim_n="#6ea8fe", dot="#ced4da"),
    "lavender": dict(prim_d="#5b5fe0", prim_n="#9a9dff", dot="#8f94ff"),
    "sunrise": dict(prim_d="#e8730c", prim_n="#ffb25e", dot="#ffa94d"),
    "spring": dict(prim_d="#12a071", prim_n="#5fe0b2", dot="#4fd1a1"),
    "sky": dict(prim_d="#1a8fe0", prim_n="#6cc4ff", dot="#4db4ff"),
}
SURF_NIGHT = {
    "white": dict(bg="#212529", hd="#2b3035", card="#2b3035", bd="#495057", st="#343a40"),
    "lavender": dict(bg="#12101f", hd="#1c1a35", card="#1c1a35", bd="#2a2850", st="#232048"),
    "sunrise": dict(bg="#1d1409", hd="#2b1d0f", card="#2b1d0f", bd="#46301a", st="#35240f"),
    "spring": dict(bg="#0b1914", hd="#112a20", card="#112a20", bd="#1c4434", st="#173629"),
    "sky": dict(bg="#0a1520", hd="#102539", card="#102539", bd="#1b3f5e", st="#163149"),
}
SURF_DAY = {
    "white": dict(bg="#f8f9fa", hd="#ffffff", card="#ffffff", bd="#dee2e6", st="#ffffff"),
    "lavender": dict(bg="#f6f6ff", hd="#ffffff", card="#f0f0ff", bd="#d9dafc", st="#ffffff"),
    "sunrise": dict(bg="#fffaf3", hd="#ffffff", card="#fff3e3", bd="#ffdcb0", st="#ffffff"),
    "spring": dict(bg="#f4fcf8", hd="#ffffff", card="#e8f8f0", bd="#bfeedc", st="#ffffff"),
    "sky": dict(bg="#f3f9ff", hd="#ffffff", card="#e6f3ff", bd="#bfdcf6", st="#ffffff"),
}


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def to255(c):
    return tuple(int(round(v * 255)) for v in c)


def mix(a, b, f):
    """Hex colour a blended towards b by factor f (0..1)."""
    ca, cb = hex2rgb(a), hex2rgb(b)
    return "#%02x%02x%02x" % tuple(int(round((x + (y - x) * f) * 255)) for x, y in zip(ca, cb))


def palette():
    th = THEMES[S["theme"]]
    night = S["mode"] == "night"
    p = dict((SURF_NIGHT if night else SURF_DAY)[S["theme"]])
    prim = th["prim_n"] if night else th["prim_d"]
    r, g, b = to255(hex2rgb(prim))
    p.update(
        prim=prim,
        onprim="#0b1020" if night else "#ffffff",
        primhover=mix(prim, "#ffffff", .15) if night else mix(prim, "#000000", .12),
        prim12="rgba(%d,%d,%d,.16)" % (r, g, b),
        text="#e9ecef" if night else "#212529",
        sub="#adb5bd" if night else "#6c757d",
        ctext=(1, 1, 1, .66) if night else (.13, .15, .17, .72),
        grid=(1, 1, 1, .09) if night else (0, 0, 0, .09),
    )
    p["ic"] = {
        "ui": (prim, mix(prim, p["card"], .40) if night else mix(prim, "#ffffff", .55)),
        "onprim": (p["onprim"], mix(p["onprim"], prim, .45)),
    }
    return p


CSS_TMPL = """
* { font-family: "Vazirmatn","Noto Sans Arabic","Noto Naskh Arabic",sans-serif; }
.appwin { background: @bg@; }
.plain { color: @text@; }
.okmsg { color: @prim@; font-weight: bold; font-size: 14px; }
.sidepane { background: @bg@; border-left: 1px solid @bd@; border-right: 1px solid @bd@; }
.listitem { background: @st@; border: 1px solid @bd@; border-radius: 10px; padding: 8px 12px; }
.appwin entry, .appwin spinbutton { background: @st@; color: @text@; border: 1px solid @bd@;
                                    border-radius: 8px; padding: 6px 10px; box-shadow: none; }
.appwin spinbutton entry { border: none; background: transparent; padding: 0 4px; }
.appwin spinbutton button { color: @text@; background-image: none; border: none; }
.appwin combobox button { background: @st@; background-image: none; border: 1px solid @bd@;
                          border-radius: 8px; padding: 6px 10px; }
.appwin combobox button label { color: @text@; }
.header { background: @hd@; border-bottom: 1px solid @bd@; padding: 6px 16px; }
.title { color: @text@; font-weight: bold; font-size: 20px; }
.subtitle { color: @sub@; font-size: 13px; }
.streak { color: #fd7e14; font-weight: bold; font-size: 15px; }
.card { background: @card@; border: 1px solid @bd@; border-radius: 16px; padding: 22px;
        box-shadow: 0 2px 10px rgba(0,0,0,.10); }
.card label { color: @text@; }
.card .cardtitle { color: @prim@; font-weight: bold; font-size: 15px; }
.card .cap { color: @sub@; font-size: 14px; }
.card .big { color: @text@; font-weight: 800; font-size: 26px; }
.card .remain { color: @prim@; font-weight: bold; font-size: 14px; }
.card combobox button, .card combobox button label { color: @text@; }
.card combobox button { background: @st@; background-image: none; border: 1px solid @bd@;
                        border-radius: 8px; padding: 6px 10px; }
.appwin button, .popupwin button { border: none; box-shadow: none; background-image: none; }
button.btn-primary { background: @prim@; border-radius: 10px; padding: 14px 20px; }
button.btn-primary:hover { background: @primhover@; }
button.btn-primary label { color: @onprim@; font-weight: bold; font-size: 16px; }
button.btn-outline { background: transparent; border: 1px solid @prim@; border-radius: 10px; padding: 12px 10px; }
button.btn-outline:hover { background: @prim12@; }
button.btn-outline label { color: @prim@; font-weight: 600; font-size: 13px; }
button.back { background: transparent; border: 1px solid @bd@; border-radius: 10px; padding: 8px 12px; }
button.back:hover { background: @prim12@; }
button.back label { color: @text@; }
button.seg { background: @st@; border: 1px solid @bd@; border-radius: 8px; padding: 8px 14px; margin: 0 2px; }
button.seg label { color: @text@; }
button.seg:checked { background: @prim@; border-color: @prim@; }
button.seg:checked label { color: @onprim@; font-weight: bold; }
button.nav { background: @st@; border: 1px solid @bd@; border-radius: 10px; padding: 6px 14px; }
button.nav label { color: @text@; }
.stat { background: @st@; border: 1px solid @bd@; border-radius: 12px; padding: 10px 12px; }
.statv { color: @text@; font-weight: bold; font-size: 16px; }
.statc { color: @sub@; font-size: 12px; }
.period { color: @text@; font-weight: bold; font-size: 15px; }
.subj { color: @text@; font-size: 14px; }
.section { color: @prim@; font-weight: bold; font-size: 14px; }
.popupwin { background: transparent; }
.popup { background: @card@; border: 1px solid @bd@; border-radius: 14px; padding: 14px;
         margin: 12px; box-shadow: 0 6px 22px rgba(0,0,0,.35); }
.popup label { color: @text@; }
.popup .ptitle { font-weight: 800; font-size: 22px; }
.popup .ptime { color: @prim@; font-weight: 800; font-size: 20px; }
.popup .pcap { color: @sub@; font-weight: bold; font-size: 12px; }
.btngroup { background: @st@; border: 1px solid @bd@; border-radius: 12px; padding: 6px; }
.popup button.btn-primary { padding: 8px 6px; border-radius: 8px; }
.popup button.btn-primary label { font-size: 12px; }
.popup button.btn-outline { padding: 8px 6px; border-radius: 8px; }
.popup button.btn-outline label { font-size: 12px; }
.popup .stat { padding: 8px 10px; }
.popup .statv { font-size: 14px; }
progressbar trough { min-height: 8px; background: @bd@; border-radius: 4px; border: none; }
progressbar progress { min-height: 8px; background: @prim@; border-radius: 4px; border: none; }
button.iconbtn { background: transparent; border: none; padding: 8px; border-radius: 10px; }
button.iconbtn:hover { background: @prim12@; }
button.dropdown-toggle { background: @st@; border: 1px solid @bd@; border-radius: 8px; padding: 8px 12px; }
button.dropdown-toggle label { color: @text@; }
button.dropdown-toggle:checked { border-color: @prim@; }
.dropdown { background: @card@; border: 1px solid @bd@; border-radius: 10px; padding: 6px;
            box-shadow: 0 6px 18px rgba(0,0,0,.25); }
button.dd-item { background: transparent; background-image: none; border: none; box-shadow: none;
                 border-radius: 8px; padding: 8px 12px; }
button.dd-item label { color: @text@; }
button.dd-item:hover { background: @prim12@; }
button.dd-item.active label { color: @prim@; font-weight: bold; }
.ddmenu { background: @card@; border: 1px solid @bd@; border-radius: 10px; padding: 6px; }
.ddmenu menuitem { padding: 8px 12px; border-radius: 8px; background: transparent; }
.ddmenu menuitem label { color: @text@; }
.ddmenu menuitem:hover { background: @prim12@; }
"""


def build_css(p):
    css = CSS_TMPL
    for k in ("bg", "hd", "bd", "card", "st", "text", "sub", "prim", "onprim", "primhover", "prim12"):
        css = css.replace("@%s@" % k, p[k])
    return css.encode()


# ------------------------------------------------------------------ database
class DB:
    def __init__(self):
        d = os.path.expanduser("~/.local/share/study-tracker")
        os.makedirs(d, exist_ok=True)
        self.dir = d
        self.c = sqlite3.connect(os.path.join(d, "data.db"))
        self.c.executescript(
            "CREATE TABLE IF NOT EXISTS sessions(id INTEGER PRIMARY KEY, start TEXT, "
            "seconds INTEGER, subject TEXT);"
            "CREATE TABLE IF NOT EXISTS settings(k TEXT PRIMARY KEY, v TEXT);")
        self.c.commit()

    def get(self, k, default=None):
        r = self.c.execute("SELECT v FROM settings WHERE k=?", (k,)).fetchone()
        return r[0] if r else default

    def set(self, k, v):
        self.c.execute("INSERT OR REPLACE INTO settings VALUES(?,?)", (k, str(v)))
        self.c.commit()

    def between(self, lo, hi):
        rows = self.c.execute(
            "SELECT start, seconds, subject FROM sessions WHERE start>=? AND start<? ORDER BY start",
            (lo.isoformat(), hi.isoformat())).fetchall()
        return [(dt.datetime.fromisoformat(s), sec, sub) for s, sec, sub in rows]

    def add(self, start, seconds, subject):
        cur = self.c.execute("INSERT INTO sessions(start,seconds,subject) VALUES(?,?,?)",
                             (start.isoformat(timespec="seconds"), int(seconds), subject))
        self.c.commit()
        return cur.lastrowid

    def update(self, rid, seconds):
        self.c.execute("UPDATE sessions SET seconds=? WHERE id=?", (int(seconds), rid))
        self.c.commit()

    def delete(self, rid):
        self.c.execute("DELETE FROM sessions WHERE id=?", (rid,))
        self.c.commit()

    def day_total(self, d):
        return sum(s for _, s, _ in self.between(d, d + dt.timedelta(days=1)))

    def clear_range(self, lo, hi):
        self.c.execute("DELETE FROM sessions WHERE start>=? AND start<?", (lo.isoformat(), hi.isoformat()))
        self.c.commit()

    def clear_all(self):
        self.c.execute("DELETE FROM sessions")
        self.c.commit()


# ------------------------------------------------------------------ drawing / icon helpers
def put_text(cr, widget, s, x, y, size=9, color=(1, 1, 1, .6), bold=False):
    layout = widget.create_pango_layout(s)
    layout.set_font_description(Pango.FontDescription("%s %s %s" % (FONT, "Bold" if bold else "", size)))
    w, h = layout.get_pixel_size()
    cr.set_source_rgba(*color)
    cr.move_to(x - w / 2, y - h / 2)
    PangoCairo.show_layout(cr, layout)


def rounded(cr, x, y, w, h, r):
    r = max(0, min(r, w / 2, h / 2))
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    cr.line_to(x + w, y + h)
    cr.line_to(x, y + h)
    cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    cr.close_path()


ICON_DIRS = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons"),
             os.path.expanduser("~/.local/share/study-tracker/icons")]
_ICON_CACHE = {}


def icon_path(name):
    for d in ICON_DIRS:
        p = os.path.join(d, name + ".png")
        if os.path.exists(p):
            return p
    return None


def tint_pixbuf(pb, c1, c2):
    """Recolour a two-tone icon: dark source tone -> c1, light source tone -> c2 (alpha kept)."""
    w, h, rs, nc = pb.get_width(), pb.get_height(), pb.get_rowstride(), pb.get_n_channels()
    data = bytearray(pb.get_pixels())
    for y in range(h):
        row = y * rs
        for x in range(w):
            i = row + x * nc
            lum = (0.299 * data[i] + 0.587 * data[i + 1] + 0.114 * data[i + 2]) / 255.0
            f = min(1.0, max(0.0, (lum - 0.34) / 0.34))
            data[i] = int(c1[0] + (c2[0] - c1[0]) * f)
            data[i + 1] = int(c1[1] + (c2[1] - c1[1]) * f)
            data[i + 2] = int(c1[2] + (c2[2] - c1[2]) * f)
    return GdkPixbuf.Pixbuf.new_from_bytes(GLib.Bytes.new(bytes(data)), GdkPixbuf.Colorspace.RGB,
                                           pb.get_has_alpha(), 8, w, h, rs)


def icon_image(name, size=24, ctx="ui"):
    p = icon_path(name)
    if p and PAL:
        c1, c2 = PAL["ic"][ctx]
        key = (name, size, c1, c2)
        try:
            if key not in _ICON_CACHE:
                pb = GdkPixbuf.Pixbuf.new_from_file_at_size(p, size * 2, size * 2)
                _ICON_CACHE[key] = tint_pixbuf(pb, to255(hex2rgb(c1)), to255(hex2rgb(c2)))
            pb = _ICON_CACHE[key]
            try:
                surf = Gdk.cairo_surface_create_from_pixbuf(pb, 2, None)
                return Gtk.Image.new_from_surface(surf)
            except Exception:
                return Gtk.Image.new_from_pixbuf(pb.scale_simple(size, size, GdkPixbuf.InterpType.BILINEAR))
        except Exception:
            pass
    return Gtk.Label(label="")


def icon_label(name, text, size=22, ctx="ui"):
    box = Gtk.Box(spacing=8)
    box.pack_start(icon_image(name, size, ctx), False, False, 0)
    box.pack_start(Gtk.Label(label=text), False, False, 0)
    return box


def logo_image(width, rgba):
    """Kurd Linux logo (black line-art with alpha) recoloured to the given Gdk.RGBA."""
    p = icon_path("kurdlinux")
    if not p:
        return Gtk.Label(label="Kurd Linux")
    try:
        pb = GdkPixbuf.Pixbuf.new_from_file_at_size(p, width * 2, width * 2)
        col = (int(rgba.red * 255), int(rgba.green * 255), int(rgba.blue * 255))
        pb = tint_pixbuf(pb, col, col)
        try:
            return Gtk.Image.new_from_surface(Gdk.cairo_surface_create_from_pixbuf(pb, 2, None))
        except Exception:
            return Gtk.Image.new_from_pixbuf(
                pb.scale_simple(pb.get_width() // 2, pb.get_height() // 2, GdkPixbuf.InterpType.BILINEAR))
    except Exception:
        return Gtk.Label(label="Kurd Linux")


def set_button(btn, icon, text, vertical=False, size=24, ctx="ui"):
    old = btn.get_child()
    if old:
        btn.remove(old)
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL if vertical else Gtk.Orientation.HORIZONTAL,
                  spacing=6 if vertical else 8)
    box.set_halign(Gtk.Align.CENTER)
    box.pack_start(icon_image(icon, size, ctx), False, False, 0)
    if text:
        lbl = Gtk.Label(label=text)
        lbl.set_line_wrap(True)
        lbl.set_justify(Gtk.Justification.CENTER)
        box.pack_start(lbl, False, False, 0)
    btn.add(box)
    btn.show_all()


ICON_SVG = ('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'
            '<circle cx="32" cy="32" r="26" fill="none" stroke="#6ea8fe" stroke-width="9"/>'
            '<path fill="#ffffff" d="M29 17h6v15l9 5-3 5-12-7z"/></svg>')


# ---- SNI BEGIN ---------------------------------------------------------------
SNI_XML = """
<node>
 <interface name="org.kde.StatusNotifierItem">
  <property name="Category" type="s" access="read"/>
  <property name="Id" type="s" access="read"/>
  <property name="Title" type="s" access="read"/>
  <property name="Status" type="s" access="read"/>
  <property name="WindowId" type="i" access="read"/>
  <property name="IconName" type="s" access="read"/>
  <property name="IconPixmap" type="a(iiay)" access="read"/>
  <property name="OverlayIconName" type="s" access="read"/>
  <property name="OverlayIconPixmap" type="a(iiay)" access="read"/>
  <property name="AttentionIconName" type="s" access="read"/>
  <property name="AttentionIconPixmap" type="a(iiay)" access="read"/>
  <property name="AttentionMovieName" type="s" access="read"/>
  <property name="ToolTip" type="(sa(iiay)ss)" access="read"/>
  <property name="ItemIsMenu" type="b" access="read"/>
  <property name="Menu" type="o" access="read"/>
  <property name="XAyatanaLabel" type="s" access="read"/>
  <property name="XAyatanaLabelGuide" type="s" access="read"/>
  <property name="XAyatanaOrderingIndex" type="u" access="read"/>
  <method name="ContextMenu"><arg type="i" name="x" direction="in"/><arg type="i" name="y" direction="in"/></method>
  <method name="Activate"><arg type="i" name="x" direction="in"/><arg type="i" name="y" direction="in"/></method>
  <method name="SecondaryActivate"><arg type="i" name="x" direction="in"/><arg type="i" name="y" direction="in"/></method>
  <method name="Scroll"><arg type="i" name="delta" direction="in"/><arg type="s" name="orientation" direction="in"/></method>
  <signal name="NewTitle"/>
  <signal name="NewIcon"/>
  <signal name="NewAttentionIcon"/>
  <signal name="NewOverlayIcon"/>
  <signal name="NewToolTip"/>
  <signal name="NewStatus"><arg type="s" name="status"/></signal>
  <signal name="XAyatanaNewLabel"><arg type="s" name="label"/><arg type="s" name="guide"/></signal>
 </interface>
</node>
"""


def pixbuf_to_argb(pb):
    """GdkPixbuf (RGB/RGBA) -> (w, h, ARGB32 bytes) as the StatusNotifierItem spec wants."""
    w, h, rs, nc = pb.get_width(), pb.get_height(), pb.get_rowstride(), pb.get_n_channels()
    data = pb.get_pixels()
    out = bytearray()
    for y in range(h):
        base = y * rs
        for x in range(w):
            i = base + x * nc
            a = data[i + 3] if nc == 4 else 255
            out += bytes((a, data[i], data[i + 1], data[i + 2]))
    return w, h, bytes(out)


class TrayItem:
    """Minimal StatusNotifierItem: a left-click calls on_activate(x, y) instead of opening a menu."""
    PATH = "/StatusNotifierItem"
    IFACE = "org.kde.StatusNotifierItem"

    def __init__(self, ident, title, on_activate, on_context=None, on_secondary=None):
        self.ident, self.title = ident, title
        self.cb_activate, self.cb_context, self.cb_secondary = on_activate, on_context, on_secondary
        self.pixmap = []
        self.label, self.guide = "", ""
        self.acquired = self.watcher_up = self.registered = False
        self.bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
        info = Gio.DBusNodeInfo.new_for_xml(SNI_XML).interfaces[0]
        self.reg_id = self.bus.register_object(self.PATH, info, self._on_call, self._on_get, None)
        self.name = "org.kde.StatusNotifierItem-%d-1" % os.getpid()
        Gio.bus_own_name_on_connection(self.bus, self.name, Gio.BusNameOwnerFlags.NONE,
                                       self._on_acquired, None)
        Gio.bus_watch_name_on_connection(self.bus, "org.kde.StatusNotifierWatcher",
                                         Gio.BusNameWatcherFlags.NONE,
                                         self._watcher_appeared, self._watcher_vanished)

    # --- registration with the shell's StatusNotifierWatcher
    def _on_acquired(self, conn, name):
        self.acquired = True
        self._register()

    def _watcher_appeared(self, conn, name, owner):
        self.watcher_up = True
        self._register()

    def _watcher_vanished(self, conn, name):
        self.watcher_up = False
        self.registered = False

    def _register(self):
        if not (self.acquired and self.watcher_up) or self.registered:
            return
        self.bus.call("org.kde.StatusNotifierWatcher", "/StatusNotifierWatcher",
                      "org.kde.StatusNotifierWatcher", "RegisterStatusNotifierItem",
                      GLib.Variant("(s)", (self.name,)), None, Gio.DBusCallFlags.NONE, -1, None,
                      self._registered_cb)

    def _registered_cb(self, bus, res):
        try:
            bus.call_finish(res)
            self.registered = True
        except Exception as e:
            print("[study-tracker] tray registration failed:", e)

    # --- D-Bus object
    def _props(self):
        px = GLib.Variant("a(iiay)", [(w, h, d) for w, h, d in self.pixmap])
        empty = GLib.Variant("a(iiay)", [])
        return {
            "Category": GLib.Variant("s", "ApplicationStatus"),
            "Id": GLib.Variant("s", self.ident),
            "Title": GLib.Variant("s", self.title),
            "Status": GLib.Variant("s", "Active"),
            "WindowId": GLib.Variant("i", 0),
            "IconName": GLib.Variant("s", ""),
            "IconPixmap": px,
            "OverlayIconName": GLib.Variant("s", ""),
            "OverlayIconPixmap": empty,
            "AttentionIconName": GLib.Variant("s", ""),
            "AttentionIconPixmap": empty,
            "AttentionMovieName": GLib.Variant("s", ""),
            "ToolTip": GLib.Variant("(sa(iiay)ss)", ("", [], self.title, "")),
            "ItemIsMenu": GLib.Variant("b", False),
            "Menu": GLib.Variant("o", "/NO_DBUSMENU"),
            "XAyatanaLabel": GLib.Variant("s", self.label),
            "XAyatanaLabelGuide": GLib.Variant("s", self.guide),
            "XAyatanaOrderingIndex": GLib.Variant("u", 0),
        }

    def _on_get(self, conn, sender, path, iface, prop):
        return self._props().get(prop)

    def _on_call(self, conn, sender, path, iface, method, params, inv):
        try:
            a = params.unpack()
            cb = {"Activate": self.cb_activate, "ContextMenu": self.cb_context or self.cb_activate,
                  "SecondaryActivate": self.cb_secondary}.get(method)
            if cb:
                GLib.idle_add(lambda: (cb(a[0], a[1]), False)[1])
        except Exception as e:
            print("[study-tracker] tray call error:", e)
        inv.return_value(None)

    def _emit(self, name, params=None):
        try:
            self.bus.emit_signal(None, self.PATH, self.IFACE, name, params)
        except Exception:
            pass

    # --- updates
    def set_icon(self, w, h, data):
        self.pixmap = [(w, h, data)]
        self._emit("NewIcon")

    def set_label(self, label, guide=""):
        if (label, guide) != (self.label, self.guide):
            self.label, self.guide = label, guide
            self._emit("XAyatanaNewLabel", GLib.Variant("(ss)", (label, guide)))
# ---- SNI END -----------------------------------------------------------------


# ------------------------------------------------------------------ app
class App(Gtk.Window):
    def __init__(self):
        super().__init__()
        self.db = DB()
        for k in S:
            S[k] = self.db.get(k, S[k])
        if S["theme"] not in THEMES:
            S["theme"] = "white"
        self.set_resizable(False)
        self.set_position(Gtk.WindowPosition.CENTER)
        wi = icon_path("stopwatch")
        if wi:
            self.set_icon_from_file(wi)
        self.get_style_context().add_class("appwin")
        self.running = False
        self.rowid = None
        self.t0 = 0.0
        self.elapsed = 0.0
        self.saved = 0
        self.base = 0
        self.ticks = 0
        self.kind = "week"
        self.offset = 0
        self.chart = ([0], [""], 0)
        self.goal = int(self.db.get("goal", 2 * 3600))
        self.mode = self.db.get("timer_mode", "stopwatch")
        self.limit = int(self.db.get("limit_min", 25)) * 60
        self.subjects = json.loads(self.db.get("subjects", json.dumps([t("general")], ensure_ascii=False)))
        self.subject = self.subjects[0]
        self.side_open = None
        self._tick_id = 0
        self._anchor_right = None
        self._win_y = 0
        self._last_x = None
        self._animate_until = 0.0
        self._drawer_open = False
        self.tray = None
        self._panel_hidden_at = 0.0
        self.css_provider = Gtk.CssProvider()
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), self.css_provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.ind = None
        self._last_label = None
        self._last_menu = None
        self._last_stats = None
        self.apply_css()
        self.setup_indicator()
        self.rebuild_ui()
        self.connect("delete-event", self.on_close)
        GLib.timeout_add(500, self.tick)

    # ----- appearance
    def apply_css(self):
        PAL.clear()
        PAL.update(palette())
        self.P = PAL
        self.css_provider.load_from_data(build_css(PAL))
        for w in (getattr(self, "ring", None), getattr(self, "chart_area", None)):
            if w:
                w.queue_draw()
        self.update_ind_icon()

    def rebuild_ui(self):
        Gtk.Widget.set_default_direction(Gtk.TextDirection.RTL if rtl() else Gtk.TextDirection.LTR)
        self.set_direction(Gtk.TextDirection.RTL if rtl() else Gtk.TextDirection.LTR)
        self.set_title(t("app_title"))
        old = self.get_child()
        if old:
            self.remove(old)
            old.destroy()
        root = Gtk.Box()
        main = self.build_today()
        main.set_size_request(WIN_W, WIN_H)
        root.pack_start(main, False, False, 0)
        self.side = Gtk.Stack()
        self.side.get_style_context().add_class("sidepane")
        self.side.set_size_request(SIDE_W, WIN_H)
        for name, page in (("reports", self.build_reports()), ("subjects", self.build_subjects_pane()),
                           ("add", self.build_add_pane())):
            self.side.add_named(page, name)
        self.revealer = Gtk.Revealer()  # in RTL GTK mirrors the direction automatically
        self.revealer.set_transition_type(Gtk.RevealerTransitionType.SLIDE_RIGHT)
        self.revealer.set_transition_duration(280)
        self.revealer.add(self.side)
        root.pack_start(self.revealer, False, False, 0)
        self.add(root)
        root.show_all()
        if self.side_open:  # keep the drawer open after a rebuild (e.g. theme / language change)
            self.side.set_visible_child_name(self.side_open)
            self.revealer.set_transition_duration(0)
            self.revealer.set_reveal_child(True)
            self.revealer.set_transition_duration(280)
        self.fill_combo()
        self.build_ind_menu()
        self.build_panel()
        self.refresh_today()
        self.refresh_reports()
        self.rebuild_subject_list()
        self.reset_add_form()

    # ----- side pane: reports / subjects / add time slide out like a drawer
    def _begin_drawer(self, opening):
        self._drawer_open = opening
        self._last_x = None
        self._anchor_right = None
        if rtl():  # keep the main pane in place: the window grows towards the left
            try:
                x, y = self.get_position()
                w, _h = self.get_size()
                self._anchor_right, self._win_y = x + w, y
            except Exception:
                pass
        self.revealer.set_reveal_child(opening)
        self._animate_until = time.monotonic() + 0.42
        if not self._tick_id:
            self._tick_id = self.add_tick_callback(self._drawer_tick)

    def _drawer_tick(self, widget, clock):
        if self._anchor_right is not None:
            x = self._anchor_right - (WIN_W + self.revealer.get_allocated_width())
            if x != self._last_x:
                self._last_x = x
                try:
                    self.move(x, self._win_y)
                except Exception:
                    pass
        if time.monotonic() > self._animate_until:
            self._tick_id = 0
            if not self._drawer_open:
                self.resize(1, 1)
            return False
        return True

    def open_side(self, name):
        if self.side_open == name:
            self.close_side()
            return
        first = self.side_open is None
        self.side_open = name
        if name == "reports":
            self.refresh_reports()
        elif name == "subjects":
            self.rebuild_subject_list()
        elif name == "add":
            self.reset_add_form()
        self.side.set_visible_child_name(name)
        if first:
            self._begin_drawer(True)

    def close_side(self, *_):
        if self.side_open is None:
            return
        self.side_open = None
        self._begin_drawer(False)

    def show_reports(self, *_):
        self.open_side("reports")

    def open_subjects(self, *_):
        self.open_side("subjects")

    def open_manual(self, *_):
        self.open_side("add")

    def toggle_mode(self, *_):
        S["mode"] = "day" if S["mode"] == "night" else "night"
        self.db.set("mode", S["mode"])
        self.apply_css()
        GLib.idle_add(self.rebuild_ui)

    # ----- header
    def header(self, title=None, icon="stopwatch", close=False):
        box = Gtk.Box(spacing=12)
        box.get_style_context().add_class("header")
        box.pack_start(icon_image(icon, 32), False, False, 0)
        if close:  # side-pane header: icon, title, close button at the far end
            lbl = Gtk.Label(label=title, xalign=0)
            lbl.get_style_context().add_class("title")
            box.pack_start(lbl, False, False, 0)
            b = Gtk.Button(label="✕")
            b.get_style_context().add_class("back")
            b.connect("clicked", self.close_side)
            box.pack_end(b, False, False, 0)
            box.set_size_request(-1, HEADER_H)
            for c in box.get_children():
                c.set_valign(Gtk.Align.CENTER)
            return box, None, None
        v = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        title_l = Gtk.Label(label=t("app_title"), xalign=0)
        title_l.get_style_context().add_class("title")
        sub = Gtk.Label(label="", xalign=0)
        sub.get_style_context().add_class("subtitle")
        v.pack_start(title_l, False, False, 0)
        v.pack_start(sub, False, False, 0)
        box.pack_start(v, False, False, 0)
        mb = Gtk.Button()
        set_button(mb, "moon" if S["mode"] == "day" else "sun", "", size=20)
        mb.get_style_context().add_class("iconbtn")
        mb.connect("clicked", self.toggle_mode)
        box.pack_end(mb, False, False, 0)
        streak = Gtk.Label()
        streak.get_style_context().add_class("streak")
        box.pack_end(streak, False, False, 6)
        box.set_size_request(-1, HEADER_H)
        for c in box.get_children():
            c.set_valign(Gtk.Align.CENTER)
        return box, sub, streak

    # ----- today page
    def build_today(self):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        hdr, self.sub_today, self.streak_today = self.header()
        page.pack_start(hdr, False, False, 0)

        card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        card.get_style_context().add_class("card")
        card.set_margin_start(16)
        card.set_margin_end(16)
        card.set_margin_top(18)
        page.pack_start(card, False, False, 0)

        ct = Gtk.Box(spacing=8)
        ct.pack_start(icon_image("goal", 26), False, False, 0)
        ctl = Gtk.Label(label=t("goal_today"), xalign=0)
        ctl.get_style_context().add_class("cardtitle")
        ct.pack_start(ctl, False, False, 0)
        card.pack_start(ct, False, False, 0)

        mid = Gtk.Box(spacing=14)
        card.pack_start(mid, False, False, 0)
        self.goal_lbl = self.stat_col(mid, t("goal"))
        self.done_lbl = self.stat_col(mid, t("done"))
        self.ring = Gtk.DrawingArea()
        self.ring.set_size_request(190, 190)
        self.ring.connect("draw", self.draw_ring)
        mid.pack_start(self.ring, True, True, 0)

        self.live_lbl = Gtk.Label(label="")
        self.live_lbl.get_style_context().add_class("remain")
        card.pack_start(self.live_lbl, False, False, 0)

        srow = Gtk.Box(spacing=8)
        srow.pack_start(Gtk.Label(label=t("subject")), False, False, 0)
        self.subj_btn = Gtk.Button()
        self.subj_btn.get_style_context().add_class("dropdown-toggle")
        hb = Gtk.Box(spacing=8)
        self.subj_lbl = Gtk.Label(label="", xalign=0)
        hb.pack_start(self.subj_lbl, True, True, 0)
        hb.pack_end(Gtk.Label(label="▾"), False, False, 0)
        self.subj_btn.add(hb)
        self.subj_btn.connect("clicked", self.open_subject_menu)
        srow.pack_start(self.subj_btn, True, True, 0)
        card.pack_start(srow, False, False, 0)

        r1 = Gtk.Box(spacing=10)
        self.start_btn = Gtk.Button()
        self.start_btn.get_style_context().add_class("btn-primary")
        self.start_btn.connect("clicked", self.toggle)
        r1.pack_start(self.start_btn, False, False, 0)
        sb = Gtk.Button()
        set_button(sb, "settings", t("settings_btn"))
        sb.get_style_context().add_class("btn-outline")
        sb.connect("clicked", self.open_settings)
        r1.pack_start(sb, True, True, 0)
        card.pack_start(r1, False, False, 0)
        self.set_start_label()

        r2 = Gtk.Box(spacing=10, homogeneous=True)
        for icon, text, cb in (("chart", t("reports"), self.show_reports),
                               ("subjects", t("subjects"), self.open_subjects),
                               ("add", t("add_time"), self.open_manual)):
            b = Gtk.Button()
            set_button(b, icon, text, vertical=True)
            b.get_style_context().add_class("btn-outline")
            b.connect("clicked", cb)
            r2.pack_start(b, True, True, 0)
        card.pack_start(r2, False, False, 0)
        return page

    def set_start_label(self):
        if self.running:
            set_button(self.start_btn, "pause", t("pause"), ctx="onprim")
        else:
            set_button(self.start_btn, "play", t("resume") if self.base > 0 else t("start"), ctx="onprim")

    def stat_col(self, parent, caption):
        v = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        v.set_valign(Gtk.Align.CENTER)
        c = Gtk.Label(label=caption, xalign=0)
        c.get_style_context().add_class("cap")
        val = Gtk.Label(label="", xalign=0)
        val.get_style_context().add_class("big")
        v.pack_start(c, False, False, 0)
        v.pack_start(val, False, False, 0)
        parent.pack_start(v, False, False, 0)
        return val

    def fill_combo(self):
        if self.subject not in self.subjects:
            self.subject = self.subjects[0]
        self.subj_lbl.set_text(self.subject)

    def open_subject_menu(self, *_):
        menu = Gtk.Menu()
        menu.get_style_context().add_class("ddmenu")
        menu.set_size_request(self.subj_btn.get_allocated_width(), -1)
        for name in self.subjects:
            mi = Gtk.MenuItem(label=("✓  " if name == self.subject else "      ") + name)
            mi.connect("activate", lambda _m, n=name: self.select_subject(n))
            menu.append(mi)
        menu.show_all()
        self._subj_menu = menu  # keep a reference while it is open
        menu.popup_at_widget(self.subj_btn, Gdk.Gravity.SOUTH_WEST, Gdk.Gravity.NORTH_WEST, None)

    def select_subject(self, name):
        if name == self.subject:
            return
        if self.running:
            self.pause()
            self.subject = name
            self.start()
        else:
            self.subject = name
        self.fill_combo()

    def draw_ring(self, w, cr):
        W, H = w.get_allocated_width(), w.get_allocated_height()
        cx, cy = W / 2, H / 2
        r = min(W, H) / 2 - 4
        prim = hex2rgb(PAL["prim"])
        text = hex2rgb(PAL["text"])
        cr.set_source_rgba(prim[0], prim[1], prim[2], .07)
        cr.arc(cx, cy, r, 0, 2 * math.pi)
        cr.fill()
        cr.set_source_rgba(prim[0], prim[1], prim[2], .10)
        cr.arc(cx, cy, r * .88, 0, 2 * math.pi)
        cr.fill()
        R, lw = r * .68, r * .14
        cr.set_line_width(lw)
        cr.set_source_rgba(text[0], text[1], text[2], .12)
        cr.arc(cx, cy, R, 0, 2 * math.pi)
        cr.stroke()
        frac = (self.base + self.current()) / self.goal if self.goal else 0
        if frac > 0:
            cr.set_source_rgba(prim[0], prim[1], prim[2], 1)
            cr.set_line_cap(1)
            if frac >= 1:
                cr.arc(cx, cy, R, 0, 2 * math.pi)
            else:
                cr.arc(cx, cy, R, -math.pi / 2, -math.pi / 2 + 2 * math.pi * frac)
            cr.stroke()
        put_text(cr, w, kd("%d%%" % int(frac * 100)), cx, cy - 8, 20, text + (1,), True)
        put_text(cr, w, t("of_goal"), cx, cy + 22, 10, text + (.65,))

    def current(self):
        return (self.elapsed + time.monotonic() - self.t0) if self.running else 0

    def day_done(self):
        return self.base + self.current()

    def refresh_today(self):
        today = dt.date.today()
        total = self.db.day_total(today)
        self.base = total - (self.saved if self.running else 0)
        self.sub_today.set_text(fmt_date(today))
        self.streak_today.set_text("◎ " + kd(self.streak()))
        self.update_labels()
        self.set_start_label()

    def update_labels(self):
        self.goal_lbl.set_text(hm(self.goal))
        self.done_lbl.set_text(hm(self.day_done()))
        self.ring.queue_draw()
        if self.running:
            txt = "%s %s" % (t("now"), hms(self.current()))
            if self.mode == "timer":
                txt += "   |   %s %s" % (t("left"), hms(max(0, self.limit - self.current())))
            self.live_lbl.set_text(txt)
        else:
            self.live_lbl.set_text("")
        self.update_indicator()

    def streak(self):
        if not self.goal:
            return 0
        today = dt.date.today()
        d = today if self.db.day_total(today) >= self.goal else today - dt.timedelta(days=1)
        n = 0
        while self.db.day_total(d) >= self.goal and n < 3650:
            n += 1
            d -= dt.timedelta(days=1)
        return n

    # ----- timer
    def toggle(self, *_):
        self.pause() if self.running else self.start()

    def start(self):
        if self.running:
            return
        self.refresh_today()
        self.rowid = self.db.add(dt.datetime.now(), 0, self.subject)
        self.saved = 0
        self.t0 = time.monotonic()
        self.elapsed = 0.0
        self.running = True
        self.ticks = 0
        self.set_start_label()

    def pause(self):
        if not self.running:
            return
        secs = int(self.current())
        self.running = False
        if secs < 1:
            self.db.delete(self.rowid)
        else:
            self.db.update(self.rowid, secs)
        self.rowid = None
        self.saved = 0
        self.refresh_today()
        self.refresh_reports()

    def tick(self):
        if self.running:
            self.ticks += 1
            if self.ticks % 20 == 0:
                self.saved = int(self.current())
                self.db.update(self.rowid, self.saved)
                if self.side_open == "reports":
                    self.refresh_reports()
                else:
                    self.update_tray_stats()
            if self.mode == "timer" and self.current() >= self.limit:
                self.pause()
                self.notify()
        self.update_labels()
        return True

    def make_dialog(self, title, height=-1, parent=None):
        d = Gtk.Dialog(title=title, transient_for=parent or self, modal=True)
        d.set_resizable(False)
        d.set_size_request(DLG_W, height)
        d.set_position(Gtk.WindowPosition.CENTER_ON_PARENT)
        return d

    def confirm(self, text, parent=None):
        d = self.make_dialog(t("app_title"), parent=parent)
        d.add_buttons(t("no"), Gtk.ResponseType.NO, t("yes"), Gtk.ResponseType.YES)
        lbl = Gtk.Label(label=text)
        lbl.set_line_wrap(True)
        lbl.set_justify(Gtk.Justification.CENTER)
        for side in ("start", "end", "top", "bottom"):
            getattr(lbl, "set_margin_" + side)(20)
        d.get_content_area().pack_start(lbl, True, True, 0)
        d.show_all()
        ok = d.run() == Gtk.ResponseType.YES
        d.destroy()
        return ok

    def reset_today(self, parent):
        if not self.confirm(t("reset_today_q"), parent):
            return
        self.pause()
        today = dt.date.today()
        self.db.clear_range(today, today + dt.timedelta(days=1))
        self.refresh_today()
        self.refresh_reports()

    def reset_all(self, parent):
        if not self.confirm(t("reset_all_q"), parent):
            return
        self.pause()
        self.db.clear_all()
        self.refresh_today()
        self.refresh_reports()

    def notify(self):
        Gdk.beep()
        try:
            cmd = ["notify-send", t("app_title"), t("timer_done")]
            ip = icon_path("teacup")
            if ip:
                cmd[1:1] = ["-i", ip]
            subprocess.Popen(cmd)
        except OSError:
            pass
        self.show_window()
        m = self.make_dialog(t("app_title"))
        m.add_button(t("ok"), Gtk.ResponseType.OK)
        box = m.get_content_area()
        for side in ("start", "end", "top", "bottom"):
            getattr(box, "set_margin_" + side)(20)
        box.set_spacing(12)
        box.pack_start(icon_image("teacup", 96), False, False, 0)
        box.pack_start(Gtk.Label(label=t("timer_done")), False, False, 0)
        m.show_all()
        m.run()
        m.destroy()

    # ----- close / indicator
    def tray_available(self):
        try:
            bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
            r = bus.call_sync("org.freedesktop.DBus", "/org/freedesktop/DBus", "org.freedesktop.DBus",
                              "NameHasOwner", GLib.Variant("(s)", ("org.kde.StatusNotifierWatcher",)),
                              GLib.VariantType("(b)"), Gio.DBusCallFlags.NONE, -1, None)
            return bool(r.unpack()[0])
        except Exception:
            return False

    def on_close(self, *_):
        if (self.tray or self.ind) and self.tray_available():  # keep running in the top bar
            self.hide()
            return True
        self.pause()
        return False

    def quit_app(self, *_):
        self.pause()
        Gtk.main_quit()

    def show_window(self, *_):
        self.show_all()
        self.present()

    def tray_pixbuf(self):
        src = icon_path("stopwatch")
        if not src:
            return None
        c1 = THEMES[S["theme"]]["prim_n"]
        pb = GdkPixbuf.Pixbuf.new_from_file_at_size(src, 64, 64)
        return tint_pixbuf(pb, to255(hex2rgb(c1)), to255(hex2rgb(mix(c1, "#000000", .5))))

    def make_ind_icon(self):
        """Tinted tray icon file for the AppIndicator fallback (one file per theme)."""
        icon_dir = os.path.join(self.db.dir, "icons")
        os.makedirs(icon_dir, exist_ok=True)
        out = os.path.join(icon_dir, "study-tracker-%s.png" % S["theme"])
        try:
            pb = self.tray_pixbuf()
            if pb:
                pb.savev(out, "png", [], [])
                return out
        except Exception:
            pass
        out = os.path.join(icon_dir, "study-tracker.svg")
        with open(out, "w") as f:
            f.write(ICON_SVG)
        return out

    def setup_indicator(self):
        # 1) own StatusNotifierItem: a click opens the quick panel right under the icon
        if os.environ.get("STUDY_TRACKER_TRAY", "sni") == "sni":
            try:
                self.tray = TrayItem("study-tracker", t("app_title"), self.tray_activate,
                                     self.tray_activate, self.tray_secondary)
                self.update_ind_icon()
                print("[study-tracker] tray: StatusNotifierItem")
                return
            except Exception as e:
                print("[study-tracker] StatusNotifierItem failed:", e)
                self.tray = None
        # 2) fallback: classic AppIndicator menu
        if not AppIndicator:
            print("[study-tracker] AppIndicator library missing:", IND_ERR)
            return
        try:
            path = self.make_ind_icon()
            self.ind = AppIndicator.Indicator.new_with_path(
                "study-tracker", path,
                AppIndicator.IndicatorCategory.APPLICATION_STATUS, os.path.dirname(path))
            self.ind.set_status(AppIndicator.IndicatorStatus.ACTIVE)
            print("[study-tracker] tray: AppIndicator menu")
        except Exception as e:
            print("[study-tracker] indicator failed:", e)
            self.ind = None

    def update_ind_icon(self):
        try:
            if self.tray:
                pb = self.tray_pixbuf()
                if pb:
                    self.tray.set_icon(*pixbuf_to_argb(pb))
            elif self.ind:
                self.ind.set_icon_full(self.make_ind_icon(), t("app_title"))
        except Exception:
            pass

    def tray_activate(self, x=0, y=0):
        if getattr(self, "panel", None) and self.panel.get_visible():
            self.panel.hide()
        elif time.monotonic() - self._panel_hidden_at > 0.35:  # click that just closed it by focus-out
            self.show_panel(x, y)

    def tray_secondary(self, x=0, y=0):
        self.toggle()

    def build_ind_menu(self):
        if not self.ind:
            return
        menu = Gtk.Menu()
        self.mi_today = Gtk.MenuItem(label="")
        self.mi_today.connect("activate", self.show_panel)
        self.mi_toggle = Gtk.MenuItem(label="")
        self.mi_toggle.connect("activate", self.toggle)
        mi_show = Gtk.MenuItem(label=t("show_window"))
        mi_show.connect("activate", self.show_window)
        mi_quit = Gtk.MenuItem(label=t("quit"))
        mi_quit.connect("activate", self.quit_app)
        for mi in (self.mi_today, self.mi_toggle, Gtk.SeparatorMenuItem(), mi_show, mi_quit):
            menu.append(mi)
        menu.show_all()
        self.ind.set_menu(menu)
        try:
            self.ind.set_secondary_activate_target(self.mi_today)  # middle-click opens the panel
        except Exception:
            pass
        self._last_label = self._last_menu = self._last_stats = None

    def update_indicator(self):
        done = self.day_done()
        label = hms(done)
        if label != self._last_label:
            self._last_label = label
            guide = hms(99 * 3600 + 59 * 60 + 59)
            if self.tray:
                self.tray.set_label(label, guide)
            elif self.ind:
                self.ind.set_label(label, guide)
        if self.ind and hasattr(self, "mi_today"):
            key = (hm(done), hm(self.goal), self.running)
            if key != self._last_menu:
                self._last_menu = key
                self.mi_today.set_label("▸ %s: %s / %s" % (t("today"), hm(done), hm(self.goal)))
                self.mi_toggle.set_label(("⏸  " + t("pause")) if self.running else ("▶  " + t("start")))
        self.update_panel()

    # ----- quick panel (opens from the top-bar menu: bold title, button row, Bootstrap stat cards)
    def build_panel(self):
        old = getattr(self, "panel", None)
        if old:
            old.destroy()
        self.panel = None
        self._p_run = None
        if not (self.tray or self.ind):
            return
        direction = Gtk.TextDirection.RTL if rtl() else Gtk.TextDirection.LTR
        w = Gtk.Window()
        w.set_decorated(False)
        w.set_resizable(False)
        w.set_keep_above(True)
        w.set_skip_taskbar_hint(True)
        w.set_skip_pager_hint(True)
        w.set_type_hint(Gdk.WindowTypeHint.UTILITY)
        w.set_size_request(PANEL_W + 2 * PANEL_MARGIN, -1)
        w.set_direction(direction)
        screen = Gdk.Screen.get_default()
        vis = screen.get_rgba_visual()
        if vis and screen.is_composited():
            w.set_visual(vis)
            w.set_app_paintable(True)
        w.get_style_context().add_class("popupwin")
        w.connect("focus-out-event", self.panel_focus_out)
        w.connect("key-press-event", lambda _w, e: self.panel.hide() if e.keyval == Gdk.KEY_Escape else None)
        w.connect("delete-event", lambda *_: (self.panel.hide(), True)[1])

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        box.get_style_context().add_class("popup")
        w.add(box)

        head = Gtk.Box()
        title = Gtk.Label(label=t("today"))
        title.get_style_context().add_class("ptitle")
        self.p_time = Gtk.Label(label="")
        self.p_time.get_style_context().add_class("ptime")
        head.pack_start(title, False, False, 0)
        head.pack_end(self.p_time, False, False, 0)
        box.pack_start(head, False, False, 0)

        self.p_bar = Gtk.ProgressBar()
        box.pack_start(self.p_bar, False, False, 0)

        group = Gtk.Box(spacing=6, homogeneous=True)
        group.get_style_context().add_class("btngroup")
        self.p_toggle = Gtk.Button()
        self.p_toggle.get_style_context().add_class("btn-primary")
        self.p_toggle.connect("clicked", self.toggle)
        b_show = Gtk.Button()
        set_button(b_show, "stopwatch", t("show_window"), vertical=True, size=20)
        b_show.get_style_context().add_class("btn-outline")
        b_show.connect("clicked", lambda *_: (self.panel.hide(), self.show_window()))
        b_quit = Gtk.Button()
        qbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        qlbl = Gtk.Label(label="✕")
        qlbl.set_size_request(-1, 20)
        qbox.pack_start(qlbl, False, False, 0)
        qbox.pack_start(Gtk.Label(label=t("quit")), False, False, 0)
        b_quit.add(qbox)
        b_quit.get_style_context().add_class("btn-outline")
        b_quit.connect("clicked", self.quit_app)
        for b in (self.p_toggle, b_show, b_quit):
            group.pack_start(b, True, True, 0)
        box.pack_start(group, False, False, 0)

        self.p_head = Gtk.Label(label="", xalign=0)
        self.p_head.get_style_context().add_class("pcap")
        box.pack_start(self.p_head, False, False, 0)
        grid = Gtk.Grid(column_spacing=8, row_spacing=8, column_homogeneous=True)
        self.p_stat_lbls = {}
        for i, key in enumerate(("total", "sessions", "active", "avg", "best", "goaldays")):
            card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
            card.get_style_context().add_class("stat")
            v = Gtk.Label(label="")
            v.get_style_context().add_class("statv")
            v.set_line_wrap(True)
            c = Gtk.Label(label=t("st_" + key))
            c.get_style_context().add_class("statc")
            c.set_line_wrap(True)
            card.pack_start(v, False, False, 0)
            card.pack_start(c, False, False, 0)
            grid.attach(card, i % 2, i // 2, 1, 1)
            self.p_stat_lbls[key] = v
        box.pack_start(grid, False, False, 0)
        self.panel = w
        self._last_stats = None
        self.update_panel()
        self.update_tray_stats()

    def update_panel(self):
        if not getattr(self, "panel", None):
            return
        done = self.day_done()
        self.p_time.set_text("%s / %s" % (hms(done), hms(self.goal)))
        self.p_bar.set_fraction(min(1.0, done / self.goal) if self.goal else 0)
        if self._p_run != self.running:
            self._p_run = self.running
            if self.running:
                set_button(self.p_toggle, "pause", t("pause"), vertical=True, size=20, ctx="onprim")
            else:
                set_button(self.p_toggle, "play", t("start"), vertical=True, size=20, ctx="onprim")

    def show_panel(self, *args):
        if not getattr(self, "panel", None):
            return
        x = args[0] if len(args) == 2 and isinstance(args[0], int) else 0
        self.update_panel()
        self._last_stats = None
        self.update_tray_stats()
        self._panel_shown = time.monotonic()
        self.panel.show_all()
        try:
            disp = Gdk.Display.get_default()
            mon = disp.get_primary_monitor() or disp.get_monitor(0)
            g = mon.get_geometry()
            full = PANEL_W + 2 * PANEL_MARGIN
            px = x - full // 2 + 14 if x > 0 else g.x + g.width - full
            px = max(g.x, min(px, g.x + g.width - full))
            self.panel.move(px, g.y + 26)
        except Exception:
            pass
        self.panel.present()

    def panel_focus_out(self, *_):
        if time.monotonic() - getattr(self, "_panel_shown", 0) > 0.5:
            self.panel.hide()
            self._panel_hidden_at = time.monotonic()
        return False

    def update_tray_stats(self):
        if not (self.tray or self.ind) or not getattr(self, "panel", None):
            return
        _title, vals, _labels, rows, daily, _subj = self.collect(self.kind, 0)
        st = self.summarize(daily, vals, rows)
        key = (self.kind, tuple(st.values()))
        if key == self._last_stats:
            return
        self._last_stats = key
        self.p_head.set_text(t("this_" + self.kind))
        for k, lbl in self.p_stat_lbls.items():
            lbl.set_text(st[k])

    # ----- dialogs
    def open_settings(self, *_):
        d = self.make_dialog(t("settings"), 560)
        d.add_buttons(t("cancel"), Gtk.ResponseType.CANCEL, t("save"), Gtk.ResponseType.OK)
        nb = Gtk.Notebook()
        d.get_content_area().pack_start(nb, True, True, 0)

        def page(label):
            b = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
            for m in ("start", "end", "top", "bottom"):
                getattr(b, "set_margin_" + m)(16)
            nb.append_page(b, Gtk.Label(label=label))
            return b

        # study tab
        sp = page(t("tab_study"))
        row = Gtk.Box(spacing=8)
        row.pack_start(Gtk.Label(label=t("daily_goal")), False, False, 0)
        gh = Gtk.SpinButton.new_with_range(0, 18, 1)
        gh.set_value(self.goal // 3600)
        gm = Gtk.SpinButton.new_with_range(0, 59, 5)
        gm.set_value(self.goal % 3600 // 60)
        for w in (gh, Gtk.Label(label=t("hours")), gm, Gtk.Label(label=t("minutes"))):
            row.pack_start(w, False, False, 0)
        sp.pack_start(row, False, False, 0)
        r1 = Gtk.RadioButton.new_with_label(None, t("stopwatch_opt"))
        r2 = Gtk.RadioButton.new_with_label_from_widget(r1, t("timer_opt"))
        (r2 if self.mode == "timer" else r1).set_active(True)
        sp.pack_start(r1, False, False, 0)
        sp.pack_start(r2, False, False, 0)
        row2 = Gtk.Box(spacing=8)
        row2.pack_start(Gtk.Label(label=t("timer_len")), False, False, 0)
        lim = Gtk.SpinButton.new_with_range(1, 480, 5)
        lim.set_value(self.limit // 60)
        row2.pack_start(lim, False, False, 0)
        row2.pack_start(Gtk.Label(label=t("minutes")), False, False, 0)
        sp.pack_start(row2, False, False, 0)

        sp.pack_start(Gtk.Separator(), False, False, 4)
        rrow = Gtk.Box(spacing=10, homogeneous=True)
        b_today = Gtk.Button(label=t("reset_today"))
        b_today.connect("clicked", lambda *_: self.reset_today(d))
        b_all = Gtk.Button(label=t("reset_all"))
        b_all.get_style_context().add_class("destructive-action")
        b_all.connect("clicked", lambda *_: self.reset_all(d))
        rrow.pack_start(b_today, True, True, 0)
        rrow.pack_start(b_all, True, True, 0)
        sp.pack_start(rrow, False, False, 0)

        # appearance tab
        ap = page(t("tab_look"))

        # language + calendar in ONE row
        lc = Gtk.Box(spacing=14, homogeneous=True)
        ap.pack_start(lc, False, False, 0)
        lv = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        lv.pack_start(Gtk.Label(label=t("language"), xalign=0), False, False, 0)
        lang = Gtk.ComboBoxText()
        for k, n in (("ku", "کوردی"), ("fa", "فارسی"), ("en", "English")):
            lang.append(k, n)
        lang.set_active_id(S["lang"])
        lv.pack_start(lang, False, False, 0)
        cv = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        cv.pack_start(Gtk.Label(label=t("calendar"), xalign=0), False, False, 0)
        cal = Gtk.ComboBoxText()
        for k in ("gregorian", "hatawi", "jalali"):
            cal.append(k, t("cal_" + k))
        cal.set_active_id(S["cal"])
        cv.pack_start(cal, False, False, 0)
        lc.pack_start(lv, True, True, 0)
        lc.pack_start(cv, True, True, 0)

        # colours in TWO columns
        ap.pack_start(Gtk.Label(label=t("theme"), xalign=0), False, False, 0)
        grid = Gtk.Grid(column_spacing=16, row_spacing=8, column_homogeneous=True)
        ap.pack_start(grid, False, False, 0)
        theme_btns = {}
        first = None
        for i, k in enumerate(THEMES):
            rb = Gtk.RadioButton.new_from_widget(first) if first else Gtk.RadioButton()
            first = first or rb
            lbl = Gtk.Label()
            lbl.set_markup('<span foreground="%s" size="large">⬤</span>  %s' % (THEMES[k]["dot"], t("th_" + k)))
            lbl.set_xalign(0)
            rb.add(lbl)
            rb.set_active(k == S["theme"])
            grid.attach(rb, i % 2, i // 2, 1, 1)
            theme_btns[k] = rb

        ap.pack_start(Gtk.Label(label=t("mode"), xalign=0), False, False, 0)
        mbox = Gtk.Box(spacing=18)
        ap.pack_start(mbox, False, False, 0)
        md = Gtk.RadioButton()
        md.add(icon_label("sun", t("day")))
        mn = Gtk.RadioButton.new_from_widget(md)
        mn.add(icon_label("moon", t("night")))
        (mn if S["mode"] == "night" else md).set_active(True)
        mbox.pack_start(md, False, False, 0)
        mbox.pack_start(mn, False, False, 0)

        # about tab: Kurd Linux logo, description, website
        ab = page(t("tab_about"))
        fg = d.get_style_context().get_color(Gtk.StateFlags.NORMAL)
        logo = logo_image(300, fg)
        logo.set_margin_top(10)
        ab.pack_start(logo, False, False, 0)
        about = Gtk.Label(label=t("about_text"))
        about.set_line_wrap(True)
        about.set_justify(Gtk.Justification.CENTER)
        about.set_max_width_chars(44)
        ab.pack_start(about, False, False, 0)
        site = Gtk.LinkButton.new_with_label("https://www.linux.krd", "www.linux.krd")
        site.set_halign(Gtk.Align.CENTER)
        ab.pack_start(site, False, False, 0)

        d.show_all()
        if d.run() == Gtk.ResponseType.OK:
            self.goal = max(60, int(gh.get_value()) * 3600 + int(gm.get_value()) * 60)
            self.mode = "timer" if r2.get_active() else "stopwatch"
            self.limit = int(lim.get_value()) * 60
            self.db.set("goal", self.goal)
            self.db.set("timer_mode", self.mode)
            self.db.set("limit_min", self.limit // 60)
            S["lang"] = lang.get_active_id() or S["lang"]
            S["cal"] = cal.get_active_id() or S["cal"]
            S["theme"] = next(k for k, b in theme_btns.items() if b.get_active())
            S["mode"] = "night" if mn.get_active() else "day"
            for k in S:
                self.db.set(k, S[k])
            self.offset = 0
            d.destroy()
            self.apply_css()
            self.rebuild_ui()
        else:
            d.destroy()

    # ----- subjects pane
    def build_subjects_pane(self):
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        hdr, _s, _k = self.header(t("subjects"), "subjects", close=True)
        outer.pack_start(hdr, False, False, 0)
        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        for m in ("start", "end", "top", "bottom"):
            getattr(body, "set_margin_" + m)(16)
        outer.pack_start(body, True, True, 0)
        sw = Gtk.ScrolledWindow()
        sw.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.subj_list = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        sw.add(self.subj_list)
        body.pack_start(sw, True, True, 0)
        row = Gtk.Box(spacing=8)
        self.new_subj = Gtk.Entry(placeholder_text=t("new_subject"))
        self.new_subj.connect("activate", self.subject_add)
        addb = Gtk.Button()
        set_button(addb, "add", t("add"), size=18, ctx="onprim")
        addb.get_style_context().add_class("btn-primary")
        addb.connect("clicked", self.subject_add)
        row.pack_start(self.new_subj, True, True, 0)
        row.pack_start(addb, False, False, 0)
        body.pack_start(row, False, False, 0)
        return outer

    def rebuild_subject_list(self):
        if not getattr(self, "subj_list", None):
            return
        for c in self.subj_list.get_children():
            self.subj_list.remove(c)
        for name in self.subjects:
            item = Gtk.Box(spacing=8)
            item.get_style_context().add_class("listitem")
            lbl = Gtk.Label(label=name)
            lbl.get_style_context().add_class("plain")
            item.pack_start(lbl, False, False, 0)
            x = Gtk.Button(label="✕")
            x.get_style_context().add_class("back")
            x.set_sensitive(len(self.subjects) > 1)
            x.connect("clicked", lambda _b, n=name: self.subject_remove(n))
            item.pack_end(x, False, False, 0)
            self.subj_list.pack_start(item, False, False, 0)
        self.subj_list.show_all()

    def subjects_changed(self):
        self.db.set("subjects", json.dumps(self.subjects, ensure_ascii=False))
        self.fill_combo()
        self.rebuild_subject_list()
        self.reset_add_form(keep_message=True)

    def subject_add(self, *_):
        txt = self.new_subj.get_text().strip()
        if txt and txt not in self.subjects:
            self.subjects.append(txt)
            self.new_subj.set_text("")
            self.subjects_changed()

    def subject_remove(self, name):
        if len(self.subjects) > 1 and name in self.subjects:
            self.subjects.remove(name)
            self.subjects_changed()

    # ----- add-time pane (date follows the selected calendar: Gregorian / Hatawi / Jalali)
    def build_add_pane(self):
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        hdr, _s, _k = self.header(t("add_time"), "add", close=True)
        outer.pack_start(hdr, False, False, 0)
        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        for m in ("start", "end", "top", "bottom"):
            getattr(body, "set_margin_" + m)(16)
        outer.pack_start(body, False, False, 0)

        def cap(text):
            l = Gtk.Label(label=text, xalign=0)
            l.get_style_context().add_class("plain")
            return l

        body.pack_start(cap(t("subject")), False, False, 0)
        self.add_subj = Gtk.ComboBoxText()
        body.pack_start(self.add_subj, False, False, 0)

        row = Gtk.Box(spacing=8)
        row.pack_start(cap(t("duration")), False, False, 0)
        self.add_mins = Gtk.SpinButton.new_with_range(1, 720, 5)
        row.pack_start(self.add_mins, False, False, 0)
        row.pack_start(cap(t("minutes")), False, False, 0)
        body.pack_start(row, False, False, 0)

        body.pack_start(cap(t("date")), False, False, 0)
        drow = Gtk.Box(spacing=8)
        self.add_day = Gtk.SpinButton.new_with_range(1, 31, 1)
        self.add_mon = Gtk.ComboBoxText()
        for i, n in enumerate(month_names()):
            self.add_mon.append(str(i + 1), n)
        self.add_year = Gtk.SpinButton.new_with_range(1900, 2100, 1)
        drow.pack_start(self.add_day, False, False, 0)
        drow.pack_start(self.add_mon, True, True, 0)
        drow.pack_start(self.add_year, False, False, 0)
        body.pack_start(drow, False, False, 0)
        self.add_mon.connect("changed", self.add_fit_days)
        self.add_year.connect("value-changed", self.add_fit_days)

        trow = Gtk.Box(spacing=8)
        trow.pack_start(cap(t("start_time")), False, False, 0)
        self.add_hh = Gtk.SpinButton.new_with_range(0, 23, 1)
        self.add_mi = Gtk.SpinButton.new_with_range(0, 59, 5)
        trow.pack_start(self.add_hh, False, False, 0)
        trow.pack_start(cap(":"), False, False, 0)
        trow.pack_start(self.add_mi, False, False, 0)
        body.pack_start(trow, False, False, 0)

        btn = Gtk.Button()
        set_button(btn, "add", t("add"), size=20, ctx="onprim")
        btn.get_style_context().add_class("btn-primary")
        btn.connect("clicked", self.add_session)
        body.pack_start(btn, False, False, 0)
        self.add_msg = Gtk.Label(label="")
        self.add_msg.get_style_context().add_class("okmsg")
        body.pack_start(self.add_msg, False, False, 0)
        return outer

    def add_fit_days(self, *_):
        try:
            y, m = int(self.add_year.get_value()), int(self.add_mon.get_active_id() or 1)
            n = month_len(y, m)
            self.add_day.set_range(1, n)
            if self.add_day.get_value() > n:
                self.add_day.set_value(n)
        except Exception:
            pass

    def reset_add_form(self, keep_message=False):
        if not getattr(self, "add_subj", None):
            return
        self.add_subj.remove_all()
        for s in self.subjects:
            self.add_subj.append_text(s)
        self.add_subj.set_active(self.subjects.index(self.subject) if self.subject in self.subjects else 0)
        now = dt.datetime.now()
        default = max(now - dt.timedelta(minutes=30), dt.datetime.combine(now.date(), dt.time(0, 0)))
        cy, cm, cd = cal_ymd(default.date())
        self.add_year.set_range(cy - 30, cy)
        self.add_year.set_value(cy)
        self.add_mon.set_active_id(str(cm))
        self.add_day.set_range(1, month_len(cy, cm))
        self.add_day.set_value(cd)
        self.add_mins.set_value(30)
        self.add_hh.set_value(default.hour)
        self.add_mi.set_value(default.minute - default.minute % 5)
        if not keep_message:
            self.add_msg.set_text("")

    def add_session(self, *_):
        y, m, dd = int(self.add_year.get_value()), int(self.add_mon.get_active_id() or 1), int(self.add_day.get_value())
        day = cal_to_greg(y, m, dd)
        start = dt.datetime.combine(day, dt.time(int(self.add_hh.get_value()), int(self.add_mi.get_value())))
        secs = int(self.add_mins.get_value()) * 60
        self.db.add(start, secs, self.add_subj.get_active_text() or self.subject)
        self.refresh_today()
        self.refresh_reports()
        self.add_msg.set_text("✓ %s: %s" % (t("added"), dur(secs)))

    # ----- reports page
    def build_reports(self):
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        hdr, _s, _k = self.header(t("reports"), "chart", close=True)
        outer.pack_start(hdr, False, False, 0)
        sw = Gtk.ScrolledWindow()
        sw.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        outer.pack_start(sw, True, True, 0)
        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        for m in ("start", "end", "top", "bottom"):
            getattr(body, "set_margin_" + m)(16)
        sw.add(body)

        seg = Gtk.Box(homogeneous=True)
        self.seg_btns = {}
        group = None
        for key in ("day", "week", "month", "year"):
            b = Gtk.RadioButton.new_with_label_from_widget(group, t(key))
            b.set_mode(False)
            b.get_style_context().add_class("seg")
            group = group or b
            self.seg_btns[key] = b
            seg.pack_start(b, True, True, 0)
        self.seg_btns[self.kind].set_active(True)
        for key, b in self.seg_btns.items():
            b.connect("toggled", self.on_kind, key)
        body.pack_start(seg, False, False, 0)

        nav = Gtk.Box(spacing=8)
        self.prev_b = Gtk.Button(label="→" if rtl() else "←")
        self.next_b = Gtk.Button(label="←" if rtl() else "→")
        for b, step in ((self.prev_b, -1), (self.next_b, 1)):
            b.get_style_context().add_class("nav")
            b.connect("clicked", self.on_nav, step)
        self.period_lbl = Gtk.Label()
        self.period_lbl.get_style_context().add_class("period")
        nav.pack_start(self.prev_b, False, False, 0)
        nav.pack_start(self.period_lbl, True, True, 0)
        nav.pack_end(self.next_b, False, False, 0)
        body.pack_start(nav, False, False, 0)

        self.chart_area = Gtk.DrawingArea()
        self.chart_area.set_size_request(-1, 240)
        self.chart_area.connect("draw", self.draw_chart)
        body.pack_start(self.chart_area, False, False, 0)

        grid = Gtk.Grid(column_spacing=8, row_spacing=8, column_homogeneous=True)
        self.stat_lbls = {}
        for i, key in enumerate(("total", "sessions", "active", "avg", "best", "goaldays")):
            b = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
            b.get_style_context().add_class("stat")
            v = Gtk.Label(label="")
            v.get_style_context().add_class("statv")
            v.set_line_wrap(True)
            c = Gtk.Label(label=t("st_" + key))
            c.get_style_context().add_class("statc")
            c.set_line_wrap(True)
            b.pack_start(v, False, False, 0)
            b.pack_start(c, False, False, 0)
            grid.attach(b, i % 3, i // 3, 1, 1)
            self.stat_lbls[key] = v
        body.pack_start(grid, False, False, 0)

        st = Gtk.Label(label=t("by_subject"), xalign=0)
        st.get_style_context().add_class("section")
        body.pack_start(st, False, False, 0)
        self.subj_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        body.pack_start(self.subj_box, False, False, 0)
        return outer

    def on_kind(self, btn, key):
        if btn.get_active():
            self.kind = key
            self.offset = 0
            self.refresh_reports()

    def on_nav(self, _b, step):
        self.offset = min(0, self.offset + step)
        self.refresh_reports()

    def period(self, kind=None, offset=None):
        kind = kind or self.kind
        offset = self.offset if offset is None else offset
        today = dt.date.today()
        names = month_names()
        if kind == "day":
            d = today + dt.timedelta(days=offset)
            return (fmt_date(d), d, d + dt.timedelta(days=1), 24,
                    [kd(h) if h % 3 == 0 else "" for h in range(24)], lambda s: s.hour)
        if kind == "week":
            base = today + dt.timedelta(weeks=offset)
            lo = base - dt.timedelta(days=(base.weekday() - 5) % 7)  # Saturday
            return ("%s – %s" % (fmt_short(lo), fmt_short(lo + dt.timedelta(days=6))), lo,
                    lo + dt.timedelta(days=7), 7, WEEK_SHORT[S["lang"]], lambda s: (s.date() - lo).days)
        if kind == "month":
            y, m, _ = cal_ymd(today)
            tot = y * 12 + (m - 1) + offset
            y1, m1 = divmod(tot, 12)
            y2, m2 = divmod(tot + 1, 12)
            lo, hi = cal_to_greg(y1, m1 + 1, 1), cal_to_greg(y2, m2 + 1, 1)
            n = (hi - lo).days
            return ("%s %s" % (names[m1], kd(y1)), lo, hi, n,
                    [kd(i + 1) if (i + 1) % 5 == 0 or i == 0 else "" for i in range(n)],
                    lambda s: (s.date() - lo).days)
        y = cal_ymd(today)[0] + offset
        return (kd(y), cal_to_greg(y, 1, 1), cal_to_greg(y + 1, 1, 1), 12,
                [kd(i + 1) for i in range(12)], lambda s: cal_ymd(s.date())[1] - 1)

    def collect(self, kind, offset):
        title, lo, hi, n, labels, idx = self.period(kind, offset)
        rows = self.db.between(lo, hi)
        vals = [0] * n
        daily, subj = {}, {}
        for s, sec, sub in rows:
            i = idx(s)
            if 0 <= i < n:
                vals[i] += sec
            daily[s.date()] = daily.get(s.date(), 0) + sec
            subj[sub] = subj.get(sub, 0) + sec
        return title, vals, labels, rows, daily, subj

    def summarize(self, daily, vals, rows):
        total = sum(vals)
        active = [v for v in daily.values() if v > 0]
        return dict(
            total=dur(total),
            sessions=kd(len(rows)),
            active=kd(len(active)),
            avg=dur(total / len(active)) if active else "—",
            best=dur(max(active)) if active else "—",
            goaldays=kd(sum(1 for v in active if v >= self.goal)),
        )

    def refresh_reports(self):
        self.update_tray_stats()
        if not getattr(self, "chart_area", None):
            return
        title, vals, labels, rows, daily, subj = self.collect(self.kind, self.offset)
        self.chart = (vals, labels, self.goal if self.kind in ("week", "month") else 0)
        self.period_lbl.set_text(title)
        self.next_b.set_sensitive(self.offset < 0)
        s = self.summarize(daily, vals, rows)
        for key, lbl in self.stat_lbls.items():
            lbl.set_text(s[key])
        for c in self.subj_box.get_children():
            self.subj_box.remove(c)
        if not subj:
            e = Gtk.Label(label=t("no_records"), xalign=0)
            e.get_style_context().add_class("statc")
            self.subj_box.pack_start(e, False, False, 0)
        for name, sec in sorted(subj.items(), key=lambda x: -x[1]):
            r = Gtk.Box()
            a = Gtk.Label(label=name)
            a.get_style_context().add_class("subj")
            b = Gtk.Label(label=dur(sec))
            b.get_style_context().add_class("subj")
            r.pack_start(a, False, False, 0)
            r.pack_end(b, False, False, 0)
            self.subj_box.pack_start(r, False, False, 0)
        self.subj_box.show_all()
        self.chart_area.queue_draw()

    def draw_chart(self, w, cr):
        vals, labels, goal = self.chart
        n = len(vals)
        W, H = w.get_allocated_width(), w.get_allocated_height()
        axis = 34
        left = 8 if rtl() else axis
        right = axis if rtl() else 8
        top, bottom = 18, 24
        cw, ch = W - left - right, H - top - bottom
        topv = math.ceil(max(max(vals) / 3600.0, goal / 3600.0, 1.0))
        ctext, grid = PAL["ctext"], PAL["grid"]
        ax_x = W - axis / 2 if rtl() else axis / 2
        put_text(cr, w, t("unit_h"), ax_x, 6, 8, ctext)
        for k in range(3):
            y = top + ch * (1 - k / 2.0)
            cr.set_source_rgba(*grid)
            cr.set_line_width(1)
            cr.move_to(left, y)
            cr.line_to(W - right, y)
            cr.stroke()
            put_text(cr, w, kd("%g" % (topv * k / 2.0)), ax_x, y, 9, ctext)
        slot = cw / float(n)
        bw = slot * .68
        prim = hex2rgb(PAL["prim"])
        for i, v in enumerate(vals):
            col = n - 1 - i if rtl() else i
            x = left + col * slot + (slot - bw) / 2
            hgt = ch * (v / 3600.0) / topv
            hit = (not goal) or v >= goal
            if v > 0:
                cr.set_source_rgba(prim[0], prim[1], prim[2], 1 if hit else .5)
                rounded(cr, x, top + ch - max(hgt, 2), bw, max(hgt, 2), 4)
                cr.fill()
            if labels[i]:
                put_text(cr, w, labels[i], x + bw / 2, H - 10, 8 if n > 12 else 9, ctext)
        if goal and goal / 3600.0 <= topv:
            y = top + ch * (1 - goal / 3600.0 / topv)
            cr.set_source_rgba(.99, .49, .08, .95)
            cr.set_line_width(1.2)
            cr.set_dash([5, 4])
            cr.move_to(left, y)
            cr.line_to(W - right, y)
            cr.stroke()
            cr.set_dash([])


def main():
    GLib.set_prgname("study-tracker")  # window class used by the dock / desktop file
    GLib.set_application_name("Time")
    Gdk.set_program_class("study-tracker")
    win = App()
    win.show_all()
    Gtk.main()


if __name__ == "__main__":
    main()
