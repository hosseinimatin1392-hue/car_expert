"""
AutoDoc - سیستم خبره پیشرفته‌ی عیب‌یابی خودرو (Tkinter)
اجرا:  python car_expert_gui.py

ویژگی‌ها:
  • رابط مدرن با تم تیره/روشن، دکمه‌ها و کارت‌های گرد، نوار پیشرفت و گیج انیمیشنی
  • گرفتن مشخصات خودرو (مدل، سال ساخت، کارکرد) و ساختن «واقعیت» از آن‌ها
  • انتخاب دسته‌ی مشکل تا سؤال‌های بی‌ربط پرسیده نشود
  • موتور استنتاج با هرس قوانین و انتخاب هوشمند سؤال بعدی
  • ضریب اطمینان (Certainty Factor) برای هر تشخیص + اصلاح آن بر اساس مدل و فرسودگی
  • شدت (بحرانی/مهم/متوسط/جزئی)، سطح هزینه، توضیح «چرا این تشخیص؟»
  • امتیاز سلامت تخمینی خودرو و ذخیره‌ی گزارش متنی
  • ۵۲ سؤال و ۸ دسته‌ی مشکل (ترمز، موتور، گیربکس، برق، اگزوز و ...)
  • ماشین دوبعدی رنگی هنگام پرسش (بخش مورد سؤال چشمک می‌زند)
  • نقشه‌ی نهایی از بالا با رنگ شدت و قیمت تعمیر هر بخش
  • برآورد هزینه، ساعت کار، وضعیت رانندگی، مقایسه با ارزش ماشین و برنامه‌ی تعمیر
"""

import datetime
import tkinter as tk
from tkinter import filedialog, messagebox

CURRENT_JALALI_YEAR = 1405
CURRENT_GREGORIAN_YEAR = 2026

# ===============================================================
# ۱) پایگاه اطلاعات خودروها (اطلاعات عمومی؛ قطعی نیست)
#    tags: دسته‌ی قطعاتی که در آن مدل شایع‌تر خراب می‌شوند (اطمینان را کمی بالا می‌برد)
# ===============================================================
CARS = {
    "پراید": {
        "aliases": ["پراید", "pride", "saipa pride"],
        "tags": ["brake", "spark", "sensor", "suspension", "oil"],
        "issues": ["فرسودگی لنت و دیسک ترمز", "خرابی شمع، وایر شمع و سنسورها",
                   "لقی جلوبندی و بوش‌ها", "نشتی روغن از واشر و کاسه‌نمدها"],
    },
    "تیبا": {
        "aliases": ["تیبا", "tiba"],
        "tags": ["sensor", "spark", "oil", "suspension"],
        "issues": ["خرابی سنسورها و شمع", "نشتی روغن", "لقی جلوبندی"],
    },
    "پژو ۲۰۶": {
        "aliases": ["206", "پژو206", "پژو 206", "peugeot 206", "پژو ۲۰۶"],
        "tags": ["spark", "oil", "sensor", "suspension", "cooling"],
        "issues": ["خرابی کویل و شمع", "نشتی روغن و آب", "خرابی سنسورهای موتور",
                   "لقی جلوبندی"],
    },
    "پژو ۴۰۵": {
        "aliases": ["405", "پژو405", "پژو 405", "peugeot 405", "پژو ۴۰۵"],
        "tags": ["oil", "belt", "cooling"],
        "issues": ["نشتی روغن", "تسمه‌ی تایم و رولبرینگ‌های آن",
                   "گرم کردن موتور (ترموستات/رادیاتور)"],
    },
    "سمند": {
        "aliases": ["سمند", "samand"],
        "tags": ["cooling", "oil", "sensor"],
        "issues": ["گرم کردن موتور (ترموستات/فن)", "نشتی روغن", "خرابی سنسورها"],
    },
    "دنا": {
        "aliases": ["دنا", "dena"],
        "tags": ["sensor", "oil", "brake", "suspension"],
        "issues": ["خرابی سنسورها", "نشتی روغن", "استهلاک لنت و جلوبندی"],
    },
    "تویوتا کرولا": {
        "aliases": ["کرولا", "corolla", "تویوتا کرولا", "toyota corolla"],
        "tags": ["suspension", "oil", "battery"],
        "issues": ["فرسودگی بوش‌ها و جلوبندی", "نشتی روغن در کیلومتر بالا",
                   "خرابی باتری و دینام با گذشت سال‌ها"],
    },
    "هیوندای النترا": {
        "aliases": ["النترا", "elantra", "هیوندای النترا", "hyundai elantra"],
        "tags": ["suspension", "sensor", "cooling"],
        "issues": ["فرسودگی جلوبندی", "خرابی سنسورها", "مشکل در سیستم خنک‌کننده"],
    },
}

GENERIC_ISSUES = ["فرسودگی لنت و دیسک", "باتری و دینام", "شمع و فیلترها",
                  "نشتی روغن و آب در کیلومتر بالا"]

WEAR_TAGS = {"oil", "suspension", "brake", "belt", "sensor", "spark", "battery", "steering"}

FA_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
EN_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")


def fa(x):
    return str(x).translate(FA_DIGITS)


def fa_num(n):
    return fa(f"{n:,}").replace(",", "٬")


def normalize(text):
    return text.translate(EN_DIGITS).strip().lower()


def parse_int(text):
    text = normalize(text).replace(",", "").replace("٬", "").replace(" ", "")
    return int(text) if text.isdigit() else None


def find_car(name):
    name = normalize(name)
    if not name:
        return None, None
    for title, info in CARS.items():
        for alias in info["aliases"]:
            a = normalize(alias)
            if a in name or name in a:
                return title, info
    return None, None


# ===============================================================
# ۲) علائم: کلید -> (متن سؤال، نام کوتاه برای توضیح تشخیص)
# ===============================================================
SYMPTOMS = {
    "no_crank": ("وقتی استارت می‌زنید موتور اصلاً نمی‌چرخد؟", "موتور استارت نمی‌خورد"),
    "click_sound": ("هنگام استارت، صدای «تک‌تک» از زیر کاپوت شنیده می‌شود؟", "صدای تک‌تک هنگام استارت"),
    "dim_lights": ("چراغ‌ها و صفحه‌ی داشبورد کم‌نور هستند یا اصلاً روشن نمی‌شوند؟", "چراغ‌ها کم‌نور"),
    "crank_no_start": ("موتور می‌چرخد (استارت می‌خورد) ولی روشن نمی‌شود؟", "موتور می‌چرخد ولی روشن نمی‌شود"),
    "fuel_empty": ("عقربه‌ی بنزین نزدیک خالی است؟", "بنزین کم است"),
    "no_fuel_pump": ("هنگام باز کردن سوئیچ، صدای زوزه‌ی پمپ بنزین (چند ثانیه) شنیده نمی‌شود؟", "صدای پمپ بنزین شنیده نمی‌شود"),
    "rough_idle": ("موتور در حالت دَرجا ناپایدار است و می‌لرزد؟", "لرزش موتور در دَرجا"),
    "check_engine": ("چراغ خطای موتور (Check Engine) روشن است؟", "چراغ Check Engine"),
    "overheat": ("عقربه‌ی دمای موتور بالا می‌رود یا چراغ هشدار دما روشن می‌شود؟", "داغ کردن موتور"),
    "coolant_low": ("سطح مایع خنک‌کننده (آب رادیاتور) پایین است؟", "آب رادیاتور کم است"),
    "white_smoke": ("از اگزوز دود سفید غلیظ خارج می‌شود؟", "دود سفید غلیظ"),
    "black_smoke": ("از اگزوز دود سیاه خارج می‌شود؟", "دود سیاه"),
    "blue_smoke": ("از اگزوز دود آبی‌رنگ خارج می‌شود؟", "دود آبی"),
    "oil_low": ("مصرف روغن موتور زیاد است یا سطح روغن مرتب پایین می‌آید؟", "مصرف روغن زیاد"),
    "squeal_brake": ("هنگام ترمز گرفتن صدای جیغ یا سایش فلز می‌شنوید؟", "صدای جیغ/سایش هنگام ترمز"),
    "brake_soft": ("پدال ترمز نرم است یا تا کف پایین می‌رود؟", "پدال ترمز نرم"),
    "pull_side": ("هنگام ترمز یا رانندگی ماشین به یک سمت کشیده می‌شود؟", "کشیدن ماشین به یک سمت"),
    "vibration_wheel": ("در سرعت‌های بالا فرمان یا بدنه‌ی خودرو می‌لرزد؟", "لرزش فرمان/بدنه در سرعت بالا"),
    "low_power": ("شتاب خودرو ضعیف شده و ماشین «نمی‌کشد»؟", "ضعف شتاب"),
    "high_consumption": ("مصرف سوخت نسبت به قبل به‌طور محسوس بیشتر شده است؟", "افزایش مصرف سوخت"),
    "battery_old": ("باتری بیش از ۳ تا ۴ سال از عمرش گذشته است؟", "باتری قدیمی"),
    "belt_noise": ("صدای جیغ‌مانند از جلوی موتور (مخصوصاً هنگام روشن شدن) شنیده می‌شود؟", "صدای جیغ از جلوی موتور"),
    "timing_done": ("تسمه‌ی تایم در ۸۰ هزار کیلومتر اخیر تعویض شده است؟", "تسمه‌ی تایم اخیراً تعویض شده"),
    "oil_light": ("چراغ هشدار روغن (فشار روغن) روشن می‌شود؟", "چراغ روغن روشن"),
    "stall": ("موتور هنگام ایستادن یا دَرجا خاموش می‌شود؟", "خاموش شدن موتور در دَرجا"),
    "hard_cold": ("صبح‌ها یا در هوای سرد موتور سخت روشن می‌شود؟", "استارت سخت در هوای سرد"),
    "steering_heavy": ("فرمان نسبت به قبل سنگین شده است؟", "فرمان سنگین"),
    "bump_noise": ("هنگام عبور از دست‌انداز صدای «تق‌تق» از زیر ماشین می‌آید؟", "صدای تق‌تق در دست‌انداز"),
    "vib_brake": ("هنگام ترمز گرفتن فرمان یا پدال می‌لرزد؟", "لرزش هنگام ترمز"),
    "coolant_smell": ("بوی شیرین از موتور یا داخل ماشین می‌آید، یا زیر ماشین خیسی دیده می‌شود؟", "بوی شیرین / خیسی زیر ماشین"),
    # --- گیربکس و کلاچ ---
    "clutch_slip": ("هنگام گاز دادن، دور موتور بالا می‌رود ولی ماشین متناسب با آن جلو نمی‌رود (کلاچ سُر می‌خورد)؟", "کلاچ سُر می‌خورد"),
    "clutch_hard": ("پدال کلاچ سفت است، گیر می‌کند یا دیر برمی‌گردد؟", "پدال کلاچ سفت یا گیر"),
    "gear_hard": ("دنده‌ها سخت جا می‌روند یا هنگام تعویض دنده صدای خرچ‌خرچ می‌آید؟", "دنده سخت جا می‌رود"),
    "gear_noise": ("از ناحیه‌ی گیربکس صدای ناله یا وزوز دائم شنیده می‌شود؟", "صدای ناله‌ی گیربکس"),
    "gear_leak": ("زیر گیربکس یا محل اتصال آن به موتور لکه‌ی روغن دیده می‌شود؟", "لکه‌ی روغن زیر گیربکس"),
    # --- برق، کولر و اگزوز ---
    "ac_weak": ("کولر مثل قبل خنک نمی‌کند؟", "ضعف کولر"),
    "ac_noise": ("هنگام روشن کردن کولر صدای غیرعادی از جلوی موتور می‌آید یا دور موتور افت می‌کند؟", "صدا یا افت دور هنگام کولر"),
    "headlight_dim": ("چراغ‌های جلو با تغییر دور موتور کم‌نور و پرنور می‌شوند؟", "نوسان نور چراغ‌ها"),
    "fuse_blow": ("فیوزها مرتب می‌سوزند یا یکی از وسایل برقی (شیشه‌بالابر، رادیو و...) ناگهان قطع می‌شود؟", "سوختن فیوز / قطع برق"),
    "exhaust_loud": ("صدای اگزوز بلندتر شده یا صدای غرش و ترکیدن از زیر ماشین می‌آید؟", "صدای بلند اگزوز"),
    "exhaust_smell": ("بوی گاز اگزوز یا بوی تخم‌مرغ گندیده داخل ماشین یا اطراف آن حس می‌شود؟", "بوی گاز اگزوز"),
    # --- لاستیک و جلوبندی ---
    "tire_wear": ("آج لاستیک‌ها ناصاف یا فقط از یک لبه ساییده شده است؟", "سایش ناصاف لاستیک"),
    "tire_old": ("لاستیک‌ها بیش از ۵ سال عمر دارند یا آج آن‌ها خیلی کم شده است؟", "لاستیک فرسوده"),
    "steer_play": ("فرمان لقی دارد یا هنگام چرخاندن صدا می‌دهد؟", "لقی یا صدای فرمان"),
    "uneven_height": ("یک طرف ماشین پایین‌تر از طرف دیگر نشسته است؟", "نشستن ماشین به یک سمت"),
    # --- موتور، خنک‌کاری، ترمز ---
    "knock": ("از داخل موتور صدای تق‌تق یا کوبش فلزی شنیده می‌شود؟", "صدای کوبش موتور"),
    "jerk_accel": ("هنگام گاز دادن ماشین پَرش می‌کند یا تکان می‌خورد؟", "پَرش هنگام گاز دادن"),
    "fuel_smell": ("بوی بنزین از اطراف ماشین یا داخل کابین می‌آید؟", "بوی بنزین"),
    "fan_not": ("وقتی موتور داغ می‌شود فن رادیاتور روشن نمی‌شود؟", "فن رادیاتور روشن نمی‌شود"),
    "heater_cold": ("بخاری ماشین گرم نمی‌کند؟", "بخاری گرم نمی‌کند"),
    "handbrake_weak": ("ترمز دستی ضعیف است یا ماشین را در سرازیری نگه نمی‌دارد؟", "ترمز دستی ضعیف"),
    "abs_light": ("چراغ ABS یا چراغ ترمز روی داشبورد روشن است؟", "چراغ ABS یا ترمز روشن"),
}

