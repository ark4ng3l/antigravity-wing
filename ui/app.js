const I18N = {
  en: {
    brand_title: 'Antigravity Wing',
    nav_profiles: 'Accounts & Quotas',
    nav_convos: 'Conversations',
    nav_analytics: 'Storage & Usage',
    nav_routing: 'Policy & Bindings',
    nav_tunnels: 'Tunnels & Proxies',
    nav_doctor: 'System & Updates',
    nav_history: 'Switch History',
    lbl_surfaces: 'SURFACES',
    lbl_network: 'CONNECTIVITY',
    lbl_strategy: 'Strategy',
    opt_best_quota: 'Best Quota First',
    opt_round_robin: 'Round-Robin',
    opt_earliest_reset: 'Earliest Reset',
    lbl_target: 'Target',
    opt_auto: 'Auto',
    lbl_workspace: 'Workspace',
    lbl_carry: 'Carry Last Chat',
    btn_refresh_due: 'Refresh Due',
    btn_refresh_all: 'Refresh All',
    btn_next_rr: 'Next (RR)',
    btn_smart_switch: 'Smart Switch',
    hdr_profiles: 'Accounts & Quotas',
    sub_profiles: 'Isolated credentials, quota pools, and multi-surface launches',
    btn_new_profile: '+ New Profile',
    hdr_convos: 'Conversations',
    sub_convos: 'Cross-surface explorer for Antigravity App, IDE, and agy CLI',
    btn_convo_guard: 'Conversation Guard',
    ph_convo_search: 'Filter by title, UUID, workspace...',
    th_convo: 'Conversation',
    th_profile: 'Profile',
    th_surface: 'Surface',
    th_artifacts: 'Artifacts',
    th_modified: 'Modified',
    th_size: 'Size',
    th_actions: 'Actions',
    hdr_analytics: 'Storage & Usage',
    sub_analytics: 'Disk allocation per profile and 90-day conversation activity',
    btn_rescan_usage: 'Rescan Disk & Usage',
    hdr_disk_usage: 'Disk Usage',
    hdr_90day: '90-Day Activity',
    hdr_routing: 'Policy & Bindings',
    sub_routing: 'Quota failover thresholds, workspace bindings, and reusable templates',
    hdr_failover_pol: 'Failover & Auto-Refresh Policy',
    lbl_low_thresh: 'Low-Quota Threshold (%)',
    lbl_pool_eval: 'Pool Evaluation',
    opt_pool_any: 'ANY pool below threshold',
    opt_pool_all: 'ALL pools below threshold',
    lbl_cache_age: 'Max Cache Age (sec)',
    lbl_bg_refresh: 'Background Refresh (min)',
    lbl_close_prev: 'Close previous window on switch',
    lbl_desktop_alert: 'Desktop alert on low quota',
    btn_save_policy: 'Save Policy',
    hdr_ws_bindings: 'Workspace Bindings',
    ph_bind_path: 'Select recent or enter path...',
    btn_bind: 'Bind',
    hdr_templates: 'Profile Templates',
    ph_tpl_name: 'template-name',
    btn_save: 'Save',
    hdr_tunnels: 'Tunnels & Proxies',
    sub_tunnels: 'Import HTTP, SOCKS5, V2Ray / Xray (VLESS, VMess, Trojan, SS), WireGuard, or OpenVPN configs',
    btn_refresh_tunnels: 'Refresh Engines',
    hdr_add_tunnel: 'Add Tunnel / Proxy',
    btn_import_file: 'Load .conf / .ovpn',
    ph_tunnel_name: 'Optional display name (e.g. Germany VLESS)',
    ph_tunnel_raw: 'Paste vless://, vmess://, trojan://, ss://, socks5://, http://, WireGuard .conf, OpenVPN .ovpn, or JSON config...',
    btn_add_tunnel: 'Import Tunnel',
    hint_tunnel_engines: 'HTTP & SOCKS5 work built-in. VLESS / VMess / Trojan / SS / WireGuard use sing-box or xray.',
    th_tunnel_name: 'Name',
    th_tunnel_proto: 'Protocol / Host',
    th_tunnel_endpoint: 'Status & Local Proxy',
    th_tunnel_check: 'Last Check',
    th_tunnel_default: 'Default',
    th_tunnel_actions: 'Actions',
    lbl_bound_tunnel: 'Bound Tunnel / VPN (optional)',
    hdr_doctor: 'System, Diagnostics & Updates',
    sub_doctor: 'Environment health, proxy test, GitHub release tracker, and IDE/MCP setup',
    btn_run_doctor: 'Run Health Check',
    hdr_env_checks: 'Environment Checks',
    hdr_net_diag: 'Network & Proxy Diagnostics',
    ph_diag_proxy: 'Optional HTTP proxy: http://127.0.0.1:7890',
    btn_test_conn: 'Test Connection',
    hdr_github_ver: 'GitHub Version & Release Tracker',
    sub_github_ver: 'Track Antigravity Wing releases and upstream ecosystem repositories',
    btn_check_gh: 'Check GitHub',
    btn_pull_upd: 'Pull Update',
    ph_gh_self: 'Your Antigravity Wing GitHub repo (owner/repo)',
    btn_save_repo: 'Save Repo',
    ph_gh_track: 'Track repo (owner/repo)',
    btn_add_track: 'Add Track',
    th_repo: 'Repository',
    th_release: 'Release',
    th_commit: 'Commit',
    th_updated: 'Updated',
    th_stars: 'Stars',
    hdr_ide_mcp: 'IDE Extension, MCP Server & Shell Completion',
    sub_ide_mcp: 'Install the Status Bar & Sidebar extension into profiles and register mcp_server.py in mcp_config.json.',
    btn_install_ext: 'Install IDE Extension & MCP',
    btn_completion: 'Shell Completion',
    hdr_history: 'Switch History',
    sub_history: 'Timeline of manual, Round-Robin, and Best-Quota switches',
    th_time: 'Time (UTC)',
    th_from: 'From',
    th_to: 'To',
    th_reason: 'Reason',
    th_workspace: 'Workspace',
    th_carried: 'Carried Chat',
    btn_donate: 'Support Project',
    btn_layout: 'Layout',
    btn_recovery: 'Recovery',
    btn_import_zip: 'Import .zip',
    ph_search_profiles: 'Search profiles, emails, tags, groups...',
    ph_ws: 'Optional project path...',
    mod_new_prof: 'Create Profile',
    lbl_prof_name: 'Profile Name (letters, numbers, hyphens)',
    ph_new_prof: 'e.g. work-pro',
    lbl_auth_only: 'Auth-Only (share extensions & settings from Default)',
    lbl_make_shortcut: 'Create OS launcher shortcut',
    lbl_from_tpl: 'From Template (optional)',
    opt_empty: '(Empty)',
    btn_cancel: 'Cancel',
    btn_create: 'Create',
    mod_edit_prof: 'Edit Profile',
    lbl_display_label: 'Display Label',
    lbl_group: 'Group',
    ph_group: 'Group (e.g. Work)',
    lbl_tags: 'Tags (comma-separated)',
    ph_tags: 'Tags comma-separated',
    lbl_def_target: 'Default Launch Target',
    opt_def_auto: 'Default Target: Auto',
    lbl_priority: 'Routing Priority',
    ph_priority: 'Priority',
    lbl_profile_proxy: 'Per-Profile HTTP/HTTPS Proxy (optional)',
    lbl_notes: 'Notes',
    ph_notes: 'Optional notes...',
    btn_shortcut: 'Create Shortcut',
    btn_clear_cd: 'Clear Cooldown',
    mod_connect: 'Connect Account',
    sub_login_modal: 'Runs isolated agy login inside this profile without affecting other accounts.',
    btn_login_browser: 'Open Browser Login',
    btn_login_url: 'Generate URL (No-Browser)',
    lbl_oauth_step1: '1. Open this Google OAuth link and authorize:',
    btn_open: 'Open',
    lbl_oauth_step2: '2. Paste authorization code:',
    ph_auth_code: 'Paste code here...',
    btn_complete: 'Complete',
    btn_close: 'Close',
    mod_copy_convo: 'Copy / Fork Conversation',
    lbl_dest_prof: 'Destination Profile',
    lbl_fork_uuid: 'Fork with new UUID',
    btn_copy_now: 'Copy Now',
    mod_recovery: 'Deleted Accounts Recovery',
    safety_title: 'Account Safety Notice',
    safety_banner_text: 'Local isolation keeps auth tokens separate, not invisible. Assign dedicated proxies/tunnels per account, keep quota polling at 15+ min, and follow Google Terms of Service.',
    btn_dismiss: 'Dismiss',
    login_safety_note: 'Verify the active profile proxy/tunnel before signing in, avoid rapid repeated logins on the same IP, and keep per-account sessions separated.',
  },
  fa: {
    brand_title: 'آنتی‌گراویتی وینگ',
    nav_profiles: 'اکانت‌ها و کواتا',
    nav_convos: 'چت‌های سراسری',
    nav_analytics: 'فضا و آمار مصرف',
    nav_routing: 'قوانین و قالب‌ها',
    nav_tunnels: 'تانل‌ها و پروکسی',
    nav_doctor: 'سیستم و آپدیت',
    nav_history: 'تاریخچه سوییچ',
    lbl_surfaces: 'محصولات شناسایی‌شده',
    lbl_network: 'وضعیت اتصال',
    lbl_strategy: 'استراتژی',
    opt_best_quota: 'بهترین سهمیه',
    opt_round_robin: 'چرخش نوبتی',
    opt_earliest_reset: 'نزدیک‌ترین ریست',
    lbl_target: 'برنامه مقصد',
    opt_auto: 'خودکار',
    lbl_workspace: 'مسیر پروژه',
    lbl_carry: 'انتقال آخرین چت',
    btn_refresh_due: 'رفرش نیازمندها',
    btn_refresh_all: 'رفرش همه',
    btn_next_rr: 'بعدی (نوبتی)',
    btn_smart_switch: 'سوییچ هوشمند',
    hdr_profiles: 'اکانت‌ها و سهمیه لحظه‌ای',
    sub_profiles: 'مدیریت یکپارچه برای Antigravity App، IDE و کنسول agy',
    btn_new_profile: '+ پروفایل جدید',
    hdr_convos: 'چت‌های سراسری',
    sub_convos: 'جستجو، پیش‌نمایش، کپی، فورک و بازیابی بین همه محصولات',
    btn_convo_guard: 'نگهبان چت‌ها',
    ph_convo_search: 'فیلتر بر اساس عنوان، شناسه یا پروژه...',
    th_convo: 'گفتگو',
    th_profile: 'پروفایل',
    th_surface: 'محصول',
    th_artifacts: 'فایل‌ها',
    th_modified: 'آخرین تغییر',
    th_size: 'حجم',
    th_actions: 'عملیات',
    hdr_analytics: 'تحلیل فضا و میزان مصرف',
    sub_analytics: 'فضای اشغال‌شده هر پروفایل و فعالیت ۹۰ روزه',
    btn_rescan_usage: 'اسکن مجدد فضا و آمار',
    hdr_disk_usage: 'مصرف دیسک',
    hdr_90day: 'فعالیت ۹۰ روزه',
    hdr_routing: 'سیاست Failover و قالب‌ها',
    sub_routing: 'تنظیم حد آستانه، اتصال پروژه‌ها به اکانت و قالب‌های آماده',
    hdr_failover_pol: 'سیاست تغییر اکانت و رفرش خودکار',
    lbl_low_thresh: 'حد آستانه سهمیه کم (%)',
    lbl_pool_eval: 'نحوه بررسی دسته‌های مدل',
    opt_pool_any: 'هر دسته زیر آستانه بود',
    opt_pool_all: 'همه دسته‌ها زیر آستانه بود',
    lbl_cache_age: 'عمر کش (ثانیه)',
    lbl_bg_refresh: 'رفرش پس‌زمینه (دقیقه)',
    lbl_close_prev: 'بستن پنجره قبلی هنگام سوییچ',
    lbl_desktop_alert: 'اعلان دسکتاپ برای سهمیه کم',
    btn_save_policy: 'ذخیره قوانین',
    hdr_ws_bindings: 'اتصال پوشه پروژه به پروفایل',
    ph_bind_path: 'انتخاب از تاریخچه یا وارد کردن مسیر...',
    btn_bind: 'اتصال',
    hdr_templates: 'قالب‌های پروفایل',
    ph_tpl_name: 'نام قالب',
    btn_save: 'ذخیره',
    hdr_tunnels: 'تانل‌ها، VPN و پروکسی',
    sub_tunnels: 'پشتیبانی از V2Ray/Xray (VLESS، VMess، Trojan، SS)، WireGuard، OpenVPN، SOCKS5 و HTTP',
    btn_refresh_tunnels: 'بروزرسانی موتورها',
    hdr_add_tunnel: 'افزودن تانل یا پروکسی جدید',
    btn_import_file: 'انتخاب فایل .conf / .ovpn',
    ph_tunnel_name: 'نام دلخواه تانل (مثلاً آلمان VLESS)',
    ph_tunnel_raw: 'لینک vless://، vmess://، trojan://، ss://، socks5://، http:// یا محتوای .conf / .ovpn / JSON را بچسبانید...',
    btn_add_tunnel: 'ثبت و ایمپورت تانل',
    hint_tunnel_engines: 'HTTP و SOCKS5 به صورت داخلی فعال‌اند. لینک‌های V2Ray و WireGuard از sing-box یا xray استفاده می‌کنند.',
    th_tunnel_name: 'نام',
    th_tunnel_proto: 'پروتکل / سرور',
    th_tunnel_endpoint: 'وضعیت و آدرس لوکال',
    th_tunnel_check: 'آخرین تست',
    th_tunnel_default: 'پیش‌فرض',
    th_tunnel_actions: 'عملیات',
    lbl_bound_tunnel: 'تانل / VPN اختصاصی پروفایل (اختیاری)',
    hdr_doctor: 'سلامت سیستم، پراکسی و آپدیت گیت‌هاب',
    sub_doctor: 'بررسی سلامت محیط، تست پراکسی، پیگیری نسخه‌های گیت‌هاب و نصب افزونه IDE/MCP',
    btn_run_doctor: 'بررسی سلامت',
    hdr_env_checks: 'وضعیت محیط اجرا',
    hdr_net_diag: 'تست شبکه و پراکسی',
    ph_diag_proxy: 'پراکسی اختیاری: http://127.0.0.1:7890',
    btn_test_conn: 'تست اتصال',
    hdr_github_ver: 'بررسی نسخه و آپدیت از گیت‌هاب',
    sub_github_ver: 'پیگیری ریلیزهای Antigravity Wing و مخازن مرجع',
    btn_check_gh: 'بررسی گیت‌هاب',
    btn_pull_upd: 'دریافت آپدیت',
    ph_gh_self: 'مخزن گیت‌هاب Antigravity Wing (owner/repo)',
    btn_save_repo: 'ذخیره مخزن',
    ph_gh_track: 'افزودن مخزن (owner/repo)',
    btn_add_track: 'پیگیری',
    th_repo: 'مخزن',
    th_release: 'نسخه',
    th_commit: 'کامیت',
    th_updated: 'بروزرسانی',
    th_stars: 'ستاره',
    hdr_ide_mcp: 'افزونه IDE، سرور MCP و تکمیل دستور شل',
    sub_ide_mcp: 'نصب افزونه نوار وضعیت در پروفایل‌ها و ثبت خودکار mcp_server.py در mcp_config.json',
    btn_install_ext: 'نصب افزونه IDE و MCP',
    btn_completion: 'اسکریپت شل',
    hdr_history: 'تاریخچه تغییر اکانت‌ها',
    sub_history: 'گزارش سوییچ‌های دستی، نوبتی و بهترین سهمیه',
    th_time: 'زمان (UTC)',
    th_from: 'از اکانت',
    th_to: 'به اکانت',
    th_reason: 'دلیل',
    th_workspace: 'پروژه',
    th_carried: 'چت منتقل‌شده',
    btn_donate: 'حمایت مالی (دونیت)',
    btn_layout: 'نمای کارت/فشرده',
    btn_recovery: 'سطل بازیابی',
    btn_import_zip: 'ایمپورت .zip',
    ph_search_profiles: 'جستجو بر اساس نام، ایمیل، تگ یا گروه...',
    ph_ws: 'مسیر اختیاری پروژه...',
    mod_new_prof: 'ساخت پروفایل جدید',
    lbl_prof_name: 'نام پروفایل (حروف، اعداد و خط تیره)',
    ph_new_prof: 'مثلاً work-pro',
    lbl_auth_only: 'فقط احراز هویت (اشتراک‌گذاری تنظیمات و افزونه‌ها از Default)',
    lbl_make_shortcut: 'ساخت میانبر اجرا در سیستم‌عامل',
    lbl_from_tpl: 'ساخت از روی قالب (اختیاری)',
    opt_empty: '(خالی)',
    btn_cancel: 'انصراف',
    btn_create: 'ساختن',
    mod_edit_prof: 'ویرایش پروفایل',
    lbl_display_label: 'نام نمایشی',
    lbl_group: 'گروه',
    ph_group: 'گروه (مثلاً کاری)',
    lbl_tags: 'تگ‌ها (با کاما جدا کنید)',
    ph_tags: 'تگ‌ها با کاما',
    lbl_def_target: 'برنامه پیش‌فرض اجرا',
    opt_def_auto: 'پیش‌فرض: خودکار',
    lbl_priority: 'اولویت روتینگ',
    ph_priority: 'اولویت',
    lbl_profile_proxy: 'پراکسی اختصاصی HTTP/HTTPS (اختیاری)',
    lbl_notes: 'یادداشت‌ها',
    ph_notes: 'یادداشت اختیاری...',
    btn_shortcut: 'ساخت میانبر',
    btn_clear_cd: 'پاک کردن کول‌داون',
    mod_connect: 'اتصال اکانت گوگل',
    sub_login_modal: 'اجرای ایزوله agy login برای این پروفایل بدون تداخل با سایر اکانت‌ها',
    btn_login_browser: 'ورود با مرورگر',
    btn_login_url: 'ساخت لینک ورود (بدون مرورگر)',
    lbl_oauth_step1: '۱. لینک زیر را باز کرده و تایید کنید:',
    btn_open: 'باز کردن',
    lbl_oauth_step2: '۲. کد تایید را اینجا وارد کنید:',
    ph_auth_code: 'کد را وارد کنید...',
    btn_complete: 'تکمیل ورود',
    btn_close: 'بستن',
    mod_copy_convo: 'کپی یا فورک گفتگو',
    lbl_dest_prof: 'پروفایل مقصد',
    lbl_fork_uuid: 'فورک با شناسه جدید (UUID)',
    btn_copy_now: 'کپی کن',
    mod_recovery: 'بازیابی اکانت‌های حذف‌شده',
    safety_title: 'هشدار ایمنی اکانت‌ها',
    safety_banner_text: 'جداسازی محلی فقط فایل‌ها و توکن‌ها را جدا می‌کند و تضمینی در برابر بن شدن نیست. برای هر اکانت پروکسی/تانل جدا تنظیم کنید، بازه رفرش خودکار را ۱۵+ دقیقه بگذارید و از قوانین گوگل تخطی نکنید.',
    btn_dismiss: 'متوجه شدم',
    login_safety_note: 'قبل از ورود، پروکسی/تانل فعال این پروفایل را بررسی کنید، از لاگین‌های پشت‌سرهم روی یک IP پرهیز کنید و سشن هر اکانت را جدا نگه دارید.',
  },
  ru: {
    brand_title: 'Antigravity Wing',
    nav_profiles: 'Аккаунты и квоты',
    nav_convos: 'Чаты и история',
    nav_analytics: 'Хранилище и статистика',
    nav_routing: 'Политики и привязки',
    nav_tunnels: 'Туннели и прокси',
    nav_doctor: 'Система и обновления',
    nav_history: 'Журнал переключений',
    lbl_surfaces: 'ПРОДУКТЫ',
    lbl_network: 'ПОДКЛЮЧЕНИЕ',
    lbl_strategy: 'Стратегия',
    opt_best_quota: 'Лучшая квота',
    opt_round_robin: 'По очереди (RR)',
    opt_earliest_reset: 'Ранний сброс',
    lbl_target: 'Цель запуска',
    opt_auto: 'Авто',
    lbl_workspace: 'Рабочая папка',
    lbl_carry: 'Перенести чат',
    btn_refresh_due: 'Обновить устаревшие',
    btn_refresh_all: 'Обновить все',
    btn_next_rr: 'Следующий (RR)',
    btn_smart_switch: 'Умное перекл.',
    hdr_profiles: 'Аккаунты и квоты',
    sub_profiles: 'Изолированные профили, пулы квот и запуск App / IDE / agy CLI',
    btn_new_profile: '+ Новый профиль',
    hdr_convos: 'Чаты по всем профилям',
    sub_convos: 'Поиск, предпросмотр, копирование и ветвление между App, IDE и CLI',
    btn_convo_guard: 'Проверка чатов',
    ph_convo_search: 'Фильтр по названию, UUID, папке...',
    th_convo: 'Диалог',
    th_profile: 'Профиль',
    th_surface: 'Продукт',
    th_artifacts: 'Файлы',
    th_modified: 'Изменён',
    th_size: 'Размер',
    th_actions: 'Действия',
    hdr_analytics: 'Диск и статистика использования',
    sub_analytics: 'Занятое место по профилям и активность чатов за 90 дней',
    btn_rescan_usage: 'Пересчитать статистику',
    hdr_disk_usage: 'Использование диска',
    hdr_90day: 'Активность за 90 дней',
    hdr_routing: 'Политики и шаблоны профилей',
    sub_routing: 'Пороги квот, привязки рабочих папок и шаблоны профилей',
    hdr_failover_pol: 'Политика автопереключения и обновления',
    lbl_low_thresh: 'Порог низкой квоты (%)',
    lbl_pool_eval: 'Проверка пулов моделей',
    opt_pool_any: 'ЛЮБОЙ пул ниже порога',
    opt_pool_all: 'ВСЕ пулы ниже порога',
    lbl_cache_age: 'Макс. возраст кэша (сек)',
    lbl_bg_refresh: 'Фоновое обновление (мин)',
    lbl_close_prev: 'Закрывать старое окно при перекл.',
    lbl_desktop_alert: 'Уведомления о низкой квоте',
    btn_save_policy: 'Сохранить политику',
    hdr_ws_bindings: 'Привязка папок к профилям',
    ph_bind_path: 'Выберите папку или введите путь...',
    btn_bind: 'Привязать',
    hdr_templates: 'Шаблоны профилей',
    ph_tpl_name: 'имя-шаблона',
    btn_save: 'Сохранить',
    hdr_tunnels: 'Туннели, VPN и прокси',
    sub_tunnels: 'Импорт HTTP, SOCKS5, V2Ray / Xray (VLESS, VMess, Trojan, SS), WireGuard и OpenVPN',
    btn_refresh_tunnels: 'Обновить движки',
    hdr_add_tunnel: 'Добавить туннель / прокси',
    btn_import_file: 'Загрузить .conf / .ovpn',
    ph_tunnel_name: 'Необязательное имя (напр. Germany VLESS)',
    ph_tunnel_raw: 'Вставьте ссылку vless://, vmess://, trojan://, ss://, socks5://, http:// или текст .conf / .ovpn / JSON...',
    btn_add_tunnel: 'Импортировать туннель',
    hint_tunnel_engines: 'HTTP и SOCKS5 работают из коробки. VLESS / VMess / Trojan / SS / WireGuard используют sing-box или xray.',
    th_tunnel_name: 'Название',
    th_tunnel_proto: 'Протокол / Хост',
    th_tunnel_endpoint: 'Статус и локальный прокси',
    th_tunnel_check: 'Последняя проверка',
    th_tunnel_default: 'По умолчанию',
    th_tunnel_actions: 'Действия',
    lbl_bound_tunnel: 'Привязанный туннель / VPN (опционально)',
    hdr_doctor: 'Система, диагностика и обновления',
    sub_doctor: 'Проверка среды, тест прокси, отслеживание релизов GitHub и интеграция с IDE/MCP',
    btn_run_doctor: 'Проверить систему',
    hdr_env_checks: 'Проверка окружения',
    hdr_net_diag: 'Диагностика сети и прокси',
    ph_diag_proxy: 'Необязательный прокси: http://127.0.0.1:7890',
    btn_test_conn: 'Проверить связь',
    hdr_github_ver: 'Версии GitHub и отслеживание релизов',
    sub_github_ver: 'Следите за релизами Antigravity Wing и исходных репозиториев',
    btn_check_gh: 'Проверить GitHub',
    btn_pull_upd: 'Обновить (Pull)',
    ph_gh_self: 'Ваш репозиторий Wing на GitHub (owner/repo)',
    btn_save_repo: 'Сохранить',
    ph_gh_track: 'Отслеживать репо (owner/repo)',
    btn_add_track: 'Добавить',
    th_repo: 'Репозиторий',
    th_release: 'Релиз',
    th_commit: 'Коммит',
    th_updated: 'Обновлено',
    th_stars: 'Звёзды',
    hdr_ide_mcp: 'Расширение IDE, MCP-сервер и автодополнение',
    sub_ide_mcp: 'Установите панель переключения в IDE и зарегистрируйте mcp_server.py в mcp_config.json.',
    btn_install_ext: 'Установить IDE и MCP',
    btn_completion: 'Скрипт для Shell',
    hdr_history: 'История переключений',
    sub_history: 'Хронология ручных, RR и Best-Quota переключений',
    th_time: 'Время (UTC)',
    th_from: 'Из',
    th_to: 'В',
    th_reason: 'Причина',
    th_workspace: 'Проект',
    th_carried: 'Перенесённый чат',
    btn_donate: 'Поддержать проект',
    btn_layout: 'Вид списка',
    btn_recovery: 'Корзина',
    btn_import_zip: 'Импорт .zip',
    ph_search_profiles: 'Поиск по профилю, email, тегу или группе...',
    ph_ws: 'Необязательный путь к проекту...',
    mod_new_prof: 'Создать профиль',
    lbl_prof_name: 'Имя профиля (буквы, цифры, дефисы)',
    ph_new_prof: 'напр. work-pro',
    lbl_auth_only: 'Только вход (общие настройки и расширения из Default)',
    lbl_make_shortcut: 'Создать ярлык запуска в системе',
    lbl_from_tpl: 'Из шаблона (опционально)',
    opt_empty: '(Пустой)',
    btn_cancel: 'Отмена',
    btn_create: 'Создать',
    mod_edit_prof: 'Редактировать профиль',
    lbl_display_label: 'Отображаемое имя',
    lbl_group: 'Группа',
    ph_group: 'Группа (напр. Work)',
    lbl_tags: 'Теги (через запятую)',
    ph_tags: 'Теги через запятую',
    lbl_def_target: 'Цель запуска по умолчанию',
    opt_def_auto: 'Цель: Авто',
    lbl_priority: 'Приоритет маршрутизации',
    ph_priority: 'Приоритет',
    lbl_profile_proxy: 'HTTP/HTTPS прокси профиля (опционально)',
    lbl_notes: 'Заметки',
    ph_notes: 'Необязательные заметки...',
    btn_shortcut: 'Создать ярлык',
    btn_clear_cd: 'Сбросить ожидание',
    mod_connect: 'Подключить Google аккаунт',
    sub_login_modal: 'Запускает изолированный agy login внутри профиля без влияния на остальные.',
    btn_login_browser: 'Войти через браузер',
    btn_login_url: 'Создать ссылку (без браузера)',
    lbl_oauth_step1: '1. Откройте ссылку OAuth и выполните вход:',
    btn_open: 'Открыть',
    lbl_oauth_step2: '2. Вставьте код авторизации:',
    ph_auth_code: 'Вставьте код...',
    btn_complete: 'Завершить',
    btn_close: 'Закрыть',
    mod_copy_convo: 'Копировать / клонировать чат',
    lbl_dest_prof: 'Целевой профиль',
    lbl_fork_uuid: 'Создать новый UUID',
    btn_copy_now: 'Копировать',
    mod_recovery: 'Восстановление удалённых аккаунтов',
    safety_title: 'Предупреждение о безопасности',
    safety_banner_text: 'Локальная изоляция разделяет токены, но не гарантирует защиту от блокировки. Используйте отдельные прокси/туннели для аккаунтов, опрос квоты не чаще 15+ мин и соблюдайте правила Google.',
    btn_dismiss: 'Скрыть',
    login_safety_note: 'Перед входом проверьте активный прокси/туннель профиля, избегайте частых повторных входов с одного IP и разделяйте сессии.',
  },
};

