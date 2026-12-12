# AGENTS.md — قواعد دائمی Agent

> این فایل برای هر Agent CLI (Codex, Claude Code, Cursor, ...) است. منبع کامل الزامات: `TASK.md`.
> قبل از هر کاری `TASK.md` را کامل بخوان. اگر تعارضی بود، `TASK.md` مقدم است.

## نقشهٔ راه
- `TASK.md` → تنها منبع حقیقت (الزامات R-01..R-23، فازها، پذیرش).
- `docs/PROGRESS.md` → چک‌لیست زنده + شاهد تست‌ها (بساز و به‌روز نگه دار).
- `README.md` → راهنمای کاربر؛ بعد از تغییرات به‌روز شود.

## قواعد ثابت
1. **پورت 8002**، سرویس `expense.service`، مخزن `HadiJad/expense`.
2. **آفلاین‌-first:** هیچ CDN/فونت/آیکون خارجی؛ همهٔ assetها محلی.
3. **بدون راز در git:** `.env`، `db.sqlite3`، `media/`، `logs/`، `backups/`، `.venv/` commit نشوند.
4. **اسکریپت‌ها فقط انگلیسی/ASCII**؛ رابط وب فارسی/انگلیسی کامل.
5. **بدون رگرسیون:** OCR، خودرو، نمودار، ورود صوتی، PWA، `/health` باید کار کنند.
6. **بدون force-push** و بدون بازنویسی تاریخچه.
7. **بدون حذف داده بدون backup**؛ `uninstall.sh` فقط طبق R-08.
8. **تست واقعی:** تا اجرای `check`، `test`، `collectstatic` و smoke test، «تمام شد» نگو.
9. **تصمیم نگیر جای کاربر** در موارد خارج از TASK.md؛ توقف و گزارش.
10. **کد تمیز:** منطبق با ساختار فعلی پروژه، نام‌گذاری موجود، و بدون وابستگی جدید غیرضروری.

## جریان کار
1. Audit وضعیت فعلی → ثبت در `docs/PROGRESS.md`.
2. فاز ۰ تا ۸ طبق بخش ۶ `TASK.md`.
3. بعد از هر فاز: تست + ثبت خروجی + commit (`feat:`, `fix:`, `chore:`, `docs:`, `test:`).
4. در پایان: گزارش فارسی بخش ۹ + انتشار GitHub (R-23).

## دستورهای سریع
```bash
python manage.py check
python manage.py test --verbosity=2
python manage.py collectstatic --noinput
bash -n install.sh start.sh stop.sh restart.sh update.sh uninstall.sh
./scripts/check_offline_assets.sh
curl -fsS http://127.0.0.1:8002/health
```

## اگر مانع بیرونی خوردی
دقیقاً همان مانع را گزارش کن (مثلاً `gh: not authenticated`)، دستور رفعش را بنویس، و هیچ push/ادعای نصب انجام نده.