FACT_LABELS = {
    "high_mileage": "کارکرد بالا (۲۰۰٬۰۰۰ کیلومتر یا بیشتر)",
    "old_car": "خودروی قدیمی (۱۵ سال یا بیشتر)",
}

CATEGORIES = [
    ("start", "🔋", "استارت و روشن نشدن", "باتری، استارتر، سوخت‌رسانی"),
    ("engine", "⚙️", "عملکرد موتور", "لرزش، ضعف شتاب، مصرف سوخت"),
    ("cooling", "🌡️", "گرم کردن موتور", "دمای بالا، آب رادیاتور، نشتی"),
    ("exhaust", "💨", "دود اگزوز", "دود، بو و صدای اگزوز"),
    ("brake", "🛑", "سیستم ترمز", "صدا، نرمی پدال، کشیدن به یک سمت"),
    ("susp", "🛞", "جلوبندی و فرمان", "لرزش، دست‌انداز، لاستیک، فرمان"),
    ("trans", "🔩", "گیربکس و کلاچ", "سُر خوردن کلاچ، دنده سخت، نشتی"),
    ("elec", "⚡", "برق و کولر", "کولر، دینام، فیوز و سیم‌کشی"),
]

SEV_LABEL = {"critical": "بحرانی", "high": "مهم", "medium": "متوسط", "low": "جزئی"}
SEV_RANK = {"critical": 4, "high": 3, "medium": 2, "low": 1}
SEV_PENALTY = {"critical": 38, "high": 22, "medium": 11, "low": 5}

# ===============================================================
# ۳) قوانین «اگر ... آنگاه ...»
#    (نام، دسته، شرط‌ها، تشخیص، راه‌حل، ضریب اطمینان، شدت، هزینه، برچسب قطعه)
#    شرط با ! یعنی «نباشد». high_mileage و old_car از مشخصات خودرو ساخته می‌شوند.
# ===============================================================
RULE_TABLE = [
    ("R1", "start", ["no_crank", "click_sound", "dim_lights"],
     "باتری ضعیف یا خالی است.",
     "باتری را شارژ یا تعویض کنید و ترمینال‌ها را از نظر سولفاته شدن بررسی کنید.",
     0.90, "medium", "کم", "battery"),
    ("R2", "start", ["no_crank", "click_sound", "!dim_lights"],
     "استارتر یا سلونوئید آن خراب است.",
     "استارتر را نزد تعمیرکار برق خودرو بررسی کنید.",
     0.80, "medium", "متوسط", "starter"),
    ("R3", "start", ["no_crank", "!click_sound", "dim_lights", "battery_old"],
     "باتری مرده است یا اتصال سرِ باتری قطع/شل است.",
     "اتصال کابل‌ها را محکم کنید؛ در صورت نیاز باتری را عوض کنید.",
     0.75, "medium", "کم", "battery"),
    ("R4", "start", ["crank_no_start", "fuel_empty"],
     "سوخت تمام شده است.",
     "باک را پر کنید.",
     0.95, "low", "کم", "fuel"),
    ("R5", "start", ["crank_no_start", "!fuel_empty", "no_fuel_pump"],
     "پمپ بنزین یا فیوز/رله‌ی پمپ بنزین مشکل دارد.",
     "فیوز و رله‌ی پمپ را چک کنید؛ در صورت سالم بودن، پمپ بنزین را تعویض کنید.",
     0.80, "high", "متوسط", "fuel"),
    ("R17", "start", ["belt_noise", "dim_lights"],
     "تسمه‌ی دینام شل یا پاره شده است.",
     "تسمه را تعویض یا سفت کنید؛ در صورت پاره شدن رانندگی نکنید.",
     0.80, "high", "کم", "belt"),
    ("R6", "engine", ["rough_idle", "check_engine", "low_power"],
     "شمع‌ها، وایر شمع یا کویل‌ها خراب شده‌اند.",
     "شمع‌ها و کویل‌ها را بررسی یا تعویض کنید.",
     0.80, "medium", "کم", "spark"),
    ("R18", "engine", ["low_power", "high_consumption", "check_engine"],
     "احتمال مشکل در سنسورها (اکسیژن / جریان هوا) یا گرفتگی کاتالیست.",
     "خودرو را به دیاگ وصل کنید و کد خطاها را بخوانید.",
     0.70, "medium", "متوسط", "sensor"),
    ("R22", "engine", ["old_car", "low_power", "high_consumption"],
     "به‌خاطر قدیمی بودن خودرو، فیلترها، شمع‌ها و انژکتورها احتمالاً فرسوده‌اند.",
     "سرویس کامل (فیلتر هوا و بنزین، شمع، شست‌وشوی انژکتور) انجام دهید.",
     0.60, "low", "کم", "spark"),
    ("R23", "engine", ["oil_light"],
     "فشار روغن موتور پایین است یا روغن کم شده است.",
     "فوراً خاموش کنید، سطح روغن را چک کنید و بدون رفع مشکل روشن نکنید.",
     0.90, "critical", "متوسط", "oil"),
    ("R24", "engine", ["stall", "check_engine"],
     "دریچه‌ی گاز/استپر موتور کثیف است یا سنسور مشکل دارد.",
     "دریچه‌ی گاز را تمیز کنید و کد خطاها را با دیاگ بخوانید.",
     0.75, "medium", "کم", "sensor"),
    ("R25", "engine", ["hard_cold", "battery_old"],
     "باتری در هوای سرد توان کافی ندارد.",
     "باتری را تست و در صورت ضعف تعویض کنید.",
     0.65, "low", "کم", "battery"),
    ("R26", "engine", ["hard_cold", "!battery_old"],
     "سنسور دمای آب، شمع‌ها یا انژکتورها مشکل دارند.",
     "سنسور دما و شمع‌ها را بررسی کنید.",
     0.60, "low", "متوسط", "sensor"),
    ("R7", "cooling", ["overheat", "coolant_low"],
     "نشتی در مدار خنک‌کننده یا کمبود مایع خنک‌کننده.",
     "فوراً خاموش کنید، بعد از خنک شدن آب رادیاتور بریزید و محل نشتی را پیدا کنید.",
     0.85, "high", "متوسط", "cooling"),
    ("R8", "cooling", ["overheat", "!coolant_low"],
     "ترموستات، فن رادیاتور یا واتر پمپ مشکل دارد.",
     "عملکرد فن و ترموستات را بررسی کنید.",
     0.70, "high", "متوسط", "cooling"),
    ("R9", "cooling", ["overheat", "white_smoke", "coolant_low"],
     "احتمال سوختن واشر سرسیلندر.",
     "رانندگی نکنید و فوراً به تعمیرگاه مراجعه کنید.",
     0.85, "critical", "زیاد", "gasket"),
    ("R30", "cooling", ["coolant_smell"],
     "نشتی مایع خنک‌کننده (شلنگ، رادیاتور یا رادیاتور بخاری).",
     "محل نشتی را پیدا کنید و شلنگ‌ها و بست‌ها را بررسی کنید.",
     0.75, "high", "متوسط", "cooling"),
    ("R10", "exhaust", ["blue_smoke", "oil_low"],
     "سوختن روغن در موتور (رینگ/پیستون یا گاید سوپاپ فرسوده).",
     "تست فشار کمپرس انجام دهید.",
     0.85, "high", "زیاد", "oil"),
    ("R19", "exhaust", ["high_mileage", "blue_smoke", "!oil_low"],
     "با توجه به کارکرد بالا، احتمال فرسودگی گاید سوپاپ یا رینگ‌ها.",
     "مصرف روغن را زیر نظر بگیرید و تست کمپرس انجام دهید.",
     0.70, "high", "زیاد", "oil"),
    ("R11", "exhaust", ["black_smoke", "high_consumption"],
     "مخلوط سوخت غلیظ است (انژکتور، سنسور اکسیژن یا فیلتر هوای کثیف).",
     "فیلتر هوا را تعویض و انژکتورها و سنسورها را تست کنید.",
     0.80, "medium", "متوسط", "sensor"),
    ("R12", "brake", ["squeal_brake"],
     "لنت ترمز ساییده شده است.",
     "لنت‌ها را هرچه سریع‌تر تعویض کنید.",
     0.90, "high", "کم", "brake"),
    ("R13", "brake", ["brake_soft", "!squeal_brake"],
     "هوا در مدار ترمز، کمبود روغن ترمز یا نشتی در سیستم ترمز.",
     "روغن ترمز را چک کنید و هواگیری انجام دهید. این مورد ایمنی است.",
     0.80, "critical", "متوسط", "brake"),
    ("R14", "brake", ["pull_side", "brake_soft"],
     "گیر کردن یکی از کالیپرها یا نشتی در یک چرخ.",
     "سیستم ترمز را نزد تعمیرکار بررسی کنید.",
     0.75, "critical", "متوسط", "brake"),
    ("R29", "brake", ["vib_brake", "!squeal_brake"],
     "دیسک ترمز کج یا ناصاف شده است.",
     "دیسک‌ها را صاف یا تعویض کنید.",
     0.80, "high", "متوسط", "brake"),
    ("R15", "susp", ["vibration_wheel", "pull_side"],
     "بالانس یا زاویه‌ی چرخ‌ها خراب است یا لاستیک ناصاف ساییده شده.",
     "بالانس و تنظیم زاویه‌ی چرخ‌ها را انجام دهید و فشار باد لاستیک را چک کنید.",
     0.80, "medium", "کم", "suspension"),
    ("R16", "susp", ["vibration_wheel", "!pull_side"],
     "بالانس چرخ‌ها خراب شده یا لاستیک/رینگ دفرمه است.",
     "بالانس چرخ‌ها را انجام دهید.",
     0.75, "low", "کم", "suspension"),
    ("R21", "susp", ["old_car", "vibration_wheel"],
     "به‌خاطر قدیمی بودن خودرو، بوش‌ها و لاستیک‌های جلوبندی احتمالاً فرسوده‌اند.",
     "جلوبندی (طبق، بوش، rotor) را بررسی کنید.",
     0.60, "medium", "متوسط", "suspension"),
    ("R27", "susp", ["steering_heavy"],
     "کمبود روغن یا خرابی سیستم هیدرولیک فرمان، یا باد کم لاستیک.",
     "فشار باد و سطح روغن فرمان را چک کنید.",
     0.70, "high", "متوسط", "steering"),
    ("R28", "susp", ["bump_noise"],
     "کمک‌فنر، طبق/بوش یا مفصل‌های جلوبندی فرسوده‌اند.",
     "جلوبندی را روی جک بررسی کنید.",
     0.70, "medium", "متوسط", "suspension"),
    ("R20", "service", ["high_mileage", "!timing_done"],
     "کارکرد بالا و عدم تعویض تسمه‌ی تایم: خطر پاره شدن تسمه.",
     "هرچه زودتر تسمه‌ی تایم و بلبرینگ‌های آن را تعویض کنید.",
     0.85, "critical", "متوسط", "belt"),
    # ---------- گیربکس و کلاچ ----------
    ("T1", "trans", ["clutch_slip"],
     "صفحه‌ی کلاچ و دیسک فرسوده شده است.",
     "کلاچ را کامل (دیسک، صفحه، بلبرینگ) تعویض کنید؛ تأخیر باعث خرابی بیشتر می‌شود.",
     0.85, "high", "زیاد", "clutch"),
    ("T2", "trans", ["clutch_hard", "!clutch_slip"],
     "کابل یا سیلندر کلاچ مشکل دارد (یا نیاز به تنظیم/روان‌کاری).",
     "کابل یا سیلندر کلاچ را تنظیم یا تعویض کنید.",
     0.70, "medium", "کم", "clutch"),
    ("T3", "trans", ["gear_hard", "clutch_hard"],
     "کلاچ کامل جدا نمی‌کند؛ احتمال هوا در مدار یا خرابی سیلندر کلاچ.",
     "هواگیری و بررسی سیلندرهای کلاچ را انجام دهید.",
     0.75, "high", "متوسط", "clutch"),
    ("T4", "trans", ["gear_hard", "!clutch_hard"],
     "روغن گیربکس کم یا کثیف است یا سنکرومش‌ها فرسوده‌اند.",
     "روغن گیربکس را تعویض و سطح آن را کنترل کنید؛ در صورت ادامه، گیربکس را باز کنید.",
     0.70, "medium", "متوسط", "gearbox"),
    ("T5", "trans", ["gear_noise", "gear_leak"],
     "بلبرینگ‌های گیربکس فرسوده شده و کاسه‌نمد نشتی دارد.",
     "گیربکس را فوراً نزد متخصص بررسی کنید.",
     0.80, "high", "زیاد", "gearbox"),
    ("T6", "trans", ["gear_leak", "!gear_noise"],
     "کاسه‌نمد یا واشر گیربکس نشتی دارد.",
     "کاسه‌نمد را تعویض و روغن گیربکس را تکمیل کنید.",
     0.75, "medium", "متوسط", "gearbox"),
    ("T7", "trans", ["gear_noise", "!gear_leak"],
     "بلبرینگ ورودی یا دنده‌های گیربکس ساییده شده‌اند.",
     "گیربکس را از نظر صدا و لقی روی جک بررسی کنید.",
     0.65, "medium", "زیاد", "gearbox"),
    # ---------- برق و کولر ----------
    ("E1", "elec", ["ac_weak", "!ac_noise"],
     "گاز کولر کم شده یا فیلتر کابین/کندانسور کثیف است.",
     "شارژ گاز، تعویض فیلتر کابین و شست‌وشوی کندانسور را انجام دهید.",
     0.75, "low", "کم", "ac"),
    ("E2", "elec", ["ac_weak", "ac_noise"],
     "کمپرسور یا کلاچ کمپرسور کولر خراب است.",
     "کمپرسور را تست و در صورت نیاز تعویض کنید.",
     0.75, "high", "زیاد", "ac"),
    ("E5", "elec", ["ac_noise", "!ac_weak"],
     "تسمه‌ی کمپرسور یا بلبرینگ پولی کولر صدا می‌دهد.",
     "تسمه و بلبرینگ پولی را بررسی کنید.",
     0.60, "low", "کم", "ac"),
    ("E3", "elec", ["headlight_dim", "!belt_noise"],
     "دینام (آلترناتور) یا رگولاتور آن ضعیف شده است.",
     "ولتاژ شارژ را اندازه بگیرید (حدود ۱۳٫۵ تا ۱۴٫۵ ولت)؛ دینام را تعمیر یا تعویض کنید.",
     0.75, "medium", "متوسط", "alternator"),
    ("E4", "elec", ["fuse_blow"],
     "اتصالی در سیم‌کشی یا یکی از مصرف‌کننده‌های برقی وجود دارد.",
     "به‌جای فیوز قوی‌تر، محل اتصالی را پیدا کنید؛ خطر آتش‌سوزی دارد.",
     0.75, "high", "متوسط", "wiring"),
    # ---------- اگزوز ----------
    ("X1", "exhaust", ["exhaust_loud"],
     "مافلر، رزوناتور یا اتصال لوله‌ی اگزوز سوراخ یا شل شده است.",
     "لوله‌ی اگزوز و بست‌ها را از نظر سوراخی و شل بودن بررسی کنید.",
     0.80, "medium", "متوسط", "exhaust"),
    ("X2", "exhaust", ["exhaust_smell", "check_engine"],
     "کاتالیست (کتالیزور) یا سنسور اکسیژن معیوب است.",
     "با دیاگ کدها را بخوانید و کاتالیست را بررسی کنید.",
     0.75, "high", "زیاد", "exhaust"),
    ("X3", "exhaust", ["exhaust_smell", "!check_engine"],
     "نشتی در لوله‌ی اگزوز زیر کف؛ خطر ورود گاز مونواکسید کربن به کابین.",
     "تا تعمیر، شیشه‌ها را کمی باز نگه دارید و فوراً به تعمیرگاه مراجعه کنید.",
     0.75, "critical", "متوسط", "exhaust"),
    # ---------- موتور ----------
    ("N1", "engine", ["knock", "oil_low"],
     "یاتاقان‌ها یا قطعات داخلی موتور با کمبود روغن آسیب دیده‌اند.",
     "موتور را خاموش کنید و رانندگی نکنید؛ فوراً به تعمیرگاه ببرید.",
     0.80, "critical", "زیاد", "oil"),
    ("N2", "engine", ["knock", "!oil_low"],
     "تایپت/سوپاپ‌ها نیاز به تنظیم دارند یا سوخت بی‌کیفیت مصرف شده است.",
     "تنظیم سوپاپ، تعویض روغن و فیلتر را انجام دهید.",
     0.65, "medium", "متوسط", "valve"),
    ("N3", "engine", ["jerk_accel", "check_engine"],
     "کویل، انژکتور یا پمپ بنزین ضعیف عمل می‌کند.",
     "با دیاگ کد خطا را بخوانید و کویل‌ها و انژکتورها را تست کنید.",
     0.70, "medium", "متوسط", "spark"),
    ("N4", "engine", ["jerk_accel", "!check_engine"],
     "فیلتر بنزین گرفته یا فشار پمپ بنزین ضعیف است.",
     "فیلتر بنزین را تعویض و فشار پمپ را تست کنید.",
     0.65, "low", "کم", "fuel"),
    ("F1", "start", ["fuel_smell"],
     "نشتی بنزین (شلنگ، ریل انژکتور یا باک): خطر آتش‌سوزی.",
     "روشن نکنید، از جرقه و شعله دور باشید و فوراً به تعمیرگاه مراجعه کنید.",
     0.80, "critical", "متوسط", "fuel"),
    # ---------- خنک‌کاری ----------
    ("C1", "cooling", ["overheat", "fan_not"],
     "فن رادیاتور، فیوز یا رله‌ی فن خراب است.",
     "فیوز و رله‌ی فن و فشنگی دما را بررسی کنید.",
     0.80, "high", "کم", "cooling"),
    ("C2", "cooling", ["heater_cold", "coolant_low"],
     "هوا در مدار آب یا نشتی مایع خنک‌کننده وجود دارد.",
     "هواگیری مدار آب را انجام دهید و محل نشتی را پیدا کنید.",
     0.70, "medium", "متوسط", "cooling"),
    ("C3", "cooling", ["heater_cold", "!coolant_low"],
     "رادیاتور بخاری گرفته یا ترموستات بسته می‌ماند.",
     "رادیاتور بخاری را شست‌وشو و ترموستات را تست کنید.",
     0.60, "low", "متوسط", "cooling"),
    # ---------- ترمز ----------
    ("B1", "brake", ["handbrake_weak"],
     "سیم یا کفشک ترمز دستی شل یا ساییده شده است.",
     "سیم ترمز دستی را تنظیم و کفشک‌ها را بررسی کنید.",
     0.75, "low", "کم", "brake"),
    ("B2", "brake", ["abs_light"],
     "سنسور ABS معیوب است یا سطح روغن ترمز پایین است.",
     "سطح روغن ترمز را چک کنید و سنسورها را با دیاگ تست کنید.",
     0.75, "high", "متوسط", "brake"),
    # ---------- جلوبندی، فرمان، لاستیک ----------
    ("S1", "susp", ["steer_play", "bump_noise"],
     "سیبک، ترک‌راد یا اتصالات فرمان فرسوده‌اند.",
     "فرمان و جلوبندی را روی جک بررسی و قطعات لق را تعویض کنید.",
     0.75, "high", "متوسط", "steering"),
    ("S2", "susp", ["steer_play", "!bump_noise"],
     "اتصال‌های فرمان یا بلبرینگ چرخ لقی دارد.",
     "لقی فرمان و بلبرینگ چرخ‌ها را بررسی کنید.",
     0.65, "medium", "متوسط", "steering"),
    ("S3", "susp", ["uneven_height"],
     "فنر شکسته یا کمک‌فنر نشتی دارد.",
     "فنرها و کمک‌فنرها را بررسی و جفتی تعویض کنید.",
     0.80, "high", "متوسط", "suspension"),
    ("S4", "susp", ["tire_old"],
     "لاستیک‌ها فرسوده‌اند؛ چسبندگی و ایمنی ترمز کاهش یافته است.",
     "لاستیک‌ها را (دست‌کم جفتی) تعویض کنید.",
     0.85, "high", "زیاد", "tire"),
    ("S5", "susp", ["tire_wear", "!pull_side"],
     "فشار باد نامناسب است یا زاویه‌ی چرخ‌ها به‌هم خورده است.",
     "فشار باد را تنظیم و بالانس و زاویه‌ی چرخ‌ها را انجام دهید.",
     0.70, "low", "کم", "tire"),
    ("S6", "susp", ["tire_wear", "pull_side"],
     "زاویه‌ی چرخ‌ها (دست‌فرمان) به‌هم خورده و لاستیک را ناصاف می‌ساید.",
     "فوراً تنظیم زاویه و بالانس انجام دهید و لاستیک را بررسی کنید.",
     0.75, "medium", "متوسط", "tire"),
]