const LANG_ORDER = ['en', 'fa', 'ru'];
const pickLang = (lang, map) => map[lang] ?? map.en;

const SVG = {
  play: '<svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor"><polygon points="6 3 20 12 6 21 6 3"/></svg>',
  terminal: '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="4 17 10 11 4 5"/><line x1="12" y1="19" x2="20" y2="19"/></svg>',
  refresh: '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="23 4 23 10 17 10"/><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"/></svg>',
  more: '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="1"/><circle cx="19" cy="12" r="1"/><circle cx="5" cy="12" r="1"/></svg>',
};

const UI_CACHE_KEY = 'wing_profiles_cache_v1';
const SAFETY_DISMISS_KEY = 'wing_safety_banner_dismissed_v1';
let stateCache = { profiles: [], products: {}, recommendations: {}, ui_prefs: { language: 'en', view_mode: 'grid' } };
let convosCache = [];
let activeLoginSessionId = null;
let activeLoginProfile = null;
let activeLoginPollTimer = null;
let activeCopyConvo = null;
let activeEditProfile = null;
let openMenuName = null;
let currentLang = null;
let refreshingProfiles = new Set();
let busyTunnels = new Set();
let profilesFetchPromise = null;
let profilesFetchDirty = false;
let liveSource = null;
let liveBootId = null;
let liveUiHash = null;
let pendingUiReload = false;
let syncTimer = null;
let pendingScopes = new Set();
let lastSyncAt = 0;
let policyDirty = false;
let toastTimer = null;

function escHtml(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function toast(msg, isError = false) {
  const el = document.getElementById('toast');
  el.textContent = msg;
  el.style.borderColor = isError ? 'var(--rose)' : 'var(--border-strong)';
  el.classList.remove('hidden');
  if (toastTimer) clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.add('hidden'), 3600);
}

async function api(path, opts = {}) {
  const { headers, ...rest } = opts;
  const res = await fetch(path, {
    cache: 'no-store',
    headers: { 'Content-Type': 'application/json', ...(headers || {}) },
    ...rest,
  });
  const data = await res.json();
  if (!res.ok || data.ok === false) {
    throw new Error(data.error || `Request failed (${res.status})`);
  }
  return data;
}

