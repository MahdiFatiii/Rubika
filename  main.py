from rubka import Robot
from rubka.context import Message
from rubka.keypad import ChatKeypadBuilder
import json, os, asyncio, threading
from datetime import datetime, timedelta

# ===============================
# 🔧 حلقه asyncio در پس‌زمینه
# ===============================
loop = asyncio.new_event_loop()

def run_loop_forever():
    asyncio.set_event_loop(loop)
    loop.run_forever()

threading.Thread(target=run_loop_forever, daemon=True).start()

# ===============================
# ⚙️ تنظیمات پایه
# ===============================
bot = Robot("BCJFB0WEGZCOBHWSBFGKLJELISWWWHGCDNBKDBXBMLUBYCVWRBNFUJZPQESZWNPI")
CREATOR_GUID = "b0HIC2x0LdP039f9a95a00aad652417d"

BASE_DIR =os.getcwd()
USERS_FILE = os.path.join(BASE_DIR, "users.json")
MOVIES_FILE = os.path.join(BASE_DIR, "movies.json")
SERIES_FILE = os.path.join(BASE_DIR, "series.json")
HORROR_FILE = os.path.join(BASE_DIR, "horror.json")
STATS_FILE = os.path.join(BASE_DIR, "stats.json")
FORCE_JOIN_FILE = os.path.join(BASE_DIR, "force_join.json")
VERIFIED_USERS_FILE = os.path.join(BASE_DIR, "verified_users.json")

# ===============================
# 🔐 سیستم جوین اجباری - نسخه ساده شده
# ===============================
def load_force_join_settings():
    """بارگذاری تنظیمات جوین اجباری"""
    try:
        if os.path.exists(FORCE_JOIN_FILE):
            with open(FORCE_JOIN_FILE, "r", encoding="utf-8") as f:
                settings = json.load(f)
                # اطمینان از وجود تمام کلیدهای لازم
                default_settings = {
                    "enabled": False,
                    "channels": [],
                    "message": "📢 برای استفاده از ربات، لطفاً در کانال‌های زیر عضو شوید:",
                    "join_button": "✅ عضویت کردم",
                    "check_button": "🔍 بررسی عضویت"
                }
                for key, value in default_settings.items():
                    if key not in settings:
                        settings[key] = value
                return settings
    except:
        pass
    
    # تنظیمات پیش‌فرض
    default_settings = {
        "enabled": False,
        "channels": [],
        "message": "📢 برای استفاده از ربات، لطفاً در کانال‌های زیر عضو شوید:",
        "join_button": "✅ عضویت کردم",
        "check_button": "🔍 بررسی عضویت"
    }
    save_force_join_settings(default_settings)
    return default_settings

def save_force_join_settings(settings):
    """ذخیره تنظیمات جوین اجباری"""
    with open(FORCE_JOIN_FILE, "w", encoding="utf-8") as f:
        json.dump(settings, f, ensure_ascii=False, indent=2)

