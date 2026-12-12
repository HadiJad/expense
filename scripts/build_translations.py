# -*- coding: utf-8 -*-
"""ساخت فایل‌های ترجمهٔ فارسی (locale/fa/django.po + django.mo).

تمام msgidها انگلیسی‌اند (زبان پایهٔ کد) و msgstr فارسی.
اجرا:  python3 scripts/build_translations.py
اسکریپت خودش پوشش رشته‌های کد را هم راستی‌آزمایی می‌کند.
"""
import re
import sys
from pathlib import Path

import polib

BASE = Path(__file__).resolve().parent.parent
LOCALE = BASE / "locale" / "fa" / "LC_MESSAGES"
LOCALE.mkdir(parents=True, exist_ok=True)

FA = {
    # ---------- templateها ----------
    "Accounting Assistant": "دستیار حساب‌داری",
    "Today": "امروز",
    "Today:": "امروز:",
    "Main menu": "منوی اصلی",
    "Dashboard": "داشبورد",
    "Expenses": "هزینه‌ها",
    "Invoices": "فاکتورها",
    "Car": "خودرو",
    "Vehicles": "وسایل نقلیه",
    "Settings": "تنظیمات",
    "Switch language": "تغییر زبان",
    "Switch to dark mode": "تغییر به حالت تاریک",
    "Switch to light mode": "تغییر به حالت روشن",
    "Logout": "خروج",
    "Login": "ورود",
    "reminders": "یادآور",
    "General expenses this month": "جمع عمومی این ماه",
    "Car expenses this month": "جمع خودرو این ماه",
    "Income this month": "درآمد این ماه",
    "Total expenses this month": "جمع کل این ماه",
    "Balance (income − expenses)": "مانده (درآمد − هزینه)",
    "Expenses vs income": "هزینه در برابر درآمد",
    "Previous month": "ماه قبل",
    "Next month": "ماه بعد",
    "Expenses vs income chart": "نمودار هزینه و درآمد",
    "No expenses or income recorded in this month.": "هیچ هزینه یا درآمدی در این ماه ثبت نشده است.",
    "No active reminders. Create maintenance types in Settings.": "یادآوری فعال وجود ندارد. از «تنظیمات» انواع نگهداری را بسازید.",
    "OCR": "OCR",
    "Expenses": "هزینه‌ها",
    "Reminders / Maintenance": "یادآورها / نگهداری",
    "days": "روز",
    "Due:": "موعد:",
    "Last:": "آخرین:",
    "Interval: every": "بازه: هر",
    "Mark done": "انجام شد",
    "Set due": "تعیین موعد",
    "Recent transactions": "آخرین تراکنش‌ها",
    "Date": "تاریخ",
    "Time": "ساعت",
    "Type": "نوع",
    "Description": "شرح",
    "Amount": "مبلغ",
    "No transaction recorded yet.": "هیچ تراکنشی ثبت نشده است.",
    "Add income": "ثبت درآمد",
    "Save income": "ذخیرهٔ درآمد",
    "Source": "منبع",
    "Delete": "حذف",
    "General expense": "هزینهٔ عمومی",
    "Car expense": "هزینهٔ خودرو",
    "Invoice OCR": "فاکتور OCR",
    "General expenses": "هزینه‌های عمومی",
    "All categories": "همهٔ دسته‌ها",
    "Apply filter": "اعمال فیلتر",
    "Clear": "پاک کردن",
    "Selected period": "بازهٔ انتخابی",
    "Total:": "جمع:",
    "Toman": "تومان",
    "Category": "دسته",
    "Qty": "تعداد",
    "Unit price": "قیمت واحد",
    "Total": "جمع",
    "Edit": "تغییر",
    "No expense recorded in this period.": "هیچ هزینه‌ای در این بازه ثبت نشده است.",
    "Add expense": "ثبت هزینه",
    "Upload invoice": "آپلود فاکتور",
    "Save": "ذخیره",
    "Back": "بازگشت",
    "Open clock dial": "بازکردن ساعت گردان",
    "Voice input": "ورود صوتی",
    "Would you like to enter the field values with your voice?": "آیا تمایل دارید با صدا مقادیر ورودی فیلدها را وارد کنید؟",
    "On date ... at time ... category ... description ... quantity ... unit price ... note ...": "در تاریخ ..... ساعت .... دسته .... شرح سند .... تعداد .... قیمت واحد ... یادداشت ...",
    "Example: on date 1404/09/11 at time 11:30 category food description salty puffs qty 1 unit price 250000 toman note empty": "مثال: در تاریخ ۱۴۰۴/۰۹/۱۱ ساعت ۱۱:۳۰ دسته خوراکی شرح سند پفک نمکی مینو تعداد یک قیمت واحد ۲۵۰۰۰۰ تومان یادداشت خالی",
    "Start listening": "شروع ضبط",
    "Stop listening": "توقف ضبط",
    "Fill fields from text": "پرکردن فیلدها از متن",
    "Your browser does not support voice input; you can type the sentence below and press Fill fields.": "مرورگر شما از ورود صوتی پشتیبانی نمی‌کند؛ می‌توانید جمله را تایپ و دکمهٔ «پرکردن فیلدها از متن» را بزنید.",
    "The sentence you read (or type) appears here...": "جمله‌ای که می‌خوانید (یا تایپ می‌کنید) اینجا ظاهر می‌شود...",
    "The category must be selected from the category list.": "دسته باید از لیست دسته انتخاب شود.",
    "The spoken values were placed into the fields. Save now?": "موارد گفته‌شده درون فیلدها قرار گرفت. ذخیره شود؟",
    "Confirm and save": "تأیید و ذخیره",
    "Cancel": "انصراف",
    "Invoice review": "بررسی فاکتور",
    "Status:": "وضعیت:",
    "View image": "مشاهدهٔ تصویر",
    "1) Fix invoice date and time": "۱) اصلاح تاریخ و ساعت فاکتور",
    "2) Recognized lines": "۲) ردیف‌های شناسایی‌شده",
    "Remove": "حذف",
    "No line recognized; add manually with the form below.": "ردیفی شناسایی نشد؛ از فرم زیر دستی اضافه کنید.",
    "3) Add a line manually": "۳) افزودن ردیف دستی",
    "Total (optional)": "جمع (اختیاری)",
    "Add + save": "افزودن + ذخیره",
    "4) Final confirmation": "۴) تأیید نهایی",
    "Default category": "دستهٔ پیش‌فرض",
    "Confirm and convert to expense": "تأیید و تبدیل به هزینه",
    "Invoice upload": "بارگذاری فاکتور",
    "Invoice upload (offline OCR)": "بارگذاری فاکتور (OCR آفلاین)",
    "Upload and process": "بارگذاری و پردازش",
    "All expenses": "همهٔ هزینه‌ها",
    "Send the invoice image; if Tesseract is installed, date/time and lines are recognized. Otherwise the image stays ready for manual entry.": "تصویر فاکتور را بفرستید؛ اگر Tesseract نصب باشد، تاریخ/ساعت و ردیف‌ها شناسایی می‌شود. وگرنه همان تصویر برای ثبت دستی آماده می‌ماند.",
    "Invoices awaiting confirmation": "فاکتورهای در انتظار تأیید",
    "Uploaded": "بارگذاری",
    "Invoice date": "تاریخ فاکتور",
    "Status": "وضعیت",
    "Review": "بررسی",
    "Car expenses": "هزینه‌های خودرو",
    "All types": "همهٔ انواع",
    "All vehicles": "همهٔ وسایل",
    "Total per vehicle": "جمع هزینه به تفکیک وسیله",
    "Vehicle": "خودرو",
    "Recorded expenses": "هزینه‌های ثبت‌شده",
    "Odometer": "کارکرد",
    "No car expense for these filters.": "هیچ هزینهٔ خودرویی برای این فیلترها نیست.",
    "Add car expense": "ثبت هزینهٔ خودرو",
    "Manage vehicles": "مدیریت وسایل",
    "New vehicle": "وسیلهٔ جدید",
    "No vehicle recorded; create a vehicle first to record car expenses.": "وسیله‌ای ثبت نشده؛ برای هزینهٔ خودرو ابتدا یک وسیله (خودرو) بسازید.",
    "Add new vehicle": "افزودن وسیلهٔ جدید",
    "Vehicles (managed from Vehicles admin)": "وسایل نقلیه (بازآرایی از مدیریت وسایل)",
    "Name": "نام",
    "Plate": "پلاک",
    "No vehicle recorded;": "وسیله‌ای ثبت نشده؛",
    "create a vehicle": "ایجاد وسیله",
    "Dashboard visibility switches for maintenance": "سوییچ نمایش مراقبت‌ها در داشبورد",
    "Maintenance type": "نوع نگهداری",
    "Show on dashboard": "نمایش در داشبورد",
    "set automatically next time": "تنظیم خودکار بعدی",
    "Save switches": "ذخیرهٔ سوییچ‌ها",
    "General expense categories": "دسته‌های هزینهٔ عمومی",
    "No category; add one.": "دسته‌ای وجود ندارد؛ یکی اضافه کنید.",
    "New category name": "نام دستهٔ جدید",
    "Add": "افزودن",
    "Maintenance types (car)": "انواع مراقبت (نوع خودرو)",
    "Interval (days)": "بازه (روز)",
    "Type name (e.g. oil change)": "نام نوع (مثلاً: تعویض روغن)",
    "Offline": "آفلاین",
    "This page is not available in offline mode.": "صفحه در حالت آفلاین در دسترس نیست.",
    "Try again": "تلاش دوباره",
    # ---------- داشبورد ویو ----------
    "%(n)s days overdue for %(period)s": "%(n)s روز از %(period)s گذشته",
    "%(n)s days left until %(period)s": "%(n)s روز تا %(period)s مانده",
    "Today: %(period)s": "امروز: %(period)s",
    "%(type)s of vehicle %(vehicle)s was done.": "«%(type)s» خودروی %(vehicle)s انجام شد.",
    "Next due date updated.": "موعد بعدی به‌روز شد.",
    "Invalid date format. Example: 1404/05/12": "قالب تاریخ نامعتبر است. مثال: ۱۴۰۴/۰۵/۱۲",
    "Dashboard switches saved.": "سوییچ‌های داشبورد ذخیره شد.",
    "Category \"%(name)s\" deleted.": "دستهٔ «%(name)s» حذف شد.",
    "Category not found.": "دسته یافت نشد.",
    "First move or delete the expenses of this category.": "ابتدا هزینه‌های این دسته را منتقل یا حذف کنید.",
    "Category name cannot be empty.": "نام دسته نمی‌تواند خالی باشد.",
    "This category already exists.": "این دسته از قبل وجود دارد.",
    "Category \"%(name)s\" added.": "دستهٔ «%(name)s» افزوده شد.",
    "This name is used by another category.": "این نام برای دستهٔ دیگری استفاده شده است.",
    "Category saved.": "دسته ذخیره شد.",
    "Type \"%(name)s\" deleted.": "نوع «%(name)s» حذف شد.",
    "Type not found.": "نوع یافت نشد.",
    "This type is used in maintenance schedules; delete those schedules first.": "این نوع در برنامه‌های نگهداری استفاده شده است؛ ابتدا آن برنامه‌ها را حذف کنید.",
    "Name and a positive (days) interval are required.": "نام و بازهٔ (روز) مثبت الزامی است.",
    "This type already exists.": "این نوع از قبل وجود دارد.",
    "Type \"%(name)s\" added.": "نوع «%(name)s» افزوده شد.",
    "This name is used by another type.": "این نام برای نوع دیگری استفاده شده است.",
    "Type saved.": "نوع ذخیره شد.",
    "General": "عمومی",
    "Car": "خودرو",
    "Income": "درآمد",
    # ---------- expenses ویو ----------
    "New expense saved.": "هزینهٔ جدید ثبت شد.",
    "Changes saved.": "تغییرات ذخیره شد.",
    "Expense deleted.": "هزینه حذف شد.",
    "Income saved.": "درآمد ثبت شد.",
    "Income deleted.": "درآمد حذف شد.",
    "%(error)s You can complete the data manually on the next page.": "%(error)s می‌توانید داده‌ها را در صفحهٔ بعد دستی تکمیل کنید.",
    "Invoice recognized; review and confirm the data.": "فاکتور شناسایی شد؛ داده‌ها را بررسی و تأیید کنید.",
    "Invalid date format; previous date kept.": "قالب تاریخ نامعتبر بود؛ تاریخ قبلی حفظ شد.",
    "Invalid time format; previous time kept.": "قالب ساعت نامعتبر بود؛ ساعت قبلی حفظ شد.",
    "Invoice confirmed; %(n)s line(s) were added to expenses.": "فاکتور تأیید شد؛ %(n)s ردیف به هزینه‌ها اضافه شد.",
    "Changes saved. Press the Confirm button to affect expenses.": "تغییرات ذخیره شد. برای اثرگذاری در هزینه‌ها، دکمهٔ «تأیید» را بزنید.",
    "Edit: %(item)s": "ویرایش: %(item)s",
    # ---------- ocr ----------
    "pytesseract/Pillow are not installed; enter the invoice manually.": "pytesseract/Pillow نصب نیست؛ فاکتور را دستی وارد کنید.",
    "Invoice image file not found; enter the invoice manually.": "فایل تصویر فاکتور یافت نشد؛ فاکتور را دستی وارد کنید.",
    "The OCR engine (Tesseract) is not installed. To recognize automatically, install the system package:\nsudo apt install tesseract-ocr tesseract-ocr-fas\nFor now you can enter the invoice manually.": "موتور OCR (Tesseract) نصب نیست. برای شناسایی خودکار، بستهٔ سیستمی را نصب کنید:\nsudo apt install tesseract-ocr tesseract-ocr-fas\nفعلاً می‌توانید فاکتور را دستی وارد کنید.",
    "Reading the image failed; enter the invoice manually.": "خواندن تصویر ناموفق بود؛ فاکتور را دستی وارد کنید.",
    # ---------- vehicles ویو ----------
    "Car expense saved; the maintenance schedule was updated.": "هزینهٔ خودرو ثبت شد؛ برنامهٔ نگهداری به‌روز شد.",
    "Car expense deleted.": "هزینهٔ خودرو حذف شد.",
    "Changes saved; the maintenance schedule was updated.": "تغییرات ذخیره شد؛ برنامهٔ نگهداری به‌روز شد.",
    "Vehicle '%(name)s' saved.": "وسیلهٔ «%(name)s» ذخیره شد.",
    "Vehicle updated.": "خودرو به‌روز شد.",
    "Edit vehicle: %(name)s": "ویرایش خودرو: %(name)s",
    "Vehicle '%(name)s' and all related expenses were deleted.": "خودرو «%(name)s» و همهٔ هزینه‌های مرتبط حذف شد.",
    # ---------- فرم‌ها ----------
    "Date (Jalali)": "تاریخ شمسی",
    "Invalid quantity.": "تعداد نامعتبر است.",
    "Invalid amount. Example: 50,000": "مبلغ نامعتبر است. مثال: ۵۰٬۰۰۰",
    "Invalid amount. Example: 500,000": "مبلغ نامعتبر است. مثال: ۵۰۰٬۰۰۰",
    "Invalid odometer value.": "کارکرد نامعتبر است.",
    "Income source": "منبع درآمد",
    "Note": "یادداشت",
    "Odometer (km)": "کارکرد (کیلومتر)",
    # ---------- مدل‌ها ----------
    "Category name": "نام دسته",
    "Expense category": "دستهٔ هزینه",
    "Expense categories": "دسته‌های هزینه",
    "Awaiting recognition": "در انتظار شناسایی",
    "Recognized": "شناسایی‌شده",
    "Confirmed": "تأییدشده",
    "Invoice image": "تصویر فاکتور",
    "Upload time": "زمان بارگذاری",
    "Invoice time": "ساعت فاکتور",
    "Raw OCR text": "متن خام OCR",
    "Invoice": "فاکتور",
    "Invoices": "فاکتورها",
    "Invoice line": "ردیف فاکتور",
    "Invoice lines": "ردیف‌های فاکتور",
    "Expense description": "شرح هزینه",
    "Manual": "دستی",
    "Expense": "هزینه",
    "Expenses": "هزینه‌ها",
    "Incomes": "درآمدها",
    "Vehicle name": "نام خودرو",
    "Plate number": "شماره پلاک",
    "Fuel": "سوخت",
    "Oil": "روغن",
    "Battery": "باتری",
    "Tires": "لاستیک",
    "Timing belt": "تسمه تایم",
    "Service": "سرویس",
    "Repair": "تعمیر",
    "Insurance": "بیمه",
    "Other": "متفرقه",
    "Car expense": "هزینهٔ خودرو",
    "Car expenses": "هزینه‌های خودرو",
    "Type name": "نام نوع",
    "Default interval (days)": "بازهٔ پیش‌فرض (روز)",
    "Maintenance types": "انواع نگهداری",
    "Last done": "آخرین انجام",
    "Next due": "موعد بعدی",
    "Done": "انجام‌شده",
    "Maintenance schedule": "برنامهٔ نگهداری",
    "Maintenance schedules": "برنامه‌های نگهداری",
    "Dashboard setting": "تنظیم داشبورد",
    "Dashboard settings": "تنظیمات داشبورد",
    # ---------- تاریخ/ساعت ----------
    "The entered date is invalid.": "تاریخ واردشده نامعتبر است.",
    "The entered time is invalid. Example: 14:30": "ساعت واردشده نامعتبر است. مثال: ۱۴:۳۰",
    "Enter a date; like 1403/05/12 or 1403/05/12 14:05": "تاریخ را وارد کنید؛ مثل ۱۴۰۳/۰۵/۱۲ یا ۱۴۰۳/۰۵/۱۲ ۱۴:۰۵",
    "Invalid date format; like 1403/05/12 and for time 14:05": "قالب تاریخ نامعتبر است؛ مثل ۱۴۰۳/۰۵/۱۲ و برای ساعت ۱۴:۰۵",
    "The entered Gregorian date is invalid.": "تاریخ میلادی واردشده نامعتبر است.",
    "Hour must be between 0 and 23.": "ساعت باید بین ۰ تا ۲۳ باشد.",
    "Minute must be between 0 and 59.": "دقیقه باید بین ۰ تا ۵۹ باشد.",
    "Second must be between 0 and 59.": "ثانیه باید بین ۰ تا ۵۹ باشد.",
    "Year must be between %(min)s and %(max)s.": "سال باید بین %(min)s و %(max)s باشد.",
    "Month must be between 1 and 12.": "ماه باید بین ۱ تا ۱۲ باشد.",
    "Month %(month)s has only %(days)s days; the entered date is invalid.": "ماه %(month)s فقط %(days)s روز دارد؛ تاریخ واردشده نامعتبر است.",
    # ---------- زبان‌ها ----------
    "Persian": "فارسی",
    "English": "انگلیسی",
}