function setBtnBusy(btnOrId, busy, busyLabel = null) {
  const btn = typeof btnOrId === 'string' ? document.getElementById(btnOrId) : btnOrId;
  if (!btn) return;
  if (busy) {
    if (!btn.dataset.origHtml) btn.dataset.origHtml = btn.innerHTML;
    btn.disabled = true;
    if (busyLabel) btn.textContent = busyLabel;
  } else {
    btn.disabled = false;
    if (btn.dataset.origHtml) {
      btn.innerHTML = btn.dataset.origHtml;
      delete btn.dataset.origHtml;
    }
  }
}

function fmtCountdown(sec) {
  if (sec == null) return '';
  if (sec <= 0) return 'due';
  const d = Math.floor(sec / 86400);
  const h = Math.floor((sec % 86400) / 3600);
  const m = Math.floor((sec % 3600) / 60);
  if (d > 0) return `${d}d ${h}h`;
  if (h > 0) return `${h}h ${m}m`;
  return `${m}m`;
}

function barClass(pct) {
  if (pct == null) return 'bar-mid';
  if (pct >= 50) return 'bar-high';
  if (pct >= 20) return 'bar-mid';
  return 'bar-low';
}

function closeAllMenus() {
  document.querySelectorAll('.dropdown-menu').forEach((m) => m.classList.add('hidden'));
  openMenuName = null;
}

function openModal(id) {
  closeAllMenus();
  document.getElementById(id).classList.remove('hidden');
}
function closeModal(id) {
  document.getElementById(id).classList.add('hidden');
  if (id === 'modal-login' && activeLoginPollTimer) {
    clearTimeout(activeLoginPollTimer);
    activeLoginPollTimer = null;
  }
  if (pendingUiReload && !document.querySelector('.modal:not(.hidden)')) {
    window.location.reload();
  }
}
window.closeModal = closeModal;

document.addEventListener('click', (e) => {
  const actEl = e.target.closest('[data-action]');
  if (actEl) {
    const act = actEl.dataset.action;
    if (act === 'toggle-menu') {
      e.stopPropagation();
      const menu = actEl.closest('.more-wrap')?.querySelector('.dropdown-menu');
      document.querySelectorAll('.dropdown-menu').forEach((m) => {
        if (m !== menu) m.classList.add('hidden');
      });
      if (menu) {
        const isHidden = menu.classList.contains('hidden');
        menu.classList.toggle('hidden', !isHidden);
        openMenuName = isHidden ? (actEl.dataset.profile || null) : null;
      }
      return;
    }
    if (actEl.classList.contains('dropdown-item') || !e.target.closest('.more-wrap')) {
      closeAllMenus();
    }
    if (act === 'launch') window.launchOne(actEl.dataset.profile, actEl.dataset.target === '__selected__' ? document.getElementById('target-select').value : actEl.dataset.target);
    else if (act === 'refresh-quota') window.refreshOneQuota(actEl.dataset.profile);
    else if (act === 'login') window.openLoginModal(actEl.dataset.profile);
    else if (act === 'edit-meta') window.openEditMetaModal(actEl.dataset.profile);
    else if (act === 'sync-settings') window.syncSettings(actEl.dataset.profile);
    else if (act === 'clone') window.cloneOne(actEl.dataset.profile);
    else if (act === 'rename') window.renameOne(actEl.dataset.profile);
    else if (act === 'export-profile') window.open(`/api/profiles/${encodeURIComponent(actEl.dataset.profile)}/export`);
    else if (act === 'delete-profile') window.deleteOne(actEl.dataset.profile);
    else if (act === 'preview-convo') window.previewConvo(Number(actEl.dataset.idx));
    else if (act === 'copy-convo') window.openCopyModal(Number(actEl.dataset.idx));
    else if (act === 'export-convo') window.open(`/api/convos/export?profile=${encodeURIComponent(actEl.dataset.profile)}&id=${encodeURIComponent(actEl.dataset.convoId)}`);
    else if (act === 'delete-convo') window.deleteConvo(Number(actEl.dataset.idx));
    else if (act === 'remove-binding') window.removeBinding(actEl.dataset.ws);
    else if (act === 'use-template') window.createFromTemplatePrompt(actEl.dataset.template);
    else if (act === 'delete-template') window.deleteTemplate(actEl.dataset.template);
    else if (act === 'remove-repo') window.removeTrackedRepo(actEl.dataset.repo);
    else if (act === 'restore-deleted') window.restoreDeleted(actEl.dataset.folder);
    else if (act === 'copy-donate') window.copyDonateText(actEl.dataset.copyVal, actEl.dataset.copyLabel);
    else if (act === 'set-default-tunnel') window.setDefaultTunnel(actEl.dataset.tunnelId || '');
    else if (act === 'toggle-tunnel') window.toggleTunnel(actEl.dataset.tunnelId, actEl.dataset.running === '1');
    else if (act === 'test-tunnel') window.testTunnel(actEl.dataset.tunnelId);
    else if (act === 'delete-tunnel') window.deleteTunnel(actEl.dataset.tunnelId);
    return;
  }
  if (!e.target.closest('.more-wrap')) {
    closeAllMenus();
  }
});

document.addEventListener('change', (e) => {
  const actEl = e.target.closest('[data-change-action]');
  if (!actEl) return;
  if (actEl.dataset.changeAction === 'toggle-rotation') {
    window.toggleRotation(actEl.dataset.profile, Boolean(actEl.checked));
  }
});

window.toggleCardMenu = (name, ev) => {
  ev.stopPropagation();
  const id = `menu-${name}`;
  document.querySelectorAll('.dropdown-menu').forEach((m) => {
    if (m.id !== id) m.classList.add('hidden');
  });
  const el = document.getElementById(id);
  if (el) {
    const isHidden = el.classList.contains('hidden');
    el.classList.toggle('hidden', !isHidden);
    openMenuName = isHidden ? name : null;
  }
};

function applyLanguage(lang, { skipTabReload = false, skipRender = false } = {}) {
  const active = LANG_ORDER.includes(lang) ? lang : 'en';
  currentLang = active;
  const dict = I18N[active] || I18N.en;
  document.documentElement.lang = active;
  document.documentElement.dir = active === 'fa' ? 'rtl' : 'ltr';
  document.getElementById('btn-lang-toggle').textContent = active.toUpperCase();
  document.querySelectorAll('[data-i18n]').forEach((el) => {
    const key = el.getAttribute('data-i18n');
    if (!dict[key]) return;
    const span = el.querySelector('span');
    if (span && el.tagName === 'BUTTON') span.textContent = dict[key];
    else el.textContent = dict[key];
  });
  document.querySelectorAll('[data-i18n-ph]').forEach((el) => {
    const key = el.getAttribute('data-i18n-ph');
    if (dict[key]) el.placeholder = dict[key];
  });
  const pSearch = document.getElementById('prof-search');
  if (pSearch) pSearch.placeholder = dict.ph_search_profiles;
  if (!skipRender) {
    renderRecommendations(stateCache.recommendations);
    renderProfiles();
    renderHealthStatus();
  }
  updatePolicySafetyNotice();
  if (!skipTabReload) {
    if (document.getElementById('tab-tunnels')?.classList.contains('active')) loadTunnels();
    if (document.getElementById('tab-convos')?.classList.contains('active')) loadConvos();
    if (document.getElementById('tab-analytics')?.classList.contains('active')) loadAnalytics();
    if (document.getElementById('tab-routing')?.classList.contains('active') || document.getElementById('tab-history')?.classList.contains('active')) loadRoutingAndHistory();
  }
}

function renderSurfaces(products) {
  document.getElementById('surfaces-list').innerHTML = Object.values(products || {}).map((p) => `
    <div class="surface-chip">
      <span>${escHtml(p.label)}</span>
      <span class="dot ${p.installed ? 'ok' : 'off'}" title="${escHtml(p.path || 'Not installed')}"></span>
    </div>
  `).join('');
}

function renderRecommendations(recs) {
  const bar = document.getElementById('recommendations-bar');
  if (!recs || (!recs.best_overall && !recs.best_gemini && !recs.best_claude)) {
    bar.classList.add('hidden');
    return;
  }
  const lang = stateCache.ui_prefs?.language || 'en';
  bar.classList.remove('hidden');
  bar.innerHTML = `
    <span style="color:var(--text-3); font-weight:600; font-size:11.5px;">${pickLang(lang, { en: 'RECOMMENDED', fa: 'پیشنهاد هوشمند', ru: 'РЕКОМЕНДУЕМ' })}</span>
    ${recs.best_overall ? `<button class="btn btn-sm btn-outline" data-action="launch" data-profile="${escHtml(recs.best_overall)}" data-target="__selected__"><span>${pickLang(lang, { en: 'Overall:', fa: 'بهترین کلی:', ru: 'Лучший:' })}</span> <bdi dir="ltr"><strong>${escHtml(recs.best_overall)}</strong></bdi></button>` : ''}
    ${recs.best_gemini ? `<button class="btn btn-sm btn-ghost" data-action="launch" data-profile="${escHtml(recs.best_gemini)}" data-target="__selected__"><bdi dir="ltr">Gemini: <strong>${escHtml(recs.best_gemini)}</strong></bdi></button>` : ''}
    ${recs.best_claude ? `<button class="btn btn-sm btn-ghost" data-action="launch" data-profile="${escHtml(recs.best_claude)}" data-target="__selected__"><bdi dir="ltr">Claude/GPT: <strong>${escHtml(recs.best_claude)}</strong></bdi></button>` : ''}
  `;
}