RULES = [
    {"name": n, "cat": cat, "if": conds, "then": then, "advice": adv,
     "cf": cf, "sev": sev, "cost": cost, "tag": tag}
    for (n, cat, conds, then, adv, cf, sev, cost, tag) in RULE_TABLE
]


# ===============================================================
# ۳-ب) قیمت‌ها، نقشه‌ی قطعات و رنگ‌ها
# ===============================================================
# قیمت‌ها «تخمین آموزشی» (قطعه + اجرت) به تومان و برای یک خودروی ایرانی ارزان هستند.
# برای ماشین‌های گران‌تر در CAR_MULT ضرب می‌شوند و با PRICE_SCALE می‌توانید
# کل قیمت‌ها را با تورم یا نرخ بازار روز تنظیم کنید.
PRICE_SCALE = 1.0
DEFAULT_MULT = 1.3
CAR_MULT = {"پراید": 1.0, "تیبا": 1.0, "پژو ۲۰۶": 1.15, "پژو ۴۰۵": 1.1, "سمند": 1.1,
            "دنا": 1.25, "تویوتا کرولا": 2.6, "هیوندای النترا": 2.4}

_M = 1_000_000
# نام قانون: (حداقل، حداکثر هزینه‌ی تومان، ساعت کار تعمیرکار)
PRICES = {
    "R1": (3 * _M, 8 * _M, 0.5), "R2": (3 * _M, 8 * _M, 2), "R3": (0.3 * _M, 8 * _M, 0.5),
    "R4": (0, 0, 0.2), "R5": (4 * _M, 10 * _M, 1.5), "R17": (1 * _M, 3.5 * _M, 1),
    "R6": (1.5 * _M, 5 * _M, 1.5), "R18": (2.5 * _M, 12 * _M, 2), "R22": (2.5 * _M, 7 * _M, 3),
    "R23": (1.5 * _M, 25 * _M, 3), "R24": (0.5 * _M, 3.5 * _M, 1), "R25": (3 * _M, 8 * _M, 0.5),
    "R26": (1 * _M, 4 * _M, 1), "R7": (2 * _M, 8 * _M, 3), "R8": (2.5 * _M, 9 * _M, 3),
    "R9": (25 * _M, 60 * _M, 20), "R30": (1.5 * _M, 6 * _M, 2.5), "R10": (35 * _M, 100 * _M, 25),
    "R19": (30 * _M, 90 * _M, 22), "R11": (2 * _M, 7 * _M, 2), "R12": (1.5 * _M, 4.5 * _M, 1.5),
    "R13": (1.5 * _M, 7 * _M, 2), "R14": (3 * _M, 9 * _M, 3), "R29": (2.5 * _M, 7 * _M, 2.5),
    "R15": (0.8 * _M, 2.5 * _M, 1.5), "R16": (0.4 * _M, 1.5 * _M, 1), "R21": (5 * _M, 18 * _M, 6),
    "R27": (2 * _M, 10 * _M, 3), "R28": (4 * _M, 14 * _M, 5), "R20": (5 * _M, 13 * _M, 5),
    "T1": (6 * _M, 18 * _M, 6), "T2": (0.6 * _M, 3 * _M, 1.5), "T3": (2 * _M, 8 * _M, 3),
    "T4": (2 * _M, 15 * _M, 4), "T5": (10 * _M, 40 * _M, 12), "T6": (3 * _M, 10 * _M, 4),
    "T7": (8 * _M, 30 * _M, 10),
    "E1": (1.5 * _M, 4 * _M, 1.5), "E2": (8 * _M, 25 * _M, 4), "E3": (4 * _M, 12 * _M, 2),
    "E4": (1 * _M, 8 * _M, 3), "E5": (1 * _M, 4 * _M, 2),
    "X1": (1.5 * _M, 7 * _M, 1.5), "X2": (8 * _M, 35 * _M, 3), "X3": (2 * _M, 8 * _M, 2),
    "N1": (30 * _M, 90 * _M, 25), "N2": (1.5 * _M, 6 * _M, 3), "N3": (2 * _M, 9 * _M, 2.5),
    "N4": (0.5 * _M, 2 * _M, 1), "F1": (1.5 * _M, 9 * _M, 3),
    "C1": (1 * _M, 4 * _M, 1.5), "C2": (2 * _M, 7 * _M, 3), "C3": (1.5 * _M, 6 * _M, 2.5),
    "B1": (0.6 * _M, 2.5 * _M, 1.5), "B2": (1.5 * _M, 8 * _M, 2),
    "S1": (3 * _M, 12 * _M, 3.5), "S2": (1.5 * _M, 6 * _M, 2), "S3": (3 * _M, 12 * _M, 3),
    "S4": (6 * _M, 20 * _M, 1.5), "S5": (0.5 * _M, 2 * _M, 1.5), "S6": (0.8 * _M, 3 * _M, 2),
}

