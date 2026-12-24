<div align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/ecosystem.png">
    <img src="assets/ecosystem.gif" width="1080" alt="پروانه‌های رنگی اکوسیستم در نشان سفید Papilio به هم می‌رسند.">
  </picture>
  <h1>Papilio</h1>
  <p>فریمورک پایتون برای کنار هم گذاشتن وب، دیتابیس، worker و بقیهٔ ابزارهای Papilio.</p>
  <p><a href="README.md">English</a> · <a href="docs/README.md">مستندات</a> · <a href="CHANGELOG.md">تغییرات</a></p>
</div>

## اولین برنامه را اجرا کن

قالب پایه با پایتون ۳.۱۳ یا ۳.۱۴، FastAPI و Dishka اجرا می‌شود.
با `papilio add db` می‌توانی SQLAlchemy و SQLite را اضافه کنی.
برای دستورهای integration این راهنما از نسخهٔ ۰٫۴٫۰ یا جدیدتر استفاده کن.

```bash
python -m pip install papilio-framework
papilio new orders
cd orders
python -m pip install -e .
orders run web
```

در ترمینال دیگری:

```console
$ curl -sS http://127.0.0.1:8000/health
{"data":{"name":"orders","status":"ok"},"success":true}
```

قالب، routerها، providerهای مربوط به قابلیت‌ها و فرمان‌های CLI را خودکار
پیدا می‌کند. هاست، پورت، فرایندهای فعال و اتصال دیتابیس را در `config.yml`
تنظیم کن. فرمان‌های پروژه مثل `orders health show` با وابستگی‌های Dishka
اجرا می‌شوند. [تنظیم و اجرای پروژه](docs/README.md#configure-and-run)

## ساختار دلخواهت را انتخاب کن

| معماری | جای کد |
| --- | --- |
| `modular` | هر app یک حوزه زیر `apps/<app>/` دارد و داخل domain، services، API و بخش‌های دیگر فایل‌ها براساس قابلیت نام‌گذاری می‌شوند. |
| `layered` | قابلیت‌ها در لایه‌های مشترک مثل `apps/api/` و `apps/services/` قرار می‌گیرند. |
| `mvc` | controller، model و view مسیرهای جداگانه‌ای زیر `apps/` دارند. |

در هر معماری، تنظیمات، providerهای مشترک و راه‌اندازی در `platform/`
هستند و فرایندها در `cli/Procfile` تعریف می‌شوند. تست‌های unit، integration
و runtime هم مسیر جدا دارند. [جزئیات معماری‌ها](docs/README.md#select-a-layout-and-add-capabilities)

```bash
papilio add app billing
papilio list integration
papilio add integration aiohttp grpc aiogram --dry-run
papilio add cache redis
papilio check --app billing
```

با `papilio list integration` اتصال‌های آماده را ببین. کش اشتراکی، کلاینت Redis
و تنظیمات را با یک فرمان اضافه می‌کند. پس از تغییر وابستگی‌ها
`python -m pip install -e .` را اجرا کن.
[راهنمای اتصال ابزارها](docs/README.md#select-a-layout-and-add-capabilities)

## ابزارهای اکوسیستم

| حوزه | پکیج | کاربرد |
| --- | --- | --- |
| HTTP | [papilio-api](https://github.com/amupouya/papilio-api) | FastAPI و Litestar، پاسخ و خطای typeدار، صفحه‌بندی و محدودیت نرخ. |
| دیتابیس | [papilio-db](https://github.com/amupouya/papilio-db) | ابزارهای async برای SQLAlchemy، Tortoise و Oxyde همراه provider و مسیر migration بومی. |
| کار پس‌زمینه | [papilio-tasks](https://github.com/amupouya/papilio-tasks) | worker، broker و scheduler با Taskiq، FastStream و Celery. [پیگیری نتیجه در Redis](docs/README.md#track-results-in-redis) برای Taskiq و FastStream. |
| وضعیت مشترک | [papilio-redis](https://github.com/amupouya/papilio-redis) | Redis و Valkey، storeهای typeدار، script و الگوریتم‌های اتمیک. |
| کش | [papilio-cache](https://github.com/amupouya/papilio-cache) | کش حافظه‌ای، Redis و کش لایه‌ای. |
| جست‌وجوی متن | [papilio-search](https://github.com/amupouya/papilio-search) | Elasticsearch و Typesense برای متن، autocomplete، facet و ایندکس. |
| بازیابی برداری | [papilio-vector](https://github.com/amupouya/papilio-vector) | collection، query و ورود داده با Qdrant و Chroma. |
| گراف | [papilio-graph](https://github.com/amupouya/papilio-graph) | Neo4j و الگوریتم‌های گراف و درخت در حافظه. |
| امنیت | [papilio-security](https://github.com/amupouya/papilio-security) | پسورد، JWT، MFA، امضا و رمزنگاری. |
| ابزارهای برنامه | [papilio-tools](https://github.com/amupouya/papilio-tools) | تنظیمات typeدار، discovery، اعتبارسنجی، mapping و اجرای کار در thread یا process. |
| تبادل داده | [papilio-tabular](https://github.com/amupouya/papilio-tabular) | ابزارهای typeدار برای Excel، CSV، TSV و JSONL. |
| زبان و تقویم | [papilio-locale](https://github.com/amupouya/papilio-locale) | عملیات زبانی، قالب‌بندی و تقویم‌ها. |
| رابط ترمینال | [papilio-cli](https://github.com/amupouya/papilio-cli) | نمایش مشترک Rich برای فرمان‌های هر پروژه. |
| انتشار | [papilio-relay](https://github.com/amupouya/papilio-relay) | اعلان انتشار و pull request از GitHub Actions. |

## راهنمای Agentهای پروژه

پاپیلیو ۰٫۳ [راهنماهای پروژه](docs/README.md#project-agent-instructions)
را برای Codex، Claude Code و سایر ابزارهای پشتیبانی‌شده همراه خودش دارد.
هنگام ساخت پروژه می‌توانی Agentهای مورد استفاده‌ات را انتخاب کنی.
ساخت راهنماها به اینترنت نیاز ندارد.

```bash
papilio new orders --agent codex --agent claude
```

پوشهٔ `orders/` را در یک نشست تازه باز کن. ساخت راهنماها اختیاری است و
نصب ابزارها جداگانه انجام می‌شود.

## ابزارهای توسعه

برای دنبال کردن ارتباط ماژول‌ها Graphify و برای جست‌وجوی ساختاری ast-grep
را نصب کن.

```bash
papilio add tool graphify ast-grep
papilio tool graphify --help
```

ابزارها در محیط محلی پروژه نصب می‌شوند. Graphify می‌تواند فقط کد یک اپ
یا یک لایه را ایندکس کند.
[دستورات بومی ابزارها](docs/README.md#install-optional-development-tools)

## نگهداری پروژه

[اجرای تست‌ها](docs/README.md#verify-the-generated-app) · [بررسی یک محدوده](docs/README.md#check-part-of-a-project) · [بازیابی platform](docs/README.md#recover-starter-platform-files) · [مشارکت](CONTRIBUTING.md) · [مجوز MIT](LICENSE)