function renderProfiles() {
  const cont = document.getElementById('profiles-container');
  const viewMode = stateCache.ui_prefs?.view_mode || 'grid';
  cont.className = viewMode === 'compact' ? 'profiles-compact' : 'profiles-grid';

  const qSearch = (document.getElementById('prof-search').value || '').trim().toLowerCase();
  const hFilter = document.getElementById('prof-health-filter').value;
  const gFilter = document.getElementById('prof-group-filter').value;

  const lang = stateCache.ui_prefs?.language || 'en';
  const allProfiles = stateCache.profiles || [];
  const groups = [...new Set(allProfiles.map((p) => p.meta?.group || 'General'))];
  const gSel = document.getElementById('prof-group-filter');
  gSel.innerHTML = `<option value="">${pickLang(lang, { en: 'All Groups', fa: 'همه گروه‌ها', ru: 'Все группы' })}</option>` + groups.map((g) => `<option value="${escHtml(g)}">${escHtml(g)}</option>`).join('');
  gSel.value = gFilter;
  const hSel = document.getElementById('prof-health-filter');
  if (hSel && hSel.options.length >= 6) {
    hSel.options[0].textContent = pickLang(lang, { en: 'All Statuses', fa: 'همه وضعیت‌ها', ru: 'Все статусы' });
    hSel.options[1].textContent = pickLang(lang, { en: 'Healthy', fa: 'سالم', ru: 'Здоров' });
    hSel.options[2].textContent = pickLang(lang, { en: 'Stale / Unfetched', fa: 'نیازمند رفرش', ru: 'Устарел' });
    hSel.options[3].textContent = pickLang(lang, { en: 'Cooldown', fa: 'کول‌داون', ru: 'Ожидание' });
    hSel.options[4].textContent = pickLang(lang, { en: 'Needs Login', fa: 'نیازمند لاگین', ru: 'Нужен вход' });
    hSel.options[5].textContent = pickLang(lang, { en: 'Disabled', fa: 'غیرفعال', ru: 'Отключён' });
  }

  const filtered = allProfiles.filter((p) => {
    if (hFilter && p.health !== hFilter) return false;
    if (gFilter && (p.meta?.group || 'General') !== gFilter) return false;
    if (qSearch) {
      const hay = `${p.name} ${p.email} ${p.meta?.label || ''} ${p.meta?.group || ''} ${(p.meta?.tags || []).join(' ')}`.toLowerCase();
      if (!hay.includes(qSearch)) return false;
    }
    return true;
  });

  cont.innerHTML = filtered.map((p) => {
    const q = p.quota || {};
    const sm = q.summary || {};
    const groupsArr = q.groups || [];
    const inRotation = p.meta?.enabled_in_rotation !== false;
    const burnText = sm.estimated_minutes_left != null ? ` • ~${sm.estimated_minutes_left}m pace` : '';
    const isFetchingQuota = refreshingProfiles.has(p.name);
    const secLeft = (b) => {
      if (b?.reset_time) {
        const ms = Date.parse(b.reset_time);
        if (!Number.isNaN(ms)) return Math.max(0, Math.floor((ms - Date.now()) / 1000));
      }
      return b?.seconds_until_reset;
    };

    let quotaHtml = '';
    if ((q.status === 'ok' || q.stale_from_error) && groupsArr.length > 0) {
      const staleNote = q.stale_from_error
        ? `<div class="quota-meta" style="color:var(--amber);" title="${escHtml(q.error || '')}">
            <span>${escHtml(q.status === 'timeout' ? pickLang(lang, { en: 'Cached (last check timed out)', fa: 'کش قدیمی (تایم‌اوت در بررسی اخیر)', ru: 'Кэш (тайм-аут проверки)' }) : pickLang(lang, { en: 'Cached (last check failed)', fa: 'کش قدیمی (خطا در بررسی اخیر)', ru: 'Кэш (ошибка проверки)' }))}</span>
            <button class="btn btn-sm btn-ghost" ${isFetchingQuota ? 'disabled' : ''} data-action="refresh-quota" data-profile="${escHtml(p.name)}">${isFetchingQuota ? pickLang(lang, { en: 'Checking...', fa: 'در حال بررسی...', ru: 'Проверка...' }) : pickLang(lang, { en: 'Retry', fa: 'تلاش مجدد', ru: 'Повтор' })}</button>
          </div>`
        : '';
      quotaHtml = `<div class="quota-block">` + staleNote + groupsArr.map((grp) => {
        const b5 = (grp.buckets || []).find((b) => b.window === '5h');
        const bw = (grp.buckets || []).find((b) => b.window === 'weekly');
        const b5Left = secLeft(b5);
        const bwLeft = secLeft(bw);
        return `
          <div class="pool-title">${escHtml(grp.name)}</div>
          ${b5 ? `
            <div class="quota-row">
              <div class="quota-meta">
                <span>${pickLang(lang, { en: '5-Hour Limit', fa: 'سهمیه ۵ ساعته', ru: 'Лимит 5 ч' })}</span>
                <span dir="ltr"><span class="quota-pct">${b5.remaining_percent ?? '-'}%</span> ${b5Left != null ? '• ' + fmtCountdown(b5Left) : ''}${escHtml(burnText)}</span>
              </div>
              <div class="bar-bg"><div class="bar-fill ${barClass(b5.remaining_percent)}" style="width:${b5.remaining_percent ?? 0}%"></div></div>
            </div>
          ` : ''}
          ${bw ? `
            <div class="quota-row">
              <div class="quota-meta">
                <span>${pickLang(lang, { en: 'Weekly Limit', fa: 'سهمیه هفتگی', ru: 'Недельный' })}</span>
                <span dir="ltr"><span class="quota-pct">${bw.remaining_percent ?? '-'}%</span> ${bwLeft != null ? '• ' + fmtCountdown(bwLeft) : ''}</span>
              </div>
              <div class="bar-bg"><div class="bar-fill ${barClass(bw.remaining_percent)}" style="width:${bw.remaining_percent ?? 0}%"></div></div>
            </div>
          ` : ''}
        `;
      }).join('') + `</div>`;
    } else {
      const qErr = q.status === 'not_signed_in'
        ? pickLang(lang, { en: 'CLI not signed in', fa: 'نیازمند لاگین CLI', ru: 'Не выполнен вход в CLI' })
        : q.status === 'timeout'
          ? pickLang(lang, { en: 'Timed out', fa: 'تایم‌اوت', ru: 'Тайм-аут' })
          : q.status === 'error'
            ? pickLang(lang, { en: 'Error', fa: 'خطا', ru: 'Ошибка' })
            : pickLang(lang, { en: 'Not fetched', fa: 'بررسی نشده', ru: 'Не получено' });
      quotaHtml = `
        <div class="quota-block">
          <div class="quota-meta" title="${escHtml(q.error || '')}">
            <span>${pickLang(lang, { en: 'Quota', fa: 'سهمیه', ru: 'Квота' })}: ${escHtml(qErr)}</span>
            <button class="btn btn-sm btn-ghost" ${isFetchingQuota ? 'disabled' : ''} data-action="refresh-quota" data-profile="${escHtml(p.name)}">${isFetchingQuota ? pickLang(lang, { en: 'Checking...', fa: 'در حال بررسی...', ru: 'Проверка...' }) : pickLang(lang, { en: 'Check', fa: 'بررسی', ru: 'Проверить' })}</button>
          </div>
        </div>
      `;
    }

    const healthBadge =
      p.health === 'cooldown' ? `<span class="tag cooldown">${pickLang(lang, { en: 'Cooldown', fa: 'کول‌داون', ru: 'Ожидание' })}</span>` :
      p.health === 'needs_attention' ? `<span class="tag bad">${pickLang(lang, { en: 'Needs Login', fa: 'نیازمند ورود', ru: 'Нужен вход' })}</span>` :
      p.health === 'disabled' ? `<span class="tag">${pickLang(lang, { en: 'Disabled', fa: 'غیرفعال', ru: 'Отключён' })}</span>` : '';

    const tagsHtml = (p.meta?.tags || []).map((t) => `<span class="tag" dir="ltr">#${escHtml(t)}</span>`).join('');
    let netBadge = '';
    if (p.meta?.proxy_url) {
      netBadge = ' · Proxy';
    } else if (p.meta?.tunnel_id && p.meta.tunnel_id !== '__none__') {
      const boundT = (stateCache.tunnels || []).find((t) => t.id === p.meta.tunnel_id);
      netBadge = boundT ? ` · VPN: ${boundT.name}` : ' · Tunnel';
    } else if (p.meta?.tunnel_id === '__none__') {
      netBadge = ' · Direct';
    } else if (stateCache.default_tunnel_id) {
      netBadge = ' · Global VPN';
    }

    return `
      <div class="profile-card">
        <div class="profile-top">
          <div>
            <div class="profile-title-row">
              <span class="profile-name">${escHtml(p.meta?.label || p.name)}</span>
              <span class="tag" dir="ltr">${escHtml(p.mode)}</span>
              <span class="tag" dir="ltr">${escHtml(p.meta?.group || 'General')}</span>
              ${p.is_running ? `<span class="tag running" dir="ltr"><span class="dot ok"></span> ${escHtml(p.running_surfaces.join(', '))}</span>` : ''}
              ${healthBadge}
              ${tagsHtml}
            </div>
            <div class="profile-email" dir="ltr">${escHtml(p.email || pickLang(lang, { en: 'No email detected', fa: 'ایمیل ثبت نشده', ru: 'Email не найден' }))}${escHtml(netBadge)}</div>
          </div>
          <span class="tag tabular" dir="ltr">${p.convo_count} ${pickLang(lang, { en: p.convo_count === 1 ? 'chat' : 'chats', fa: 'چت', ru: 'чат.' })}</span>
        </div>

        ${quotaHtml}

        <div class="card-actions">
          <div class="launch-group">
            <button class="btn btn-sm btn-primary" data-action="launch" data-profile="${escHtml(p.name)}" data-target="app">${SVG.play} App</button>
            <button class="btn btn-sm btn-outline" data-action="launch" data-profile="${escHtml(p.name)}" data-target="ide">IDE</button>
            <button class="btn btn-sm btn-outline" data-action="launch" data-profile="${escHtml(p.name)}" data-target="cli">${SVG.terminal} CLI</button>
          </div>

          <div class="launch-group">
            <button class="btn btn-sm btn-ghost" ${isFetchingQuota ? 'disabled' : ''} title="${pickLang(lang, { en: 'Refresh quota', fa: 'بروزرسانی سهمیه', ru: 'Обновить квоту' })}" data-action="refresh-quota" data-profile="${escHtml(p.name)}"><span class="${isFetchingQuota ? 'spin' : ''}">${SVG.refresh}</span></button>
            <div class="more-wrap">
              <button class="btn btn-sm btn-ghost" title="${pickLang(lang, { en: 'More actions', fa: 'عملیات بیشتر', ru: 'Ещё действия' })}" data-action="toggle-menu" data-profile="${escHtml(p.name)}">${SVG.more}</button>
              <div id="menu-${escHtml(p.name)}" class="dropdown-menu ${openMenuName === p.name ? '' : 'hidden'}">
                <button class="dropdown-item" data-action="login" data-profile="${escHtml(p.name)}">${pickLang(lang, { en: 'Connect / Login', fa: 'اتصال و ورود', ru: 'Войти / Подключить' })}</button>
                <button class="dropdown-item" data-action="edit-meta" data-profile="${escHtml(p.name)}">${pickLang(lang, { en: 'Edit Profile & Proxy', fa: 'ویرایش پروفایل و پراکسی', ru: 'Изменить профиль и прокси' })}</button>
                ${!p.is_default ? `<button class="dropdown-item" data-action="sync-settings" data-profile="${escHtml(p.name)}">${pickLang(lang, { en: 'Sync Settings & Skills', fa: 'همگام‌سازی تنظیمات و مهارت‌ها', ru: 'Синхр. настройки и навыки' })}</button>` : ''}
                ${!p.is_default ? `<button class="dropdown-item" data-action="clone" data-profile="${escHtml(p.name)}">${pickLang(lang, { en: 'Clone Profile', fa: 'کلون پروفایل', ru: 'Клонировать профиль' })}</button>` : ''}
                ${!p.is_default ? `<button class="dropdown-item" data-action="rename" data-profile="${escHtml(p.name)}">${pickLang(lang, { en: 'Rename Profile', fa: 'تغییر نام پروفایل', ru: 'Переименовать профиль' })}</button>` : ''}
                ${!p.is_default ? `<button class="dropdown-item" data-action="export-profile" data-profile="${escHtml(p.name)}">${pickLang(lang, { en: 'Export .zip', fa: 'خروجی .zip', ru: 'Экспорт .zip' })}</button>` : ''}
                ${!p.is_default ? `<div class="dropdown-sep"></div><button class="dropdown-item danger" data-action="delete-profile" data-profile="${escHtml(p.name)}">${pickLang(lang, { en: 'Delete Profile', fa: 'حذف پروفایل', ru: 'Удалить профиль' })}</button>` : ''}
              </div>
            </div>
          </div>
        </div>

        <div class="card-footer">
          <label class="toggle-check">
            <input type="checkbox" ${inRotation ? 'checked' : ''} data-change-action="toggle-rotation" data-profile="${escHtml(p.name)}" />
            <span>${pickLang(lang, { en: 'Active in rotation', fa: 'فعال در چرخش', ru: 'В ротации' })}</span>
          </label>
          <span class="tabular" dir="ltr">${q.fetched_at ? (q.is_due ? pickLang(lang, { en: 'Stale · ', fa: 'قدیمی · ', ru: 'Устар. · ' }) : '') + q.fetched_at.slice(11, 16) + ' UTC' : ''}</span>
        </div>
      </div>
    `;
  }).join('');

  const fillSelect = (id, includeAll = false) => {
    const sel = document.getElementById(id);
    if (!sel) return;
    const cur = sel.value;
    const allTxt = pickLang(lang, { en: 'All Profiles', fa: 'همه پروفایل‌ها', ru: 'Все профили' });
    sel.innerHTML = (includeAll ? `<option value="">${allTxt}</option>` : '') +
      allProfiles.map((p) => {
        const disp = p.meta?.label && p.meta.label !== p.name ? `${p.meta.label} (${p.name})` : p.name;
        return `<option value="${escHtml(p.name)}">${escHtml(disp)}</option>`;
      }).join('');
    if (cur && allProfiles.some((p) => p.name === cur)) sel.value = cur;
  };
  fillSelect('convo-profile-filter', true);
  fillSelect('bind-profile');
  fillSelect('tpl-source-profile');
  fillSelect('copy-convo-dest');
}

function applyProfilesData(data) {
  stateCache = data;
  const stratEl = document.getElementById('strategy-select');
  if (stratEl && document.activeElement !== stratEl) {
    stratEl.value = data.strategy || 'best-quota';
  }
  const tgtEl = document.getElementById('target-select');
  if (tgtEl && document.activeElement !== tgtEl) {
    tgtEl.value = data.default_target || 'auto';
  }
  const nextLang = data.ui_prefs?.language || 'en';
  if (nextLang !== currentLang) {
    applyLanguage(nextLang, { skipTabReload: true, skipRender: true });
  }
  renderSurfaces(data.products);
  renderRecommendations(data.recommendations);
  renderProfiles();
}

function hydrateCachedProfiles() {
  try {
    const raw = localStorage.getItem(UI_CACHE_KEY);
    if (raw) {
      const cached = JSON.parse(raw);
      if (cached && Array.isArray(cached.profiles) && cached.profiles.length > 0) {
        applyProfilesData(cached);
        return true;
      }
    }
  } catch {}
  const cont = document.getElementById('profiles-container');
  if (cont && !cont.innerHTML.trim()) {
    cont.innerHTML = '<div class="subtitle" style="padding:12px 4px;">Loading accounts...</div>';
  }
  return false;
}

async function loadProfiles() {
  if (profilesFetchPromise) {
    profilesFetchDirty = true;
    return profilesFetchPromise;
  }
  profilesFetchPromise = (async () => {
    try {
      do {
        profilesFetchDirty = false;
        const data = await api('/api/profiles');
        lastSyncAt = Date.now();
        applyProfilesData(data);
        try {
          localStorage.setItem(UI_CACHE_KEY, JSON.stringify({
            profiles: data.profiles,
            recommendations: data.recommendations,
            strategy: data.strategy,
            default_target: data.default_target,
            last_active_profile: data.last_active_profile,
            ui_prefs: data.ui_prefs,
            products: data.products,
            default_tunnel_id: data.default_tunnel_id,
            tunnels: data.tunnels,
          }));
        } catch {}
      } while (profilesFetchDirty);
    } catch (e) {
      toast(e.message, true);
    } finally {
      profilesFetchPromise = null;
    }
  })();
  return profilesFetchPromise;
}

async function loadRecentWorkspaces() {
  try {
    const data = await api('/api/recent-workspaces');
    document.getElementById('recent-ws-datalist').innerHTML = (data.workspaces || [])
      .map((w) => `<option value="${escHtml(w)}"></option>`)
      .join('');
  } catch {}
}

let lastNetHealth = null;

function renderHealthStatus() {
  const pill = document.getElementById('network-status');
  if (!pill) return;
  const lang = stateCache.ui_prefs?.language || 'en';
  if (!lastNetHealth) return;
  if (lastNetHealth.reachable) {
    const onTxt = pickLang(lang, { en: 'Online', fa: 'آنلاین', ru: 'Онлайн' });
    pill.innerHTML = `<span class="dot ok"></span> ${onTxt}${lastNetHealth.public_ip ? ' · ' + escHtml(lastNetHealth.public_ip) : ''}${lastNetHealth.country ? ' (' + escHtml(lastNetHealth.country) + ')' : ''}`;
    pill.style.color = 'var(--text)';
  } else {
    const offTxt = pickLang(lang, { en: 'Unreachable (Check Proxy)', fa: 'غیرقابل دسترس (پراکسی؟)', ru: 'Недоступно (проверьте прокси)' });
    pill.innerHTML = `<span class="dot off"></span> ${offTxt}`;
    pill.style.color = '#fda4af';
  }
}

async function loadHealth() {
  try {
    const data = await api('/api/health?network=1');
    lastNetHealth = data.network;
    renderHealthStatus();
  } catch {
    document.getElementById('network-status').textContent = 'Health check failed';
  }
}

async function loadConvos() {
  try {
    const lang = stateCache.ui_prefs?.language || 'en';
    const q = document.getElementById('convo-search').value;
    const prof = document.getElementById('convo-profile-filter').value;
    const data = await api(`/api/convos?q=${encodeURIComponent(q)}&profile=${encodeURIComponent(prof)}`);
    convosCache = data.conversations || [];
    document.getElementById('convos-tbody').innerHTML = convosCache.map((c, idx) => `
      <tr>
        <td><strong>${escHtml(c.title)}</strong><br><code style="color:var(--text-3)">${escHtml(c.id)}</code></td>
        <td>${escHtml(c.profile)}</td>
        <td><span class="tag">${escHtml(c.surface)}</span></td>
        <td>${escHtml((c.artifacts || []).join(', ') || '-')}</td>
        <td class="tabular">${escHtml(c.mtime)}</td>
        <td class="tabular">${escHtml(c.size_formatted)}</td>
        <td>
          <div class="table-actions">
            <button class="btn btn-sm btn-ghost" data-action="preview-convo" data-idx="${idx}">${pickLang(lang, { en: 'Preview', fa: 'پیش‌نمایش', ru: 'Просмотр' })}</button>
            <button class="btn btn-sm btn-outline" data-action="copy-convo" data-idx="${idx}">${pickLang(lang, { en: 'Copy', fa: 'کپی', ru: 'Копия' })}</button>
            <button class="btn btn-sm btn-ghost" data-action="export-convo" data-profile="${escHtml(c.profile)}" data-convo-id="${escHtml(c.id)}">Zip</button>
            <button class="btn btn-sm btn-danger" data-action="delete-convo" data-idx="${idx}">${pickLang(lang, { en: 'Delete', fa: 'حذف', ru: 'Удалить' })}</button>
          </div>
        </td>
      </tr>
    `).join('') || `<tr><td colspan="7" class="subtitle">${pickLang(lang, { en: 'No conversations found.', fa: 'گفتگویی پیدا نشد.', ru: 'Диалоги не найдены.' })}</td></tr>`;
  } catch (e) { toast(e.message, true); }
}