# ابعاد خودرو در نقشه‌ی دوبعدی (نمای از بالا، جلوی ماشین بالاست)
CAR_W, CAR_L = 104, 220
WHEELS = [(0, 52, 14, 90), (90, 52, 104, 90), (0, 150, 14, 188), (90, 150, 104, 188)]

# بخش‌های قابل‌نمایش روی نقشه: نام -> (برچسب فارسی، [مستطیل‌ها])
ZONES = {
    "wheels": ("لاستیک و رینگ", WHEELS),
    "suspension": ("جلوبندی و کمک‌فنر", [(15, 69, 89, 75), (15, 167, 89, 173)]),
    "brake": ("ترمز", [(3, 60, 11, 82), (93, 60, 101, 82), (3, 158, 11, 180), (93, 158, 101, 180)]),
    "radiator": ("رادیاتور و خنک‌کاری", [(28, 6, 76, 15)]),
    "battery": ("باتری", [(16, 19, 32, 33)]),
    "belt": ("تسمه و دینام", [(16, 37, 32, 53)]),
    "engine": ("موتور", [(36, 19, 68, 52)]),
    "starter": ("استارتر", [(72, 19, 86, 32)]),
    "ac": ("کمپرسور کولر", [(72, 36, 86, 52)]),
    "sensor": ("سنسور و انژکتور", [(36, 56, 68, 66)]),
    "steering": ("فرمان", [(34, 77, 70, 84)]),
    "wiring": ("فیوزبکس و سیم‌کشی", [(20, 93, 42, 103)]),
    "gearbox": ("گیربکس و کلاچ", [(42, 114, 62, 148)]),
    "fuel": ("باک و پمپ بنزین", [(22, 180, 56, 206)]),
    "exhaust": ("اگزوز", [(70, 150, 75, 198), (62, 198, 82, 214)]),
}
# سمت نمایش جعبه‌ی قیمت: L = چپ، R = راست
ZONE_SIDE = {"wheels": "L", "suspension": "L", "brake": "L", "battery": "L", "belt": "L",
             "wiring": "L", "fuel": "L", "radiator": "R", "engine": "R", "starter": "R",
             "ac": "R", "sensor": "R", "steering": "R", "gearbox": "R", "exhaust": "R"}

# برچسب قطعه‌ی قانون -> بخش‌های روی نقشه (اولی بخش اصلیِ هزینه است)
TAG_ZONES = {
    "battery": ["battery"], "starter": ["starter"], "fuel": ["fuel"], "belt": ["belt"],
    "alternator": ["belt"], "spark": ["engine"], "oil": ["engine"], "gasket": ["engine"],
    "valve": ["engine"], "sensor": ["sensor"], "cooling": ["radiator"], "brake": ["brake"],
    "suspension": ["suspension"], "steering": ["steering"], "tire": ["wheels"],
    "clutch": ["gearbox"], "gearbox": ["gearbox"], "ac": ["ac"], "wiring": ["wiring"],
    "exhaust": ["exhaust"],
}

# علامت -> بخشی از خودرو که آن سؤال درباره‌ی آن است (برای رنگ‌آمیزی ماشین)
SYMPTOM_ZONES = {
    "no_crank": ["battery", "starter"], "click_sound": ["starter", "battery"],
    "dim_lights": ["battery", "belt"], "crank_no_start": ["fuel", "engine"],
    "fuel_empty": ["fuel"], "no_fuel_pump": ["fuel"], "rough_idle": ["engine"],
    "check_engine": ["engine", "sensor"], "overheat": ["radiator", "engine"],
    "coolant_low": ["radiator"], "white_smoke": ["exhaust", "engine"],
    "black_smoke": ["exhaust", "sensor"], "blue_smoke": ["exhaust", "engine"],
    "oil_low": ["engine"], "squeal_brake": ["brake"], "brake_soft": ["brake"],
    "pull_side": ["brake", "suspension"], "vibration_wheel": ["wheels", "suspension"],
    "low_power": ["engine", "sensor"], "high_consumption": ["sensor", "engine"],
    "battery_old": ["battery"], "belt_noise": ["belt"], "timing_done": ["belt", "engine"],
    "oil_light": ["engine"], "stall": ["sensor", "engine"], "hard_cold": ["battery", "sensor"],
    "steering_heavy": ["steering"], "bump_noise": ["suspension"], "vib_brake": ["brake"],
    "coolant_smell": ["radiator"],
    "clutch_slip": ["gearbox"], "clutch_hard": ["gearbox"], "gear_hard": ["gearbox"],
    "gear_noise": ["gearbox"], "gear_leak": ["gearbox"],
    "ac_weak": ["ac"], "ac_noise": ["ac", "belt"], "headlight_dim": ["belt", "battery"],
    "fuse_blow": ["wiring"], "exhaust_loud": ["exhaust"], "exhaust_smell": ["exhaust"],
    "tire_wear": ["wheels"], "tire_old": ["wheels"], "steer_play": ["steering"],
    "uneven_height": ["suspension"], "knock": ["engine"], "jerk_accel": ["engine", "fuel"],
    "fuel_smell": ["fuel"], "fan_not": ["radiator"], "heater_cold": ["radiator"],
    "handbrake_weak": ["brake"], "abs_light": ["brake"],
}
# در این سؤال‌ها پاسخ «بله» یعنی سالم بودن
INVERTED = {"timing_done"}

# رنگ‌بندی تشخیص روی نقشه
SEV_COLOR = {"low": "#a3e635", "medium": "#fbbf24", "high": "#fb923c", "critical": "#ef4444"}
SEV_FG = {"low": "#14210a", "medium": "#2b1d03", "high": "#2b1303", "critical": "#ffffff"}
COLOR_OK = "#34d399"        # بررسی شده و سالم
COLOR_SUSPECT = "#fbbf24"   # پاسخ «بله» داده شده (مشکوک)
COLOR_NEUTRAL = "#475569"   # هنوز بررسی نشده
BODY_COLORS = [("آبی", "#3b82f6"), ("قرمز", "#e11d48"), ("سفید", "#f1f5f9"),
               ("نقره‌ای", "#94a3b8"), ("سبز", "#16a34a"), ("زرد", "#eab308"),
               ("مشکی", "#1f2937")]


def money(x):
    if x <= 0:
        return "۰"
    if x >= 1_000_000:
        v = f"{x / 1_000_000:.1f}".rstrip("0").rstrip(".")
        return fa(v).replace(".", "٫") + " میلیون"
    return fa_num(int(round(x / 1000))) + " هزار"


def price_range(lo, hi):
    if hi <= 0:
        return "بدون هزینه‌ی تعمیر"
    if lo >= 1_000_000 and hi >= 1_000_000:
        return f"{money(lo).replace(' میلیون', '')} تا {money(hi)} تومان"
    return f"{money(lo)} تا {money(hi)} تومان"


def _round50(x):
    return int(round(x / 50_000) * 50_000)


def rule_price(rule, mult):
    lo, hi, hrs = PRICES.get(rule["name"], (1_000_000, 5_000_000, 2))
    m = mult * PRICE_SCALE
    return _round50(lo * m), _round50(hi * m), hrs


def price_text(rule, mult):
    lo, hi, _ = rule_price(rule, mult)
    return price_range(lo, hi)


