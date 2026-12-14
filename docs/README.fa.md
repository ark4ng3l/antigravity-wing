<div dir="rtl">

# Antigravity Wing (آنتی‌گراویتی وینگ)

**مدیریت یکپارچه پروفایل‌ها، کواتا، روتر هوشمند اکانت‌ها و چت‌ها برای تمام محصولات Google Antigravity**

[![Version](https://img.shields.io/badge/version-0.2.1-fafafa?style=flat-square&labelColor=18181d)](../VERSION)
[![License](https://img.shields.io/badge/license-MIT-a1a1aa?style=flat-square&labelColor=18181d)](../LICENSE)

[English README](../README.md) • [راهنمای فارسی](./README.fa.md) • [Русский](./README.ru.md)

</div>

---

<div dir="rtl">

## امکانات اصلی
* **پشتیبانی از هر سه محصول:** اجرای مجزا و یکپارچه برای **Antigravity App**، **Antigravity IDE** و کنسول **`agy` CLI** روی ویندوز، مک و لینوکس.
* **ایزوله‌سازی کامل اکانت در نسخه‌های جدید (`v2.6+` / `v1.5.30+`):** پشتیبانی از `jetski-standalone-oauth-token-unified`، بازیابی توکن‌های قدیمی `state.vscdb`، لاگین مستقیم با `agy login` (مرورگر و `--no-browser`) و تنظیم پراکسی مجزا (`HTTP_PROXY`/`HTTPS_PROXY`) برای هر پروفایل.
* **نمایش کواتای چندگروهی:** سهمیه‌ی ۵ ساعته و هفتگی برای تمام دسته‌های مدل (Gemini، Claude & GPT و ...) همراه تایمر ریست، تخمین زمان تمام شدن (`burn-rate`) و رفرش پس‌زمینه.
* **روتر هوشمند و لود بالانس:**
  * **Best Quota First:** انتخاب بهترین اکانت (اکانت‌هایی که سهمیه هفتگی زیر آستانه دارند خودکار حذف می‌شوند)
  * **Round-Robin:** چرخش نوبتی بین اکانت‌های فعال با رد کردن اکانت‌های Cooldown
  * **Earliest Reset:** مصرف اکانتی که زمان ریستش نزدیک‌تر است
  * **Workspace Binding:** اتصال خودکار هر پوشه پروژه به اکانت دلخواه
* **انتقال چت هنگام سوییچ:** کپی ایمن آخرین گفتگو و `brain` به اکانت جدید همراه با خلاصه‌ی کانتکست.
* **مدیریت سراسری چت‌ها و آمار مصرف:** جستجو بین چت‌های App، IDE و CLI، پیش‌نمایش Artifactها، Export/Import `.zip`، **Conversation Guard** (تشخیص چت‌های یتیم‌شده) و نمودار فعالیت ۹۰ روزه.
* **پشتیبانی از تانل، VPN و پروکسی‌های چندپروتکل:** پل داخلی `SOCKS5 به HTTP` بدون نیاز به ابزار اضافه، به‌علاوه پشتیبانی از لینک‌های V2Ray/Xray (`vless://`, `vmess://`, `trojan://`, `ss://`, JSON) با موتورهای `sing-box`/`xray`، فایل‌های WireGuard (`.conf`) و OpenVPN (`.ovpn`)، به همراه تست پینگ و تنظیم تانل سراسری یا اختصاصی برای هر پروفایل.
* **رابط وب سه‌زبانه (فارسی RTL / انگلیسی / روسی) + اکستنشن IDE + سرور MCP + System Tray ویندوز.**

---

## تصاویر بخش‌های مختلف برنامه

### ۱. اکانت‌ها، کواتاها و پیشنهاد هوشمند
![Accounts & Quotas](./screenshots/01-accounts.png)

### ۲. مدیریت سراسری چت‌ها (App / IDE / CLI)
![Conversations](./screenshots/02-conversations.png)

### ۳. تحلیل فضای دیسک و آمار مصرف
![Analytics](./screenshots/03-analytics.png)

### ۴. سیاست Failover، اتصال پروژه‌ها و قالب‌ها
![Policy & Bindings](./screenshots/04-policy.png)

### ۵. بررسی سلامت سیستم، پراکسی، آپدیت گیت‌هاب و نصب اکستنشن/MCP
![System & Updates](./screenshots/05-system-updates.png)

### ۶. نمای کامل فارسی (RTL)
![Persian RTL](./screenshots/06-persian-rtl.png)

### ۷. مدیریت تانل‌ها، VPN و پروکسی‌های چندپروتکل
ایمپورت لینک‌های V2Ray/Xray (`vless://`, `vmess://`, `trojan://`, `ss://`)، فایل‌های WireGuard و OpenVPN، یا پروکسی‌های `SOCKS5`/`HTTP` همراه با تست اتصال و اتصال به پروفایل دلخواه.
![Tunnels & Proxies](./screenshots/07-tunnels.png)

### ۸. پشتیبانی کامل از رابط روسی (`RU`)
![Russian Interface](./screenshots/08-russian.png)

---

## نصب و راه‌اندازی سریع

### پیش‌نیازها
* **Python 3.11 یا بالاتر** (بدون نیاز به نصب کتابخانه خارجی یا `pip install`)
* نصب بودن حداقل یکی از محصولات Antigravity (`Antigravity App`، `Antigravity IDE` یا `agy`)

### اجرا در ویندوز
1. پروژه را دانلود یا کلون کنید و وارد پوشه‌ی `antigravity-wing` شوید.
2. برای باز شدن داشبورد وب روی **`start-wing.bat`** دابل‌کلیک کنید (`http://127.0.0.1:20129`).
3. برای اجرا در **System Tray** کنار ساعت، روی **`start-tray.bat`** دابل‌کلیک کنید.

### اجرا در macOS و Linux
```bash
chmod +x start-wing.sh
./start-wing.sh
```

### نصب اکستنشن IDE و سرور MCP با یک کلیک
وارد تب **System & Updates** (یا در حالت فارسی **سیستم و آپدیت**) شوید و دکمه‌ی **Install IDE Extension & MCP** را بزنید — یا در ترمینال اجرا کنید:
```bash
python wing.py install-integrations
```

---

## دستورات پرکاربرد خط فرمان (`wing.py`)
```bash
python wing.py status                    # نمایش وضعیت همه پروفایل‌ها و ایمیل‌ها
python wing.py refresh-due               # رفرش فقط اکانت‌هایی که کش قدیمی یا ریست گذشته دارند
python wing.py switch --strategy best-quota --carry-convo
python wing.py switch --strategy round-robin
python wing.py new work --auth-only      # ساخت پروفایل سبک با تنظیمات و افزونه‌های مشترک
python wing.py login work                # لاگین ایزوله با agy
python wing.py convo list work           # لیست چت‌های پروفایل
python wing.py tunnels list              # مدیریت تانل‌های V2Ray / WireGuard / SOCKS5
python wing.py version --check           # بررسی نسخه و آپدیت از گیت‌هاب
```

---

## هشدار ایمنی اکانت‌ها و نکات مهم (Disclaimer)

> **جداسازی محلی (Local Isolation) به تنهایی تضمینی در برابر بن یا محدودیت اکانت گوگل نیست.**
> Antigravity Wing فایل‌ها، مسیر `user-data-dir`، توکن‌ها و تنظیمات پراکسی را روی سیستم شما جدا می‌کند، اما سیاست‌های سمت سرور گوگل و قوانین استفاده (Terms of Service) همچنان پابرجاست. از پروفایل‌های جداگانه فقط برای کارهای مجاز و تفکیک محیط‌های کاری/شخصی استفاده کنید.

برای کاهش ریسک محدودیت یا فلگ شدن:
* **تنظیم پراکسی/تانل اختصاصی برای هر اکانت:** از تب **تانل‌ها و پروکسی** برای هر پروفایل آدرس خروج مجزا و پایدار تنظیم کرده و قبل از لاگین IP خروجی را تست کنید.
* **عدم رفرش با فاصله کوتاه:** مقدار رفرش خودکار پس‌زمینه را روی **۱۵+ دقیقه** و کش کواتا را روی **۱۸۰۰ ثانیه** نگه دارید (زمان‌بند پس‌زمینه به‌صورت خودکار پروفایل‌های غیرفعال یا بدون لاگین را رد کرده و درخواست‌ها را با فاصله ارسال می‌کند).
* **جلوگیری از هم‌زمانی و لاگین‌های پیاپی:** پیش از لاگین از صحت IP پروفایل مطمئن شوید، از ورودهای مکرر با یک IP خودداری کنید و در صورت نیاز گزینه **بستن پنجره قبلی هنگام سوییچ** را فعال کنید.

---

## حمایت مالی (Donate)
* **شماره کارت بانکی:** `6219-8619-0388-5910` به نام **محمد پارسا شاه حسینی**

---

## منابع و الهام‌ها (Credits & Sources)
این پروژه با مطالعه و ترکیب بهترین ویژگی‌های پروژه‌های متن‌باز زیر به زبان Python خالص پیاده‌سازی شده است:

* [`saur8bh/multigravityide-pro`](https://github.com/saur8bh/multigravityide-pro) — ایده‌ی پروفایل‌های ایزوله، `--user-data-dir` و حالت سبک Auth-Only
* [`Pulkit7070/multigravity-pro`](https://github.com/Pulkit7070/multigravity-pro) — ساخت شورتکات ویندوز، سطل بازیابی و مدیریت چرخه پروفایل
* [`sujitagarwal/multigravity-cli`](https://github.com/sujitagarwal/multigravity-cli) — ساختار دستورات خط فرمان چندپلتفرمی
* [`lbjlaq/Antigravity-Manager`](https://github.com/lbjlaq/Antigravity-Manager) — داشبورد کواتا، وضعیت سلامت اکانت‌ها و تجربه کاربری سوییچ
* [`Draculabo/AntigravityManager`](https://github.com/Draculabo/AntigravityManager) — دسته‌بندی گروه‌ها و نمایش متادیتای اکانت‌ها
* [`erennyuksell/ag-multi-account-switchboard`](https://github.com/erennyuksell/ag-multi-account-switchboard) — نوار وضعیت اکانت فعال و ایده‌های سوییچ‌برد IDE
* [`zcop/agy-cli-manager`](https://github.com/zcop/agy-cli-manager) — ایزوله‌سازی `agy` CLI و جریان لاگین `--no-browser`
* [`ZhangNy301/agy-switch`](https://github.com/ZhangNy301/agy-switch) — سوییچ سریع بین اکانت‌ها و ایزوله‌سازی نسخه‌های جدید
* [`BoyGR/antigravity-account-switcher`](https://github.com/BoyGR/antigravity-account-switcher) — الگوهای جابه‌جایی سریع اکانت در IDE
* [`decolua/9router`](https://github.com/decolua/9router) — الگوریتم‌های روتینگ هوشمند (Best-Quota، Round-Robin، Earliest-Reset و فیلتر Cooldown)

موتورهای اختیاری تانل قابل اتصال (نصب توسط کاربر): `sing-box`، `Xray-core`، `WireGuard` و `OpenVPN`.

</div>