async function loadAnalytics() {
  const btn = document.getElementById('btn-reload-analytics');
  setBtnBusy(btn, true);
  try {
    const lang = stateCache.ui_prefs?.language || 'en';
    const [stStats, usage] = await Promise.all([api('/api/storage-stats'), api('/api/analytics')]);
    document.getElementById('analytics-kpis').innerHTML = `
      <div class="kpi-card"><div class="subtitle">${pickLang(lang, { en: 'Total Conversations', fa: 'کل گفتگوها', ru: 'Всего диалогов' })}</div><div class="kpi-val">${usage.total_conversations}</div></div>
      <div class="kpi-card"><div class="subtitle">${pickLang(lang, { en: 'Conversations Size', fa: 'حجم گفتگوها', ru: 'Размер чатов' })}</div><div class="kpi-val" dir="ltr">${escHtml(usage.total_size_formatted)}</div></div>
      <div class="kpi-card"><div class="subtitle">${pickLang(lang, { en: 'Estimated Tokens', fa: 'تخمین توکن', ru: 'Оценка токенов' })}</div><div class="kpi-val">${Number(usage.total_estimated_tokens || 0).toLocaleString()}</div></div>
      <div class="kpi-card"><div class="subtitle">${pickLang(lang, { en: 'Custom Profiles', fa: 'پروفایل‌های سفارشی', ru: 'Профилей' })}</div><div class="kpi-val">${(stStats.profiles || []).length}</div></div>
    `;

    const allSizes = [...(stStats.profiles || []), ...(stStats.templates || [])].map((x) => x.size_bytes || 0);
    const maxBytes = Math.max(1024 * 100, ...allSizes);
    const barPct = (b) => (b <= 0 ? 0 : Math.min(100, Math.max(2, Math.round((b / maxBytes) * 100))));
    const lblFor = (name) => {
      const m = (stateCache.profiles || []).find((p) => p.name === name);
      return m?.meta?.label && m.meta.label !== name ? `${m.meta.label} (${name})` : name;
    };
    document.getElementById('storage-bars').innerHTML = [
      ...(stStats.profiles || []).map((p) => `
        <div class="quota-row">
          <div class="quota-meta"><span>${escHtml(lblFor(p.name))}</span><span class="tabular" dir="ltr">${escHtml(p.size_formatted)}</span></div>
          <div class="bar-bg"><div class="bar-fill bar-high" style="width:${barPct(p.size_bytes)}%"></div></div>
        </div>
      `),
      ...(stStats.templates || []).map((t) => `
        <div class="quota-row">
          <div class="quota-meta"><span>Template: ${escHtml(t.name)}</span><span class="tabular" dir="ltr">${escHtml(t.size_formatted)}</span></div>
          <div class="bar-bg"><div class="bar-fill bar-mid" style="width:${barPct(t.size_bytes)}%"></div></div>
        </div>
      `),
    ].join('') || `<div class="subtitle">${pickLang(lang, { en: 'No custom profiles yet.', fa: 'هنوز پروفایلی ساخته نشده است.', ru: 'Пользовательских профилей пока нет.' })}</div>`;

    document.getElementById('activity-heatmap').innerHTML = (usage.heatmap || []).map((d) => {
      const cls = d.count >= 5 ? 'l3' : d.count >= 2 ? 'l2' : 'l1';
      return `<div class="heat-cell ${cls}" title="${escHtml(d.date)}: ${d.count}"></div>`;
    }).join('') || `<div class="subtitle">${pickLang(lang, { en: 'No dated activity found yet.', fa: 'هنوز فعالیتی ثبت نشده است.', ru: 'История активности пока пуста.' })}</div>`;
  } catch (e) {
    toast(e.message, true);
  } finally {
    setBtnBusy(btn, false);
  }
}

async function loadRoutingAndHistory() {
  try {
    const [st, tpls] = await Promise.all([api('/api/state'), api('/api/templates')]);
    const pol = st.routing_policy || {};
    const editingPolicy = Boolean(document.activeElement?.closest('#tab-routing .policy-grid'));
    if (!policyDirty && !editingPolicy) {
      document.getElementById('pol-threshold').value = pol.threshold_percent ?? 5;
      document.getElementById('pol-pool-mode').value = pol.pool_mode || 'any';
      document.getElementById('pol-cache-age').value = pol.max_cache_age_seconds ?? 1800;
      document.getElementById('pol-auto-refresh').value = pol.auto_refresh_minutes ?? 15;
      document.getElementById('pol-close-source').checked = Boolean(pol.close_source_on_switch);
      document.getElementById('pol-notify-low').checked = pol.notify_low_quota !== false;
    }
    updatePolicySafetyNotice();

    const lang = stateCache.ui_prefs?.language || 'en';
    const bindings = st.workspace_bindings || {};
    document.getElementById('bindings-list').innerHTML = Object.entries(bindings).map(([ws, prof]) => `
      <div class="list-item">
        <span class="mono" dir="ltr">${escHtml(ws)} → <strong>${escHtml(prof)}</strong></span>
        <button class="btn btn-sm btn-danger" data-action="remove-binding" data-ws="${escHtml(ws)}">${pickLang(lang, { en: 'Remove', fa: 'حذف', ru: 'Удалить' })}</button>
      </div>
    `).join('') || `<div class="subtitle">${pickLang(lang, { en: 'No workspace bindings yet.', fa: 'هنوز هیچ پروژه‌ای متصل نشده است.', ru: 'Привязок пока нет.' })}</div>`;

    const tplList = tpls.templates || [];
    document.getElementById('templates-list').innerHTML = tplList.map((t) => `
      <div class="list-item">
        <span>${escHtml(t.name)}</span>
        <div class="header-actions">
          <button class="btn btn-sm btn-outline" data-action="use-template" data-template="${escHtml(t.name)}">${pickLang(lang, { en: 'Use', fa: 'استفاده', ru: 'Использовать' })}</button>
          <button class="btn btn-sm btn-danger" data-action="delete-template" data-template="${escHtml(t.name)}">${pickLang(lang, { en: 'Delete', fa: 'حذف', ru: 'Удалить' })}</button>
        </div>
      </div>
    `).join('') || `<div class="subtitle">${pickLang(lang, { en: 'No templates saved.', fa: 'هیچ قالبی ذخیره نشده است.', ru: 'Сохранённых шаблонов нет.' })}</div>`;

    document.getElementById('new-prof-template').innerHTML =
      `<option value="">${pickLang(lang, { en: '(Empty)', fa: '(خالی)', ru: '(Пустой)' })}</option>` + tplList.map((t) => `<option value="${escHtml(t.name)}">${escHtml(t.name)}</option>`).join('');

    document.getElementById('history-tbody').innerHTML = (st.switch_history || []).map((h) => `
      <tr>
        <td class="tabular">${escHtml(h.ts)}</td>
        <td>${escHtml(h.from || '-')}</td>
        <td><strong>${escHtml(h.to)}</strong></td>
        <td><span class="tag">${escHtml(h.reason)}</span></td>
        <td>${escHtml(h.target)}</td>
        <td class="mono">${escHtml(h.workspace || '-')}</td>
        <td class="mono">${escHtml(h.carried_convo || '-')}</td>
      </tr>
    `).join('') || `<tr><td colspan="7" class="subtitle">${pickLang(lang, { en: 'No account switches recorded yet.', fa: 'هنوز هیچ تغییری ثبت نشده است.', ru: 'Переключений пока не было.' })}</td></tr>`;
  } catch (e) { toast(e.message, true); }
}

async function loadDoctor() {
  const btn = document.getElementById('btn-run-doctor');
  setBtnBusy(btn, true);
  try {
    const res = await api('/api/doctor');
    document.getElementById('doctor-checks').innerHTML = (res.checks || []).map((c) => `
      <div class="list-item">
        <span><span class="dot ${c.ok ? 'ok' : 'off'}" style="margin-inline-end:6px;"></span><strong>${escHtml(c.name)}</strong></span>
        <small class="mono" style="color:var(--text-3)">${escHtml(c.detail)}</small>
      </div>
    `).join('');
    await checkGitHubVersions(false, true);
  } catch (e) {
    toast(e.message, true);
  } finally {
    setBtnBusy(btn, false);
  }
}

async function loadLocalVersionBadge() {
  try {
    const data = await api('/api/version-check?local_only=1');
    const loc = data.local || {};
    document.getElementById('sidebar-version').textContent = `v${loc.wing_version || '0.2.1'}`;
    document.getElementById('local-versions-bar').innerHTML = `
      <span>Antigravity Wing: <strong>v${escHtml(loc.wing_version || '0.2.1')}</strong></span>
      <span>agy CLI: <strong>${escHtml(loc.agy_cli_version || '-')}</strong></span>
      <span>App: <strong>${escHtml(loc.antigravity_app_version || '-')}</strong></span>
      <span>Git: <strong>${loc.git?.is_git ? escHtml((loc.git.branch || '') + ' @ ' + (loc.git.commit || '')) : 'Local'}</strong></span>
    `;
  } catch {}
}

function renderGitHubVersions(data) {
  const loc = data.local || {};
  document.getElementById('studio-gh-repo').value = data.wing_repo || '';
  const badge = document.getElementById('sidebar-version');
  badge.textContent = data.update_available
    ? `v${loc.wing_version} · Update`
    : `v${loc.wing_version || '0.2.1'}`;

  const pullBtn = document.getElementById('btn-git-pull');
  if (loc.git?.is_git && data.wing_repo) pullBtn.classList.remove('hidden');
  else pullBtn.classList.add('hidden');

  document.getElementById('local-versions-bar').innerHTML = `
    <span>Antigravity Wing: <strong>v${escHtml(loc.wing_version || '0.2.1')}</strong></span>
    <span>agy CLI: <strong>${escHtml(loc.agy_cli_version || '-')}</strong></span>
    <span>App: <strong>${escHtml(loc.antigravity_app_version || '-')}</strong></span>
    ${data.wing_remote ? `<span>Remote: <strong>${escHtml(data.wing_remote.latest_release || data.wing_remote.latest_commit || '-')}</strong> ${data.update_available ? '<span class="tag running">Update Available</span>' : '<span class="tag">Up to date</span>'}</span>` : ''}
  `;

  const rows = [];
  if (data.wing_remote) rows.push({ ...data.wing_remote, isWing: true });
  (data.tracked || []).forEach((r) => rows.push({ ...r, isWing: false }));

  document.getElementById('github-repos-tbody').innerHTML = rows.map((r) => `
    <tr>
      <td>
        <a href="${escHtml(r.html_url || ('https://github.com/' + r.repo))}" target="_blank" style="color:var(--text); text-decoration:none; font-weight:600;">
          ${escHtml(r.repo)}
        </a>
        ${r.commit_message ? `<br><small style="color:var(--text-3)">${escHtml(r.commit_message)}</small>` : ''}
        ${!r.ok ? `<br><small style="color:var(--rose)">${escHtml(r.error || 'Error')}</small>` : ''}
      </td>
      <td>${r.latest_release ? `<span class="tag running">${escHtml(r.latest_release)}</span>` : '<span class="tag">none</span>'}</td>
      <td><code>${escHtml(r.latest_commit || '-')}</code></td>
      <td class="tabular">${escHtml((r.published_at || r.commit_date || '-').slice(0, 10))}</td>
      <td class="tabular">${r.stars != null ? Number(r.stars).toLocaleString() : '-'}</td>
      <td>
        ${!r.isWing ? `<button class="btn btn-sm btn-danger" data-action="remove-repo" data-repo="${escHtml(r.repo)}">Remove</button>` : '<span class="tag">Self</span>'}
      </td>
    </tr>
  `).join('');
}

async function checkGitHubVersions(force = false, cacheOnly = false) {
  const btn = document.getElementById('btn-check-github');
  if (force) setBtnBusy(btn, true);
  try {
    if (force) toast('Checking GitHub API...');
    const data = await api(`/api/version-check?force=${force ? '1' : '0'}&cache_only=${cacheOnly ? '1' : '0'}`);
    renderGitHubVersions(data);
    if (force) toast('GitHub versions updated');
  } catch (e) {
    toast(e.message, true);
  } finally {
    if (force) setBtnBusy(btn, false);
  }
}

window.removeTrackedRepo = async (repoSlug) => {
  try {
    const st = await api('/api/state');
    const next = (st.updater?.tracked_repos || []).filter((r) => r !== repoSlug);
    await api('/api/version-check/repos', { method: 'POST', body: JSON.stringify({ tracked_repos: next }) });
    checkGitHubVersions(false, true);
  } catch (e) { toast(e.message, true); }
};

window.launchOne = async (name, target) => {
  try {
    const workspace = document.getElementById('global-workspace').value.trim() || null;
    await api(`/api/profiles/${encodeURIComponent(name)}/launch`, {
      method: 'POST', body: JSON.stringify({ target, workspace }),
    });
    toast(`Launched ${name} on ${target.toUpperCase()}`);
    await loadProfiles();
  } catch (e) { toast(e.message, true); }
};

window.refreshOneQuota = async (name) => {
  if (refreshingProfiles.has(name)) return;
  refreshingProfiles.add(name);
  renderProfiles();
  try {
    toast(`Fetching quota for ${name}...`);
    const res = await api(`/api/profiles/${encodeURIComponent(name)}/quota`, { method: 'POST', body: '{}' });
    const q = res.quota || {};
    if (q.status === 'ok') {
      toast(`Updated quota for ${name}`);
    } else if (q.status === 'not_signed_in') {
      toast(`${name}: CLI not signed in`, true);
    } else {
      toast(`${name}: ${q.error || q.status || 'Quota check failed'}`, true);
    }
  } catch (e) {
    toast(e.message, true);
  } finally {
    refreshingProfiles.delete(name);
    await loadProfiles();
  }
};

window.syncSettings = async (name) => {
  try {
    const res = await api(`/api/profiles/${encodeURIComponent(name)}/sync-settings`, { method: 'POST', body: '{}' });
    toast(`Synced ${res.synced.length} items to ${name}`);
  } catch (e) { toast(e.message, true); }
};

window.cloneOne = async (name) => {
  const dest = prompt(`Clone '${name}' as new profile name:`);
  if (!dest) return;
  try {
    await api(`/api/profiles/${encodeURIComponent(name)}/clone`, { method: 'POST', body: JSON.stringify({ dest_name: dest.trim() }) });
    toast(`Cloned ${name} -> ${dest}`);
    await loadProfiles();
    if (document.getElementById('tab-analytics')?.classList.contains('active')) await loadAnalytics();
  } catch (e) { toast(e.message, true); }
};

window.renameOne = async (name) => {
  const newName = prompt(`Rename '${name}' to:`, name);
  if (!newName || newName.trim() === name) return;
  try {
    await api(`/api/profiles/${encodeURIComponent(name)}/rename`, { method: 'POST', body: JSON.stringify({ new_name: newName.trim() }) });
    toast(`Renamed ${name} -> ${newName}`);
    await loadProfiles();
    if (document.getElementById('tab-routing')?.classList.contains('active') || document.getElementById('tab-history')?.classList.contains('active')) await loadRoutingAndHistory();
  } catch (e) { toast(e.message, true); }
};

window.deleteOne = async (name) => {
  if (!confirm(`Move profile '${name}' to Recovery Bin?`)) return;
  try {
    await api(`/api/profiles/${encodeURIComponent(name)}/delete`, { method: 'POST', body: JSON.stringify({ soft_delete: true }) });
    toast(`Moved ${name} to Recovery`);
    await loadProfiles();
    if (document.getElementById('tab-analytics')?.classList.contains('active')) await loadAnalytics();
  } catch (e) { toast(e.message, true); }
};

window.toggleRotation = async (name, enabled) => {
  try {
    await api(`/api/profiles/${encodeURIComponent(name)}/meta`, {
      method: 'PATCH', body: JSON.stringify({ enabled_in_rotation: enabled }),
    });
    toast(`${name} ${enabled ? 'enabled' : 'excluded'} in rotation`);
    await loadProfiles();
  } catch (e) {
    toast(e.message, true);
    await loadProfiles();
  }
};