def build_plan(items, mult):
    """از تشخیص‌ها: هزینه، ساعت کار، وضعیت رانندگی، هزینه‌ی هر بخش و برنامه‌ی تعمیر را می‌سازد."""
    zones, lo, hi, hours = {}, 0, 0, 0.0
    for it in items:
        r = it["rule"]
        a, b, h = rule_price(r, mult)
        it["lo"], it["hi"], it["hours"] = a, b, h
        lo, hi, hours = lo + a, hi + b, hours + h
        z = TAG_ZONES.get(r["tag"], ["engine"])[0]
        d = zones.setdefault(z, {"lo": 0, "hi": 0, "n": 0, "sev": "low", "items": []})
        d["lo"] += a
        d["hi"] += b
        d["n"] += 1
        d["items"].append(it)
        if SEV_RANK[r["sev"]] > SEV_RANK[d["sev"]]:
            d["sev"] = r["sev"]
    sevs = {it["rule"]["sev"] for it in items}
    if not items:
        work, drive = "نیازی به تعمیر مشخص نیست", ("خودرو در بخش بررسی‌شده مشکلی ندارد", "ok")
    else:
        work = ("سرویس جزئی" if hours < 5 else "تعمیرات متوسط" if hours < 15
                else "تعمیرات سنگین" if hours < 30 else "تعمیرات اساسی (چند روز در تعمیرگاه)")
        if "critical" in sevs:
            drive = ("ممنوع: تا بررسی تعمیرکار رانندگی نکنید", "critical")
        elif "high" in sevs:
            drive = ("فقط مسافت کوتاه و با احتیاط", "high")
        else:
            drive = ("قابل استفاده؛ تعمیر را در اولین سرویس انجام دهید", "medium")
    groups = [("همین امروز", "critical"), ("این هفته", "high"),
              ("ظرف یک ماه", "medium"), ("در سرویس بعدی", "low")]
    steps = [(title, sev, [it for it in items if it["rule"]["sev"] == sev])
             for title, sev in groups]
    return {"lo": lo, "hi": hi, "mid": (lo + hi) / 2, "hours": hours,
            "days": max(1, int(-(-hours // 6))) if items else 0,
            "workload": min(1.0, hours / 40.0), "work_label": work, "drive": drive,
            "zones": zones, "steps": [s for s in steps if s[2]]}


def resale_verdict(mid, value_m):
    """مقایسه‌ی هزینه‌ی تعمیر با ارزش تقریبی خودرو (value_m به میلیون تومان)."""
    if not value_m or mid <= 0:
        return None
    ratio = mid / (value_m * 1_000_000)
    pct = int(round(ratio * 100))
    if ratio < 0.08:
        return pct, "تعمیر کاملاً به‌صرفه است", COLOR_OK
    if ratio < 0.25:
        return pct, "تعمیر منطقی و به‌صرفه است", SEV_COLOR["low"]
    if ratio < 0.5:
        return pct, "هزینه سنگین است؛ قبل از تعمیر با قیمت فروش مقایسه کنید", SEV_COLOR["high"]
    return pct, "تعمیر به‌صرفه نیست؛ فروش یا تعویض خودرو را بررسی کنید", SEV_COLOR["critical"]


# ===============================================================
# ۴) موتور استنتاج
# ===============================================================
def evaluate(rules, facts, answers, categories):
    """
    قوانین هر دسته را بررسی می‌کند:
      • قانونی که یک شرطش نادرست باشد حذف (هرس) می‌شود.
      • قانونی که همه‌ی شرط‌هایش درست باشد فعال می‌شود.
      • از بین علائم نامعلوم قوانین باقی‌مانده، علامتی که در بیشترین قانون
        نقش دارد برای پرسیدن انتخاب می‌شود.
    خروجی: (علامت بعدی یا None، قوانین فعال، تعداد علائم باقی‌مانده، تعداد فرضیه‌های باز)
    """
    active = [r for r in rules
              if "all" in categories or r["cat"] in categories or r["cat"] == "service"]
    fired, pending = [], []
    for rule in active:
        failed = False
        unknown = []
        for cond in rule["if"]:
            negated = cond.startswith("!")
            symptom = cond.lstrip("!")
            if symptom in facts:
                value = facts[symptom]
            elif symptom in answers:
                value = answers[symptom]
            else:
                unknown.append(symptom)
                continue
            if negated:
                value = not value
            if not value:
                failed = True
                break
        if failed:
            continue
        if unknown:
            pending.append((rule, unknown))
        else:
            fired.append(rule)

    if not pending:
        return None, fired, 0, 0
    weight = {}
    for _, unknown in pending:
        for s in unknown:
            weight[s] = weight.get(s, 0.0) + 1.0 / len(unknown)
    best = max(weight, key=weight.get)
    return best, fired, len(weight), len(pending)


def score_rule(rule, facts, car_info):
    """ضریب اطمینان نهایی: ضریب قانون + اصلاح بر اساس مدل و فرسودگی خودرو."""
    cf = rule["cf"]
    notes = []
    if car_info and rule["tag"] in car_info["tags"]:
        cf += 0.06
        notes.append("★ از مشکلات رایج این مدل است (+۶٪)")
    if rule["tag"] in WEAR_TAGS:
        if facts.get("high_mileage"):
            cf += 0.04
            notes.append("★ کارکرد بالا احتمال خرابی را بیشتر می‌کند (+۴٪)")
        elif facts.get("old_car"):
            cf += 0.03
            notes.append("★ قدیمی بودن خودرو احتمال را بیشتر می‌کند (+۳٪)")
    return min(cf, 0.98), notes


def compute_health(items):
    if not items:
        return 100
    penalty = sum(SEV_PENALTY[it["rule"]["sev"]] * it["conf"] for it in items)
    return int(max(5, min(100, round(100 - penalty))))


def evidence(rule):
    out = []
    for cond in rule["if"]:
        negated = cond.startswith("!")
        key = cond.lstrip("!")
        if key in FACT_LABELS:
            out.append(FACT_LABELS[key])
        else:
            out.append(f"{SYMPTOMS[key][1]}: {'خیر' if negated else 'بله'}")
    return out


# ===============================================================
# ۵) ابزارهای رابط گرافیکی
# ===============================================================
DARK = dict(bg="#0b1020", panel="#10172e", card="#151e3b", card2="#1d2850",
            text="#e9edff", sub="#93a0cc", accent="#6c8cff", accent2="#22d3ee",
            good="#34d399", bad="#f87171", warn="#fbbf24", border="#26335f")
LIGHT = dict(bg="#eef2fb", panel="#ffffff", card="#ffffff", card2="#eef2ff",
             text="#14204a", sub="#5b6a99", accent="#3b5bdb", accent2="#0891b2",
             good="#059669", bad="#dc2626", warn="#d97706", border="#d3dcf3")

FONT = "Tahoma"
F_TITLE = (FONT, 20, "bold")
F_H2 = (FONT, 16, "bold")
F_H3 = (FONT, 13, "bold")
F_BODY = (FONT, 11)
F_BODY_B = (FONT, 11, "bold")
F_SMALL = (FONT, 10)
F_SMALL_B = (FONT, 10, "bold")
F_BTN = (FONT, 12, "bold")
F_Q = (FONT, 19, "bold")
F_BIG = (FONT, 30, "bold")


def mix(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def rrect(cv, x1, y1, x2, y2, r=14, **kw):
    r = max(0, min(r, (x2 - x1) / 2, (y2 - y1) / 2))
    pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
           x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    return cv.create_polygon(pts, smooth=True, **kw)


class RButton(tk.Canvas):
    """دکمه‌ی گرد با افکت هاور."""

    def __init__(self, parent, text, command, bg, fg="#ffffff", width=180, height=46,
                 font=F_BTN, radius=14):
        super().__init__(parent, width=width, height=height, bg=parent["bg"],
                         highlightthickness=0, bd=0, cursor="hand2")
        self.w, self.h, self.r = width, height, radius
        self.label_text, self.fg, self.fnt = text, fg, font
        self.base = bg
        self.hover = mix(bg, "#ffffff", 0.16)
        self.cmd = command
        self.paint(self.base)
        self.bind("<Enter>", lambda e: self.paint(self.hover))
        self.bind("<Leave>", lambda e: self.paint(self.base))
        self.bind("<ButtonRelease-1>", lambda e: self.cmd())

    def paint(self, color):
        try:
            self.delete("all")
            rrect(self, 1, 1, self.w - 1, self.h - 1, self.r, fill=color, outline=color)
            self.create_text(self.w / 2, self.h / 2, text=self.label_text,
                             fill=self.fg, font=self.fnt)
        except tk.TclError:
            pass


class Tile(tk.Canvas):
    """کارت قابل‌کلیک برای انتخاب دسته‌ی مشکل."""

    def __init__(self, parent, icon, title, desc, command, P, width=290, height=100):
        super().__init__(parent, width=width, height=height, bg=parent["bg"],
                         highlightthickness=0, bd=0, cursor="hand2")
        self.w, self.h, self.P = width, height, P
        self.icon, self.title_text, self.desc = icon, title, desc
        self.cmd = command
        self.paint(P["card"], P["border"])
        self.bind("<Enter>", lambda e: self.paint(P["card2"], P["accent"]))
        self.bind("<Leave>", lambda e: self.paint(P["card"], P["border"]))
        self.bind("<ButtonRelease-1>", lambda e: self.cmd())

    def paint(self, fill, outline):
        try:
            self.delete("all")
            rrect(self, 2, 2, self.w - 2, self.h - 2, 18, fill=fill, outline=outline, width=2)
            self.create_text(self.w - 38, self.h / 2, text=self.icon, font=(FONT, 26),
                             fill=self.P["text"])
            self.create_text(self.w - 76, self.h * 0.36, text=self.title_text, font=F_H3, anchor="e",
                             fill=self.P["text"])
            self.create_text(self.w - 76, self.h * 0.68, text=self.desc, font=F_SMALL, anchor="e",
                             fill=self.P["sub"], width=self.w - 110, justify="right")
        except tk.TclError:
            pass


class ProgressBar(tk.Canvas):
    """نوار پیشرفت گرد و انیمیشنی (از راست به چپ پر می‌شود)."""

    def __init__(self, parent, width, height, track, fill):
        super().__init__(parent, width=width, height=height, bg=parent["bg"],
                         highlightthickness=0, bd=0)
        self.w, self.h = width, height
        self.track, self.fillc = track, fill
        self.value = 0.0
        self.target = 0.0
        self.paint()

    def set(self, v):
        self.target = max(0.0, min(1.0, v))
        self.step()

    def step(self):
        diff = self.target - self.value
        if abs(diff) < 0.004:
            self.value = self.target
            self.paint()
            return
        self.value += diff * 0.16
        self.paint()
        try:
            self.after(16, self.step)
        except tk.TclError:
            pass

    def paint(self):
        try:
            self.delete("all")
            rrect(self, 0, 0, self.w, self.h, self.h / 2, fill=self.track, outline=self.track)
            if self.value > 0.01:
                fw = max(self.h, self.w * self.value)
                rrect(self, self.w - fw, 0, self.w, self.h, self.h / 2,
                      fill=self.fillc, outline=self.fillc)
        except tk.TclError:
            pass


class Gauge(tk.Canvas):
    """گیج نیم‌دایره برای امتیاز سلامت."""

    def __init__(self, parent, sz, P):
        super().__init__(parent, width=sz, height=sz, bg=parent["bg"],
                         highlightthickness=0, bd=0)
        self.sz, self.P = sz, P
        self.value, self.target, self.color = 0.0, 0.0, P["good"]
        self.paint()

    def set(self, target, color):
        self.target, self.color = target, color
        self.step()

    def step(self):
        diff = self.target - self.value
        if abs(diff) < 0.4:
            self.value = self.target
            self.paint()
            return
        self.value += diff * 0.10
        self.paint()
        try:
            self.after(16, self.step)
        except tk.TclError:
            pass

    def paint(self):
        try:
            self.delete("all")
            s, pad = self.sz, 16
            box = (pad, pad, s - pad, s - pad)
            self.create_arc(*box, start=210, extent=-240, style="arc", width=15,
                            outline=self.P["border"])
            if self.value > 0.5:
                self.create_arc(*box, start=210, extent=-240 * self.value / 100, style="arc",
                                width=15, outline=self.color)
            self.create_text(s / 2, s / 2 - 4, text=fa(int(round(self.value))), font=F_BIG,
                             fill=self.P["text"])
            self.create_text(s / 2, s / 2 + 30, text="از ۱۰۰", font=F_SMALL, fill=self.P["sub"])
        except tk.TclError:
            pass


class StepBar(tk.Canvas):
    """نوار مراحل (راست‌به‌چپ)."""
    LABELS = ["مشخصات خودرو", "نوع مشکل", "پاسخ به علائم", "نتیجه"]

    def __init__(self, parent, current, P):
        super().__init__(parent, height=64, bg=parent["bg"], highlightthickness=0, bd=0)
        self.current, self.P = current, P
        self.bind("<Configure>", lambda e: self.paint())
        self.paint()

    def paint(self):
        try:
            self.delete("all")
            P = self.P
            w = max(self.winfo_width(), 700)
            n = len(self.LABELS)
            slot = w / n
            for i, label in enumerate(self.LABELS):
                cx = w - slot * (i + 0.5)
                done, now = (i + 1) < self.current, (i + 1) == self.current
                if i < n - 1:
                    nx = w - slot * (i + 1.5)
                    col = P["accent"] if done else P["border"]
                    self.create_line(cx - 20, 22, nx + 20, 22, fill=col, width=3)
                fill = P["accent"] if (done or now) else P["card"]
                outline = P["accent"] if (done or now) else P["border"]
                self.create_oval(cx - 15, 7, cx + 15, 37, fill=fill, outline=outline, width=2)
                self.create_text(cx, 22, text="✓" if done else fa(i + 1), font=F_SMALL_B,
                                 fill="#ffffff" if (done or now) else P["sub"])
                self.create_text(cx, 52, text=label, font=F_SMALL_B if now else F_SMALL,
                                 fill=P["text"] if now else P["sub"])
        except tk.TclError:
            pass


class ScrollFrame(tk.Frame):
    def __init__(self, parent, bg):
        super().__init__(parent, bg=bg)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self.bar = tk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.bar.set)
        self.bar.pack(side="left", fill="y")
        self.canvas.pack(side="right", fill="both", expand=True)
        self.inner = tk.Frame(self.canvas, bg=bg)
        self.win = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.inner.bind("<Configure>",
                        lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(self.win, width=e.width))


def chip(parent, text, bg, fg="#ffffff"):
    return tk.Label(parent, text=text, bg=bg, fg=fg, font=F_SMALL_B, padx=10, pady=3)


# ===============================================================
# ۵-ب) نقشه‌ی دوبعدی خودرو (نمای از بالا) با رنگ‌بندی تشخیص
# ===============================================================
class CarView(tk.Canvas):
    """ماشین دوبعدی از بالا؛ هر بخش با رنگ وضعیتش پر می‌شود و می‌تواند چشمک بزند
    یا جعبه‌ی قیمت (callout) داشته باشد."""
    PULSE = ("#22d3ee", "#e0fbff")

    def __init__(self, parent, width, height, P, body, scale, states=None, pulse=(),
                 callouts=None):
        super().__init__(parent, width=width, height=height, bg=parent["bg"],
                         highlightthickness=0, bd=0)
        self.W, self.H, self.P, self.body, self.s = width, height, P, body, scale
        self.ox = (width - CAR_W * scale) / 2
        self.oy = (height - CAR_L * scale) / 2
        self.states = states or {}
        self.pulse = tuple(pulse)
        self.callouts = callouts or []
        self.on = False
        self.paint()

    def X(self, x):
        return self.ox + x * self.s

    def Y(self, y):
        return self.oy + y * self.s

    def rr(self, r, rad, **kw):
        x1, y1, x2, y2 = r
        return rrect(self, self.X(x1), self.Y(y1), self.X(x2), self.Y(y2), rad * self.s, **kw)

    def poly(self, pts, **kw):
        flat = []
        for x, y in pts:
            flat += [self.X(x), self.Y(y)]
        return self.create_polygon(flat, **kw)

    def start_pulse(self):
        if self.pulse:
            self.after(450, self._tick)

    def _tick(self):
        try:
            if not self.winfo_exists():
                return
            self.on = not self.on
            self.paint()
            self.after(450, self._tick)
        except tk.TclError:
            pass

    def paint(self):
        try:
            self.delete("all")
            P, s, b = self.P, self.s, self.body
            dark = mix(b, "#000000", 0.45)
            light = mix(b, "#ffffff", 0.16)
            edge = mix(b, "#000000", 0.25)
            self.rr((9, 8, 101, 224), 34, fill=mix(P["bg"], "#000000", 0.35), outline="")
            for w in WHEELS:
                self.rr(w, 4, fill="#0b0f1a", outline="#000000")
            self.rr((6, 2, 98, 218), 34, fill=b, outline=dark, width=2)
            self.rr((14, 8, 90, 86), 24, fill=light, outline=edge)
            self.poly([(22, 90), (82, 90), (76, 112), (28, 112)], fill="#1e293b", outline=dark)
            self.rr((26, 112, 78, 156), 8, fill=light, outline=edge)
            self.poly([(28, 156), (76, 156), (82, 176), (22, 176)], fill="#1e293b", outline=dark)
            self.rr((16, 180, 88, 212), 14, fill=light, outline=edge)
            self.rr((1, 96, 9, 108), 4, fill=b, outline=dark)
            self.rr((95, 96, 103, 108), 4, fill=b, outline=dark)
            self.rr((10, 4, 28, 12), 4, fill="#fde68a", outline=dark)
            self.rr((76, 4, 94, 12), 4, fill="#fde68a", outline=dark)
            self.rr((10, 209, 28, 216), 3, fill="#ef4444", outline=dark)
            self.rr((76, 209, 94, 216), 3, fill="#ef4444", outline=dark)
            self.create_rectangle(self.X(14), self.Y(70), self.X(90), self.Y(74),
                                  fill="#64748b", outline="")
            self.create_rectangle(self.X(14), self.Y(168), self.X(90), self.Y(172),
                                  fill="#64748b", outline="")
            for name, (label, rects) in ZONES.items():
                col = self.PULSE[int(self.on)] if name in self.pulse else self.states.get(name)
                if col:
                    kw = dict(fill=col, outline=mix(col, "#000000", 0.45), width=2)
                else:
                    kw = dict(fill=mix(b, "#000000", 0.38), outline=mix(b, "#ffffff", 0.45),
                              width=1, dash=(2, 2))
                for r in rects:
                    self.rr(r, 3, **kw)
            if self.callouts:
                self.draw_callouts()
        except tk.TclError:
            pass

    def draw_callouts(self):
        P = self.P
        BW, BH, GAP = 214, 58, 8
        items = []
        for c in self.callouts:
            x1, y1, x2, y2 = ZONES[c["zone"]][1][0]
            side = ZONE_SIDE[c["zone"]]
            items.append(dict(c, side=side, ax=self.X(x1) if side == "L" else self.X(x2),
                              ay=self.Y((y1 + y2) / 2)))
        for side in ("L", "R"):
            col = sorted((i for i in items if i["side"] == side), key=lambda i: i["ay"])
            prev = 6
            for it in col:
                it["by"] = max(it["ay"] - BH / 2, prev)
                prev = it["by"] + BH + GAP
            nxt = self.H - 6
            for it in reversed(col):
                it["by"] = min(it["by"], nxt - BH)
                nxt = it["by"] - GAP
            bx = 8 if side == "L" else self.W - 8 - BW
            for it in col:
                by, color = it["by"], it["color"]
                ex = bx + BW if side == "L" else bx
                self.create_line(it["ax"], it["ay"], ex, by + BH / 2, fill=color, width=2)
                self.create_oval(it["ax"] - 4, it["ay"] - 4, it["ax"] + 4, it["ay"] + 4,
                                 fill=color, outline="#ffffff")
                rrect(self, bx, by, bx + BW, by + BH, 12, fill=P["card2"], outline=color, width=2)
                tx = bx + BW - 12
                self.create_text(tx, by + 14, text=it["title"], anchor="e", font=F_SMALL_B,
                                 fill=P["text"])
                self.create_text(tx, by + 32, text=it["price"], anchor="e", font=F_SMALL_B,
                                 fill=color)
                self.create_text(tx, by + 47, text=it["sub"], anchor="e", font=(FONT, 9),
                                 fill=P["sub"])


def legend(parent, P, entries, vertical=False, bg=None):
    """راهنمای رنگ‌ها."""
    bg = bg or parent["bg"]
    f = tk.Frame(parent, bg=bg)
    for color, text in entries:
        cell = tk.Frame(f, bg=bg)
        cell.pack(side="top" if vertical else "right", padx=6, pady=1, anchor="e")
        tk.Label(cell, text=text, font=F_SMALL, fg=P["sub"], bg=bg).pack(side="right")
        tk.Label(cell, bg=color, width=2).pack(side="right", padx=(0, 5))
    return f


# ===============================================================
# ۶) برنامه‌ی اصلی
# ===============================================================
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("AutoDoc | سیستم خبره عیب‌یابی خودرو")
        self.P = DARK
        self.dark = True
        w, h = 1040, 760
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"{w}x{h}+{max((sw - w) // 2, 0)}+{max((sh - h) // 3, 0)}")
        self.minsize(900, 680)

        self.form = {"model": "", "year": "", "km": "", "value": ""}
        self.e_model = self.e_year = self.e_km = self.e_value = None
        self.err_label = None
        self.car_title, self.car_info = "", None
        self.age, self.km = 0, 0
        self.facts, self.answers, self.history = {}, {}, []
        self.categories = {"all"}
        self.cur_symptom = None
        self.last_progress = 0.0
        self.last_items, self.last_health = [], 100
        self.scroll_canvas = None
        self.view = ("show_start", ())
        self.body_color = BODY_COLORS[0][1]
        self.swatches = {}
        self.car_value = None
        self.mult = DEFAULT_MULT
        self.last_plan = None

        self.bind_all("<MouseWheel>", self.on_wheel)
        self.bind_all("<Button-4>", lambda e: self.on_wheel(e, 1))
        self.bind_all("<Button-5>", lambda e: self.on_wheel(e, -1))
        self.bind("<Key>", self.on_key)
        self.render()

    # ---------- رندر کلی ----------
    def go(self, name, *args):
        self.view = (name, args)
        self.render()

    def save_form(self):
        if self.view[0] == "show_start" and self.e_model is not None:
            try:
                self.form = {"model": self.e_model.get(), "year": self.e_year.get(),
                             "km": self.e_km.get(), "value": self.e_value.get()}
            except Exception:
                pass

    def render(self):
        self.save_form()
        self.scroll_canvas = None
        self.e_model = self.e_year = self.e_km = self.e_value = None
        P = self.P
        self.configure(bg=P["bg"])
        for widget in self.winfo_children():
            widget.destroy()
        self.build_chrome()
        name, args = self.view
        getattr(self, name)(*args)

    def build_chrome(self):
        P = self.P
        head = tk.Frame(self, bg=P["panel"], height=66)
        head.pack(fill="x")
        head.pack_propagate(False)
        tk.Label(head, text="🚘  AutoDoc", font=F_TITLE, fg=P["accent"],
                 bg=P["panel"]).pack(side="right", padx=(8, 22))
        tk.Label(head, text="سیستم خبره عیب‌یابی خودرو", font=F_BODY, fg=P["sub"],
                 bg=P["panel"]).pack(side="right")
        label = "☀  تم روشن" if self.dark else "🌙  تم تیره"
        RButton(head, label, self.toggle_theme, P["card2"], P["text"], width=120, height=36,
                font=F_SMALL_B, radius=12).pack(side="left", padx=18, pady=15)
        if self.car_title and self.view[0] != "show_start":
            chip(head, f"🚗 {self.car_title} • {fa(self.age)} ساله • {fa_num(self.km)} km",
                 P["card2"], P["text"]).pack(side="left", padx=4)
        tk.Frame(self, bg=P["border"], height=1).pack(fill="x")

        step = {"show_start": 1, "show_cats": 2, "show_question": 3, "show_result": 4}[self.view[0]]
        sb = StepBar(self, step, P)
        sb.pack(fill="x", padx=40, pady=(10, 0))
        self.content = tk.Frame(self, bg=P["bg"])
        self.content.pack(fill="both", expand=True, padx=34, pady=(6, 18))

    def toggle_theme(self):
        self.dark = not self.dark
        self.P = DARK if self.dark else LIGHT
        self.render()

    def on_wheel(self, event, direction=None):
        if self.scroll_canvas is None:
            return
        step = direction if direction is not None else (1 if event.delta > 0 else -1)
        try:
            self.scroll_canvas.yview_scroll(-step * 2, "units")
        except tk.TclError:
            pass

    def on_key(self, event):
        if self.view[0] != "show_question":
            return
        k = (event.char or "").lower()
        if k in ("y", "1"):
            self.answer(True)
        elif k in ("n", "2"):
            self.answer(False)

    def card(self, parent, pad=20):
        P = self.P
        return tk.Frame(parent, bg=P["card"], highlightbackground=P["border"],
                        highlightthickness=1, padx=pad, pady=pad)

    def link(self, parent, text, command, bg=None):
        P = self.P
        lbl = tk.Label(parent, text=text, font=F_BODY_B, fg=P["accent2"],
                       bg=bg or parent["bg"], cursor="hand2")
        lbl.bind("<Button-1>", lambda e: command())
        return lbl

    # ---------- مرحله ۱: مشخصات ----------
    def field(self, parent, label, key):
        P = self.P
        tk.Label(parent, text=label, font=F_BODY_B, fg=P["sub"], bg=P["card"],
                 anchor="e").pack(fill="x", pady=(9, 4))
        e = tk.Entry(parent, font=(FONT, 13), justify="right", relief="flat", bg=P["card2"],
                     fg=P["text"], insertbackground=P["text"], highlightthickness=1,
                     highlightbackground=P["border"], highlightcolor=P["accent"], width=48)
        e.pack(fill="x", ipady=7)
        e.insert(0, self.form.get(key, ""))
        e.bind("<Return>", lambda ev: self.start_diagnosis())
        return e

    def show_start(self):
        P = self.P
        wrap = tk.Frame(self.content, bg=P["bg"])
        wrap.pack(expand=True)
        card = self.card(wrap, 26)
        card.pack(pady=2)
        tk.Label(card, text="مشخصات خودرو", font=F_H2, fg=P["text"], bg=P["card"],
                 anchor="e").pack(fill="x")
        tk.Label(card, text="برای تشخیص دقیق‌تر، اول اطلاعات ماشین را وارد کنید.", font=F_BODY,
                 fg=P["sub"], bg=P["card"], anchor="e").pack(fill="x", pady=(4, 0))

        self.e_model = self.field(card, "مدل خودرو", "model")
        quick = tk.Frame(card, bg=P["card"])
        quick.pack(fill="x", pady=(8, 0))
        for name in ["پراید", "تیبا", "۲۰۶", "۴۰۵", "سمند", "دنا", "کرولا", "النترا"]:
            c = tk.Label(quick, text=name, font=F_SMALL_B, bg=P["card2"], fg=P["accent2"],
                         padx=11, pady=4, cursor="hand2")
            c.pack(side="right", padx=3)
            c.bind("<Button-1>", lambda ev, n=name: (self.e_model.delete(0, "end"),
                                                      self.e_model.insert(0, n)))
        self.e_year = self.field(card, "سال ساخت (شمسی مثل ۱۳۹۰ یا میلادی مثل ۲۰۱۱)", "year")
        self.e_km = self.field(card, "کارکرد خودرو (کیلومتر)", "km")
        self.e_value = self.field(card, "ارزش تقریبی خودرو به میلیون تومان (اختیاری؛ برای مقایسه با هزینه‌ی تعمیر)",
                                  "value")

        cr = tk.Frame(card, bg=P["card"])
        cr.pack(fill="x", pady=(10, 0))
        tk.Label(cr, text="رنگ بدنه‌ی خودرو در نقشه:", font=F_BODY_B, fg=P["sub"],
                 bg=P["card"]).pack(side="right")
        self.swatches = {}
        for cname, hexc in BODY_COLORS:
            sw = tk.Label(cr, bg=hexc, width=3, height=1, cursor="hand2",
                          highlightthickness=3, highlightbackground=P["card"])
            sw.pack(side="right", padx=4)
            sw.bind("<Button-1>", lambda ev, h=hexc: self.pick_color(h))
            self.swatches[hexc] = sw
        self.pick_color(self.body_color)

        self.err_label = tk.Label(card, text="", font=F_BODY_B, fg=P["bad"], bg=P["card"],
                                  anchor="e")
        self.err_label.pack(fill="x", pady=(6, 0))
        RButton(card, "ادامه", self.start_diagnosis, P["accent"], width=220,
                height=46).pack(pady=(6, 0))
        self.e_model.focus_set()

    def pick_color(self, hexc):
        self.body_color = hexc
        for h, sw in self.swatches.items():
            try:
                sw.config(highlightbackground=self.P["accent2"] if h == hexc else self.P["card"])
            except tk.TclError:
                pass

    def start_diagnosis(self):
        name = self.e_model.get().strip()
        year = parse_int(self.e_year.get())
        km = parse_int(self.e_km.get())
        raw_val = self.e_value.get().strip()
        val = parse_int(raw_val) if raw_val else None
        err = None
        if not name:
            err = "مدل خودرو را وارد کنید."
        elif year is None or not (1300 <= year <= CURRENT_JALALI_YEAR
                                  or 1900 <= year <= CURRENT_GREGORIAN_YEAR):
            err = "سال ساخت معتبر نیست (مثلاً ۱۳۹۰ یا ۲۰۱۱)."
        elif km is None:
            err = "کارکرد را به‌صورت عدد وارد کنید."
        elif raw_val and val is None:
            err = "ارزش خودرو را فقط با عدد (میلیون تومان) وارد کنید یا خالی بگذارید."
        if err:
            self.err_label.config(text="⚠  " + err)
            return

        title, info = find_car(name)
        self.car_title = title if info else name
        self.car_info = info
        self.mult = CAR_MULT.get(title, DEFAULT_MULT) if info else DEFAULT_MULT
        self.car_value = val
        self.age = max((CURRENT_JALALI_YEAR if year < 1500 else CURRENT_GREGORIAN_YEAR) - year, 0)
        self.km = km
        self.facts = {"high_mileage": km >= 200000, "old_car": self.age >= 15}
        self.save_form()
        self.go("show_cats")

    # ---------- مرحله ۲: انتخاب نوع مشکل ----------
    def show_cats(self):
        P = self.P
        tk.Label(self.content, text="مشکل اصلی خودرو در کدام بخش است؟", font=F_H2,
                 fg=P["text"], bg=P["bg"]).pack(pady=(14, 4))
        tk.Label(self.content, text="با انتخاب بخش، فقط سؤال‌های مرتبط پرسیده می‌شود.",
                 font=F_BODY, fg=P["sub"], bg=P["bg"]).pack(pady=(0, 10))
        grid = tk.Frame(self.content, bg=P["bg"])
        grid.pack()
        for i, (key, icon, title, desc) in enumerate(CATEGORIES):
            t = Tile(grid, icon, title, desc, lambda k=key: self.choose_category({k}), P)
            t.grid(row=i // 3, column=2 - (i % 3), padx=9, pady=6)
        RButton(self.content, "🔍  بررسی کامل (همه‌ی بخش‌ها)",
                lambda: self.choose_category({"all"}), P["accent2"], "#06222b",
                width=420, height=52).pack(pady=(16, 8))
        self.link(self.content, "بازگشت و ویرایش مشخصات",
                  lambda: self.go("show_start")).pack(pady=6)

    def choose_category(self, cats):
        self.categories = set(cats)
        self.answers, self.history = {}, []
        self.last_progress = 0.0
        self.next_step()

    # ---------- مرحله ۳: پرسش ----------
    def next_step(self):
        sym, fired, remaining, pending = evaluate(RULES, self.facts, self.answers,
                                                  self.categories)
        if sym is None:
            self.go("show_result", fired)
        else:
            self.go("show_question", sym, remaining, pending)

    def zone_states(self):
        """رنگ هر بخش بر اساس پاسخ‌های تاکنون: سبز = سالم، زرد = مشکوک."""
        st = {}
        for sym, val in self.answers.items():
            bad = (not val) if sym in INVERTED else val
            for z in SYMPTOM_ZONES.get(sym, []):
                if bad:
                    st[z] = COLOR_SUSPECT
                elif z not in st:
                    st[z] = COLOR_OK
        return st

    def show_question(self, symptom, remaining, pending):
        P = self.P
        self.cur_symptom = symptom
        wrap = tk.Frame(self.content, bg=P["bg"])
        wrap.pack(expand=True)
        card = self.card(wrap, 24)
        card.pack()

        # --- ستون چپ: ماشین دوبعدی رنگی ---
        left = tk.Frame(card, bg=P["card"])
        left.pack(side="left", padx=(0, 22))
        zones = SYMPTOM_ZONES.get(symptom, [])
        car = CarView(left, 210, 330, P, self.body_color, 1.4,
                      states=self.zone_states(), pulse=zones)
        car.pack()
        car.start_pulse()
        names = " + ".join(ZONES[z][0] for z in zones)
        tk.Label(left, text=f"بخش در حال بررسی:\n{names}", font=F_SMALL_B, fg=P["accent2"],
                 bg=P["card"], justify="center").pack(pady=(6, 4))
        legend(left, P, [(COLOR_OK, "سالم (پاسخ خیر)"), (COLOR_SUSPECT, "مشکوک (پاسخ بله)"),
                         (CarView.PULSE[0], "در حال بررسی"), (COLOR_NEUTRAL, "بررسی نشده")],
               vertical=True, bg=P["card"]).pack()

        # --- ستون راست: سؤال ---
        right = tk.Frame(card, bg=P["card"])
        right.pack(side="right", fill="both", expand=True)
        top = tk.Frame(right, bg=P["card"])
        top.pack(fill="x")
        chip(top, f"سؤال {fa(len(self.history) + 1)}", P["accent"]).pack(side="right")
        chip(top, f"فرضیه‌های در حال بررسی: {fa(pending)}", P["card2"],
             P["accent2"]).pack(side="left")

        asked = len(self.history)
        target = asked / (asked + remaining) if remaining else 1.0
        bar = ProgressBar(right, 470, 12, P["card2"], P["accent"])
        bar.pack(pady=(18, 4))
        bar.value = self.last_progress
        bar.set(target)
        self.last_progress = target
        tk.Label(right, text=f"{fa(int(target * 100))}٪ پیشرفت (تخمینی)", font=F_SMALL,
                 fg=P["sub"], bg=P["card"], anchor="e").pack(fill="x")

        tk.Label(right, text=SYMPTOMS[symptom][0], font=F_Q, fg=P["text"], bg=P["card"],
                 wraplength=460, justify="center").pack(pady=(30, 32))

        row = tk.Frame(right, bg=P["card"])
        row.pack()
        RButton(row, "✔   بله", lambda: self.answer(True), P["good"], "#04251a",
                width=210, height=58, font=(FONT, 14, "bold"), radius=18).pack(side="right", padx=8)
        RButton(row, "✘   خیر", lambda: self.answer(False), P["bad"], "#2a0707",
                width=210, height=58, font=(FONT, 14, "bold"), radius=18).pack(side="right", padx=8)

        tk.Label(right, text="میانبر صفحه‌کلید:  Y = بله ،  N = خیر", font=F_SMALL,
                 fg=P["sub"], bg=P["card"]).pack(pady=(20, 0))
        self.link(right, "بازگشت به سؤال قبلی", self.go_back, P["card"]).pack(pady=(10, 0))

    def answer(self, value):
        if self.cur_symptom is None:
            return
        self.answers[self.cur_symptom] = value
        self.history.append(self.cur_symptom)
        self.cur_symptom = None
        self.next_step()

    def go_back(self):
        if not self.history:
            self.go("show_cats")
            return
        last = self.history.pop()
        self.answers.pop(last, None)
        self.last_progress = max(0.0, self.last_progress - 0.1)
        self.next_step()

    # ---------- مرحله ۴: نتیجه ----------
    def show_result(self, fired):
        P = self.P
        items = []
        for rule in fired:
            conf, notes = score_rule(rule, self.facts, self.car_info)
            items.append({"rule": rule, "conf": conf, "notes": notes})
        items.sort(key=lambda it: (SEV_RANK[it["rule"]["sev"]], it["conf"]), reverse=True)
        health = compute_health(items)
        plan = build_plan(items, self.mult)
        self.last_items, self.last_health, self.last_plan = items, health, plan
        sev_color = SEV_COLOR

        bar = tk.Frame(self.content, bg=P["bg"])
        bar.pack(side="bottom", fill="x", pady=(12, 0))
        RButton(bar, "عیب‌یابی جدید", lambda: self.go("show_start"), P["accent"],
                width=170, height=44).pack(side="right", padx=6)
        RButton(bar, "💾  ذخیره‌ی گزارش", self.save_report, P["accent2"], "#06222b",
                width=170, height=44).pack(side="right", padx=6)
        RButton(bar, "ویرایش پاسخ‌ها", lambda: self.go("show_cats"), P["card2"], P["text"],
                width=150, height=44).pack(side="right", padx=6)
        RButton(bar, "خروج", self.destroy, P["card2"], P["sub"], width=90,
                height=44).pack(side="left", padx=6)

        sf = ScrollFrame(self.content, P["bg"])
        sf.pack(fill="both", expand=True)
        self.scroll_canvas = sf.canvas
        inner = sf.inner

        # --- کارت خلاصه ---
        summary = self.card(inner, 22)
        summary.pack(fill="x", pady=(2, 12), padx=(0, 10))
        row = tk.Frame(summary, bg=P["card"])
        row.pack(fill="x")
        gauge = Gauge(row, 178, P)
        gauge.pack(side="left", padx=(6, 18))
        info = tk.Frame(row, bg=P["card"])
        info.pack(side="right", fill="both", expand=True)
        tk.Label(info, text="نتیجه‌ی عیب‌یابی", font=F_H2, fg=P["text"], bg=P["card"],
                 anchor="e").pack(fill="x")
        tk.Label(info, text=f"{self.car_title}  •  {fa(self.age)} ساله  •  {fa_num(self.km)} کیلومتر",
                 font=F_BODY, fg=P["sub"], bg=P["card"], anchor="e").pack(fill="x", pady=(4, 10))
        counts = {s: sum(1 for it in items if it["rule"]["sev"] == s) for s in SEV_LABEL}
        crow = tk.Frame(info, bg=P["card"])
        crow.pack(fill="x")
        for s in ("low", "medium", "high", "critical"):
            if counts[s]:
                chip(crow, f"{fa(counts[s])} مورد {SEV_LABEL[s]}", sev_color[s],
                     SEV_FG[s]).pack(side="left", padx=3)
        chip(crow, f"{fa(len(items))} تشخیص", P["card2"], P["text"]).pack(side="right", padx=3)
        tk.Label(info, text="امتیاز سلامت تخمینی خودرو بر اساس شدت و اطمینان تشخیص‌ها محاسبه شده است.",
                 font=F_SMALL, fg=P["sub"], bg=P["card"], anchor="e", wraplength=560,
                 justify="right").pack(fill="x", pady=(10, 0))
        color = P["good"] if health >= 75 else (P["warn"] if health >= 45 else P["bad"])
        gauge.set(health, color)

        # --- هشدار بحرانی ---
        crit = [it for it in items if it["rule"]["sev"] == "critical"]
        if crit:
            alert = tk.Frame(inner, bg=P["bad"], padx=18, pady=14)
            alert.pack(fill="x", pady=(0, 12), padx=(0, 10))
            tk.Label(alert, text="⚠  هشدار ایمنی: موارد بحرانی پیدا شد. تا بررسی توسط تعمیرکار "
                                 "از رانندگی (به‌ویژه مسافت طولانی) خودداری کنید.",
                     font=F_BODY_B, fg="#ffffff", bg=P["bad"], wraplength=800,
                     justify="right", anchor="e").pack(fill="x")

        # --- نقشه‌ی رنگی، هزینه و برنامه‌ی تعمیر ---
        self.result_map(inner, items, plan)
        if items:
            self.result_cost(inner, items, plan)
            self.result_roadmap(inner, items, plan)

        # --- کارت تشخیص‌ها ---
        if not items:
            c = self.card(inner, 22)
            c.pack(fill="x", pady=(0, 12), padx=(0, 10))
            tk.Label(c, text="با پاسخ‌های شما هیچ قانونی فعال نشد.", font=F_H3, fg=P["text"],
                     bg=P["card"], anchor="e").pack(fill="x")
            tk.Label(c, text="این یعنی در بخش بررسی‌شده نشانه‌ی مشخصی پیدا نشد. می‌توانید «بررسی "
                             "کامل» را امتحان کنید یا خودرو را به یک مرکز دیاگ ببرید.",
                     font=F_BODY, fg=P["sub"], bg=P["card"], wraplength=780, justify="right",
                     anchor="e").pack(fill="x", pady=(8, 0))

        for idx, it in enumerate(items, 1):
            rule, conf = it["rule"], it["conf"]
            outer = tk.Frame(inner, bg=P["card"], highlightbackground=P["border"],
                             highlightthickness=1)
            outer.pack(fill="x", pady=(0, 12), padx=(0, 10))
            tk.Frame(outer, bg=sev_color[rule["sev"]], width=8).pack(side="right", fill="y")
            body = tk.Frame(outer, bg=P["card"], padx=18, pady=14)
            body.pack(side="right", fill="both", expand=True)

            chips = tk.Frame(body, bg=P["card"])
            chips.pack(fill="x")
            chip(chips, f"شدت: {SEV_LABEL[rule['sev']]}", sev_color[rule["sev"]],
                 SEV_FG[rule["sev"]]).pack(side="right", padx=3)
            chip(chips, f"هزینه: {price_range(it['lo'], it['hi'])}", P["card2"],
                 P["text"]).pack(side="right", padx=3)
            chip(chips, f"≈ {fa(int(round(it['hours'])))} ساعت کار", P["card2"],
                 P["sub"]).pack(side="right", padx=3)
            if self.car_info and rule["tag"] in self.car_info["tags"]:
                chip(chips, "رایج در این مدل", P["card2"], P["accent2"]).pack(side="right", padx=3)

            tk.Label(body, text=f"{fa(idx)}) {rule['then']}", font=F_H3, fg=P["text"],
                     bg=P["card"], wraplength=760, justify="right", anchor="e").pack(fill="x", pady=(10, 8))

            crow2 = tk.Frame(body, bg=P["card"])
            crow2.pack(fill="x")
            tk.Label(crow2, text="اطمینان", font=F_SMALL_B, fg=P["sub"], bg=P["card"]).pack(side="right")
            pb = ProgressBar(crow2, 360, 12, P["card2"], sev_color[rule["sev"]])
            pb.pack(side="right", padx=10)
            tk.Label(crow2, text=f"{fa(int(round(conf * 100)))}٪", font=F_BODY_B, fg=P["text"],
                     bg=P["card"]).pack(side="right")
            pb.set(conf)

            tk.Label(body, text=f"🔧  راه‌حل پیشنهادی: {rule['advice']}", font=F_BODY, fg=P["good"],
                     bg=P["card"], wraplength=760, justify="right", anchor="e").pack(fill="x", pady=(10, 4))

            why = tk.Frame(body, bg=P["card2"], padx=14, pady=10)
            for line in evidence(rule):
                tk.Label(why, text=f"✔  {line}", font=F_BODY, fg=P["text"], bg=P["card2"],
                         anchor="e", justify="right").pack(fill="x")
            for note in it["notes"]:
                tk.Label(why, text=note, font=F_SMALL_B, fg=P["accent2"], bg=P["card2"],
                         anchor="e", justify="right").pack(fill="x", pady=(4, 0))
            tk.Label(why, text=f"قانون {rule['name']}", font=F_SMALL, fg=P["sub"], bg=P["card2"],
                     anchor="e").pack(fill="x", pady=(4, 0))

            toggle = tk.Label(body, text="▾  چرا این تشخیص داده شد؟", font=F_BODY_B,
                              fg=P["accent2"], bg=P["card"], cursor="hand2", anchor="e")
            toggle.pack(fill="x", pady=(4, 0))

            def flip(ev, w=why, t=toggle):
                if w.winfo_ismapped():
                    w.pack_forget()
                    t.config(text="▾  چرا این تشخیص داده شد؟")
                else:
                    w.pack(fill="x", pady=(6, 0))
                    t.config(text="▴  بستن توضیح")
            toggle.bind("<Button-1>", flip)

        # --- مشکلات رایج مدل ---
        issues = self.car_info["issues"] if self.car_info else GENERIC_ISSUES
        c = self.card(inner, 20)
        c.pack(fill="x", pady=(0, 12), padx=(0, 10))
        tk.Label(c, text="مشکلات رایج این مدل / نوع خودرو", font=F_H3, fg=P["text"],
                 bg=P["card"], anchor="e").pack(fill="x", pady=(0, 6))
        for text in issues:
            tk.Label(c, text=f"•  {text}", font=F_BODY, fg=P["sub"], bg=P["card"],
                     anchor="e", justify="right").pack(fill="x", pady=1)
        tk.Label(inner, text="این برنامه یک سیستم آموزشی مبتنی بر قانون است و جایگزین بازدید "
                             "تعمیرکار نیست. اطلاعات مدل‌ها عمومی و قطعی نیست.",
                 font=F_SMALL, fg=P["sub"], bg=P["bg"], wraplength=800, justify="right",
                 anchor="e").pack(fill="x", pady=(0, 14), padx=(0, 10))

    # ---------- بخش‌های جدید نتیجه ----------
    def result_map(self, inner, items, plan):
        """نقشه‌ی دوبعدی از بالا با رنگ شدت و قیمت روی هر بخش."""
        P = self.P
        c = self.card(inner, 20)
        c.pack(fill="x", pady=(0, 12), padx=(0, 10))
        tk.Label(c, text="🗺  نقشه‌ی رنگیِ تشخیص (نمای دوبعدی از بالا)", font=F_H3,
                 fg=P["text"], bg=P["card"], anchor="e").pack(fill="x")
        tk.Label(c, text="رنگ هر بخش نشان‌دهنده‌ی شدت مشکل و جعبه‌ها برآورد هزینه‌ی تعمیر آن بخش هستند.",
                 font=F_SMALL, fg=P["sub"], bg=P["card"], anchor="e").pack(fill="x", pady=(2, 6))
        states = self.zone_states()
        callouts, sides = [], {"L": 0, "R": 0}
        for z, d in plan["zones"].items():
            col = SEV_COLOR[d["sev"]]
            states[z] = col
            sides[ZONE_SIDE[z]] += 1
            callouts.append({"zone": z, "title": ZONES[z][0], "color": col,
                             "price": price_range(d["lo"], d["hi"]),
                             "sub": f"{fa(d['n'])} مورد  •  شدت {SEV_LABEL[d['sev']]}"})
            for it in d["items"]:
                for other in TAG_ZONES.get(it["rule"]["tag"], [])[1:]:
                    states[other] = col
        scale = 2.0
        H = max(int(CAR_L * scale) + 40, max(sides.values()) * 66 + 16)
        CarView(c, 800, H, P, self.body_color, scale, states=states,
                callouts=callouts).pack(pady=6)
        legend(c, P, [(COLOR_NEUTRAL, "بررسی نشده"), (SEV_COLOR["critical"], "بحرانی"),
                      (SEV_COLOR["high"], "مهم"), (SEV_COLOR["medium"], "متوسط / مشکوک"),
                      (SEV_COLOR["low"], "جزئی"), (COLOR_OK, "بررسی‌شده و سالم")],
               bg=P["card"]).pack(fill="x")

    def result_cost(self, inner, items, plan):
        """برآورد کل هزینه، زمان، حجم کار، وضعیت رانندگی و مقایسه با ارزش خودرو."""
        P = self.P
        c = self.card(inner, 20)
        c.pack(fill="x", pady=(0, 12), padx=(0, 10))
        tk.Label(c, text="💰  برآورد هزینه و حجم کار لازم", font=F_H3, fg=P["text"],
                 bg=P["card"], anchor="e").pack(fill="x")
        row = tk.Frame(c, bg=P["card"])
        row.pack(fill="x", pady=(12, 8))

        def tile(title, value, color, sub=""):
            t = tk.Frame(row, bg=P["card2"], padx=14, pady=10)
            t.pack(side="right", fill="both", expand=True, padx=4)
            tk.Label(t, text=title, font=F_SMALL_B, fg=P["sub"], bg=P["card2"],
                     anchor="e").pack(fill="x")
            tk.Label(t, text=value, font=F_H3, fg=color, bg=P["card2"], anchor="e",
                     wraplength=250, justify="right").pack(fill="x", pady=(4, 0))
            if sub:
                tk.Label(t, text=sub, font=F_SMALL, fg=P["sub"], bg=P["card2"], anchor="e",
                         wraplength=250, justify="right").pack(fill="x", pady=(2, 0))

        dcolor = COLOR_OK if plan["drive"][1] == "ok" else SEV_COLOR[plan["drive"][1]]
        tile("برآورد کل هزینه", price_range(plan["lo"], plan["hi"]), P["accent2"],
             "قطعه + اجرت، تخمینی")
        tile("زمان کار تعمیرکار", f"حدود {fa(int(round(plan['hours'])))} ساعت", P["text"],
             f"≈ {fa(plan['days'])} روز کاری (بدون انتظار قطعه)")
        tile("وضعیت رانندگی", plan["drive"][0], dcolor)

        lab = tk.Frame(c, bg=P["card"])
        lab.pack(fill="x", pady=(8, 2))
        tk.Label(lab, text=f"حجم کار لازم: {plan['work_label']}", font=F_BODY_B, fg=P["text"],
                 bg=P["card"]).pack(side="right")
        pb = ProgressBar(c, 700, 12, P["card2"],
                         COLOR_OK if plan["workload"] < 0.2 else
                         SEV_COLOR["medium"] if plan["workload"] < 0.5 else
                         SEV_COLOR["high"] if plan["workload"] < 0.75 else SEV_COLOR["critical"])
        pb.pack(anchor="e", pady=(2, 6))
        pb.set(max(plan["workload"], 0.04))

        verdict = resale_verdict(plan["mid"], self.car_value)
        if verdict:
            pct, text, color = verdict
            v = tk.Frame(c, bg=P["card2"], padx=14, pady=10)
            v.pack(fill="x", pady=(6, 4))
            tk.Label(v, text=f"⚖  هزینه‌ی تعمیر ≈ {fa(pct)}٪ ارزش خودرو  —  {text}",
                     font=F_BODY_B, fg=color, bg=P["card2"], anchor="e", wraplength=800,
                     justify="right").pack(fill="x")

        tk.Label(c, text="سهم هزینه‌ی هر بخش", font=F_BODY_B, fg=P["sub"], bg=P["card"],
                 anchor="e").pack(fill="x", pady=(12, 4))
        total = max(plan["mid"], 1)
        for z, d in sorted(plan["zones"].items(), key=lambda kv: -(kv[1]["lo"] + kv[1]["hi"])):
            r = tk.Frame(c, bg=P["card"])
            r.pack(fill="x", pady=2)
            tk.Label(r, text=ZONES[z][0], font=F_SMALL_B, fg=P["text"], bg=P["card"],
                     width=18, anchor="e").pack(side="right")
            b = ProgressBar(r, 300, 10, P["card2"], SEV_COLOR[d["sev"]])
            b.pack(side="right", padx=8)
            b.set(max(((d["lo"] + d["hi"]) / 2) / total, 0.03))
            tk.Label(r, text=price_range(d["lo"], d["hi"]), font=F_SMALL, fg=P["sub"],
                     bg=P["card"]).pack(side="right")

    def result_roadmap(self, inner, items, plan):
        """برنامه‌ی پیشنهادی تعمیر به ترتیب اولویت + نکات."""
        P = self.P
        c = self.card(inner, 20)
        c.pack(fill="x", pady=(0, 12), padx=(0, 10))
        tk.Label(c, text="🧭  برنامه‌ی پیشنهادی تعمیر (به ترتیب اولویت)", font=F_H3,
                 fg=P["text"], bg=P["card"], anchor="e").pack(fill="x", pady=(0, 6))
        n = 0
        for title, sev, group in plan["steps"]:
            h = tk.Frame(c, bg=P["card"])
            h.pack(fill="x", pady=(8, 2))
            chip(h, f"{title}  •  شدت {SEV_LABEL[sev]}", SEV_COLOR[sev], SEV_FG[sev]).pack(side="right")
            for it in group:
                n += 1
                r = it["rule"]
                tk.Label(c, text=f"{fa(n)}) {r['then']}   ←   {price_range(it['lo'], it['hi'])}",
                         font=F_BODY, fg=P["text"], bg=P["card"], anchor="e", justify="right",
                         wraplength=780).pack(fill="x", pady=1)
        tips = []
        if len(items) >= 3:
            tips.append("اگر چند تعمیر را هم‌زمان انجام دهید، اجرتِ باز و بسته کردن مشترک کمتر می‌شود "
                        "(صرفه‌جویی تقریبی ۵ تا ۱۰٪ اجرت).")
        if self.facts.get("high_mileage"):
            tips.append("کارکرد بالا است؛ بهتر است هم‌زمان سرویس کامل (روغن، فیلترها، تسمه‌ها) را هم انجام دهید.")
        if self.car_info and any(it["rule"]["tag"] in self.car_info["tags"] for it in items):
            tips.append("برخی از این خرابی‌ها از مشکلات رایج همین مدل هستند؛ از تعمیرکار متخصص همین مدل کمک بگیرید.")
        tips.append("قبل از تعمیر از دست‌کم دو تعمیرکار قیمت بگیرید؛ مبلغ‌ها تخمین آموزشی‌اند "
                    "(ضریب قیمت‌ها در PRICE_SCALE قابل تنظیم است).")
        tk.Label(c, text="نکات هوشمند", font=F_BODY_B, fg=P["accent2"], bg=P["card"],
                 anchor="e").pack(fill="x", pady=(14, 4))
        for t in tips:
            tk.Label(c, text=f"💡  {t}", font=F_SMALL, fg=P["sub"], bg=P["card"], anchor="e",
                     justify="right", wraplength=780).pack(fill="x", pady=1)

    # ---------- گزارش ----------
    def build_report(self):
        lines = ["گزارش عیب‌یابی خودرو - AutoDoc", "=" * 48,
                 f"تاریخ: {datetime.date.today().isoformat()}",
                 f"خودرو: {self.car_title} | سن: {self.age} سال | کارکرد: {self.km:,} کیلومتر",
                 f"امتیاز سلامت تخمینی: {self.last_health} از 100", "-" * 48]
        if not self.last_items:
            lines.append("هیچ قانونی فعال نشد؛ نشانه‌ی مشخصی پیدا نشد.")
        for i, it in enumerate(self.last_items, 1):
            r = it["rule"]
            lines += [f"{i}) {r['then']}",
                      f"   شدت: {SEV_LABEL[r['sev']]} | اطمینان: {int(round(it['conf'] * 100))}% | "
                      f"هزینه: {price_range(it['lo'], it['hi'])} | کار: {int(round(it['hours']))} ساعت",
                      f"   راه‌حل: {r['advice']}",
                      "   دلایل: " + " ، ".join(evidence(r)), ""]
        plan = self.last_plan
        if plan and self.last_items:
            lines += ["-" * 48, "برآورد کلی:",
                      f" - هزینه‌ی کل (تخمینی): {price_range(plan['lo'], plan['hi'])}",
                      f" - زمان کار: حدود {int(round(plan['hours']))} ساعت ({plan['days']} روز کاری)",
                      f" - حجم کار: {plan['work_label']}",
                      f" - وضعیت رانندگی: {plan['drive'][0]}"]
            verdict = resale_verdict(plan["mid"], self.car_value)
            if verdict:
                lines.append(f" - نسبت هزینه به ارزش خودرو: {verdict[0]}٪ ({verdict[1]})")
            lines += ["", "هزینه‌ی هر بخش:"]
            for z, d in plan["zones"].items():
                lines.append(f" - {ZONES[z][0]}: {price_range(d['lo'], d['hi'])}")
            lines += ["", "برنامه‌ی تعمیر:"]
            for title, sev, group in plan["steps"]:
                for it in group:
                    lines.append(f" - [{title}] {it['rule']['then']}")
        issues = self.car_info["issues"] if self.car_info else GENERIC_ISSUES
        lines += ["-" * 48, "مشکلات رایج این مدل (اطلاعات عمومی):"] + [f" - {x}" for x in issues]
        return "\n".join(lines)

    def save_report(self):
        path = filedialog.asksaveasfilename(
            title="ذخیره‌ی گزارش", defaultextension=".txt", initialfile="car_report.txt",
            filetypes=[("Text file", "*.txt")])
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8-sig") as f:
                f.write(self.build_report())
            messagebox.showinfo("ذخیره شد", "گزارش با موفقیت ذخیره شد.")
        except OSError as exc:
            messagebox.showerror("خطا", f"ذخیره‌ی فایل ممکن نشد:\n{exc}")


def main():
    App().mainloop()


if __name__ == "__main__":
    main()