def extract_used_msgids():
    TRANS_RE = re.compile(r"""{%\s*translate\s+(['"])(.+?)\1""")
    GETTEXT_RE = re.compile(r"""_lazy?\(\s*(['"])(.+?)\1""")
    GETTEXT2_RE = re.compile(r"""(?:[^a-zA-Z_]|^)_\(\s*(['"])(.+?)\1""")
    found = set()
    for tpl in (BASE / "templates").rglob("*.html"):
        text = tpl.read_text(encoding="utf-8")
        for m in TRANS_RE.finditer(text):
            found.add(m.group(2))
    for d in ["core", "expenses", "vehicles", "dashboard", "config"]:
        for py in (BASE / d).rglob("*.py"):
            if "__pycache__" in str(py):
                continue
            text = py.read_text(encoding="utf-8")
            for m in GETTEXT_RE.finditer(text):
                found.add(m.group(2))
            for m in GETTEXT2_RE.finditer(text):
                found.add(m.group(2))
    # رشتهٔ چندسطری OCR (ترکیب ضمنی رشته‌ها) — دستی اضافه می‌شود
    manual = [
        "The OCR engine (Tesseract) is not installed. To recognize automatically, "
        "install the system package:\nsudo apt install tesseract-ocr tesseract-ocr-fas\n"
        "For now you can enter the invoice manually.",
    ]
    # تکه‌های ناقصِ رشته‌های ترکیبی حذف می‌شوند (زیررشته/پایان با \n)
    cleaned = set()
    for s in found:
        if s.endswith("\\n"):
            continue
        if any(s in m and s != m for m in manual):
            continue
        if s in FA or True:
            cleaned.add(s)
    found = cleaned | set(manual)
    return found