window.openEditMetaModal = (name) => {
  const prof = (stateCache.profiles || []).find((p) => p.name === name);
  if (!prof) return;
  activeEditProfile = name;
  const m = prof.meta || {};
  document.getElementById('edit-meta-name').textContent = name;
  document.getElementById('meta-label').value = m.label || name;
  document.getElementById('meta-group').value = m.group || 'General';
  document.getElementById('meta-tags').value = (m.tags || []).join(', ');
  document.getElementById('meta-target').value = m.default_target || 'auto';
  document.getElementById('meta-priority').value = m.priority ?? 10;

  const lang = stateCache.ui_prefs?.language || 'en';
  const tSel = document.getElementById('meta-tunnel');
  if (tSel) {
    const defId = stateCache.default_tunnel_id;
    const defObj = (stateCache.tunnels || []).find((t) => t.id === defId);
    const followTxt = pickLang(lang, {
      en: defObj ? `Follow Global Default (${defObj.name})` : 'Follow Global Default Tunnel',
      fa: defObj ? `پیروی از تانل پیش‌فرض (${defObj.name})` : 'پیروی از تانل پیش‌فرض سراسری',
      ru: defObj ? `Глобальный туннель (${defObj.name})` : 'Глобальный туннель по умолчанию',
    });
    const directTxt = pickLang(lang, {
      en: 'Direct (Bypass Global Tunnel)',
      fa: 'مستقیم (بدون تانل سراسری)',
      ru: 'Напрямую (без глобального VPN)',
    });
    tSel.innerHTML = `<option value="">${escHtml(followTxt)}</option><option value="__none__">${escHtml(directTxt)}</option>` +
      (stateCache.tunnels || []).map((t) => `<option value="${escHtml(t.id)}">${escHtml(t.name)} [${escHtml(t.kind)}]</option>`).join('');
    tSel.value = m.tunnel_id || '';
  }

  document.getElementById('meta-proxy').value = m.proxy_url || '';
  document.getElementById('meta-notes').value = m.notes || '';
  openModal('modal-edit-meta');
};

window.openLoginModal = (name) => {
  if (activeLoginPollTimer) {
    clearTimeout(activeLoginPollTimer);
    activeLoginPollTimer = null;
  }
  activeLoginProfile = name;
  activeLoginSessionId = null;
  document.getElementById('login-prof-title').textContent = name;
  document.getElementById('nobrowser-box').classList.add('hidden');
  document.getElementById('login-auth-code').value = '';
  const banner = document.getElementById('login-status-banner');
  if (banner) {
    banner.textContent = '';
    banner.classList.add('hidden');
  }
  openModal('modal-login');
};

window.previewConvo = async (idx) => {
  const c = convosCache[idx];
  if (!c) return;
  try {
    const res = await api(`/api/convos/preview?profile=${encodeURIComponent(c.profile)}&id=${encodeURIComponent(c.id)}`);
    document.getElementById('prev-convo-title').textContent = c.title;
    document.getElementById('prev-convo-meta').textContent = `${c.profile} · ${c.surface} · ${c.id}`;
    const blocks = [];
    for (const [k, v] of Object.entries(res.artifacts || {})) {
      blocks.push(`<div><strong>${escHtml(k)}</strong><pre class="preview-box">${escHtml(v)}</pre></div>`);
    }
    if ((res.transcript_turns || []).length > 0) {
      const turns = res.transcript_turns.map((t) => `[${t.role}] ${t.text}`).join('\n\n---\n\n');
      blocks.push(`<div><strong>Recent Transcript</strong><pre class="preview-box">${escHtml(turns)}</pre></div>`);
    }
    document.getElementById('prev-convo-body').innerHTML = blocks.join('') || '<div class="subtitle">No readable markdown artifacts or transcript preview found.</div>';
    openModal('modal-preview-convo');
  } catch (e) { toast(e.message, true); }
};

window.openCopyModal = (idx) => {
  const c = convosCache[idx];
  if (!c) return;
  activeCopyConvo = c;
  document.getElementById('copy-convo-desc').textContent = `${c.title} (${c.profile} / ${c.surface})`;
  openModal('modal-copy-convo');
};

window.deleteConvo = async (idx) => {
  const c = convosCache[idx];
  if (!c || !confirm(`Delete conversation '${c.title}' from '${c.profile}'?`)) return;
  try {
    await api('/api/convos/delete', { method: 'POST', body: JSON.stringify({ profile: c.profile, convo_id: c.id }) });
    toast('Conversation deleted');
    loadConvos();
  } catch (e) { toast(e.message, true); }
};

window.deleteTemplate = async (name) => {
  if (!confirm(`Delete template '${name}'?`)) return;
  try {
    await api('/api/templates/delete', { method: 'POST', body: JSON.stringify({ template_name: name }) });
    toast('Template deleted');
    loadRoutingAndHistory();
  } catch (e) { toast(e.message, true); }
};

window.createFromTemplatePrompt = async (tplName) => {
  const name = prompt(`New profile name from template '${tplName}':`);
  if (!name) return;
  try {
    await api('/api/profiles', { method: 'POST', body: JSON.stringify({ name: name.trim(), from_template: tplName }) });
    toast(`Created '${name}' from '${tplName}'`);
    loadProfiles();
  } catch (e) { toast(e.message, true); }
};

window.removeBinding = async (ws) => {
  try {
    const st = await api('/api/state');
    const bindings = { ...(st.workspace_bindings || {}) };
    delete bindings[ws];
    await api('/api/settings', { method: 'PATCH', body: JSON.stringify({ workspace_bindings: bindings }) });
    loadRoutingAndHistory();
  } catch (e) { toast(e.message, true); }
};

window.restoreDeleted = async (folder) => {
  try {
    await api('/api/recovery/restore', { method: 'POST', body: JSON.stringify({ folder }) });
    toast('Profile restored');
    closeModal('modal-recovery');
    loadProfiles();
  } catch (e) { toast(e.message, true); }
};

window.copyDonateText = async (val, label) => {
  try {
    await navigator.clipboard.writeText(val);
    toast(`Copied ${label}`);
  } catch {
    toast(val);
  }
};

// Navigation & Event Listeners
document.querySelectorAll('.nav-item').forEach((btn) => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.nav-item').forEach((b) => b.classList.remove('active'));
    document.querySelectorAll('.tab-panel').forEach((p) => p.classList.remove('active'));
    btn.classList.add('active');
    const tab = btn.dataset.tab;
    document.getElementById(`tab-${tab}`).classList.add('active');
    if (tab === 'convos') loadConvos();
    if (tab === 'analytics') loadAnalytics();
    if (tab === 'routing' || tab === 'history') loadRoutingAndHistory();
    if (tab === 'tunnels') loadTunnels();
    if (tab === 'doctor') loadDoctor();
  });
});

document.getElementById('btn-lang-toggle').addEventListener('click', async () => {
  const cur = stateCache.ui_prefs?.language || 'en';
  const next = LANG_ORDER[(LANG_ORDER.indexOf(cur) + 1) % LANG_ORDER.length];
  await api('/api/settings', { method: 'PATCH', body: JSON.stringify({ ui_prefs: { language: next } }) });
  stateCache.ui_prefs = { ...(stateCache.ui_prefs || {}), language: next };
  applyLanguage(next);
});

document.getElementById('btn-view-toggle').addEventListener('click', async () => {
  const next = (stateCache.ui_prefs?.view_mode || 'grid') === 'grid' ? 'compact' : 'grid';
  await api('/api/settings', { method: 'PATCH', body: JSON.stringify({ ui_prefs: { view_mode: next } }) });
  stateCache.ui_prefs = { ...(stateCache.ui_prefs || {}), view_mode: next };
  renderProfiles();
});

['prof-search', 'prof-health-filter', 'prof-group-filter'].forEach((id) => {
  document.getElementById(id).addEventListener('input', renderProfiles);
  document.getElementById(id).addEventListener('change', renderProfiles);
});

document.getElementById('strategy-select').addEventListener('change', async (e) => {
  const prev = stateCache.strategy || 'best-quota';
  try {
    await api('/api/settings', { method: 'PATCH', body: JSON.stringify({ strategy: e.target.value }) });
    stateCache.strategy = e.target.value;
    toast(`Default strategy: ${e.target.value}`);
  } catch (err) {
    e.target.value = prev;
    toast(err.message, true);
  }
});

document.getElementById('target-select').addEventListener('change', async (e) => {
  const prev = stateCache.default_target || 'auto';
  try {
    await api('/api/settings', { method: 'PATCH', body: JSON.stringify({ default_target: e.target.value }) });
    stateCache.default_target = e.target.value;
    toast(`Default target: ${e.target.value.toUpperCase()}`);
  } catch (err) {
    e.target.value = prev;
    toast(err.message, true);
  }
});

document.getElementById('btn-refresh-due').addEventListener('click', async () => {
  const btn = document.getElementById('btn-refresh-due');
  const lang = stateCache.ui_prefs?.language || 'en';
  setBtnBusy(btn, true, pickLang(lang, { en: 'Refreshing...', fa: 'در حال رفرش...', ru: 'Обновление...' }));
  try {
    toast('Refreshing due quotas...');
    const res = await api('/api/quota/refresh-due', { method: 'POST', body: '{}' });
    toast(`Refreshed ${res.refreshed_profiles.length} due profile(s)`);
  } catch (e) {
    toast(e.message, true);
  } finally {
    setBtnBusy(btn, false);
    await loadProfiles();
  }
});

document.getElementById('btn-refresh-quotas').addEventListener('click', async () => {
  const btn = document.getElementById('btn-refresh-quotas');
  const lang = stateCache.ui_prefs?.language || 'en';
  setBtnBusy(btn, true, pickLang(lang, { en: 'Refreshing...', fa: 'در حال رفرش...', ru: 'Обновление...' }));
  try {
    toast('Refreshing all quotas...');
    await api('/api/quota/refresh-all', { method: 'POST', body: '{}' });
    toast('All quotas updated');
  } catch (e) {
    toast(e.message, true);
  } finally {
    setBtnBusy(btn, false);
    await loadProfiles();
  }
});

async function triggerSwitch(strategyOverride = null) {
  try {
    const res = await api('/api/switch', {
      method: 'POST',
      body: JSON.stringify({
        strategy: strategyOverride,
        fallback_strategy: document.getElementById('strategy-select').value,
        target_app: document.getElementById('target-select').value,
        workspace: document.getElementById('global-workspace').value.trim() || null,
        carry_last_convo: document.getElementById('carry-convo-chk').checked,
      }),
    });
    toast(`Switched to ${res.to} (${res.reason})`);
    await loadProfiles();
    if (document.getElementById('tab-history')?.classList.contains('active') || document.getElementById('tab-routing')?.classList.contains('active')) {
      await loadRoutingAndHistory();
    }
    if (document.getElementById('tab-convos')?.classList.contains('active')) {
      await loadConvos();
    }
  } catch (e) { toast(e.message, true); }
}

document.getElementById('btn-round-robin').addEventListener('click', () => triggerSwitch('round-robin'));
document.getElementById('btn-smart-switch').addEventListener('click', () => triggerSwitch(null));

document.getElementById('btn-new-profile').addEventListener('click', async () => {
  await loadRoutingAndHistory();
  openModal('modal-new-profile');
});

document.getElementById('btn-confirm-new-profile').addEventListener('click', async () => {
  const btn = document.getElementById('btn-confirm-new-profile');
  setBtnBusy(btn, true);
  try {
    await api('/api/profiles', {
      method: 'POST',
      body: JSON.stringify({
        name: document.getElementById('new-prof-name').value.trim(),
        auth_only: document.getElementById('new-prof-auth-only').checked,
        make_shortcut: document.getElementById('new-prof-shortcut').checked,
        from_template: document.getElementById('new-prof-template').value || null,
      }),
    });
    document.getElementById('new-prof-name').value = '';
    closeModal('modal-new-profile');
    toast('Profile created');
    await loadProfiles();
    if (document.getElementById('tab-analytics')?.classList.contains('active')) await loadAnalytics();
  } catch (e) {
    toast(e.message, true);
  } finally {
    setBtnBusy(btn, false);
  }
});

document.getElementById('btn-import-profile').addEventListener('click', async () => {
  const archivePath = prompt('Full path to profile .zip archive:');
  if (!archivePath) return;
  const customName = prompt('Custom profile name (leave empty to auto-detect):') || null;
  try {
    const res = await api('/api/profiles/import', {
      method: 'POST', body: JSON.stringify({ archive_path: archivePath.trim(), custom_name: customName }),
    });
    toast(`Imported profile '${res.imported_as}'`);
    loadProfiles();
  } catch (e) { toast(e.message, true); }
});

document.getElementById('btn-recovery-bin').addEventListener('click', async () => {
  try {
    const res = await api('/api/recovery');
    document.getElementById('recovery-list').innerHTML = (res.items || []).map((r) => `
      <div class="list-item">
        <span><strong>${escHtml(r.original_name)}</strong> <small>(${escHtml(r.deleted_at)})</small></span>
        <button class="btn btn-sm btn-primary" data-action="restore-deleted" data-folder="${escHtml(r.folder)}">Restore</button>
      </div>
    `).join('') || '<div class="subtitle">Recovery bin is empty.</div>';
    openModal('modal-recovery');
  } catch (e) { toast(e.message, true); }
});

document.getElementById('btn-save-meta').addEventListener('click', async () => {
  if (!activeEditProfile) return;
  try {
    const tags = document.getElementById('meta-tags').value.split(',').map((s) => s.trim()).filter(Boolean);
    await api(`/api/profiles/${encodeURIComponent(activeEditProfile)}/meta`, {
      method: 'PATCH',
      body: JSON.stringify({
        label: document.getElementById('meta-label').value.trim(),
        group: document.getElementById('meta-group').value.trim() || 'General',
        tags,
        default_target: document.getElementById('meta-target').value,
        priority: Number(document.getElementById('meta-priority').value || 10),
        tunnel_id: document.getElementById('meta-tunnel')?.value || null,
        proxy_url: document.getElementById('meta-proxy').value.trim(),
        notes: document.getElementById('meta-notes').value.trim(),
      }),
    });
    closeModal('modal-edit-meta');
    toast('Profile updated');
    loadProfiles();
  } catch (e) { toast(e.message, true); }
});

document.getElementById('btn-clear-cooldown').addEventListener('click', async () => {
  if (!activeEditProfile) return;
  try {
    await api(`/api/profiles/${encodeURIComponent(activeEditProfile)}/meta`, {
      method: 'PATCH', body: JSON.stringify({ cooldown_until: null }),
    });
    closeModal('modal-edit-meta');
    toast('Cooldown cleared');
    loadProfiles();
  } catch (e) { toast(e.message, true); }
});

document.getElementById('btn-create-shortcut').addEventListener('click', async () => {
  if (!activeEditProfile) return;
  try {
    const res = await api(`/api/profiles/${encodeURIComponent(activeEditProfile)}/shortcut`, { method: 'POST', body: '{}' });
    toast(res.shortcut ? `Shortcut created: ${res.shortcut}` : 'Shortcut skipped (Default or unsupported OS)', !res.shortcut);
  } catch (e) { toast(e.message, true); }
});

function setLoginStatusBanner(msg, isError = false) {
  const banner = document.getElementById('login-status-banner');
  if (!banner) return;
  if (!msg) {
    banner.textContent = '';
    banner.classList.add('hidden');
    return;
  }
  banner.textContent = msg;
  banner.style.borderColor = isError ? 'rgba(244, 63, 94, 0.45)' : '';
  banner.style.color = isError ? '#fda4af' : '';
  banner.classList.remove('hidden');
}