def load_verified_users():
    """بارگذاری لیست کاربران تأیید شده"""
    try:
        if os.path.exists(VERIFIED_USERS_FILE):
            with open(VERIFIED_USERS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
    except:
        pass
    return []

def save_verified_users(verified_users):
    """ذخیره لیست کاربران تأیید شده"""
    with open(VERIFIED_USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(verified_users, f, ensure_ascii=False, indent=2)

def is_user_verified(user_id):
    """بررسی اینکه کاربر قبلاً تأیید شده است"""
    verified_users = load_verified_users()
    return str(user_id) in verified_users

def verify_user(user_id):
    """افزودن کاربر به لیست تأیید شده"""
    verified_users = load_verified_users()
    if str(user_id) not in verified_users:
        verified_users.append(str(user_id))
        save_verified_users(verified_users)
    return True

def add_force_join_channel(channel_username):
    """افزودن کانال به لیست جوین اجباری"""
    settings = load_force_join_settings()
    if channel_username not in settings["channels"]:
        settings["channels"].append(channel_username)
        save_force_join_settings(settings)
    return settings

def remove_force_join_channel(channel_username):
    """حذف کانال از لیست جوین اجباری"""
    settings = load_force_join_settings()
    if channel_username in settings["channels"]:
        settings["channels"].remove(channel_username)
        save_force_join_settings(settings)
    return settings

def create_force_join_keypad():
    """ایجاد کیبورد جوین اجباری"""
    settings = load_force_join_settings()
    keypad = ChatKeypadBuilder()
    
    # اضافه کردن دکمه‌های کانال‌ها
    for channel in settings["channels"]:
        keypad.row(ChatKeypadBuilder().button(f"📢 {channel}", f"عضویت_{channel}"))
    
    # دکمه‌های عضویت و بررسی
    keypad.row(
        ChatKeypadBuilder().button(settings["join_button"], "بررسی_عضویت"),
        ChatKeypadBuilder().button(settings["check_button"], "تایید_عضویت")
    )
    
    return keypad.build()

def show_force_join_message(message: Message):
    """نمایش پیام جوین اجباری"""
    settings = load_force_join_settings()
    
    if not settings["enabled"] or not settings["channels"]:
        return False
    
    channels_list = "\n".join([f"• @{channel}" for channel in settings["channels"]])
    
    full_message = f"{settings['message']}\n\n{channels_list}\n\n⚠️ پس از عضویت، روی دکمه '🔍 بررسی عضویت' کلیک کنید."
    
    message.reply_keypad(
        full_message,
        keypad=create_force_join_keypad()
    )
    return True

def force_join_admin_panel(message: Message):
    """پنل مدیریت جوین اجباری"""
    settings = load_force_join_settings()
    
    status = "✅ فعال" if settings["enabled"] else "❌ غیرفعال"
    channels_count = len(settings["channels"])
    
    admin_keypad = (
        ChatKeypadBuilder()
        .row(
            ChatKeypadBuilder().button("✅ فعال کردن", "فعال_جوین"),
            ChatKeypadBuilder().button("❌ غیرفعال کردن", "غیرفعال_جوین")
        )
        .row(
            ChatKeypadBuilder().button("📢 افزودن کانال", "افزودن_کانال"),
            ChatKeypadBuilder().button("🗑️ حذف کانال", "حذف_کانال")
        )
        .row(ChatKeypadBuilder().button("📊 وضعیت فعلی", "وضعیت_جوین"))
        .row(ChatKeypadBuilder().button("🔙 بازگشت", "بازگشت_مدیریت"))
        .build()
    )
    
    status_message = f"""🔐 **پنل مدیریت جوین اجباری**

📊 وضعیت: {status}
📢 تعداد کانال‌ها: {channels_count}"""

    message.reply_keypad(status_message, keypad=admin_keypad)

# ===============================
# 🧱 فایل‌ها
# ===============================
def ensure_files_exist():
    """اطمینان از وجود فایل‌های لازم"""
    for path, default_content in {
        MOVIES_FILE: "{}",
        SERIES_FILE: "{}",
        USERS_FILE: "[]",
        HORROR_FILE: "{}",
        STATS_FILE: '{"users": {}, "downloads": [], "active_users": {}}',
        FORCE_JOIN_FILE: '{"enabled": false, "channels": [], "message": "📢 برای استفاده از ربات، لطفاً در کانال‌های زیر عضو شوید:", "join_button": "✅ عضویت کردم", "check_button": "🔍 بررسی عضویت"}',
        VERIFIED_USERS_FILE: '[]'
    }.items():
        if not os.path.exists(path):
            with open(path, "w", encoding="utf-8") as f:
                f.write(default_content)

def load_json(file):
    """بارگذاری فایل JSON"""
    ensure_files_exist()
    try:
        with open(file, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"⚠️ خطا در خواندن {file}: {e}")
        return {} if file not in [USERS_FILE, VERIFIED_USERS_FILE] else []

def save_json(file, data):
    """ذخیره داده در فایل JSON"""
    with open(file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# ===============================
# 📧 سیستم ارسال همگانی
# ===============================
def get_all_users():
    """دریافت لیست تمام کاربران"""
    stats = load_json(STATS_FILE)
    return list(stats["users"].keys())

def send_broadcast_message_sync(bot, user_id, content, content_type="text"):
    """ارسال پیام به کاربر (نسخه سینک)"""
    try:
        if content_type == "text":
            result = bot.send_message(chat_id=user_id, text=content)
        elif content_type == "photo":
            result = bot.send_photo(chat_id=user_id, photo=content)
        elif content_type == "video":
            result = bot.send_video(chat_id=user_id, video=content)
        elif content_type == "document":
            result = bot.send_document(chat_id=user_id, document=content)
        print(f"✅ ارسال به {user_id} موفق بود")
        return True
    except Exception as e:
        print(f"⚠️ خطا در ارسال به کاربر {user_id}: {e}")
        return False

async def broadcast_handler(bot, message, content, content_type="text"):
    """مدیریت ارسال همگانی"""
    users = get_all_users()
    total_users = len(users)
    
    if total_users == 0:
        await bot.send_message(chat_id=message.chat_id, text="❌ هیچ کاربری برای ارسال همگانی وجود ندارد.")
        return
    
    successful = 0
    failed = 0
    
    # ارسال پیام شروع
    progress_msg = bot.send_message(
        chat_id=message.chat_id,
        text=f"📤 شروع ارسال همگانی...\n👥 تعداد کاربران: {total_users}\n✅ موفق: 0\n❌ ناموفق: 0\n📊 پیشرفت: 0/{total_users} (0%)"
    )
    
    for i, user_id in enumerate(users, 1):
        success = send_broadcast_message_sync(bot, user_id, content, content_type)
        
        if success:
            successful += 1
        else:
            failed += 1
        
        # بروزرسانی پیشرفت هر 5 کاربر
        if i % 5 == 0 or i == total_users:
            try:
                progress_text = f"📤 در حال ارسال همگانی...\n👥 تعداد کاربران: {total_users}\n✅ موفق: {successful}\n❌ ناموفق: {failed}\n📊 پیشرفت: {i}/{total_users} ({i/total_users*100:.1f}%)"
                bot.edit_message(
                    chat_id=message.chat_id,
                    message_id=progress_msg.message_id,
                    text=progress_text
                )
                print(f"🔄 پیشرفت: {i}/{total_users}")
            except Exception as e:
                print(f"⚠️ خطا در بروزرسانی پیشرفت: {e}")
        
        # تأخیر برای جلوگیری از محدودیت
        await asyncio.sleep(1)
    
    # گزارش نهایی
    report = f"""📊 **گزارش ارسال همگانی**

👥 کل کاربران: {total_users}
✅ ارسال موفق: {successful}
❌ ارسال ناموفق: {failed}
📈 نرخ موفقیت: {successful/max(total_users, 1)*100:.1f}%"""
    
    bot.send_message(chat_id=message.chat_id, text=report)
    print(f"✅ ارسال همگانی کامل شد: {successful}/{total_users} موفق")

def show_broadcast_panel(message: Message):
    """نمایش پنل ارسال همگانی"""
    broadcast_keypad = (
        ChatKeypadBuilder()
        .row(
            ChatKeypadBuilder().button("📝 متن همگانی", "همگانی_متن"),
            ChatKeypadBuilder().button("🖼️ عکس همگانی", "همگانی_عکس")
        )
        .row(
            ChatKeypadBuilder().button("🎥 ویدیو همگانی", "همگانی_ویدیو"),
            ChatKeypadBuilder().button("📎 فایل همگانی", "همگانی_فایل")
        )
        .row(ChatKeypadBuilder().button("📊 آمار کاربران", "آمار_کاربران"))
        .row(ChatKeypadBuilder().button("🔙 بازگشت", "بازگشت_مدیریت"))
        .build()
    )
    
    message.reply_keypad("📧 پنل ارسال همگانی:", keypad=broadcast_keypad)

def show_broadcast_stats(message: Message):
    """نمایش آمار کاربران برای ارسال همگانی"""
    users = get_all_users()
    total_users = len(users)
    
    if total_users == 0:
        message.reply("❌ هیچ کاربری در سیستم ثبت نشده است.")
        return
    
    # کاربران فعال در هفته گذشته
    stats = load_json(STATS_FILE)
    week_ago = (datetime.now() - timedelta(days=7)).date().isoformat()
    active_users = set()
    
    for date_str, user_list in stats["active_users"].items():
        if date_str >= week_ago:
            active_users.update(user_list)
    
    active_count = len(active_users)
    
    report = f"""📊 **آمار کاربران برای ارسال همگانی**

👥 کل کاربران ثبت شده: {total_users}
✅ کاربران فعال (هفته گذشته): {active_count}
📈 نرخ فعال: {active_count/max(total_users, 1)*100:.1f}%"""

    message.reply(report)

# ===============================
# 📊 سیستم آمار و گزارش‌گیری
# ===============================
def update_user_activity(user_id, username=None, first_name=None, last_name=None):
    """بررسی و بروزرسانی فعالیت کاربر"""
    stats = load_json(STATS_FILE)
    
    # اطمینان از ساختار صحیح فایل آمار
    if "users" not in stats:
        stats["users"] = {}
    if "active_users" not in stats:
        stats["active_users"] = {}
    
    # اطلاعات کاربر
    if str(user_id) not in stats["users"]:
        stats["users"][str(user_id)] = {
            "username": username,
            "first_name": first_name,
            "last_name": last_name,
            "first_seen": datetime.now().isoformat(),
            "last_seen": datetime.now().isoformat(),
            "download_count": 0
        }
    else:
        stats["users"][str(user_id)]["last_seen"] = datetime.now().isoformat()
        if username:
            stats["users"][str(user_id)]["username"] = username
        if first_name:
            stats["users"][str(user_id)]["first_name"] = first_name
        if last_name:
            stats["users"][str(user_id)]["last_name"] = last_name
    
    # کاربر فعال
    today = datetime.now().date().isoformat()
    if today not in stats["active_users"]:
        stats["active_users"][today] = []
    
    if str(user_id) not in stats["active_users"][today]:
        stats["active_users"][today].append(str(user_id))
    
    save_json(STATS_FILE, stats)

def record_download(user_id, content_type, content_name, part_name=None, quality=None):
    """ثبت دانلود کاربر"""
    stats = load_json(STATS_FILE)
    
    # اطمینان از وجود لیست دانلودها
    if "downloads" not in stats:
        stats["downloads"] = []
    
    download_record = {
        "user_id": str(user_id),
        "content_type": content_type,
        "content_name": content_name,
        "part_name": part_name,
        "quality": quality,
        "timestamp": datetime.now().isoformat()
    }
    
    stats["downloads"].append(download_record)
    
    # افزایش تعداد دانلود کاربر
    if str(user_id) in stats["users"]:
        stats["users"][str(user_id)]["download_count"] += 1
    
    save_json(STATS_FILE, stats)

def get_weekly_stats():
    """آمار هفته جاری"""
    stats = load_json(STATS_FILE)
    end_date = datetime.now()
    start_date = end_date - timedelta(days=7)
    
    weekly_downloads = 0
    weekly_users = set()
    
    for download in stats.get("downloads", []):
        download_date = datetime.fromisoformat(download["timestamp"])
        if start_date <= download_date <= end_date:
            weekly_downloads += 1
            weekly_users.add(download["user_id"])
    
    # کاربران فعال هفته
    active_weekly_users = set()
    for date_str, users in stats.get("active_users", {}).items():
        date = datetime.fromisoformat(date_str).date()
        if start_date.date() <= date <= end_date.date():
            active_weekly_users.update(users)
    
    return {
        "downloads": weekly_downloads,
        "unique_users": len(weekly_users),
        "active_users": len(active_weekly_users)
    }

def get_monthly_stats():
    """آمار ماه جاری"""
    stats = load_json(STATS_FILE)
    now = datetime.now()
    start_date = datetime(now.year, now.month, 1)
    
    monthly_downloads = 0
    monthly_users = set()
    
    for download in stats.get("downloads", []):
        download_date = datetime.fromisoformat(download["timestamp"])
        if download_date >= start_date:
            monthly_downloads += 1
            monthly_users.add(download["user_id"])
    
    # کاربران فعال ماه
    active_monthly_users = set()
    for date_str, users in stats.get("active_users", {}).items():
        date = datetime.fromisoformat(date_str).date()
        if date >= start_date.date():
            active_monthly_users.update(users)
    
    return {
        "downloads": monthly_downloads,
        "unique_users": len(monthly_users),
        "active_users": len(active_monthly_users)
    }

def get_all_time_stats():
    """آمار کلی"""
    stats = load_json(STATS_FILE)
    
    total_users = len(stats.get("users", {}))
    total_downloads = len(stats.get("downloads", []))
    
    # کاربران فعال امروز
    today = datetime.now().date().isoformat()
    today_active = len(stats.get("active_users", {}).get(today, []))
    
    # کاربران فعال دیروز
    yesterday = (datetime.now() - timedelta(days=1)).date().isoformat()
    yesterday_active = len(stats.get("active_users", {}).get(yesterday, []))
    
    return {
        "total_users": total_users,
        "total_downloads": total_downloads,
        "today_active": today_active,
        "yesterday_active": yesterday_active
    }

def get_top_users(limit=10):
    """برترین کاربران بر اساس تعداد دانلود"""
    stats = load_json(STATS_FILE)
    
    users_list = []
    for user_id, user_data in stats.get("users", {}).items():
        users_list.append({
            "user_id": user_id,
            "username": user_data.get("username", "بدون نام"),
            "first_name": user_data.get("first_name", ""),
            "last_name": user_data.get("last_name", ""),
            "download_count": user_data.get("download_count", 0),
            "last_seen": user_data.get("last_seen", "")
        })
    
    # مرتب‌سازی بر اساس تعداد دانلود
    users_list.sort(key=lambda x: x["download_count"], reverse=True)
    return users_list[:limit]

def get_popular_content(limit=10):
    """پرطرفدارترین محتوا"""
    stats = load_json(STATS_FILE)
    
    content_count = {}
    
    for download in stats.get("downloads", []):
        content_key = f"{download['content_type']}_{download['content_name']}"
        if download.get('part_name'):
            content_key += f"_{download['part_name']}"
        
        if content_key not in content_count:
            content_count[content_key] = 0
        content_count[content_key] += 1
    
    # تبدیل به لیست و مرتب‌سازی
    content_list = [{"content": k, "downloads": v} for k, v in content_count.items()]
    content_list.sort(key=lambda x: x["downloads"], reverse=True)
    return content_list[:limit]

def show_stats_panel(message: Message):
    """نمایش پنل آمار"""
    stats_keypad = (
        ChatKeypadBuilder()
        .row(
            ChatKeypadBuilder().button("📊 آمار هفته", "آمار_هفته"),
            ChatKeypadBuilder().button("📈 آمار ماه", "آمار_ماه")
        )
        .row(
            ChatKeypadBuilder().button("🏆 آمار کلی", "آمار_کلی"),
            ChatKeypadBuilder().button("👥 کاربران برتر", "کاربران_برتر")
        )
        .row(
            ChatKeypadBuilder().button("🎬 محتوای پرطرفدار", "محتوای_پرطرفدار"),
            ChatKeypadBuilder().button("📋 کاربران اخیر", "کاربران_اخیر")
        )
        .row(ChatKeypadBuilder().button("🔙 بازگشت", "بازگشت_مدیریت"))
        .build()
    )
    
    message.reply_keypad("📊 پنل آمار و گزارش‌گیری:", keypad=stats_keypad)

def show_weekly_stats(message: Message):
    """نمایش آمار هفته"""
    stats = get_weekly_stats()
    
    report = f"""📊 **آمار هفته جاری**

📥 تعداد دانلود: {stats['downloads']}
👥 کاربران منحصربفرد: {stats['unique_users']}
✅ کاربران فعال: {stats['active_users']}"""
    
    message.reply(report)

def show_monthly_stats(message: Message):
    """نمایش آمار ماه"""
    stats = get_monthly_stats()
    
    report = f"""📈 **آمار ماه جاری**

📥 تعداد دانلود: {stats['downloads']}
👥 کاربران منحصربفرد: {stats['unique_users']}
✅ کاربران فعال: {stats['active_users']}"""
    
    message.reply(report)

def show_all_time_stats(message: Message):
    """نمایش آمار کلی"""
    stats = get_all_time_stats()
    
    report = f"""🏆 **آمار کلی ربات**

👥 کل کاربران: {stats['total_users']}
📥 کل دانلودها: {stats['total_downloads']}
✅ کاربران فعال امروز: {stats['today_active']}
📅 کاربران فعال دیروز: {stats['yesterday_active']}"""
    
    message.reply(report)

def show_top_users(message: Message):
    """نمایش کاربران برتر"""
    top_users = get_top_users(15)
    
    if not top_users:
        return message.reply("📭 هیچ کاربری یافت نشد.")
    
    report = "🏆 **برترین کاربران (بر اساس تعداد دانلود)**\n\n"
    
    for i, user in enumerate(top_users, 1):
        username = user['username']
        if user['first_name'] or user['last_name']:
            name = f"{user['first_name']} {user['last_name']}".strip()
            username = f"{name} (@{username})" if username != "بدون نام" else name
        
        report += f"{i}. {username}\n"
        report += f"   📥 {user['download_count']} دانلود\n"
        report += f"   ⏰ آخرین فعالیت: {datetime.fromisoformat(user['last_seen']).strftime('%Y-%m-%d %H:%M')}\n\n"
    
    message.reply(report)

def show_popular_content(message: Message):
    """نمایش محتوای پرطرفدار"""
    popular_content = get_popular_content(15)
    
    if not popular_content:
        return message.reply("📭 هیچ محتوایی یافت نشد.")
    
    report = "🎬 **پرطرفدارترین محتوا**\n\n"
    
    for i, content in enumerate(popular_content, 1):
        content_parts = content['content'].split('_')
        content_type = "فیلم" if content_parts[0] == "movie" else "سریال" if content_parts[0] == "series" else "فیلم ترسناک"
        content_name = content_parts[1]
        
        if len(content_parts) > 2:
            part_info = f" - قسمت {content_parts[2]}"
        else:
            part_info = ""
        
        report += f"{i}. {content_type} {content_name}{part_info}\n"
        report += f"   📥 {content['downloads']} دانلود\n\n"
    
    message.reply(report)

def show_recent_users(message: Message):
    """نمایش کاربران اخیر"""
    stats = load_json(STATS_FILE)
    
    # مرتب‌سازی کاربران بر اساس آخرین فعالیت
    users_list = []
    for user_id, user_data in stats.get("users", {}).items():
        users_list.append({
            "user_id": user_id,
            "username": user_data.get("username", "بدون نام"),
            "first_name": user_data.get("first_name", ""),
            "last_name": user_data.get("last_name", ""),
            "last_seen": user_data.get("last_seen", "")
        })
    
    users_list.sort(key=lambda x: x["last_seen"], reverse=True)
    recent_users = users_list[:15]
    
    if not recent_users:
        return message.reply("📭 هیچ کاربری یافت نشد.")
    
    report = "📋 **کاربران اخیر**\n\n"
    
    for i, user in enumerate(recent_users, 1):
        username = user['username']
        if user['first_name'] or user['last_name']:
            name = f"{user['first_name']} {user['last_name']}".strip()
            username = f"{name} (@{username})" if username != "بدون نام" else name
        
        last_seen = datetime.fromisoformat(user['last_seen']).strftime('%Y-%m-%d %H:%M')
        report += f"{i}. {username}\n"
        report += f"   ⏰ {last_seen}\n\n"
    
    message.reply(report)

# ===============================
# 🎛️ کیبوردها - نسخه فارسی شده
# ===============================
main_keypad = (
    ChatKeypadBuilder()
    .row(
        ChatKeypadBuilder().button("🎬 فیلم‌ها", "📺کارتون"),
        ChatKeypadBuilder().button("📺 سریال‌ها", "🎥 سریال")
    )
    .row(
        ChatKeypadBuilder().button("👻 فیلم ترسناک", "🎭 سینمایی"),
        ChatKeypadBuilder().button("📞 👨🏻‍💻 پشتیبانی", "👨🏻‍💻 پشتیبانی")
    )
    .build()
)

admin_keypad = (
    ChatKeypadBuilder()
    .row(
        ChatKeypadBuilder().button("🎬 افزودن فیلم", "افزودن_فیلم"),
        ChatKeypadBuilder().button("📺 افزودن سریال", "افزودن_سریال"),
        ChatKeypadBuilder().button("👻 افزودن ترسناک", "افزودن_ترسناک")
    )
    .row(
        ChatKeypadBuilder().button("🗑️ حذف فیلم", "حذف_فیلم"),
        ChatKeypadBuilder().button("🗑️ حذف سریال", "حذف_سریال"),
        ChatKeypadBuilder().button("🗑️ حذف ترسناک", "حذف_ترسناک")
    )
    .row(
        ChatKeypadBuilder().button("📊 آمار و گزارش", "آمار_مدیریت"),
        ChatKeypadBuilder().button("📧 ارسال همگانی", "ارسال_همگانی")
    )
    .row(
        ChatKeypadBuilder().button("🔐 جوین اجباری", "مدیریت_جوین")
    )
    .row(ChatKeypadBuilder().button("🔙 بازگشت", "بازگشت_اصلی"))
    .build()
)

quality_keypad_template = (
    ChatKeypadBuilder()
    .row(ChatKeypadBuilder().button("📱 ۴۸۰p", "480p"),
         ChatKeypadBuilder().button("💻 ۷۲۰p", "720p"))
    .row(ChatKeypadBuilder().button("🖥️ ۱۰۸۰p", "1080p"),
         ChatKeypadBuilder().button("📺 ۴K", "4k"))
    .build()
)

# ===============================
# 🧠 وضعیت کاربران
# ===============================
admin_sessions = {}

# ===============================
# ⏳ ارسال و حذف خودکار ویدیو
# ===============================
async def forward_and_delete(bot, from_chat_id, message_id, to_chat_id, original_message):
    try:
        # فوروارد پیام
        msg = bot.forward_message(
            from_chat_id=from_chat_id,
            to_chat_id=to_chat_id,
            message_id=message_id
        )
        
        # دریافت message_id از پیام فوروارد شده
        if hasattr(msg, 'message_id'):
            forwarded_msg_id = msg.message_id
        elif isinstance(msg, dict) and 'message_id' in msg:
            forwarded_msg_id = msg['message_id']
        else:
            print("❌ نمی‌توان message_id را دریافت کرد")
            return
        
        print(f"✅ پیام فوروارد شد. ID: {forwarded_msg_id} - حذف در 30 ثانیه...")
        
        # انتظار 30 ثانیه برای حذف
        await asyncio.sleep(30)
        
        # حذف پیام
        try:
            bot.delete_message(chat_id=to_chat_id, message_id=forwarded_msg_id)
            print(f"✅ پیام حذف شد: {forwarded_msg_id}")
        except Exception as e:
            print(f"⚠️ خطا در حذف پیام: {e}")
            
    except Exception as e:
        print(f"❌ خطا در ارسال پیام: {e}")

# ===============================
# 📞 👨🏻‍💻 پشتیبانی
# ===============================
def show_support(message: Message):
    message.reply("📞 برای ارتباط با 👨🏻‍💻 پشتیبانی: @iLiYa_aLMaSi")

# ===============================
# 🗑️ سیستم حذف فیلم‌ها
# ===============================
def show_delete_movies_list(message: Message):
    movies = load_json(MOVIES_FILE)
    if not movies:
        return message.reply("📭 هیچ فیلمی برای حذف وجود ندارد.")
    
    delete_keypad = ChatKeypadBuilder()
    for name in movies.keys():
        delete_keypad.row(ChatKeypadBuilder().button(f"🗑️ {name}", f"حذف_فیلم_{name}"))
    delete_keypad.row(ChatKeypadBuilder().button("🔙 بازگشت", "بازگشت_مدیریت"))
    message.reply_keypad("🎬 انتخاب فیلم برای حذف:", keypad=delete_keypad.build())

def show_delete_series_list(message: Message):
    series = load_json(SERIES_FILE)
    if not series:
        return message.reply("📭 هیچ سریالی برای حذف وجود ندارد.")
    
    delete_keypad = ChatKeypadBuilder()
    for name in series.keys():
        delete_keypad.row(ChatKeypadBuilder().button(f"🗑️ {name}", f"حذف_سریال_{name}"))
    delete_keypad.row(ChatKeypadBuilder().button("🔙 بازگشت", "بازگشت_مدیریت"))
    message.reply_keypad("📺 انتخاب سریال برای حذف:", keypad=delete_keypad.build())

def show_delete_horror_list(message: Message):
    horrors = load_json(HORROR_FILE)
    if not horrors:
        return message.reply("📭 هیچ فیلم ترسناکی برای حذف وجود ندارد.")
    
    delete_keypad = ChatKeypadBuilder()
    for name in horrors.keys():
        delete_keypad.row(ChatKeypadBuilder().button(f"🗑️ {name}", f"حذف_ترسناک_{name}"))
    delete_keypad.row(ChatKeypadBuilder().button("🔙 بازگشت", "بازگشت_مدیریت"))
    message.reply_keypad("👻 انتخاب فیلم ترسناک برای حذف:", keypad=delete_keypad.build())

def delete_movie(message: Message, movie_name):
    movies = load_json(MOVIES_FILE)
    if movie_name in movies:
        del movies[movie_name]
        save_json(MOVIES_FILE, movies)
        message.reply(f"✅ فیلم '{movie_name}' با موفقیت حذف شد!")
    else:
        message.reply("❌ فیلم مورد نظر یافت نشد.")
    return admin_panel(message)

def delete_series(message: Message, series_name):
    series = load_json(SERIES_FILE)
    if series_name in series:
        del series[series_name]
        save_json(SERIES_FILE, series)
        message.reply(f"✅ سریال '{series_name}' با موفقیت حذف شد!")
    else:
        message.reply("❌ سریال مورد نظر یافت نشد.")
    return admin_panel(message)

def delete_horror(message: Message, horror_name):
    horrors = load_json(HORROR_FILE)
    if horror_name in horrors:
        del horrors[horror_name]
        save_json(HORROR_FILE, horrors)
        message.reply(f"✅ فیلم ترسناک '{horror_name}' با موفقیت حذف شد!")
    else:
        message.reply("❌ فیلم ترسناک مورد نظر یافت نشد.")
    return admin_panel(message)

# ===============================
# 🏠 نمایش لیست فیلم‌ها و سریال‌ها
# ===============================
def show_movies_list(message: Message):
    movies = load_json(MOVIES_FILE)
    if not movies:
        return message.reply("📭 هیچ فیلمی ثبت نشده است.")
    movies_keypad = ChatKeypadBuilder()
    for name in movies.keys():
        movies_keypad.row(ChatKeypadBuilder().button(f"🎞️ {name}", f"فیلم_{name}"))
    movies_keypad.row(ChatKeypadBuilder().button("🔙 بازگشت", "بازگشت_اصلی"))
    message.reply_keypad("🎬 لیست فیلم‌ها:", keypad=movies_keypad.build())

def show_movie_parts(message: Message, movie_name):
    movies = load_json(MOVIES_FILE)
    if movie_name not in movies:
        return message.reply("❌ فیلم یافت نشد.")
    parts_keypad = ChatKeypadBuilder()
    for part in movies[movie_name]["parts"].keys():
        parts_keypad.row(ChatKeypadBuilder().button(f"🎬 {part}", f"قسمت_{movie_name}_{part}"))
    parts_keypad.row(ChatKeypadBuilder().button("🔙 بازگشت", "📺کارتون"))
    message.reply_keypad(f"📁 قسمت‌های فیلم {movie_name}:", keypad=parts_keypad.build())

def show_part_qualities(message: Message, movie_name, part_name, is_movie=True):
    movies_or_series = load_json(MOVIES_FILE if is_movie else SERIES_FILE)
    qualities = movies_or_series[movie_name]["parts"][part_name]
    quality_keypad = ChatKeypadBuilder()
    for q in qualities.keys():
        quality_keypad.row(ChatKeypadBuilder().button(f"🎯 {q}", f"کیفیت_{movie_name}_{part_name}_{q}_{'فیلم' if is_movie else 'سریال'}"))
    quality_keypad.row(ChatKeypadBuilder().button("🔙 بازگشت", f"{'فیلم' if is_movie else 'سریال'}_{movie_name}"))
    message.reply_keypad(f"🎞️ کیفیت‌های قسمت {part_name}:", keypad=quality_keypad.build())

# ===============================
# 📡 ارسال فیلم با حذف خودکار
# ===============================
def send_media(bot, message, name, part_name, quality, is_movie=True):
    movies_or_series = load_json(MOVIES_FILE if is_movie else SERIES_FILE)
    data = movies_or_series[name]["parts"][part_name][quality]
    
    # ثبت آمار کاربر
    update_user_activity(
        message.chat_id,
        None,  # username
        None,  # first_name
        None   # last_name
    )
    
    # ثبت دانلود
    content_type = "فیلم" if is_movie else "سریال"
    record_download(message.chat_id, content_type, name, part_name, quality)
    
    message.reply(f"📤 در حال ارسال {name} - {part_name} ({quality})")
    
    try:
        if "owner_chat_id" in data and "owner_message_id" in data:
            # استفاده از forward_and_delete برای ارسال و حذف خودکار
            asyncio.run_coroutine_threadsafe(
                forward_and_delete(bot, data["owner_chat_id"], data["owner_message_id"], message.chat_id, message),
                loop
            )
        else:
            # اگر داده‌های قدیمی داریم
            asyncio.run_coroutine_threadsafe(
                forward_and_delete(bot, data["channel_guid"], data["message_id"], message.chat_id, message),
                loop
            )
        
        # بلافاصله بعد از ارسال، به منوی اصلی برگرد
        message.reply_keypad("✅ ارسال شد. (پس از ۳۰ ثانیه حذف می‌شود)\n✨ منوی اصلی:", keypad=main_keypad)
        
    except Exception as e:
        message.reply(f"❌ خطا در ارسال: {e}")

# ===============================
# 👻 فیلم ترسناک
# ===============================
def show_horror_list(message: Message):
    horrors = load_json(HORROR_FILE)
    if not horrors:
        return message.reply("📭 هیچ فیلم ترسناکی ثبت نشده است.")
    horror_keypad = ChatKeypadBuilder()
    for name in horrors.keys():
        horror_keypad.row(ChatKeypadBuilder().button(f"👻 {name}", f"ترسناک_{name}"))
    horror_keypad.row(ChatKeypadBuilder().button("🔙 بازگشت", "بازگشت_اصلی"))
    message.reply_keypad("👻 لیست فیلم‌های ترسناک:", keypad=horror_keypad.build())

def show_horror_qualities(message: Message, horror_name):
    horrors = load_json(HORROR_FILE)
    if horror_name not in horrors:
        return message.reply("❌ فیلم ترسناک یافت نشد.")
    quality_keypad = ChatKeypadBuilder()
    for q in horrors[horror_name].keys():
        quality_keypad.row(ChatKeypadBuilder().button(f"🎯 {q}", f"کیفیت_ترسناک_{horror_name}_{q}"))
    quality_keypad.row(ChatKeypadBuilder().button("🔙 بازگشت", "🎭 سینمایی"))
    message.reply_keypad(f"🎬 کیفیت‌های فیلم {horror_name}:", keypad=quality_keypad.build())

def send_horror(bot, message, name, quality):
    horrors = load_json(HORROR_FILE)
    data = horrors[name][quality]
    
    # ثبت آمار کاربر
    update_user_activity(
        message.chat_id,
        None,  # username
        None,  # first_name
        None   # last_name
    )
    
    # ثبت دانلود
    record_download(message.chat_id, "ترسناک", name, None, quality)
    
    message.reply(f"📤 در حال ارسال {name} ({quality})")
    
    try:
        if "owner_chat_id" in data and "owner_message_id" in data:
            asyncio.run_coroutine_threadsafe(
                forward_and_delete(bot, data["owner_chat_id"], data["owner_message_id"], message.chat_id, message),
                loop
            )
        else:
            asyncio.run_coroutine_threadsafe(
                forward_and_delete(bot, data["channel_guid"], data["message_id"], message.chat_id, message),
                loop
            )
        
        # بلافاصله بعد از ارسال، به منوی اصلی برگرد
        message.reply_keypad("✅ ارسال شد. (پس از ۳۰ ثانیه حذف می‌شود)\n✨ منوی اصلی:", keypad=main_keypad)
        
    except Exception as e:
        message.reply(f"❌ خطا در ارسال: {e}")

# ===============================
# ⚙️ پنل مدیریت
# ===============================
def admin_panel(message: Message):
    message.reply_keypad("🛠️ پنل مدیریت:", keypad=admin_keypad)

# ===============================
# 🧩 هندلر اصلی پیام‌ها
# ===============================
@bot.on_message()
def handle_message(bot, message: Message):
    text = message.text.strip() if message.text else ""
    user_id = message.chat_id

    # ثبت فعالیت برای تمام کاربران
    update_user_activity(user_id, None, None, None)

    # 🔐 سیستم جوین اجباری ساده شده
    settings = load_force_join_settings()
    
    # اگر کاربر عادی است و سیستم جوین اجباری فعال است
    if user_id != CREATOR_GUID and settings["enabled"] and settings["channels"]:
        # اگر کاربر قبلاً تأیید نشده است
        if not is_user_verified(user_id):
            # اگر کاربر روی دکمه "بررسی عضویت" کلیک کرده
            if text == "تایید_عضویت":
                # کاربر را تأیید کن و به منوی اصلی برو
                verify_user(user_id)
                message.reply_keypad("✅ عضویت شما تأیید شد! اکنون می‌توانید از ربات استفاده کنید.\n✨ منوی اصلی:", keypad=main_keypad)
                return
            
            # اگر کاربر روی دکمه‌های دیگر کلیک کرده، پیام جوین اجباری نشان بده
            if not text.startswith("عضویت_") and text != "بررسی_عضویت":
                show_force_join_message(message)
                return

    # ورود ادمین
    if text == "/admin" and user_id == CREATOR_GUID:
        admin_sessions[user_id] = {"state": None}
        return admin_panel(message)

    # مراحل افزودن فیلم، سریال، یا ترسناک
    if user_id == CREATOR_GUID and user_id in admin_sessions:
        state = admin_sessions[user_id].get("state")

        # افزودن فیلم یا سریال یا ترسناک
        if text in ["افزودن_فیلم", "افزودن_سریال", "افزودن_ترسناک"]:
            if text == "افزودن_ترسناک":
                admin_sessions[user_id]["state"] = "دریافت_نام_ترسناک"
                admin_sessions[user_id]["type"] = "ترسناک"
                return message.reply("👻 نام فیلم ترسناک را وارد کنید:")
            else:
                admin_sessions[user_id]["state"] = "دریافت_نام"
                admin_sessions[user_id]["type"] = "فیلم" if text == "افزودن_فیلم" else "سریال"
                return message.reply(f"🎬 نام {'فیلم' if text=='افزودن_فیلم' else 'سریال'} را وارد کنید:")

        # سیستم جوین اجباری
        elif text == "مدیریت_جوین":
            return force_join_admin_panel(message)

        elif text == "فعال_جوین":
            settings = load_force_join_settings()
            settings["enabled"] = True
            save_force_join_settings(settings)
            message.reply("✅ سیستم جوین اجباری فعال شد!")
            return force_join_admin_panel(message)

        elif text == "غیرفعال_جوین":
            settings = load_force_join_settings()
            settings["enabled"] = False
            save_force_join_settings(settings)
            message.reply("❌ سیستم جوین اجباری غیرفعال شد!")
            return force_join_admin_panel(message)

        elif text == "افزودن_کانال":
            admin_sessions[user_id]["state"] = "افزودن_کانال"
            return message.reply("📢 لطفاً یوزرنیم کانال را وارد کنید (مثال: @channel_username):")

        elif text == "حذف_کانال":
            settings = load_force_join_settings()
            if not settings["channels"]:
                return message.reply("❌ هیچ کانالی برای حذف وجود ندارد.")
            
            remove_keypad = ChatKeypadBuilder()
            for channel in settings["channels"]:
                remove_keypad.row(ChatKeypadBuilder().button(f"🗑️ {channel}", f"حذف_کانال_{channel}"))
            remove_keypad.row(ChatKeypadBuilder().button("🔙 بازگشت", "مدیریت_جوین"))
            message.reply_keypad("🗑️ انتخاب کانال برای حذف:", keypad=remove_keypad.build())
            return

        elif text == "وضعیت_جوین":
            settings = load_force_join_settings()
            status = "✅ فعال" if settings["enabled"] else "❌ غیرفعال"
            channels_list = "\n".join([f"• {channel}" for channel in settings["channels"]]) if settings["channels"] else "❌ هیچ کانالی"
            
            status_message = f"""🔐 **وضعیت جوین اجباری**

📊 وضعیت: {status}
📢 تعداد کانال‌ها: {len(settings['channels'])}
💬 پیام: {settings['message']}
🔘 دکمه عضویت: {settings['join_button']}
🔍 دکمه بررسی: {settings['check_button']}

📋 لیست کانال‌ها:
{channels_list}"""
            
            message.reply(status_message)
            return

        elif text.startswith("حذف_کانال_"):
            channel_name = text.replace("حذف_کانال_", "")
            settings = remove_force_join_channel(channel_name)
            message.reply(f"✅ کانال {channel_name} با موفقیت حذف شد!")
            return force_join_admin_panel(message)

        elif state == "افزودن_کانال":
            channel_username = text.strip()
            if not channel_username.startswith('@'):
                channel_username = '@' + channel_username
            
            settings = add_force_join_channel(channel_username)
            admin_sessions[user_id]["state"] = None
            message.reply(f"✅ کانال {channel_username} با موفقیت اضافه شد!")
            return force_join_admin_panel(message)

        # افزودن فیلم یا سریال
        elif state == "دریافت_نام":
            admin_sessions[user_id]["name"] = text.strip()
            admin_sessions[user_id]["state"] = "دریافت_قسمت"
            return message.reply("🎞️ نام قسمت را وارد کنید:")

        elif state == "دریافت_قسمت":
            admin_sessions[user_id]["part"] = text.strip()
            admin_sessions[user_id]["state"] = "دریافت_کیفیت"
            return message.reply_keypad("🎯 کیفیت را انتخاب کنید:", keypad=quality_keypad_template)

        # افزودن فیلم ترسناک (بدون قسمت)
        elif state == "دریافت_نام_ترسناک":
            admin_sessions[user_id]["name"] = text.strip()
            admin_sessions[user_id]["state"] = "دریافت_کیفیت_ترسناک"
            return message.reply_keypad("🎯 کیفیت فیلم ترسناک را انتخاب کنید:", keypad=quality_keypad_template)

        elif text in ["480p", "720p", "1080p", "4k"] and state == "دریافت_کیفیت_ترسناک":
            admin_sessions[user_id]["quality"] = text.strip()
            admin_sessions[user_id]["state"] = "دریافت_فایل_ترسناک"
            return message.reply("📤 لطفاً فیلم ترسناک را ارسال یا فورواد کنید:")

        elif text in ["480p", "720p", "1080p", "4k"] and state == "دریافت_کیفیت":
            admin_sessions[user_id]["quality"] = text.strip()
            admin_sessions[user_id]["state"] = "دریافت_فایل"
            return message.reply("📤 لطفاً فیلم را ارسال یا فورواد کنید:")

        # سیستم ارسال همگانی
        elif text == "همگانی_متن":
            admin_sessions[user_id]["state"] = "همگانی_متن"
            return message.reply("📝 لطفاً متن پیام همگانی را ارسال کنید:")

        elif text == "همگانی_عکس":
            admin_sessions[user_id]["state"] = "همگانی_عکس"
            return message.reply("🖼️ لطفاً عکس مورد نظر برای ارسال همگانی را ارسال کنید:")

        elif text == "همگانی_ویدیو":
            admin_sessions[user_id]["state"] = "همگانی_ویدیو"
            return message.reply("🎥 لطفاً ویدیوی مورد نظر برای ارسال همگانی را ارسال کنید:")

        elif text == "همگانی_فایل":
            admin_sessions[user_id]["state"] = "همگانی_فایل"
            return message.reply("📎 لطفاً فایل مورد نظر برای ارسال همگانی را ارسال کنید:")

        elif state == "همگانی_متن":
            # ارسال همگانی متن
            print(f"📝 شروع ارسال همگانی متن: {text}")
            asyncio.run_coroutine_threadsafe(
                broadcast_handler(bot, message, text, "text"),
                loop
            )
            admin_sessions[user_id]["state"] = None
            return

        elif state in ["همگانی_عکس", "همگانی_ویدیو", "همگانی_فایل"]:
            # ارسال همگانی مدیا
            content_type = state.replace("همگانی_", "")
            print(f"📤 شروع ارسال همگانی {content_type}")
            
            if hasattr(message, content_type):
                media_content = getattr(message, content_type)
                asyncio.run_coroutine_threadsafe(
                    broadcast_handler(bot, message, media_content, content_type),
                    loop
                )
            else:
                message.reply(f"❌ لطفاً یک {content_type} معتبر ارسال کنید.")
            
            admin_sessions[user_id]["state"] = None
            return

        elif state == "دریافت_فایل_ترسناک":
            fwd_chat = getattr(message, "forward_from_chat_id", None)
            fwd_msg = getattr(message, "forward_message_id", None)
            has_file = hasattr(message, "file") and message.file is not None

            if not has_file and not (fwd_chat and fwd_msg):
                return message.reply("⚠️ لطفاً فیلم ترسناک ارسال کنید یا از کانال فورواد کنید.")

            name = admin_sessions[user_id]["name"]
            quality = admin_sessions[user_id]["quality"]

            if fwd_chat and fwd_msg:
                owner_chat_id = fwd_chat
                owner_message_id = fwd_msg
            else:
                owner_chat_id = message.chat_id
                owner_message_id = message.message_id

            file_data = {
                "owner_chat_id": owner_chat_id,
                "owner_message_id": owner_message_id
            }

            # ذخیره فیلم ترسناک
            file_json = HORROR_FILE
            data_store = load_json(file_json)
            data_store.setdefault(name, {})
            data_store[name][quality] = file_data

            save_json(file_json, data_store)
            admin_sessions[user_id]["state"] = None
            message.reply("✅ فیلم ترسناک با موفقیت ذخیره شد!")
            return admin_panel(message)

        elif state == "دریافت_فایل":
            fwd_chat = getattr(message, "forward_from_chat_id", None)
            fwd_msg = getattr(message, "forward_message_id", None)
            has_file = hasattr(message, "file") and message.file is not None

            if not has_file and not (fwd_chat and fwd_msg):
                return message.reply("⚠️ لطفاً فیلم ارسال کنید یا از کانال فورواد کنید.")

            name = admin_sessions[user_id]["name"]
            part_name = admin_sessions[user_id].get("part")
            quality = admin_sessions[user_id]["quality"]
            content_type = admin_sessions[user_id]["type"]

            if fwd_chat and fwd_msg:
                owner_chat_id = fwd_chat
                owner_message_id = fwd_msg
            else:
                owner_chat_id = message.chat_id
                owner_message_id = message.message_id

            file_data = {
                "owner_chat_id": owner_chat_id,
                "owner_message_id": owner_message_id
            }

            if content_type == "فیلم":
                file_json = MOVIES_FILE
                data_store = load_json(file_json)
                data_store.setdefault(name, {"parts": {}})
                data_store[name]["parts"].setdefault(part_name, {})
                data_store[name]["parts"][part_name][quality] = file_data
            elif content_type == "سریال":
                file_json = SERIES_FILE
                data_store = load_json(file_json)
                data_store.setdefault(name, {"parts": {}})
                data_store[name]["parts"].setdefault(part_name, {})
                data_store[name]["parts"][part_name][quality] = file_data

            save_json(file_json, data_store)
            admin_sessions[user_id]["state"] = None
            message.reply("✅ با موفقیت ذخیره شد!")
            return admin_panel(message)

    # کاربران عادی
    if text == "بررسی_عضویت":
        # فقط پیام تأیید نشان بده
        message.reply("🔍 برای تأیید عضویت، لطفاً روی دکمه '🔍 بررسی عضویت' کلیک کنید.")
        return

    elif text.startswith("عضویت_"):
        channel_username = text.replace("عضویت_", "")
        message.reply(f"📢 لطفاً در کانال زیر عضو شوید:\n{channel_username}\n\nسپس دکمه '🔍 بررسی عضویت' را بزنید.")
        return

    elif text == "📺کارتون" or text == "🎬 فیلم‌ها":
        return show_movies_list(message)

    elif text == "🎥 سریال" or text == "📺 سریال‌ها":
        series = load_json(SERIES_FILE)
        if not series:
            return message.reply("📭 هیچ سریالی ثبت نشده است.")
        series_keypad = ChatKeypadBuilder()
        for name in series.keys():
            series_keypad.row(ChatKeypadBuilder().button(f"📺 {name}", f"سریال_{name}"))
        series_keypad.row(ChatKeypadBuilder().button("🔙 بازگشت", "بازگشت_اصلی"))
        message.reply_keypad("📺 لیست سریال‌ها:", keypad=series_keypad.build())

    elif text == "🎭 سینمایی" or text == "👻 فیلم ترسناک":
        return show_horror_list(message)

    elif text == "👨🏻‍💻 پشتیبانی" or text == "📞 👨🏻‍💻 پشتیبانی":
        return show_support(message)

    # سیستم حذف فیلم‌ها
    elif text == "حذف_فیلم":
        return show_delete_movies_list(message)

    elif text == "حذف_سریال":
        return show_delete_series_list(message)

    elif text == "حذف_ترسناک":
        return show_delete_horror_list(message)

    # سیستم آمار و گزارش‌گیری
    elif text == "آمار_مدیریت":
        return show_stats_panel(message)

    elif text == "ارسال_همگانی":
        return show_broadcast_panel(message)

    elif text == "آمار_کاربران":
        return show_broadcast_stats(message)

    elif text == "آمار_هفته":
        return show_weekly_stats(message)

    elif text == "آمار_ماه":
        return show_monthly_stats(message)

    elif text == "آمار_کلی":
        return show_all_time_stats(message)

    elif text == "کاربران_برتر":
        return show_top_users(message)

    elif text == "محتوای_پرطرفدار":
        return show_popular_content(message)

    elif text == "کاربران_اخیر":
        return show_recent_users(message)

    elif text.startswith("حذف_فیلم_"):
        movie_name = text.replace("حذف_فیلم_", "")
        return delete_movie(message, movie_name)

    elif text.startswith("حذف_سریال_"):
        series_name = text.replace("حذف_سریال_", "")
        return delete_series(message, series_name)

    elif text.startswith("حذف_ترسناک_"):
        horror_name = text.replace("حذف_ترسناک_", "")
        return delete_horror(message, horror_name)

    elif text.startswith("فیلم_"):
        movie_name = text.replace("فیلم_", "")
        return show_movie_parts(message, movie_name)

    elif text.startswith("قسمت_"):
        parts = text.replace("قسمت_", "").split("_")
        if len(parts) >= 2:
            movie_name, part_name = parts[0], parts[1]
            return show_part_qualities(message, movie_name, part_name, is_movie=True)

    elif text.startswith("سریال_"):
        series_name = text.replace("سریال_", "")
        series_data = load_json(SERIES_FILE)
        if series_name not in series_data:
            return message.reply("❌ سریال یافت نشد.")
        parts_keypad = ChatKeypadBuilder()
        for part in series_data[series_name]["parts"].keys():
            parts_keypad.row(ChatKeypadBuilder().button(f"🎬 {part}", f"قسمت_سریال_{series_name}_{part}"))
        parts_keypad.row(ChatKeypadBuilder().button("🔙 بازگشت", "🎥 سریال"))
        message.reply_keypad(f"📁 قسمت‌های سریال {series_name}:", keypad=parts_keypad.build())

    elif text.startswith("قسمت_سریال_"):
        parts = text.replace("قسمت_سریال_", "").split("_")
        if len(parts) >= 2:
            series_name, part_name = parts[0], parts[1]
            return show_part_qualities(message, series_name, part_name, is_movie=False)

    elif text.startswith("کیفیت_"):
        parts = text.replace("کیفیت_", "").split("_")
        if len(parts) >= 4:
            name, part_name, quality, typ = parts[0], parts[1], parts[2], parts[3]
            is_movie = (typ == "فیلم")
            return send_media(bot, message, name, part_name, quality, is_movie=is_movie)

    # 👻 فیلم ترسناک
    elif text.startswith("ترسناک_"):
        horror_name = text.replace("ترسناک_", "")
        return show_horror_qualities(message, horror_name)

    elif text.startswith("کیفیت_ترسناک_"):
        parts = text.replace("کیفیت_ترسناک_", "").split("_")
        if len(parts) == 2:
            name, quality = parts
            return send_horror(bot, message, name, quality)

    elif text == "بازگشت_اصلی":
        return message.reply_keypad("✨ منوی اصلی:", keypad=main_keypad)

    elif text == "بازگشت_مدیریت":
        return admin_panel(message)

    else:
        # اگر کاربر تأیید شده است، منوی اصلی را نشان بده
        if is_user_verified(user_id) or user_id == CREATOR_GUID or not settings["enabled"] or not settings["channels"]:
            message.reply_keypad("✨ لطفاً از منو استفاده کنید:", keypad=main_keypad)
        else:
            show_force_join_message(message)

# 🚀 اجرای ربات
if __name__ == "__main__":
    ensure_files_exist()
    print("🤖 ربات فیلم و سریال با دکمه‌های فارسی و سیستم جوین اجباری فعال شد.")
    bot.run()