def main():
    used = extract_used_msgids()
    missing = [s for s in sorted(used) if s not in FA]
    if missing:
        print("MISSING FA translations:")
        for s in missing:
            print("  -", repr(s))
        sys.exit(1)

    po = polib.POFile()
    po.metadata = {
        "Project-Id-Version": "expense 1.2.0",
        "Report-Msgid-Bugs-To": "",
        "POT-Creation-Date": "2026-12-02 00:00+0000",
        "PO-Revision-Date": "2026-12-02 00:00+0000",
        "Last-Translator": "expense project",
        "Language": "fa",
        "Language-Team": "fa",
        "Plural-Forms": "nplurals=2; plural=(n > 0);",
        "MIME-Version": "1.0",
        "Content-Type": "text/plain; charset=utf-8",
        "Content-Transfer-Encoding": "8bit",
    }
    for msgid in sorted(FA):
        entry = polib.POEntry(msgid=msgid, msgstr=FA[msgid])
        if "%(" in msgid:
            entry.occurrences = []
        po.append(entry)
    po.save(str(LOCALE / "django.po"))
    po.save_as_mofile(str(LOCALE / "django.mo"))
    print(f"OK: {len(FA)} entries -> {LOCALE}/django.po + django.mo")


if __name__ == "__main__":
    main()