async function handleLoginSessionUpdate(sess) {
  if (!sess) return;
  if (Array.isArray(sess.logs) && sess.logs.length > 0) {
    const logsEl = document.getElementById('login-logs');
    if (logsEl) logsEl.textContent = sess.logs.join('\n');
  }
  if (!sess.done) return;

  if (activeLoginPollTimer) {
    clearTimeout(activeLoginPollTimer);
    activeLoginPollTimer = null;
  }
  const prof = sess.profile || activeLoginProfile;
  if (sess.success) {
    toast(`Signed in ${prof}!`);
    if (activeLoginSessionId === sess.session_id && !document.getElementById('modal-login').classList.contains('hidden')) {
      closeModal('modal-login');
    }
    activeLoginSessionId = null;
    await loadProfiles();
    if (prof) {
      refreshOneQuota(prof);
    }
  } else {
    setLoginStatusBanner('Login did not complete. Check details and try again.', true);
    toast(`Login failed for ${prof}`, true);
  }
}

function watchLoginSession(sid, profile) {
  if (!sid) return;
  if (activeLoginPollTimer) clearTimeout(activeLoginPollTimer);
  const poll = async () => {
    if (activeLoginSessionId !== sid) return;
    try {
      const sess = await api(`/api/login/session/${encodeURIComponent(sid)}`);
      await handleLoginSessionUpdate(sess);
      if (!sess.done && activeLoginSessionId === sid) {
        activeLoginPollTimer = setTimeout(poll, 1200);
      }
    } catch {
      if (activeLoginSessionId === sid) {
        activeLoginPollTimer = setTimeout(poll, 2000);
      }
    }
  };
  setLoginStatusBanner(`Waiting for ${profile} Google OAuth login to finish...`);
  activeLoginPollTimer = setTimeout(poll, 1200);
}

document.getElementById('btn-login-browser').addEventListener('click', async () => {
  const btn = document.getElementById('btn-login-browser');
  setBtnBusy(btn, true);
  try {
    const res = await api(`/api/profiles/${encodeURIComponent(activeLoginProfile)}/login`, { method: 'POST', body: JSON.stringify({ no_browser: false }) });
    activeLoginSessionId = res.session_id || null;
    toast(`Browser login opened for ${activeLoginProfile}`);
    if (res.session_id) {
      watchLoginSession(res.session_id, activeLoginProfile);
    }
  } catch (e) {
    toast(e.message, true);
  } finally {
    setBtnBusy(btn, false);
  }
});

document.getElementById('btn-login-nobrowser').addEventListener('click', async () => {
  const btn = document.getElementById('btn-login-nobrowser');
  setBtnBusy(btn, true);
  try {
    const res = await api(`/api/profiles/${encodeURIComponent(activeLoginProfile)}/login`, { method: 'POST', body: JSON.stringify({ no_browser: true }) });
    activeLoginSessionId = res.session_id;
    document.getElementById('nobrowser-box').classList.remove('hidden');
    document.getElementById('login-auth-url').value = res.auth_url || 'Check logs below...';
    document.getElementById('login-logs').textContent = (res.logs || []).join('\n');
    setLoginStatusBanner('Authorize in browser and paste the code below.');
  } catch (e) {
    toast(e.message, true);
  } finally {
    setBtnBusy(btn, false);
  }
});

document.getElementById('btn-open-auth-url').addEventListener('click', () => {
  const url = document.getElementById('login-auth-url').value;
  if (url.startsWith('http')) window.open(url, '_blank');
});

document.getElementById('btn-submit-auth-code').addEventListener('click', async () => {
  if (!activeLoginSessionId) return;
  const btn = document.getElementById('btn-submit-auth-code');
  setBtnBusy(btn, true);
  try {
    const res = await api(`/api/login/session/${activeLoginSessionId}/code`, {
      method: 'POST', body: JSON.stringify({ code: document.getElementById('login-auth-code').value }),
    });
    document.getElementById('login-logs').textContent = (res.logs || []).join('\n');
    if (res.done) {
      await handleLoginSessionUpdate({
        session_id: activeLoginSessionId,
        profile: activeLoginProfile,
        done: true,
        success: Boolean(res.ok),
        logs: res.logs,
      });
    } else {
      watchLoginSession(activeLoginSessionId, activeLoginProfile);
    }
  } catch (e) {
    toast(e.message, true);
  } finally {
    setBtnBusy(btn, false);
  }
});

document.getElementById('convo-search').addEventListener('input', loadConvos);
document.getElementById('convo-profile-filter').addEventListener('change', loadConvos);

document.getElementById('btn-check-orphans').addEventListener('click', async () => {
  try {
    const res = await api('/api/convos/orphans');
    const b = document.getElementById('orphans-banner');
    const list = res.orphans || [];
    b.classList.remove('hidden');
    b.innerHTML = list.length === 0
      ? 'Conversation Guard: All conversations on disk are cleanly indexed.'
      : `Found ${list.length} orphaned conversation(s) not listed in summary DB: ` +
        list.map((c) => `<code>${escHtml(c.profile)}/${escHtml(c.id.slice(0, 8))}</code>`).join(', ');
  } catch (e) { toast(e.message, true); }
});

document.getElementById('btn-import-convo').addEventListener('click', async () => {
  const archivePath = prompt('Full path to conversation .zip archive:');
  if (!archivePath) return;
  const destProfile = prompt('Destination profile name:', 'Default');
  if (!destProfile) return;
  try {
    const res = await api('/api/convos/import', {
      method: 'POST', body: JSON.stringify({ archive_path: archivePath.trim(), dest_profile: destProfile.trim(), fork: true }),
    });
    toast(`Imported conversation ${res.target_id}`);
    loadConvos();
  } catch (e) { toast(e.message, true); }
});

document.getElementById('btn-confirm-copy-convo').addEventListener('click', async () => {
  if (!activeCopyConvo) return;
  try {
    const res = await api('/api/convos/copy', {
      method: 'POST',
      body: JSON.stringify({
        source_profile: activeCopyConvo.profile,
        convo_id: activeCopyConvo.id,
        dest_profile: document.getElementById('copy-convo-dest').value,
        fork: document.getElementById('copy-convo-fork').checked,
      }),
    });
    closeModal('modal-copy-convo');
    toast(`Copied '${res.title}' to ${res.dest_profile}`);
    loadConvos();
  } catch (e) { toast(e.message, true); }
});

document.getElementById('btn-reload-analytics').addEventListener('click', loadAnalytics);

function updatePolicySafetyNotice() {
  const box = document.getElementById('policy-safety-warning');
  const txt = document.getElementById('policy-safety-text');
  if (!box || !txt) return;
  const lang = stateCache.ui_prefs?.language || currentLang || 'en';
  const cacheAge = Number(document.getElementById('pol-cache-age')?.value || 1800);
  const refreshMin = Number(document.getElementById('pol-auto-refresh')?.value || 15);
  const risky = (refreshMin > 0 && refreshMin < 5) || (cacheAge > 0 && cacheAge < 300);
  box.classList.toggle('is-risk', risky);
  if (risky) {
    txt.textContent = pickLang(lang, {
      en: 'Warning: Aggressive quota polling (<5 min or <300s cache age) generates frequent API traffic and increases rate-limit / account-flagging risk. 15+ min and 1800s cache age are recommended.',
      fa: 'هشدار: بازه رفرش کوتاه‌تر از ۵ دقیقه یا کش کمتر از ۳۰۰ ثانیه درخواست‌های مکرر می‌فرستد و ریسک محدودیت یا فلگ شدن اکانت را بالا می‌برد. مقدار ۱۵+ دقیقه و کش ۱۸۰۰ ثانیه توصیه می‌شود.',
      ru: 'Внимание: слишком частый опрос квот (<5 мин или кэш <300с) повышает нагрузку и риск ограничений или блокировки. Рекомендуется 15+ мин и кэш 1800с.',
    });
  } else {
    txt.textContent = pickLang(lang, {
      en: 'Safety tip: Keep auto-refresh at 15+ min, assign dedicated per-profile proxies/tunnels for multiple accounts, and enable "Close previous window on switch" to avoid overlapping concurrent sessions.',
      fa: 'توصیه ایمنی: بازه رفرش را روی ۱۵+ دقیقه نگه دارید، برای اکانت‌های مختلف پروکسی/تانل جدا بگذارید و برای جلوگیری از هم‌زمانی سشن‌ها گزینه «بستن پنجره قبلی هنگام سوییچ» را فعال کنید.',
      ru: 'Совет по безопасности: держите автообновление от 15+ мин, назначайте отдельные прокси/туннели на профили и включайте закрытие предыдущего окна при переключении во избежание одновременных сессий.',
    });
  }
}

['pol-threshold', 'pol-pool-mode', 'pol-cache-age', 'pol-auto-refresh', 'pol-close-source', 'pol-notify-low'].forEach((id) => {
  const el = document.getElementById(id);
  if (el) {
    el.addEventListener('input', () => { policyDirty = true; updatePolicySafetyNotice(); });
    el.addEventListener('change', () => { policyDirty = true; updatePolicySafetyNotice(); });
  }
});

document.getElementById('btn-save-policy').addEventListener('click', async () => {
  const btn = document.getElementById('btn-save-policy');
  setBtnBusy(btn, true);
  try {
    await api('/api/settings', {
      method: 'PATCH',
      body: JSON.stringify({
        routing_policy: {
          threshold_percent: Number(document.getElementById('pol-threshold').value || 5),
          pool_mode: document.getElementById('pol-pool-mode').value,
          max_cache_age_seconds: Number(document.getElementById('pol-cache-age').value || 1800),
          auto_refresh_minutes: Number(document.getElementById('pol-auto-refresh').value || 15),
          close_source_on_switch: document.getElementById('pol-close-source').checked,
          notify_low_quota: document.getElementById('pol-notify-low').checked,
        },
      }),
    });
    policyDirty = false;
    toast('Routing policy saved');
    await Promise.all([loadRoutingAndHistory(), loadProfiles()]);
  } catch (e) {
    toast(e.message, true);
  } finally {
    setBtnBusy(btn, false);
  }
});

document.getElementById('btn-add-binding').addEventListener('click', async () => {
  try {
    const ws = document.getElementById('bind-path').value.trim();
    const prof = document.getElementById('bind-profile').value;
    if (!ws || !prof) return;
    const st = await api('/api/state');
    const bindings = { ...(st.workspace_bindings || {}), [ws]: prof };
    await api('/api/settings', { method: 'PATCH', body: JSON.stringify({ workspace_bindings: bindings }) });
    document.getElementById('bind-path').value = '';
    toast('Workspace bound');
    loadRoutingAndHistory();
  } catch (e) { toast(e.message, true); }
});

document.getElementById('btn-save-template').addEventListener('click', async () => {
  try {
    await api('/api/templates', {
      method: 'POST',
      body: JSON.stringify({
        profile: document.getElementById('tpl-source-profile').value,
        template_name: document.getElementById('tpl-name').value.trim(),
      }),
    });
    document.getElementById('tpl-name').value = '';
    toast('Template saved');
    loadRoutingAndHistory();
  } catch (e) { toast(e.message, true); }
});

document.getElementById('btn-run-doctor').addEventListener('click', loadDoctor);

document.getElementById('btn-run-diag').addEventListener('click', async () => {
  const btn = document.getElementById('btn-run-diag');
  setBtnBusy(btn, true);
  try {
    const px = document.getElementById('diag-proxy-url').value.trim();
    const res = await api(`/api/health?network=1&proxy=${encodeURIComponent(px)}`);
    const net = res.network || {};
    document.getElementById('diag-result').innerHTML = [
      `<div class="list-item"><span>Public IP</span><strong>${escHtml(net.public_ip || 'Unknown')} (${escHtml(net.country || '-')})</strong></div>`,
      ...(net.endpoints || []).map((e) => `
        <div class="list-item">
          <span><span class="dot ${e.ok ? 'ok' : 'off'}" style="margin-inline-end:6px;"></span>${escHtml(e.host)}</span>
          <small class="mono">${e.ok ? e.latency_ms + ' ms' : escHtml(e.error)}</small>
        </div>
      `),
    ].join('');
  } catch (e) {
    toast(e.message, true);
  } finally {
    setBtnBusy(btn, false);
  }
});

document.getElementById('btn-install-integrations').addEventListener('click', async () => {
  const btn = document.getElementById('btn-install-integrations');
  setBtnBusy(btn, true);
  try {
    const res = await api('/api/integrations/install', { method: 'POST', body: '{}' });
    const box = document.getElementById('integration-output');
    box.classList.remove('hidden');
    box.textContent = JSON.stringify(res, null, 2);
    toast('IDE Extension & MCP Server installed');
    await loadDoctor();
  } catch (e) {
    toast(e.message, true);
  } finally {
    setBtnBusy(btn, false);
  }
});

document.getElementById('btn-show-completion').addEventListener('click', async () => {
  try {
    const res = await api('/api/completion');
    const box = document.getElementById('integration-output');
    box.classList.remove('hidden');
    box.textContent = res.script;
  } catch (e) { toast(e.message, true); }
});

document.getElementById('btn-check-github').addEventListener('click', () => checkGitHubVersions(true));

document.getElementById('btn-save-studio-repo').addEventListener('click', async () => {
  try {
    const slug = document.getElementById('studio-gh-repo').value.trim();
    await api('/api/version-check/repos', { method: 'POST', body: JSON.stringify({ wing_repo: slug }) });
    toast('Antigravity Wing GitHub repo saved');
    checkGitHubVersions(true);
  } catch (e) { toast(e.message, true); }
});

document.getElementById('btn-add-tracked-repo').addEventListener('click', async () => {
  try {
    const slug = document.getElementById('add-tracked-repo').value.trim();
    if (!slug) return;
    const st = await api('/api/state');
    const cur = st.updater?.tracked_repos || [];
    if (!cur.includes(slug)) cur.push(slug);
    await api('/api/version-check/repos', { method: 'POST', body: JSON.stringify({ tracked_repos: cur }) });
    document.getElementById('add-tracked-repo').value = '';
    checkGitHubVersions(true);
  } catch (e) { toast(e.message, true); }
});

document.getElementById('btn-git-pull').addEventListener('click', async () => {
  const btn = document.getElementById('btn-git-pull');
  setBtnBusy(btn, true);
  try {
    const res = await api('/api/version-check/update', { method: 'POST', body: '{}' });
    toast(res.output || 'Updated via git pull');
    await Promise.all([checkGitHubVersions(true), loadLocalVersionBadge()]);
  } catch (e) {
    toast(e.message, true);
  } finally {
    setBtnBusy(btn, false);
  }
});

