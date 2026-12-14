# Antigravity Wing

**Единый менеджер профилей, квот, умного роутинга, чатов и туннелей для всей экосистемы Google Antigravity.**

Управляйте **Antigravity App**, **Antigravity IDE** и **`agy` CLI** из одной тёмной панели управления на Python 3.11+ без внешних зависимостей.

[![Version](https://img.shields.io/badge/version-0.2.1-fafafa?style=flat-square&labelColor=18181d)](../VERSION)
[![Python](https://img.shields.io/badge/python-3.11%2B-3b82f6?style=flat-square&labelColor=18181d)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-10b981?style=flat-square&labelColor=18181d)](#установка-и-запуск)
[![License](https://img.shields.io/badge/license-MIT-a1a1aa?style=flat-square&labelColor=18181d)](../LICENSE)

[English README](../README.md) • [فارسی](./README.fa.md) • [Русский](./README.ru.md)

---

## Основные возможности

- **Все продукты Antigravity в одном месте:** раздельное или одновременное управление **Antigravity App**, **Antigravity IDE** и консольным **`agy` CLI** на Windows, macOS и Linux.
- **Изоляция авторизации (`v2.6+` / `v1.5.30+`):** поддержка `jetski-standalone-oauth-token-unified`, перенос legacy-токенов из `state.vscdb`, изолированный `agy login` (браузер и `--no-browser`), а также `HTTP_PROXY` / `HTTPS_PROXY` для каждого профиля.
- **Мониторинг квот по пулам моделей:** опрос `agy usage --json` отдельно для пулов (*Gemini Models*, *Claude & GPT* и др.), 5-часовые и недельные лимиты, таймеры сброса, оценка скорости расхода (`burn-rate`) и фоновое обновление `refresh-due`.
- **Умный роутинг и балансировка аккаунтов:**
  - **Best Quota First:** выбирает профиль с максимальным запасом (автоматически исключает аккаунты ниже порога недельной квоты).
  - **Round-Robin:** циклическая ротация активных профилей с пропуском аккаунтов в `cooldown`.
  - **Earliest Reset:** приоритет аккаунтам, чей лимит обнулится раньше.
  - **Привязка рабочих папок:** автоматический выбор профиля при открытии конкретного проекта.
- **Перенос контекста (Handoff):** безопасное копирование последнего чата и артефактов `brain/` (`task.md`, `implementation_plan.md`, `transcript.jsonl`) при переключении аккаунта.
- **Поиск по чатам и Conversation Guard:** глобальный поиск, предпросмотр, SQLite-безопасное клонирование/ветвление, экспорт/импорт `.zip`, поиск потерянных диалогов и 90-дневная тепловая карта активности.
- **Туннели, VPN и прокси (Proxy / V2Ray / WireGuard / OpenVPN):**
  - Встроенный pure-Python мост **SOCKS5 → HTTP CONNECT** (с удалённым DNS, не требует сторонних бинарников).
  - Импорт ссылок **V2Ray / Xray / Sing-Box** (`vless://`, `vmess://`, `trojan://`, `ss://`, JSON) при наличии установленного пользователем `sing-box` или `xray` в `PATH` / `~/.antigravity-wing/bin/`.
  - Поддержка **WireGuard (`.conf`)** в user-space через `sing-box` (без прав администратора) или системный `wireguard`/`wg-quick`, а также **OpenVPN (`.ovpn`)** через системный `openvpn`.
  - Проверка задержки и внешнего IP, глобальный туннель по умолчанию и индивидуальная привязка туннеля к профилю (либо режим `Direct` в обход глобального).
- **Трёхъязычный интерфейс (`EN` / `فارسی RTL` / `RU`), расширение для IDE, MCP-сервер и System Tray для Windows.**

---

## Скриншоты

### 1. Аккаунты, квоты по пулам и умные рекомендации
![Accounts & Quotas](./screenshots/01-accounts.png)

### 2. Глобальный обозреватель чатов (App / IDE / CLI)
![Conversations](./screenshots/02-conversations.png)

### 3. Хранилище и 90-дневная аналитика
![Storage & Usage](./screenshots/03-analytics.png)

### 4. Политики переключения, привязки и шаблоны
![Policy & Bindings](./screenshots/04-policy.png)

### 5. Диагностика системы, трекер GitHub и интеграции
![System & Updates](./screenshots/05-system-updates.png)

### 6. Интерфейс с поддержкой RTL (`فارسی`) и переключением языков (`EN / FA / RU`)
![Persian RTL](./screenshots/06-persian-rtl.png)

### 7. Туннели, VPN и прокси (Proxy / V2Ray / WireGuard / OpenVPN)
Импорт ссылок `vless://`, `vmess://`, `trojan://`, `ss://`, `socks5://`, `http://`, конфигов WireGuard `.conf` и OpenVPN `.ovpn`, проверка задержки и внешнего IP, а также привязка к каждому профилю.
![Tunnels & Proxies](./screenshots/07-tunnels.png)

### 8. Русский интерфейс (`RU`)
![Russian Interface](./screenshots/08-russian.png)

---

## Установка и запуск

### Требования
- **Python 3.11+** (используется только стандартная библиотека — `pip install` не требуется).
- Установленный **Antigravity App**, **Antigravity IDE** или **`agy` CLI**.
- *(Опционально для VPN/V2Ray)* установленный [`sing-box`](https://github.com/SagerNet/sing-box) или [`xray`](https://github.com/XTLS/Xray-core) в `PATH` или `~/.antigravity-wing/bin/`.

### Быстрый старт

**Windows:**
- Запустите **`start-wing.bat`** — откроется веб-панель управления (`http://127.0.0.1:20129`).
- Или запустите **`start-tray.bat`** для работы в системном трее Windows.

**macOS / Linux:**
```bash
chmod +x start-wing.sh
./start-wing.sh
```

### Интеграция с IDE и MCP
В разделе **Система и обновления** нажмите **Install IDE Extension & MCP**, либо выполните в терминале:
```bash
python wing.py install-integrations
```

---

## Основные команды CLI (`wing.py`)

```bash
python wing.py status                       # Список профилей, email и квот
python wing.py refresh-due                  # Обновить только устаревшие квоты
python wing.py switch --strategy best-quota --carry-convo
python wing.py new work-pro --auth-only     # Лёгкий профиль с общими расширениями
python wing.py login work-pro               # Изолированный вход через agy login
python wing.py tunnels list                 # Список туннелей и доступных движков
python wing.py tunnels add "socks5://127.0.0.1:1080" --name local-socks
python wing.py tunnels test <tunnel_id>     # Проверить задержку и выходной IP
python wing.py version --check              # Проверить обновления и релизы GitHub
```

---

## Безопасность аккаунтов и дисклеймер

> [!WARNING]
> **Локальная изоляция не гарантирует защиту от ограничений со стороны Google.**
> Antigravity Wing изолирует директории профилей (`--user-data-dir`, `XDG_*`), токены и переменные прокси на вашем устройстве, но не влияет на серверные правила и Условия использования (ToS). Используйте разделение профилей ответственно (например, для разделения личных, рабочих и клиентских сред).

Чтобы снизить риск срабатывания антифрода и rate-limit:
- **Назначайте отдельный прокси или туннель на каждый аккаунт** и проверяйте выходной IP перед входом (`wing tunnels test`).
- **Не используйте слишком частый опрос квот:** оставляйте фоновое обновление на уровне **15+ минут** и TTL кэша **1800 секунд** (фоновый планировщик автоматически пропускает отключённые и неавторизованные профили и распределяет запросы по времени).
- **Избегайте частых повторных входов и одновременных сессий:** не логиньтесь сериями с одного IP и при необходимости включайте опцию закрытия предыдущего окна при переключении.

---

## Поддержка проекта (Donate)

Если **Antigravity Wing** упрощает вашу работу, вы можете поддержать развитие проекта:

- **Банковская карта:** `6219-8619-0388-5910` — **محمد پارسا شاه حسینی**
- Дополнительные ссылки или криптокошельки можно указать в [`donate.json`](../donate.json).

---

## Источники и благодарности (Credits & Sources)

Проект **Antigravity Wing** написан с нуля на чистом Python 3.11+ на основе лучших идей и решений из следующих open-source репозиториев:

| Репозиторий | Вклад / вдохновение |
|---|---|
| [`saur8bh/multigravityide-pro`](https://github.com/saur8bh/multigravityide-pro) | Изолированные профили, запуск через `--user-data-dir` и режим Auth-Only через симлинки/junctions |
| [`Pulkit7070/multigravity-pro`](https://github.com/Pulkit7070/multigravity-pro) | Ярлыки Windows, корзина восстановления и жизненный цикл профилей |
| [`sujitagarwal/multigravity-cli`](https://github.com/sujitagarwal/multigravity-cli) | Идеи кросс-платформенного CLI-оркестратора |
| [`lbjlaq/Antigravity-Manager`](https://github.com/lbjlaq/Antigravity-Manager) | Дашборды квот, статусы здоровья/cooldown и логика переключения |
| [`Draculabo/AntigravityManager`](https://github.com/Draculabo/AntigravityManager) | Группировка аккаунтов, теги и отображение метаданных |
| [`erennyuksell/ag-multi-account-switchboard`](https://github.com/erennyuksell/ag-multi-account-switchboard) | Панель быстрого переключения (switchboard) и интеграция со статус-баром IDE |
| [`zcop/agy-cli-manager`](https://github.com/zcop/agy-cli-manager) | Изоляция учётных данных `agy` CLI и вход через `--no-browser` |
| [`ZhangNy301/agy-switch`](https://github.com/ZhangNy301/agy-switch) | Быстрое переключение CLI/IDE и изоляция авторизации в версиях `v2.6+` / `v1.5.30+` |
| [`BoyGR/antigravity-account-switcher`](https://github.com/BoyGR/antigravity-account-switcher) | Подходы к переключению аккаунтов внутри Antigravity IDE |
| [`decolua/9router`](https://github.com/decolua/9router) | Алгоритмы роутинга (Best-Quota, Round-Robin, Earliest-Reset и фильтрация cooldown) |

Поддерживаемые внешние движки туннелей (устанавливаются пользователем): [`SagerNet/sing-box`](https://github.com/SagerNet/sing-box), [`XTLS/Xray-core`](https://github.com/XTLS/Xray-core), [WireGuard](https://www.wireguard.com/) и [OpenVPN](https://openvpn.net/).

---

## Лицензия

Проект распространяется под лицензией [MIT License](../LICENSE).
