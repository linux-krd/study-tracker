<div align="center">

<img src="icons/stopwatch.png" width="96" alt="Time">

# کات · زمان · Time

**بەرنامەی تۆمارکردن و بەڕێوەبردنی کاتی خوێندنی ڕۆژانە**

دێبیان و ئوبونتو · Python 3 + GTK 3 · GPL-3.0

[کوردی](#ku) · [فارسی](#fa) · [English](#en)

</div>

---
![](https://github.com/linux-krd/study-tracker/blob/main/cover/001.jpg)

<a id="ku"></a>

# 🟢 کوردی

## ئەمە چییە؟

«کات» بەرنامەیەکی سەرچاوە کراوە (Open Source)ی دێسکتۆپە بۆ ئەوەی کاتی خوێندنی ڕۆژانەت تۆمار بکەیت، ئامانجی ڕۆژانە دابنێیت و ڕاپۆرتی ڕۆژ، هەفتە، مانگ و ساڵ ببینیت. دروستکراوی [کورد لینوکس](https://www.linux.krd)ە.

## تایبەتمەندییەکان

- **ئامانجی ڕۆژانە** لەگەڵ بازنەی ڕێژە و ژمارەی ڕۆژە بەردەوامەکان
- **کرۆنۆمەتر و تایمەر** (دواکەوتنەوە)، لەگەڵ ئاگادارکردنەوە کاتێک تایمەر تەواو دەبێت
- **بابەت (وانە)**: بۆ هەر کاتێکی خوێندن بابەتێک هەڵدەبژێریت
- **ڕاپۆرتی ڕۆژ، هەفتە، مانگ و ساڵ** لەگەڵ هێڵکاری و ئامار: کۆی کات، ژمارەی کاتەکان، ڕۆژی چالاک، تێکڕای ڕۆژانە، باشترین ڕۆژ و ڕۆژی گەیشتن بە ئامانج
- **زیادکردنی کات بە دەست**، بە بەروار و کاتژمێری دیاریکراو
- **سێ ڕۆژژمێر**: زایینی، هەتاوی و جەلالی
- **سێ زمان**: کوردی (سۆرانی)، فارسی و ئینگلیزی، بە ڕاست‌بۆ‌چەپ و چەپ‌بۆ‌ڕاست
- **ڕەنگ و دۆخ**: سپی (بنەڕەت)، بنەوشەیی، بەرەبەیان، بەهار و ئاسمان، لەگەڵ دۆخی ڕۆژ و شەو
- **ئایکۆن لە سەرووی ئوبونتو**: کاتی ئەمڕۆ بە شێوەی `٠٠:٠٠:٠٠` و پانێڵی خێرا بۆ وەستاندن، پیشاندانی پەنجەرە و دەرچوون
- **ڕیسێت**: سڕینەوەی کاتی ئەمڕۆ یان هەموو تۆمارەکان
- داتاکانت **لەسەر کۆمپیوتەرەکەی خۆتدان** (SQLite) و بۆ هیچ شوێنێک نانێردرێن


![](https://github.com/linux-krd/study-tracker/blob/main/cover/0001.jpg)
## پێداویستییەکان

- دێبیان یان ئوبونتو (دێسکتۆپی GNOME باشترینە)
- Python 3 و GTK 3 (`python3-gi`)
- ئارەزوومەندانە: `libnotify-bin` (ئاگادارکردنەوە)، AppIndicator (ئایکۆنی سەرەوە)، فۆنتی Vazirmatn

## دامەزراندن

### ڕێگای یەکەم: فایلی `.deb` (پێشنیارکراو)

فایلی `study-tracker_1.0.0_all.deb` لە بەشی [Releases](https://github.com/linux-krd/time/releases) دابەزێنە و دایمەزرێنە:

```bash
sudo apt install ./study-tracker_1.0.0_all.deb
```

پێداویستییەکان خۆکار دادەمەزرێن و «کات» دەکەوێتە ناو پێڕستی بەرنامەکان.

### ڕێگای دووەم: لە سەرچاوەوە

```bash
git clone https://github.com/linux-krd/time.git
cd time
bash install.sh
```

> ⚠️ پێش `bash` وشەی `sudo` مەنووسە. سکریپتەکە خۆی لە کاتی پێویستدا وشەی نهێنی دەپرسێت و بەرنامەکە لە ناو پێڕستی بەرنامەکان دادەنێت.

دواتر لە پێڕستی بەرنامەکان «کات» بدۆزەرەوە، یان لە تێرمیناڵ بنووسە:

```bash
study-tracker
```

بەبێ دامەزراندن دەتوانیت ڕاستەوخۆ ڕایبکەیت:

```bash
python3 study_tracker.py
```

## ئایکۆنی سەرووی ئوبونتو

![](https://github.com/linux-krd/study-tracker/blob/main/cover/01.jpg)

- کلیکی چەپ لەسەر ئایکۆن پانێڵی خێرا دەکاتەوە، کلیکی ناوەڕاست تایمەر دەست پێدەکات یان دەوەستێنێت.
- ئوبونتو ئەم توانایەی بە ئەکستێنشنی AppIndicator هەیە. لە دێبیان: `sudo apt install gnome-shell-extension-appindicator`
- ئەگەر ئایکۆنەکە دەرنەکەوت، بە شێوەی کلاسیک (مێنیو) ڕایبکە: `STUDY_TRACKER_TRAY=menu python3 study_tracker.py`
- لە Wayland بەرنامەکە خۆکار لە ڕێگەی XWayland دەکرێتەوە بۆ ئەوەی پانێڵەکە لە ژێر ئایکۆنەکە بکرێتەوە.

## داتا و لابردن

داتا لێرە هەڵدەگیرێت: `~/.local/share/study-tracker/data.db`

ئەگەر بە فایلی `.deb` دامەزراندووتە: `sudo apt remove study-tracker` (داتاکانت ناسڕێنەوە). ئەگەر بە `install.sh` دامەزراندووتە:

```bash
rm ~/.local/bin/study-tracker
rm ~/.local/share/applications/study-tracker.desktop
rm ~/.local/share/icons/hicolor/256x256/apps/study-tracker.png
rm -r ~/.local/share/study-tracker      # داتاکانیش دەسڕێنەوە
```

## پێکهاتەی پڕۆژە

```
study_tracker.py   # بەرنامەکە
icons/             # ئایکۆنەکان و لۆگۆی کورد لینوکس
install.sh         # دامەزرێنەر بۆ دێبیان و ئوبونتو
build_deb.sh       # دروستکردنی فایلی .deb (bash build_deb.sh)
```

## مۆڵەت

[GNU GPL v3.0](https://www.gnu.org/licenses/gpl-3.0.html) · دروستکراوی [کورد لینوکس](https://www.linux.krd)

---

<a id="fa"></a>

# 🔵 فارسی

## این چیست؟

«زمان» یک برنامه‌ی دسکتاپ متن‌باز است برای ثبت زمان مطالعه‌ی روزانه، تعیین هدف روزانه و دیدن گزارش روزانه، هفتگی، ماهانه و سالانه. ساخته‌شده توسط [کورد لینوکس](https://www.linux.krd).

## امکانات

- **هدف روزانه** با حلقه‌ی درصد و شمارش روزهای پیاپی
- **کرونومتر و تایمر** (شمارش معکوس) با اعلان هنگام پایان تایمر
- **درس‌ها**: برای هر زمان مطالعه یک درس انتخاب می‌کنید
- **گزارش روز، هفته، ماه و سال** با نمودار و آمار: مجموع زمان، تعداد جلسه‌ها، روزهای فعال، میانگین روزانه، بهترین روز و روزهای رسیدن به هدف
- **افزودن دستی زمان** با تاریخ و ساعت دلخواه
- **سه تقویم**: میلادی، هتاوی و جلالی
- **سه زبان**: کوردی (سورانی)، فارسی و انگلیسی، با جهت راست‌به‌چپ و چپ‌به‌راست
- **رنگ و حالت**: سفید (پیش‌فرض)، بنفش، طلوع، بهار و آسمان، با حالت روز و شب
- **آیکون نوار بالای اوبونتو**: زمان امروز به‌صورت `۰۰:۰۰:۰۰` و پنل سریع برای توقف، نمایش پنجره و خروج
- **ریست**: پاک‌کردن زمان امروز یا همه‌ی سوابق
- داده‌ها **روی کامپیوتر خودتان** می‌مانند (SQLite) و به جایی ارسال نمی‌شوند

## پیش‌نیازها

- دبیان یا اوبونتو (دسکتاپ GNOME بهترین گزینه است)
- Python 3 و GTK 3 (`python3-gi`)
- اختیاری: `libnotify-bin` (اعلان)، AppIndicator (آیکون نوار بالا)، فونت Vazirmatn

## نصب

### روش اول: فایل `.deb` (پیشنهادی)

فایل `study-tracker_1.0.0_all.deb` را از بخش [Releases](https://github.com/linux-krd/time/releases) دانلود و نصب کنید:

```bash
sudo apt install ./study-tracker_1.0.0_all.deb
```

پیش‌نیازها خودکار نصب می‌شوند و «زمان» در منوی برنامه‌ها قرار می‌گیرد.

### روش دوم: از روی سورس

```bash
git clone https://github.com/linux-krd/time.git
cd time
bash install.sh
```

> ⚠️ قبل از `bash` عبارت `sudo` ننویسید. خود اسکریپت در صورت نیاز رمز را می‌پرسد و برنامه را در منوی برنامه‌ها قرار می‌دهد.

سپس «زمان» را در منوی برنامه‌ها پیدا کنید، یا در ترمینال بنویسید:

```bash
study-tracker
```

بدون نصب هم می‌توانید مستقیم اجرا کنید:

```bash
python3 study_tracker.py
```

## آیکون نوار بالای اوبونتو

- کلیک چپ روی آیکون پنل سریع را باز می‌کند و کلیک وسط تایمر را شروع یا متوقف می‌کند.
- اوبونتو این قابلیت را با افزونه‌ی AppIndicator دارد. در دبیان: `sudo apt install gnome-shell-extension-appindicator`
- اگر آیکون ظاهر نشد، با روش کلاسیک (منو) اجرا کنید: `STUDY_TRACKER_TRAY=menu python3 study_tracker.py`
- روی Wayland برنامه خودکار از طریق XWayland اجرا می‌شود تا پنل زیر آیکون باز شود.

## داده‌ها و حذف

داده‌ها اینجا ذخیره می‌شوند: `~/.local/share/study-tracker/data.db`

اگر با فایل `.deb` نصب کرده‌اید: `sudo apt remove study-tracker` (داده‌های شما پاک نمی‌شود). اگر با `install.sh` نصب کرده‌اید:

```bash
rm ~/.local/bin/study-tracker
rm ~/.local/share/applications/study-tracker.desktop
rm ~/.local/share/icons/hicolor/256x256/apps/study-tracker.png
rm -r ~/.local/share/study-tracker      # داده‌ها هم پاک می‌شوند
```

## ساختار پروژه

```
study_tracker.py   # برنامه
icons/             # آیکون‌ها و لوگوی کورد لینوکس
install.sh         # نصب‌کننده برای دبیان و اوبونتو
build_deb.sh       # ساخت فایل .deb (bash build_deb.sh)
```

## مجوز

[GNU GPL v3.0](https://www.gnu.org/licenses/gpl-3.0.html) · ساخته‌شده توسط [کورد لینوکس](https://www.linux.krd)

---

<a id="en"></a>

# 🟠 English

## What is it?

**Time** is an open-source desktop app for logging your daily study time, setting a daily goal and viewing daily, weekly, monthly and yearly reports. Made by [Kurd Linux](https://www.linux.krd).

## Features

- **Daily goal** with a progress ring and a day streak
- **Stopwatch and countdown timer**, with a notification when the timer ends
- **Subjects**: pick a subject for every study session
- **Day, week, month and year reports** with charts and stats: total time, sessions, active days, daily average, best day and goal days
- **Manual time entry** with a custom date and start time
- **Three calendars**: Gregorian, Hatawi (Kurdish solar) and Jalali (Persian)
- **Three languages**: Kurdish (Sorani), Persian and English, with right-to-left and left-to-right layouts
- **Colors and modes**: White (default), Lavender, Sunrise, Spring and Sky, with day and night modes
- **Ubuntu top-bar icon**: today's time as `00:00:00` and a quick panel to pause, show the window or quit
- **Reset**: clear today's time or all records
- Your data **stays on your computer** (SQLite) and is never sent anywhere

## Requirements

- Debian or Ubuntu (GNOME desktop recommended)
- Python 3 and GTK 3 (`python3-gi`)
- Optional: `libnotify-bin` (notifications), AppIndicator (top-bar icon), the Vazirmatn font

## Installation

### Option 1: the `.deb` package (recommended)

Download `study-tracker_1.0.0_all.deb` from [Releases](https://github.com/linux-krd/time/releases) and install it:

```bash
sudo apt install ./study-tracker_1.0.0_all.deb
```

Dependencies are installed automatically and **Time** appears in your applications menu.

### Option 2: from source

```bash
git clone https://github.com/linux-krd/time.git
cd time
bash install.sh
```

> ⚠️ Do **not** put `sudo` in front of `bash`. The script asks for your password itself when needed and adds the app to your applications menu.

Then find **Time** in your applications menu, or run in a terminal:

```bash
study-tracker
```

You can also run it without installing:

```bash
python3 study_tracker.py
```

## Top-bar icon (Ubuntu)

- Left-click the icon to open the quick panel; middle-click starts or pauses the timer.
- Ubuntu supports this through the AppIndicator extension. On Debian: `sudo apt install gnome-shell-extension-appindicator`
- If the icon does not appear, use the classic menu mode: `STUDY_TRACKER_TRAY=menu python3 study_tracker.py`
- On Wayland the app automatically runs through XWayland so the panel can open right under the icon.

## Data and uninstall

Data is stored in `~/.local/share/study-tracker/data.db`

If you installed the `.deb`: `sudo apt remove study-tracker` (your data is kept). If you used `install.sh`:

```bash
rm ~/.local/bin/study-tracker
rm ~/.local/share/applications/study-tracker.desktop
rm ~/.local/share/icons/hicolor/256x256/apps/study-tracker.png
rm -r ~/.local/share/study-tracker      # this also deletes your data
```

## Project structure

```
study_tracker.py   # the app
icons/             # icons and the Kurd Linux logo
install.sh         # installer for Debian and Ubuntu
build_deb.sh       # builds the .deb (bash build_deb.sh)
```

## License

[GNU GPL v3.0](https://www.gnu.org/licenses/gpl-3.0.html) · Made by [Kurd Linux](https://www.linux.krd)