document.getElementById('btn-open-donate').addEventListener('click', async () => {
  try {
    const data = await api('/api/donate');
    const lang = stateCache.ui_prefs?.language || 'en';
    document.getElementById('donate-modal-title').textContent =
      lang === 'fa' ? (data.title_fa || data.title_en) : lang === 'ru' ? (data.title_ru || data.title_en) : (data.title_en || data.title_fa);
    document.getElementById('donate-modal-subtitle').textContent =
      lang === 'fa' ? (data.subtitle_fa || data.subtitle_en) : lang === 'ru' ? (data.subtitle_ru || data.subtitle_en) : (data.subtitle_en || data.subtitle_fa);

    const parts = [];
    const card = data.bank_card || {};
    if (card.number) {
      const digits = String(card.number).replace(/\D/g, '');
      const formatted = digits.replace(/(\d{4})(?=\d)/g, '$1 ');
      parts.push(`
        <div class="donate-card-box">
          <div class="quota-meta">
            <span>${pickLang(lang, { en: 'Bank Card', fa: 'کارت بانکی', ru: 'Банковская карта' })}</span>
            <strong style="color:var(--text)">${escHtml(card.holder || '')}</strong>
          </div>
          <div class="copy-row" style="align-items:center;">
            <span class="donate-card-num" dir="ltr">${escHtml(formatted)}</span>
            <button class="btn btn-sm btn-primary" data-action="copy-donate" data-copy-val="${escHtml(digits)}" data-copy-label="card number">Copy</button>
          </div>
        </div>
      `);
    }
    (data.links || []).forEach((lk) => {
      if (lk.url) {
        parts.push(`<a class="btn btn-outline" href="${escHtml(lk.url)}" target="_blank" style="text-align:center; text-decoration:none;">${escHtml(lk.label || lk.url)}</a>`);
      }
    });
    (data.crypto || []).forEach((cr) => {
      if (cr.address) {
        parts.push(`
          <div class="donate-card-box">
            <div class="quota-meta"><span>${escHtml(cr.label || 'Crypto')}</span></div>
            <div class="copy-row">
              <input type="text" readonly value="${escHtml(cr.address)}" dir="ltr" />
              <button class="btn btn-sm btn-primary" data-action="copy-donate" data-copy-val="${escHtml(cr.address)}" data-copy-label="${escHtml(cr.label || 'address')}">Copy</button>
            </div>
          </div>
        `);
      }
    });

    document.getElementById('donate-modal-body').innerHTML = parts.join('') || '<div class="subtitle">No donation methods configured.</div>';
    openModal('modal-donate');
  } catch (e) { toast(e.message, true); }
});

async function loadTunnels() {
  const refBtn = document.getElementById('btn-refresh-tunnels');
  setBtnBusy(refBtn, true);
  try {
    const data = await api('/api/tunnels');
    stateCache.tunnels = data.tunnels || [];
    stateCache.default_tunnel_id = data.default_tunnel_id || null;
    const lang = stateCache.ui_prefs?.language || 'en';

    const engBar = document.getElementById('tunnel-engines-bar');
    if (engBar) {
      const labels = {
        python_bridge: 'HTTP / SOCKS5 Bridge',
        sing_box: 'sing-box (V2Ray + WireGuard)',
        xray: 'xray-core (V2Ray)',
        wireguard: 'WireGuard CLI',
        openvpn: 'OpenVPN CLI',
      };
      engBar.innerHTML = `<span style="color:var(--text-3); font-weight:600; font-size:11.5px;">${pickLang(lang, { en: 'ENGINES', fa: 'موتورها', ru: 'ДВИЖКИ' })}</span>` +
        Object.entries(data.engines || {}).map(([k, v]) => `
          <span class="tag" title="${escHtml(v.path || 'Not installed on PATH')}">
            <span class="dot ${v.installed ? 'ok' : 'off'}"></span>
            ${escHtml(labels[k] || k)}
          </span>
        `).join('');
    }

    const tbody = document.getElementById('tunnels-tbody');
    if (tbody) {
      const defId = data.default_tunnel_id;
      tbody.innerHTML = (data.tunnels || []).map((t) => {
        const hostText = t.server ? `${t.server}:${t.port || ''}` : t.host ? `${t.host}:${t.port || ''}` : t.wireguard ? `${t.wireguard.server}:${t.wireguard.port}` : (t.url || t.kind);
        const isDef = defId === t.id;
        const isBusy = busyTunnels.has(t.id);
        const lt = t.last_test;
        const testHtml = lt
          ? (lt.ok ? `<span class="tag running" dir="ltr">${lt.latency_ms ?? '-'}ms${lt.country ? ' · ' + escHtml(lt.country) : ''}${lt.public_ip ? ' · ' + escHtml(lt.public_ip) : ''}</span>` : `<span class="tag bad" title="${escHtml(lt.error || '')}">${pickLang(lang, { en: 'Failed', fa: 'خطا', ru: 'Ошибка' })}</span>`)
          : '<span class="subtitle">-</span>';
        const epHtml = t.running
          ? `<span class="tag running" dir="ltr"><span class="dot ok"></span> ${escHtml(t.local_proxy_url || 'Running')}</span>`
          : `<span class="tag">${escHtml(t.kind === 'http' ? pickLang(lang, { en: 'Direct URL', fa: 'لینک مستقیم', ru: 'Прямой URL' }) : pickLang(lang, { en: 'Stopped', fa: 'متوقف', ru: 'Остановлен' }))}</span>`;
        return `
          <tr>
            <td><strong>${escHtml(t.name)}</strong><br><span class="subtitle" dir="ltr">${escHtml(t.id)}</span></td>
            <td dir="ltr"><span class="tag">${escHtml(t.kind)}</span> ${escHtml(hostText)}</td>
            <td>${epHtml}</td>
            <td>${testHtml}</td>
            <td>
              <button class="btn btn-sm ${isDef ? 'btn-primary' : 'btn-ghost'}" data-action="set-default-tunnel" data-tunnel-id="${isDef ? '' : escHtml(t.id)}">${isDef ? pickLang(lang, { en: 'Default', fa: 'پیش‌فرض', ru: 'Основной' }) : pickLang(lang, { en: 'Set Default', fa: 'تنظیم پیش‌فرض', ru: 'Сделать осн.' })}</button>
            </td>
            <td>
              <div class="table-actions">
                <button class="btn btn-sm btn-outline" ${isBusy ? 'disabled' : ''} data-action="toggle-tunnel" data-tunnel-id="${escHtml(t.id)}" data-running="${t.running ? '1' : '0'}">${t.running ? pickLang(lang, { en: 'Stop', fa: 'توقف', ru: 'Стоп' }) : pickLang(lang, { en: 'Start', fa: 'شروع', ru: 'Старт' })}</button>
                <button class="btn btn-sm btn-ghost" ${isBusy ? 'disabled' : ''} data-action="test-tunnel" data-tunnel-id="${escHtml(t.id)}">${isBusy ? '...' : pickLang(lang, { en: 'Test', fa: 'تست', ru: 'Тест' })}</button>
                <button class="btn btn-sm btn-ghost" style="color:var(--rose);" ${isBusy ? 'disabled' : ''} data-action="delete-tunnel" data-tunnel-id="${escHtml(t.id)}">${pickLang(lang, { en: 'Delete', fa: 'حذف', ru: 'Удалить' })}</button>
              </div>
            </td>
          </tr>
        `;
      }).join('') || `<tr><td colspan="6" class="subtitle">${pickLang(lang, { en: 'No tunnels imported yet. Paste any proxy URL, V2Ray link, WireGuard .conf, or OpenVPN .ovpn above.', fa: 'هنوز تانلی ثبت نشده است. لینک پروکسی، V2Ray یا فایل WireGuard / OpenVPN را در بالا وارد کنید.', ru: 'Туннели ещё не добавлены. Вставьте ссылку прокси, V2Ray или конфиг WireGuard / OpenVPN выше.' })}</td></tr>`;
    }
  } catch (e) {
    toast(e.message, true);
  } finally {
    setBtnBusy(refBtn, false);
  }
}

window.toggleTunnel = async (id, isRunning) => {
  if (busyTunnels.has(id)) return;
  busyTunnels.add(id);
  loadTunnels();
  try {
    const res = await api(`/api/tunnels/${encodeURIComponent(id)}/${isRunning ? 'stop' : 'start'}`, { method: 'POST', body: '{}' });
    toast(isRunning ? 'Tunnel stopped' : `Tunnel started (${res.local_proxy_url || res.mode || 'active'})`);
  } catch (e) {
    toast(e.message, true);
  } finally {
    busyTunnels.delete(id);
    await loadTunnels();
  }
};

window.testTunnel = async (id) => {
  if (busyTunnels.has(id)) return;
  busyTunnels.add(id);
  loadTunnels();
  try {
    toast('Testing tunnel connectivity...');
    const res = await api(`/api/tunnels/${encodeURIComponent(id)}/test`, { method: 'POST', body: '{}' });
    toast(res.ok ? `Connected in ${res.latency_ms}ms (${res.public_ip || 'OK'})` : `Test failed: ${res.error}`, !res.ok);
  } catch (e) {
    toast(e.message, true);
  } finally {
    busyTunnels.delete(id);
    await loadTunnels();
  }
};

window.setDefaultTunnel = async (id) => {
  try {
    await api('/api/tunnels/default', { method: 'POST', body: JSON.stringify({ tunnel_id: id || null }) });
    toast(id ? 'Global default tunnel updated' : 'Global default tunnel cleared');
    await Promise.all([loadTunnels(), loadProfiles()]);
  } catch (e) { toast(e.message, true); }
};

window.deleteTunnel = async (id) => {
  if (!confirm('Delete this tunnel configuration?')) return;
  try {
    await api(`/api/tunnels/${encodeURIComponent(id)}/delete`, { method: 'POST', body: '{}' });
    toast('Tunnel deleted');
    await Promise.all([loadTunnels(), loadProfiles()]);
  } catch (e) { toast(e.message, true); }
};

document.getElementById('btn-refresh-tunnels').addEventListener('click', loadTunnels);

document.getElementById('btn-tunnel-upload').addEventListener('click', () => {
  document.getElementById('tunnel-file-input').click();
});

document.getElementById('tunnel-file-input').addEventListener('change', (e) => {
  const file = e.target.files?.[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = () => {
    document.getElementById('tunnel-raw-input').value = String(reader.result || '');
    const nameEl = document.getElementById('tunnel-name-input');
    if (!nameEl.value.trim()) {
      nameEl.value = file.name.replace(/\.(conf|ovpn|json|txt)$/i, '');
    }
  };
  reader.readAsText(file);
});

document.getElementById('btn-add-tunnel').addEventListener('click', async () => {
  const btn = document.getElementById('btn-add-tunnel');
  const raw = document.getElementById('tunnel-raw-input').value.trim();
  const name = document.getElementById('tunnel-name-input').value.trim() || null;
  if (!raw) {
    toast('Paste a link or config first', true);
    return;
  }
  setBtnBusy(btn, true);
  try {
    const res = await api('/api/tunnels', { method: 'POST', body: JSON.stringify({ raw, name }) });
    document.getElementById('tunnel-raw-input').value = '';
    document.getElementById('tunnel-name-input').value = '';
    toast(`Imported tunnel: ${res.tunnel?.name || res.id}`);
    await Promise.all([loadTunnels(), loadProfiles()]);
  } catch (e) {
    toast(e.message, true);
  } finally {
    setBtnBusy(btn, false);
  }
});

function reloadUiSafely() {
  if (!document.querySelector('.modal:not(.hidden)')) {
    window.location.reload();
  } else {
    pendingUiReload = true;
    toast('App updated — closing this dialog will reload the UI');
  }
}

function scheduleSync(scopes = ['profiles']) {
  for (const sc of scopes) pendingScopes.add(sc);
  if (syncTimer) return;
  syncTimer = setTimeout(async () => {
    syncTimer = null;
    const batch = new Set(pendingScopes);
    pendingScopes.clear();

    if (batch.has('ui')) {
      reloadUiSafely();
      return;
    }

    const tasks = [];
    if (batch.has('profiles')) {
      tasks.push(loadProfiles());
    }
    if (batch.has('tunnels') && document.getElementById('tab-tunnels')?.classList.contains('active')) {
      tasks.push(loadTunnels());
    }
    if (batch.has('convos') && document.getElementById('tab-convos')?.classList.contains('active')) {
      tasks.push(loadConvos());
    }
    if (batch.has('analytics') && document.getElementById('tab-analytics')?.classList.contains('active')) {
      tasks.push(loadAnalytics());
    }
    if ((batch.has('routing') || batch.has('history')) && (document.getElementById('tab-routing')?.classList.contains('active') || document.getElementById('tab-history')?.classList.contains('active'))) {
      tasks.push(loadRoutingAndHistory());
    }
    if (batch.has('doctor') && document.getElementById('tab-doctor')?.classList.contains('active')) {
      tasks.push(loadDoctor());
    }
    await Promise.allSettled(tasks);
  }, 150);
}

function initLiveSync() {
  if (typeof EventSource === 'undefined') return;
  if (liveSource) {
    try { liveSource.close(); } catch {}
  }
  const es = new EventSource('/api/events');
  liveSource = es;

  es.addEventListener('hello', (ev) => {
    try {
      const info = JSON.parse(ev.data || '{}');
      const restarted = liveBootId && info.boot_id && info.boot_id !== liveBootId;
      const uiChanged = liveUiHash && info.ui_hash && info.ui_hash !== liveUiHash;
      liveBootId = info.boot_id || liveBootId;
      liveUiHash = info.ui_hash || liveUiHash;
      if (uiChanged) {
        reloadUiSafely();
        return;
      }
      if (restarted) {
        scheduleSync(['profiles', 'tunnels', 'convos', 'analytics', 'routing', 'history', 'doctor']);
      }
    } catch {}
  });

  es.addEventListener('update', (ev) => {
    try {
      const msg = JSON.parse(ev.data || '{}');
      const scopes = Array.isArray(msg.scopes) ? msg.scopes : ['profiles'];
      if (scopes.includes('ui') && msg.ui_hash && msg.ui_hash !== liveUiHash) {
        liveUiHash = msg.ui_hash;
        reloadUiSafely();
        return;
      }
      if (scopes.includes('login') && msg.session && msg.session.session_id === activeLoginSessionId) {
        handleLoginSessionUpdate(msg.session);
      }
      scheduleSync(scopes);
    } catch {}
  });

  es.onerror = () => {
    if (es.readyState === EventSource.CLOSED) {
      setTimeout(() => {
        if (liveSource === es) initLiveSync();
      }, 3000);
    }
  };
}

window.addEventListener('focus', () => {
  if (Date.now() - lastSyncAt > 2500) {
    scheduleSync(['profiles', 'tunnels', 'convos', 'analytics', 'routing', 'history']);
  }
});

document.addEventListener('visibilitychange', () => {
  if (!document.hidden && Date.now() - lastSyncAt > 2500) {
    scheduleSync(['profiles', 'tunnels', 'convos', 'analytics', 'routing', 'history']);
  }
});

setInterval(() => {
  if (document.hidden) return;
  if (document.getElementById('tab-profiles')?.classList.contains('active')) {
    renderProfiles();
  }
}, 30000);

function initSafetyBanner() {
  const banner = document.getElementById('safety-banner');
  const dismissBtn = document.getElementById('btn-dismiss-safety');
  if (!banner) return;
  let dismissed = false;
  try {
    dismissed = localStorage.getItem(SAFETY_DISMISS_KEY) === '1';
  } catch {}
  banner.classList.toggle('hidden', dismissed);
  if (dismissBtn) {
    dismissBtn.addEventListener('click', () => {
      banner.classList.add('hidden');
      try {
        localStorage.setItem(SAFETY_DISMISS_KEY, '1');
      } catch {}
    });
  }
}

initSafetyBanner();
updatePolicySafetyNotice();
hydrateCachedProfiles();
initLiveSync();
loadProfiles().finally(() => {
  loadRecentWorkspaces();
  loadHealth();
  loadLocalVersionBadge();
});
