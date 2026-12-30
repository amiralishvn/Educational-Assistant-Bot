import os
from datetime import datetime, date, time
import jdatetime
from zoneinfo import ZoneInfo
from dotenv import load_dotenv
from telegram import Update
from telegram import ReplyKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters
)
TEHRAN_TZ = ZoneInfo("Asia/Tehran")

from database import (
    create_database,
    save_student,
    get_student,
    save_course,
    get_courses,
    delete_course,
    update_course,
    save_event,
    get_events,
    delete_event,
    update_event,
    get_all_events,
    is_reminder_sent,
    save_reminder_log
)

# Load environment variables
load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")

# Main Reply Keyboard
def main_menu():

    keyboard = [
        ["📚 درس‌های من", "➕ ثبت درس"],
        ["📅 امتحانات و تکالیف", "➕ ثبت رویداد"],
        ["✏️ ویرایش درس", "🗑️ حذف درس"],
        ["✏️ ویرایش رویداد", "🗑️ حذف رویداد"],
        ["👤 پروفایل من", "ℹ️ راهنما"]
    ]

    return ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True
    )

# Conversation states
WAITING_FOR_NAME = 1
WAITING_FOR_SEMESTER = 2
WAITING_FOR_COURSE_NAME = 3
WAITING_FOR_PROFESSOR = 4
WAITING_FOR_COURSE_CODE = 5
WAITING_FOR_UNITS = 6
WAITING_FOR_DELETE_ID = 7
WAITING_FOR_EDIT_ID = 8
WAITING_FOR_EDIT_NAME = 9
WAITING_FOR_EDIT_PROFESSOR = 10
WAITING_FOR_EDIT_CODE = 11
WAITING_FOR_EDIT_UNITS = 12
WAITING_FOR_EVENT_COURSE = 13
WAITING_FOR_EVENT_TITLE = 14
WAITING_FOR_EVENT_TYPE = 15
WAITING_FOR_EVENT_DATE = 16
WAITING_FOR_EVENT_DESCRIPTION = 17
WAITING_FOR_DELETE_EVENT_ID = 18
WAITING_FOR_EDIT_EVENT_ID = 19
WAITING_FOR_EDIT_EVENT_TITLE = 20
WAITING_FOR_EDIT_EVENT_TYPE = 21
WAITING_FOR_EDIT_EVENT_DATE = 22
WAITING_FOR_EDIT_EVENT_DESCRIPTION = 23


# Start command
async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    user = update.effective_user

    # Check if student is already registered
    student = get_student(user.id)

    if student:
        await update.message.reply_text(
            f"سلام دوباره {student[1]}! 👋\n\n"
            f"ترم تحصیلی: {student[2]}\n"
            "اطلاعاتت قبلاً ثبت شده.\n\n"
            "از منوی زیر می‌تونی امکانات ربات رو مدیریت کنی.",
            reply_markup=main_menu()
        )

        return ConversationHandler.END

    await update.message.reply_text(
        f"سلام {user.first_name}! به دستیار آموزشی خوش اومدی. 🎓\n\n"
        "برای شروع، لطفاً نام و نام خانوادگی خودت رو وارد کن."
    )

    return WAITING_FOR_NAME


# Receive student's name
async def receive_name(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    full_name = update.message.text.strip()

    if len(full_name) < 3:
        await update.message.reply_text(
            "لطفاً نام و نام خانوادگی معتبر وارد کن."
        )
        return WAITING_FOR_NAME

    context.user_data["full_name"] = full_name

    await update.message.reply_text(
        f"خوش اومدی {full_name}! 🌱\n\n"
        "حالا شماره ترم تحصیلیت رو وارد کن.\n"
        "مثلاً: 5"
    )

    return WAITING_FOR_SEMESTER


# Receive student's semester
async def receive_semester(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    semester_text = update.message.text.strip()

    if not semester_text.isdigit():
        await update.message.reply_text(
            "لطفاً شماره ترم رو به صورت عدد وارد کن."
        )
        return WAITING_FOR_SEMESTER

    semester = int(semester_text)

    if not 1 <= semester <= 20:
        await update.message.reply_text(
            "شماره ترم باید بین 1 تا 20 باشه."
        )
        return WAITING_FOR_SEMESTER

    user = update.effective_user
    full_name = context.user_data["full_name"]

    # Save student information
    save_student(user.id, full_name, semester)

    await update.message.reply_text(
        "ثبت‌نامت با موفقیت انجام شد! 🎉\n\n"
        f"نام: {full_name}\n"
        f"ترم: {semester}\n\n"
        "از منوی زیر می‌تونی امکانات ربات رو مدیریت کنی.",
        reply_markup = main_menu()
    )

    return ConversationHandler.END


# Cancel registration
async def cancel(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    context.user_data.clear()

    await update.message.reply_text(
        "فرایند ثبت‌نام لغو شد.\n"
        "هر زمان خواستی با /start دوباره شروع کن."
    )

    return ConversationHandler.END


# Start course registration
async def add_course_start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    user = update.effective_user

    # Check student registration
    student = get_student(user.id)

    if not student:
        await update.message.reply_text(
            "ابتدا باید ثبت‌نام کنی.\n"
            "لطفاً دستور /start رو ارسال کن."
        )
        return ConversationHandler.END

    await update.message.reply_text(
        "📚 ثبت درس جدید\n\n"
        "لطفاً نام درس رو وارد کن."
    )

    return WAITING_FOR_COURSE_NAME


# Receive course name
async def receive_course_name(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    course_name = update.message.text.strip()

    if not course_name:
        await update.message.reply_text(
            "لطفاً نام معتبر درس رو وارد کن."
        )
        return WAITING_FOR_COURSE_NAME

    context.user_data["course_name"] = course_name

    await update.message.reply_text(
        "نام و نام خانوادگی استاد درس رو وارد کن."
    )

    return WAITING_FOR_PROFESSOR


# Receive professor name
async def receive_professor(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    professor = update.message.text.strip()

    if len(professor) < 3:
        await update.message.reply_text(
            "لطفاً نام معتبر استاد رو وارد کن."
        )
        return WAITING_FOR_PROFESSOR

    context.user_data["professor"] = professor

    await update.message.reply_text(
        "کد درس رو وارد کن."
    )

    return WAITING_FOR_COURSE_CODE


# Receive course code
async def receive_course_code(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    course_code = update.message.text.strip()

    if not course_code:
        await update.message.reply_text(
            "لطفاً کد درس رو وارد کن."
        )
        return WAITING_FOR_COURSE_CODE

    context.user_data["course_code"] = course_code

    await update.message.reply_text(
        "تعداد واحدهای درس رو وارد کن.\n\n"
        "مثلاً: 3"
    )

    return WAITING_FOR_UNITS


# Receive course units
async def receive_units(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    units_text = update.message.text.strip()

    # Convert Persian and Arabic digits to English
    translation = str.maketrans(
        "۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩",
        "01234567890123456789"
    )

    units_text = units_text.translate(translation)
    units_text = units_text.replace("٫", ".")

    try:
        units = float(units_text)

    except ValueError:
        await update.message.reply_text(
            "لطفاً تعداد واحد رو به صورت عدد وارد کن.\n"
            "مثلاً: 3"
        )
        return WAITING_FOR_UNITS

    if not 0 < units <= 10:
        await update.message.reply_text(
            "تعداد واحد باید بیشتر از صفر و حداکثر 10 باشه."
        )
        return WAITING_FOR_UNITS

    user = update.effective_user

    course_name = context.user_data["course_name"]
    professor = context.user_data["professor"]
    course_code = context.user_data["course_code"]

    # Save course in database
    saved = save_course(
        user.id,
        course_name,
        professor,
        course_code,
        units
    )

    if not saved:
        await update.message.reply_text(
            "این کد درس قبلاً برای تو ثبت شده!\n"
            "لطفاً با /addcourse یک درس جدید ثبت کن."
        )
        context.user_data.clear()
        return ConversationHandler.END

    await update.message.reply_text(
        "✅ درس با موفقیت ثبت شد!\n\n"
        f"📚 نام درس: {course_name}\n"
        f"👨‍🏫 استاد: {professor}\n"
        f"🔢 کد درس: {course_code}\n"
        f"📖 تعداد واحد: {units:g}\n\n"
        "برای ثبت درس بعدی دستور /addcourse رو بفرست."
    )

    context.user_data.clear()

    return ConversationHandler.END


# Cancel course registration
async def cancel_operation(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    context.user_data.clear()

    await update.message.reply_text(
        "عملیات فعلی با موفقیت لغو شد."
    )

    return ConversationHandler.END


# Show student's registered courses
async def my_courses(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    user = update.effective_user

    # Check student registration
    student = get_student(user.id)

    if not student:
        await update.message.reply_text(
            "ابتدا باید ثبت‌نام کنی.\n"
            "لطفاً دستور /start رو ارسال کن."
        )
        return

    # Get student's courses
    courses = get_courses(user.id)

    if not courses:
        await update.message.reply_text(
            "هنوز هیچ درسی ثبت نکردی! 📚\n\n"
            "برای ثبت اولین درس از دستور زیر استفاده کن:\n"
            "/addcourse"
        )
        return

    message = (
        f"📚 فهرست دروس {student[1]}\n"
        f"🎓 ترم تحصیلی: {student[2]}\n\n"
    )

    total_units = 0

    for index, course in enumerate(courses, start=1):

        course_id, course_name, professor, course_code, units = course

        message += (
            f"**{index}. {course_name}**\n"
            f"👨‍🏫 استاد: {professor}\n"
            f"🔢 کد درس: {course_code}\n"
            f"📖 واحد: {units:g}\n\n"
        )

        total_units += units

    message += (
        "━━━━━━━━━━━━━━\n"
        f"📊 تعداد دروس: {len(courses)}\n"
        f"📖 مجموع واحدها: {total_units:g}"
    )

    await update.message.reply_text(
        message,
        parse_mode="Markdown"
    )

async def delete_course_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user = update.effective_user

    student = get_student(user.id)

    if not student:
        await update.message.reply_text(
            "ابتدا باید ثبت‌نام کنی. از /start استفاده کن."
        )
        return

    courses = get_courses(user.id)

    if not courses:
        await update.message.reply_text(
            "هنوز هیچ درسی ثبت نکردی."
        )
        return

    message = "🗑️ برای حذف درس، شناسه آن را ارسال کن:\n\n"

    for course in courses:
        course_id, course_name, professor, course_code, units = course

        message += (
            f"شناسه: {course_id}\n"
            f"درس: {course_name}\n"
            f"کد درس: {course_code}\n"
            "------------------\n"
        )

    message += "\nبرای لغو عملیات /cancel رو بفرست."

    await update.message.reply_text(message)

    return WAITING_FOR_DELETE_ID

async def receive_delete_id(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user = update.effective_user
    text = update.message.text.strip()

    if not text.isdigit():
        await update.message.reply_text(
            "لطفاً شناسه درس رو به‌صورت عدد وارد کن."
        )
        return WAITING_FOR_DELETE_ID

    course_id = int(text)

    success = delete_course(user.id, course_id)

    if success:
        await update.message.reply_text(
            "✅ درس موردنظر با موفقیت حذف شد."
        )
    else:
        await update.message.reply_text(
            "❌ درسی با این شناسه در فهرست تو پیدا نشد."
        )

    return ConversationHandler.END


async def cancel_delete(update, context):
    await update.message.reply_text(
        "عملیات حذف لغو شد."
    )

    return ConversationHandler.END

async def edit_course_start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user = update.effective_user

    student = get_student(user.id)

    if not student:
        await update.message.reply_text(
            "ابتدا باید ثبت‌نام کنی. از /start استفاده کن."
        )
        return ConversationHandler.END

    courses = get_courses(user.id)

    if not courses:
        await update.message.reply_text(
            "هنوز هیچ درسی ثبت نکردی."
        )
        return ConversationHandler.END

    message = "✏️ برای ویرایش درس، شناسه آن را ارسال کن:\n\n"

    for course in courses:
        course_id, course_name, professor, course_code, units = course

        message += (
            f"شناسه: {course_id}\n"
            f"درس: {course_name}\n"
            f"استاد: {professor}\n"
            f"کد درس: {course_code}\n"
            f"واحد: {units:g}\n"
            "------------------\n"
        )

    message += "\nبرای لغو عملیات /cancel رو بفرست."

    await update.message.reply_text(message)

    return WAITING_FOR_EDIT_ID

async def receive_edit_id(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user = update.effective_user
    text = update.message.text.strip()

    if not text.isdigit():
        await update.message.reply_text(
            "لطفاً شناسه درس رو به‌صورت عدد وارد کن."
        )
        return WAITING_FOR_EDIT_ID

    course_id = int(text)

    courses = get_courses(user.id)

    selected_course = None

    for course in courses:
        if course[0] == course_id:
            selected_course = course
            break

    if selected_course is None:
        await update.message.reply_text(
            "درسی با این شناسه در فهرست تو پیدا نشد. "
            "لطفاً شناسه معتبر وارد کن."
        )
        return WAITING_FOR_EDIT_ID

    context.user_data["edit_course_id"] = course_id

    await update.message.reply_text(
        f"درس انتخاب‌شده: {selected_course[1]}\n\n"
        "حالا نام جدید درس رو وارد کن."
    )

    return WAITING_FOR_EDIT_NAME

async def receive_edit_name(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    course_name = update.message.text.strip()

    if not course_name:
        await update.message.reply_text(
            "لطفاً نام معتبر درس رو وارد کن."
        )
        return WAITING_FOR_EDIT_NAME

    context.user_data["edit_course_name"] = course_name

    await update.message.reply_text(
        "نام و نام خانوادگی جدید استاد رو وارد کن."
    )

    return WAITING_FOR_EDIT_PROFESSOR

async def receive_edit_professor(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    professor = update.message.text.strip()

    if len(professor) < 3:
        await update.message.reply_text(
            "لطفاً نام معتبر استاد رو وارد کن."
        )
        return WAITING_FOR_EDIT_PROFESSOR

    context.user_data["edit_professor"] = professor

    await update.message.reply_text(
        "کد جدید درس رو وارد کن."
    )

    return WAITING_FOR_EDIT_CODE

async def receive_edit_code(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    course_code = update.message.text.strip()

    if not course_code:
        await update.message.reply_text(
            "لطفاً کد درس رو وارد کن."
        )
        return WAITING_FOR_EDIT_CODE

    context.user_data["edit_course_code"] = course_code

    await update.message.reply_text(
        "تعداد واحد جدید درس رو وارد کن.\n\n"
        "مثلاً: 3 یا 1.5"
    )

    return WAITING_FOR_EDIT_UNITS

async def receive_edit_units(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    units_text = update.message.text.strip()

    translation = str.maketrans(
        "۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩",
        "01234567890123456789"
    )

    units_text = units_text.translate(translation)
    units_text = units_text.replace("٫", ".")

    try:
        units = float(units_text)

    except ValueError:
        await update.message.reply_text(
            "لطفاً تعداد واحد رو به‌صورت عدد وارد کن.\n"
            "مثلاً: 3 یا 1.5"
        )
        return WAITING_FOR_EDIT_UNITS

    if not 0 < units <= 10:
        await update.message.reply_text(
            "تعداد واحد باید بیشتر از صفر و حداکثر 10 باشه."
        )
        return WAITING_FOR_EDIT_UNITS

    user = update.effective_user

    course_id = context.user_data["edit_course_id"]
    course_name = context.user_data["edit_course_name"]
    professor = context.user_data["edit_professor"]
    course_code = context.user_data["edit_course_code"]

    success = update_course(
        user.id,
        course_id,
        course_name,
        professor,
        course_code,
        units
    )

    if success:
        await update.message.reply_text(
            "✅ اطلاعات درس با موفقیت ویرایش شد!\n\n"
            f"📚 نام درس: {course_name}\n"
            f"👨‍🏫 استاد: {professor}\n"
            f"🔢 کد درس: {course_code}\n"
            f"📖 تعداد واحد: {units:g}\n\n"
            "برای مشاهده فهرست جدید دروس از /mycourses استفاده کن."
        )

    else:
        await update.message.reply_text(
            "❌ ویرایش انجام نشد!\n\n"
            "احتمالاً کد جدید درس قبلاً برای یکی از دروس تو ثبت شده."
        )

    context.user_data.clear()

    return ConversationHandler.END

async def add_event_start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user = update.effective_user

    student = get_student(user.id)

    if not student:
        await update.message.reply_text(
            "ابتدا باید ثبت‌نام کنی. از /start استفاده کن."
        )
        return ConversationHandler.END

    courses = get_courses(user.id)

    if not courses:
        await update.message.reply_text(
            "هنوز هیچ درسی ثبت نکردی!\n"
            "ابتدا با /addcourse یک درس ثبت کن."
        )
        return ConversationHandler.END

    message = "📚 برای ثبت رویداد، شناسه درس موردنظر رو وارد کن:\n\n"

    for course in courses:
        course_id, course_name, professor, course_code, units = course

        message += (
            f"شناسه: {course_id}\n"
            f"درس: {course_name}\n"
            f"کد درس: {course_code}\n"
            "------------------\n"
        )

    message += "\nبرای لغو عملیات /cancel رو بفرست."

    await update.message.reply_text(message)

    return WAITING_FOR_EVENT_COURSE

async def receive_event_course(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user = update.effective_user
    text = update.message.text.strip()

    if not text.isdigit():
        await update.message.reply_text(
            "لطفاً شناسه درس رو به‌صورت عدد وارد کن."
        )
        return WAITING_FOR_EVENT_COURSE

    course_id = int(text)

    courses = get_courses(user.id)

    selected_course = None

    for course in courses:
        if course[0] == course_id:
            selected_course = course
            break

    if selected_course is None:
        await update.message.reply_text(
            "این شناسه در فهرست دروس تو وجود نداره."
        )
        return WAITING_FOR_EVENT_COURSE

    context.user_data["event_course_id"] = course_id
    context.user_data["event_course_name"] = selected_course[1]

    await update.message.reply_text(
        f"درس انتخاب‌شده: {selected_course[1]}\n\n"
        "حالا عنوان رویداد رو وارد کن.\n"
        "مثلاً: امتحان میان ترم یا تکلیف چهارم"
    )

    return WAITING_FOR_EVENT_TITLE

async def receive_event_title(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    title = update.message.text.strip()

    if not title:
        await update.message.reply_text(
            "لطفاً عنوان رویداد رو وارد کن."
        )
        return WAITING_FOR_EVENT_TITLE

    context.user_data["event_title"] = title

    await update.message.reply_text(
        "نوع رویداد رو مشخص کن:\n\n"
        "1. امتحان\n"
        "2. تکلیف\n\n"
        "یکی از این دو گزینه رو ارسال کن."
    )

    return WAITING_FOR_EVENT_TYPE

async def receive_event_type(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    event_type = update.message.text.strip()

    if event_type not in ["امتحان", "تکلیف"]:
        await update.message.reply_text(
            "لطفاً فقط یکی از دو گزینه زیر رو وارد کن:\n"
            "امتحان یا تکلیف"
        )
        return WAITING_FOR_EVENT_TYPE

    context.user_data["event_type"] = event_type

    await update.message.reply_text(
        "📅 تاریخ رویداد رو وارد کن.\n\n"
        "می‌تونی تاریخ رو به یکی از دو تقویم وارد کنی:\n\n"
        "شمسی: 1405/10/15\n"
        "میلادی: 2027-01-05\n\n"
        "اعداد فارسی و انگلیسی هر دو قابل قبول هستند."
    )


    return WAITING_FOR_EVENT_DATE

async def receive_event_description(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user = update.effective_user

    description = update.message.text.strip()

    if description.lower() == "ندارد":
        description = ""

    course_id = context.user_data["event_course_id"]
    course_name = context.user_data["event_course_name"]
    title = context.user_data["event_title"]
    event_type = context.user_data["event_type"]
    event_date = context.user_data["event_date"]

    save_event(
        user.id,
        course_id,
        title,
        event_type,
        event_date,
        description
    )

    message = (
        "✅ رویداد با موفقیت ثبت شد!\n\n"
        f"📚 درس: {course_name}\n"
        f"📌 عنوان: {title}\n"
        f"📂 نوع: {event_type}\n"
        f"📅 تاریخ شمسی: {format_event_date(event_date)}\n"
        f"📅 تاریخ میلادی: {event_date}\n"
        f"📝 توضیحات: {description or 'ندارد'}\n\n"
        "برای مشاهده رویدادها از /myevents استفاده کن."
    )

    await update.message.reply_text(message)

    context.user_data.clear()

    return ConversationHandler.END

async def my_events(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user = update.effective_user

    student = get_student(user.id)

    if not student:
        await update.message.reply_text(
            "ابتدا باید ثبت‌نام کنی. از /start استفاده کن."
        )
        return

    events = get_events(user.id)

    if not events:
        await update.message.reply_text(
            "هنوز هیچ امتحان یا تکلیفی ثبت نکردی! 📅\n\n"
            "برای ثبت اولین رویداد از دستور /addevent استفاده کن."
        )
        return

    message = "📅 فهرست امتحانات و تکالیف تو:\n\n"

    for index, event in enumerate(events, start=1):

        event_id, course_name, title, event_type, event_date, description = event

        message += (
            f"**{index}. {title}**\n"
            f"📚 درس: {course_name}\n"
            f"📂 نوع: {event_type}\n"
            f"📅 تاریخ شمسی: {format_event_date(event_date)}\n"
            f"📅 تاریخ میلادی: {event_date}\n"
            f"📝 توضیحات: {description or 'ندارد'}\n"
            "━━━━━━━━━━━━━━\n"
        )

    await update.message.reply_text(
        message,
        parse_mode="Markdown"
    )

# Show student's profile
async def my_profile(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    user = update.effective_user

    student = get_student(user.id)

    if not student:
        await update.message.reply_text(
            "ابتدا باید ثبت‌نام کنی. از /start استفاده کن."
        )
        return

    courses = get_courses(user.id)

    total_units = sum(course[4] for course in courses)

    message = (
        "👤 پروفایل دانشجو\n\n"
        f"📝 نام و نام خانوادگی: {student[1]}\n"
        f"🎓 ترم تحصیلی: {student[2]}\n"
        f"📚 تعداد دروس ثبت‌شده: {len(courses)}\n"
        f"📖 مجموع واحدهای اخذشده: {total_units:g}\n"
    )

    await update.message.reply_text(message)

# Show bot guide
async def show_guide(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    message = (
        "ℹ️ راهنمای دستیار آموزشی\n\n"
        "📚 مدیریت دروس:\n"
        "/addcourse - ثبت درس\n"
        "/mycourses - مشاهده دروس\n"
        "/editcourse - ویرایش درس\n"
        "/deletecourse - حذف درس\n\n"
        "📅 مدیریت امتحانات و تکالیف:\n"
        "/addevent - ثبت رویداد\n"
        "/myevents - مشاهده رویدادها\n"
        "/editevent - ویرایش رویداد\n"
        "/deleteevent - حذف رویداد\n\n"
        "برای لغو عملیات در حال انجام:\n"
        "/cancel\n\n"
        "یادآوری رویدادها به‌صورت خودکار "
        "در زمان‌های تعیین‌شده ارسال می‌شه."
    )

    await update.message.reply_text(message)

def convert_to_gregorian(date_text):
    translation = str.maketrans(
        "۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩",
        "01234567890123456789"
    )

    date_text = date_text.translate(translation)
    date_text = date_text.strip().replace("-", "/")

    try:
        parts = date_text.split("/")

        if len(parts) != 3:
            return None

        year, month, day = map(int, parts)

        if 1300 <= year <= 1600:
            # Jalali date
            jalali_date = jdatetime.date(year, month, day)
            gregorian_date = jalali_date.togregorian()

        else:
            # Gregorian date
            gregorian_date = date(year, month, day)

        if gregorian_date < datetime.now(TEHRAN_TZ).date():
            return None

        return gregorian_date.isoformat()

    except ValueError:
        return None

def format_event_date(date_text):
    gregorian_date = datetime.strptime(
        date_text,
        "%Y-%m-%d"
    ).date()

    jalali_date = jdatetime.date.fromgregorian(
        date=gregorian_date
    )

    return (
        f"{jalali_date.year:04d}/"
        f"{jalali_date.month:02d}/"
        f"{jalali_date.day:02d}"
    )

async def receive_event_date(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    date_text = update.message.text.strip()

    event_date = convert_to_gregorian(date_text)

    if event_date is None:
        await update.message.reply_text(
            "📅 تاریخ رویداد رو وارد کن.\n\n"
            "می‌تونی تاریخ رو به یکی از دو تقویم وارد کنی:\n\n"
            "شمسی: 1405/10/15\n"
            "میلادی: 2027-01-05\n\n"
            "اعداد فارسی و انگلیسی هر دو قابل قبول هستند."  
        )
        return WAITING_FOR_EVENT_DATE

    context.user_data["event_date"] = event_date

    await update.message.reply_text(
        "📝 اگر توضیحات بیشتری برای این رویداد داری، وارد کن.\n\n"
        "اگر توضیحی نداری، عبارت «ندارد» رو بفرست."
    )

    return WAITING_FOR_EVENT_DESCRIPTION

async def delete_event_start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user = update.effective_user

    events = get_events(user.id)

    if not events:
        await update.message.reply_text(
            "هنوز هیچ رویدادی ثبت نکردی."
        )
        return ConversationHandler.END

    message = "🗑️ شناسه رویدادی که می‌خوای حذف کنی رو وارد کن:\n\n"

    for event in events:
        event_id, course_name, title, event_type, event_date, description = event

        message += (
            f"شناسه: {event_id}\n"
            f"عنوان: {title}\n"
            f"درس: {course_name}\n"
            f"نوع: {event_type}\n"
            f"تاریخ: {format_event_date(event_date)}\n"
            "------------------\n"
        )

    message += "\nبرای لغو عملیات /cancel رو بفرست."

    await update.message.reply_text(message)

    return WAITING_FOR_DELETE_EVENT_ID

async def receive_delete_event_id(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user = update.effective_user
    text = update.message.text.strip()

    if not text.isdigit():
        await update.message.reply_text(
            "لطفاً شناسه رویداد رو به‌صورت عدد وارد کن."
        )
        return WAITING_FOR_DELETE_EVENT_ID

    event_id = int(text)

    success = delete_event(user.id, event_id)

    if success:
        await update.message.reply_text(
            "✅ رویداد با موفقیت حذف شد."
        )
    else:
        await update.message.reply_text(
            "❌ رویدادی با این شناسه در فهرست تو پیدا نشد."
        )

    return ConversationHandler.END

async def edit_event_start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user = update.effective_user

    events = get_events(user.id)

    if not events:
        await update.message.reply_text(
            "هنوز هیچ رویدادی ثبت نکردی."
        )
        return ConversationHandler.END

    message = "✏️ شناسه رویدادی که می‌خوای ویرایش کنی رو وارد کن:\n\n"

    for event in events:
        event_id, course_name, title, event_type, event_date, description = event

        message += (
            f"شناسه: {event_id}\n"
            f"عنوان: {title}\n"
            f"درس: {course_name}\n"
            f"نوع: {event_type}\n"
            f"تاریخ: {format_event_date(event_date)}\n"
            "------------------\n"
        )

    message += "\nبرای لغو عملیات /cancel رو بفرست."

    await update.message.reply_text(message)

    return WAITING_FOR_EDIT_EVENT_ID

async def receive_edit_event_id(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user = update.effective_user
    text = update.message.text.strip()

    if not text.isdigit():
        await update.message.reply_text(
            "لطفاً شناسه رویداد رو به‌صورت عدد وارد کن."
        )
        return WAITING_FOR_EDIT_EVENT_ID

    event_id = int(text)

    events = get_events(user.id)

    selected_event = None

    for event in events:
        if event[0] == event_id:
            selected_event = event
            break

    if selected_event is None:
        await update.message.reply_text(
            "رویدادی با این شناسه در فهرست تو وجود نداره."
        )
        return WAITING_FOR_EDIT_EVENT_ID

    context.user_data["edit_event_id"] = event_id

    await update.message.reply_text(
        f"رویداد انتخاب‌شده: {selected_event[2]}\n\n"
        "عنوان جدید رو وارد کن."
    )

    return WAITING_FOR_EDIT_EVENT_TITLE

async def receive_edit_event_title(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    title = update.message.text.strip()

    if not title:
        await update.message.reply_text(
            "لطفاً عنوان معتبر وارد کن."
        )
        return WAITING_FOR_EDIT_EVENT_TITLE

    context.user_data["edit_event_title"] = title

    await update.message.reply_text(
        "نوع جدید رویداد رو وارد کن:\n\n"
        "امتحان\n"
        "تکلیف"
    )

    return WAITING_FOR_EDIT_EVENT_TYPE

async def receive_edit_event_type(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    event_type = update.message.text.strip()

    if event_type not in ["امتحان", "تکلیف"]:
        await update.message.reply_text(
            "لطفاً فقط «امتحان» یا «تکلیف» رو وارد کن."
        )
        return WAITING_FOR_EDIT_EVENT_TYPE

    context.user_data["edit_event_type"] = event_type

    await update.message.reply_text(
        "تاریخ جدید رو وارد کن.\n\n"
        "شمسی: 1405/10/15\n"
        "میلادی: 2027-01-05"
    )

    return WAITING_FOR_EDIT_EVENT_DATE

async def receive_edit_event_date(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    date_text = update.message.text.strip()

    event_date = convert_to_gregorian(date_text)

    if event_date is None:
        await update.message.reply_text(
            "❌ تاریخ معتبر نیست یا در گذشته قرار داره.\n\n"
            "شمسی: 1405/10/15\n"
            "میلادی: 2027-01-05"
        )
        return WAITING_FOR_EDIT_EVENT_DATE

    context.user_data["edit_event_date"] = event_date

    await update.message.reply_text(
        "توضیحات جدید رو وارد کن.\n\n"
        "اگر توضیحی نداری، عبارت «ندارد» رو بفرست."
    )

    return WAITING_FOR_EDIT_EVENT_DESCRIPTION

async def receive_edit_event_description(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user = update.effective_user

    description = update.message.text.strip()

    if description.lower() == "ندارد":
        description = ""

    event_id = context.user_data["edit_event_id"]
    title = context.user_data["edit_event_title"]
    event_type = context.user_data["edit_event_type"]
    event_date = context.user_data["edit_event_date"]

    success = update_event(
        user.id,
        event_id,
        title,
        event_type,
        event_date,
        description
    )

    if success:
        await update.message.reply_text(
            "✅ رویداد با موفقیت ویرایش شد!\n\n"
            f"عنوان: {title}\n"
            f"نوع: {event_type}\n"
            f"تاریخ شمسی: {format_event_date(event_date)}\n"
            f"تاریخ میلادی: {event_date}\n"
            f"توضیحات: {description or 'ندارد'}\n\n"
            "برای مشاهده رویدادها از /myevents استفاده کن."
        )
    else:
        await update.message.reply_text(
            "❌ ویرایش رویداد انجام نشد."
        )

    context.user_data.clear()

    return ConversationHandler.END

def create_reminder_message(
    course_name,
    title,
    event_type,
    days_left,
    reminder_key
):

    if event_type == "تکلیف":

        if reminder_key == "homework_7_days":
            return (
                f"📚 یادآوری تکلیف\n\n"
                f"درس: {course_name}\n"
                f"عنوان تکلیف: {title}\n\n"
                f"⏳ فقط ۷ روز تا موعد تحویل تکلیف باقی مونده.\n"
                f"بهتره از همین حالا براش برنامه‌ریزی کنی!"
            )

        elif reminder_key == "homework_1_day":
            return (
                f"⚠️ یادآوری مهم تکلیف\n\n"
                f"درس: {course_name}\n"
                f"عنوان تکلیف: {title}\n\n"
                f"فقط یک روز تا موعد تحویل باقی مونده!\n"
                f"مطمئن شو که کارهات رو به‌موقع انجام می‌دی."
            )

        elif reminder_key == "homework_due_10am":
            return (
                f"📌 امروز موعد تحویل تکلیفه!\n\n"
                f"درس: {course_name}\n"
                f"عنوان تکلیف: {title}\n\n"
                f"امروز آخرین مهلت تحویل این تکلیفه.\n"
                f"موفق باشی!"
            )

        elif reminder_key == "homework_due_5pm":
            return (
                f"🔔 یادآوری دوم تکلیف\n\n"
                f"درس: {course_name}\n"
                f"عنوان تکلیف: {title}\n\n"
                f"امروز موعد تحویل این تکلیفه.\n"
                f"اگر هنوز تحویلش ندادی، حواست باشه فرصت زیادی باقی نمونده!"
            )

    elif event_type == "امتحان":

        if reminder_key == "exam_10_days":
            return (
                f"📖 یادآوری امتحان\n\n"
                f"درس: {course_name}\n"
                f"عنوان: {title}\n\n"
                f"۱۰ روز تا امتحان باقی مونده.\n"
                f"برای مطالعه‌ات برنامه‌ریزی کن."
            )

        elif reminder_key == "exam_7_days":
            return (
                f"📖 یادآوری امتحان\n\n"
                f"درس: {course_name}\n"
                f"عنوان: {title}\n\n"
                f"یک هفته تا امتحان باقی مونده.\n"
                f"امیدوارم مطالعه‌ات طبق برنامه پیش بره!"
            )

        elif reminder_key == "exam_4_days":
            return (
                f"⏳ امتحان نزدیکه!\n\n"
                f"درس: {course_name}\n"
                f"عنوان: {title}\n\n"
                f"۴ روز تا امتحان باقی مونده.\n"
                f"مرور مطالب رو جدی‌تر دنبال کن."
            )

        elif reminder_key == "exam_2_days":
            return (
                f"⚠️ یادآوری امتحان\n\n"
                f"درس: {course_name}\n"
                f"عنوان: {title}\n\n"
                f"فقط ۲ روز تا امتحان باقی مونده.\n"
                f"روی جمع‌بندی و مرور تمرکز کن."
            )

        elif reminder_key == "exam_1_day":
            return (
                f"📌 فردا امتحان داری!\n\n"
                f"درس: {course_name}\n"
                f"عنوان: {title}\n\n"
                f"فقط یک روز تا امتحان باقی مونده.\n"
                f"امیدوارم با آمادگی کامل سر جلسه حاضر بشی!"
            )

        elif reminder_key == "exam_due_7am":
            return (
                f"🎓 امروز روز امتحانه!\n\n"
                f"درس: {course_name}\n"
                f"عنوان: {title}\n\n"
                f"تمام تلاشت رو کردی؛ حالا با آرامش و اعتمادبه‌نفس سر جلسه حاضر شو.\n\n"
                f"برات آرزوی موفقیت دارم! 🌟"
            )

    return None

async def send_event_reminder(
    context,
    user_id,
    event_id,
    course_name,
    title,
    event_type,
    days_left,
    reminder_key
):

    if is_reminder_sent(event_id, reminder_key):
        return

    message = create_reminder_message(
        course_name,
        title,
        event_type,
        days_left,
        reminder_key
    )

    if message is None:
        return

    await context.bot.send_message(
        chat_id=user_id,
        text=message
    )

    save_reminder_log(event_id, reminder_key)

async def check_event_reminders(context, check_hour):

    today = datetime.now(TEHRAN_TZ).date()

    events = get_all_events()

    for event in events:

        user_id = event[0]
        event_id = event[1]
        course_name = event[2]
        title = event[3]
        event_type = event[4]
        event_date = event[5]

        try:
            target_date = date.fromisoformat(event_date)
        except (ValueError, TypeError):
            continue

        days_left = (target_date - today).days

        reminder_key = None

        if event_type == "تکلیف":

            if check_hour == 10:

                if days_left == 7:
                    reminder_key = "homework_7_days"

                elif days_left == 1:
                    reminder_key = "homework_1_day"

                elif days_left == 0:
                    reminder_key = "homework_due_10am"

            elif check_hour == 17 and days_left == 0:

                reminder_key = "homework_due_5pm"

        elif event_type == "امتحان":

            if check_hour == 10:

                if days_left == 10:
                    reminder_key = "exam_10_days"

                elif days_left == 7:
                    reminder_key = "exam_7_days"

                elif days_left == 4:
                    reminder_key = "exam_4_days"

                elif days_left == 2:
                    reminder_key = "exam_2_days"

                elif days_left == 1:
                    reminder_key = "exam_1_day"

            elif check_hour == 7 and days_left == 0:

                reminder_key = "exam_due_7am"

        if reminder_key is None:
            continue

        try:

            await send_event_reminder(
                context,
                user_id,
                event_id,
                course_name,
                title,
                event_type,
                days_left,
                reminder_key
            )

        except Exception as error:

            print(
                f"Reminder error | "
                f"Event ID: {event_id} | "
                f"User ID: {user_id} | "
                f"Error: {error}"
            )

async def morning_exam_reminders(context):
    await check_event_reminders(context, 7)


async def daily_reminders(context):
    await check_event_reminders(context, 10)


async def afternoon_homework_reminders(context):
    await check_event_reminders(context, 17)


# Test reminder messages
async def test_reminders(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    user = update.effective_user

    student = get_student(user.id)

    if not student:
        await update.message.reply_text(
            "ابتدا باید با /start ثبت‌نام کنی."
        )
        return

    # Test homework reminder
    homework_message = create_reminder_message(
        course_name="آمار مهندسی",
        title="تکلیف شماره ۳",
        event_type="تکلیف",
        days_left=1,
        reminder_key="homework_1_day"
    )

    # Test exam reminder
    exam_message = create_reminder_message(
        course_name="تحقیق در عملیات ۱",
        title="امتحان پایان‌ترم",
        event_type="امتحان",
        days_left=0,
        reminder_key="exam_due_7am"
    )

    await update.message.reply_text(
        "🧪 شروع تست سیستم یادآوری..."
    )

    await context.bot.send_message(
        chat_id=user.id,
        text=homework_message
    )

    await context.bot.send_message(
        chat_id=user.id,
        text=exam_message
    )

    await update.message.reply_text(
        "✅ تست ارسال پیام‌های یادآوری با موفقیت انجام شد."
    )


# Main function
def main():

    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN was not found!")

    # Create database
    create_database()

    app = Application.builder().token(BOT_TOKEN).build()

    # Registration conversation
    registration_handler = ConversationHandler(

        entry_points=[
            CommandHandler("start", start)
        ],

        states={

            WAITING_FOR_NAME: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_name
                )
            ],

            WAITING_FOR_SEMESTER: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_semester
                )
            ]

        },

        fallbacks=[
            CommandHandler("cancel", cancel)
        ]
    )


    # Course registration conversation
    course_handler = ConversationHandler(

        entry_points=[
            CommandHandler("addcourse", add_course_start),

            MessageHandler(
                filters.Regex("^➕ ثبت درس$"),
                add_course_start
            )
        ],

        states={

            WAITING_FOR_COURSE_NAME: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_course_name
                )
            ],

            WAITING_FOR_PROFESSOR: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_professor
                )
            ],

            WAITING_FOR_COURSE_CODE: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_course_code
                )
            ],

            WAITING_FOR_UNITS: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_units
                )
            ]

        },

        fallbacks=[
            CommandHandler("cancel", cancel_operation)
        ]
    )
        # Delete course conversation
    delete_handler = ConversationHandler(

        entry_points=[
            CommandHandler("deletecourse", delete_course_command),

            MessageHandler(
                filters.Regex("^🗑️ حذف درس$"),
                delete_course_command
            )
        ],

        states={
            WAITING_FOR_DELETE_ID: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_delete_id
                )
            ]
        },

        fallbacks=[
            CommandHandler("cancel", cancel_delete)
        ]
    )


    # Edit course conversation
    edit_handler = ConversationHandler(

        entry_points=[
            CommandHandler("editcourse", edit_course_start),

            MessageHandler(
                filters.Regex("^✏️ ویرایش درس$"),
                edit_course_start
            )
        ],

        states={
            WAITING_FOR_EDIT_ID: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_edit_id
                )
            ],

            WAITING_FOR_EDIT_NAME: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_edit_name
                )
            ],

            WAITING_FOR_EDIT_PROFESSOR: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_edit_professor
                )
            ],

            WAITING_FOR_EDIT_CODE: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_edit_code
                )
            ],

            WAITING_FOR_EDIT_UNITS: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_edit_units
                )
            ]
        },

        fallbacks=[
            CommandHandler("cancel", cancel_operation)
        ]
    )


    # Add event conversation
    event_handler = ConversationHandler(

        entry_points=[
            CommandHandler("addevent", add_event_start),

            MessageHandler(
                filters.Regex("^➕ ثبت رویداد$"),
                add_event_start
            )
        ],

        states={
            WAITING_FOR_EVENT_COURSE: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_event_course
                )
            ],

            WAITING_FOR_EVENT_TITLE: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_event_title
                )
            ],

            WAITING_FOR_EVENT_TYPE: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_event_type
                )
            ],

            WAITING_FOR_EVENT_DATE: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_event_date
                )
            ],

            WAITING_FOR_EVENT_DESCRIPTION: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_event_description
                )
            ]
        },

        fallbacks=[
            CommandHandler("cancel", cancel_operation)
        ]
    )


    # Delete event conversation
    delete_event_handler = ConversationHandler(

        entry_points=[
            CommandHandler("deleteevent", delete_event_start),

            MessageHandler(
                filters.Regex("^🗑️ حذف رویداد$"),
                delete_event_start
            )
        ],

        states={
            WAITING_FOR_DELETE_EVENT_ID: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_delete_event_id
                )
            ]
        },

        fallbacks=[
            CommandHandler("cancel", cancel_operation)
        ]
    )


    # Edit event conversation
    edit_event_handler = ConversationHandler(

        entry_points=[
            CommandHandler("editevent", edit_event_start),

            MessageHandler(
                filters.Regex("^✏️ ویرایش رویداد$"),
                edit_event_start
            )
        ],

        states={
            WAITING_FOR_EDIT_EVENT_ID: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_edit_event_id
                )
            ],

            WAITING_FOR_EDIT_EVENT_TITLE: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_edit_event_title
                )
            ],

            WAITING_FOR_EDIT_EVENT_TYPE: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_edit_event_type
                )
            ],

            WAITING_FOR_EDIT_EVENT_DATE: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_edit_event_date
                )
            ],

            WAITING_FOR_EDIT_EVENT_DESCRIPTION: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    receive_edit_event_description
                )
            ]
        },

        fallbacks=[
            CommandHandler("cancel", cancel_operation)
        ]
    )

    # Registration handler
    app.add_handler(registration_handler)

    # Course registration
    app.add_handler(course_handler)

    # My courses - menu button
    app.add_handler(
        MessageHandler(
            filters.Regex("^📚 درس‌های من$"),
            my_courses
        )
    )

    # My courses - command
    app.add_handler(
        CommandHandler("mycourses", my_courses)
    )

    # Delete course
    app.add_handler(delete_handler)

    # Edit course
    app.add_handler(edit_handler)

    # Add event
    app.add_handler(event_handler)

    # My events - menu button
    app.add_handler(
        MessageHandler(
            filters.Regex("^📅 امتحانات و تکالیف$"),
            my_events
        )
    )

    # My events - command
    app.add_handler(
        CommandHandler("myevents", my_events)
    )

    # Delete event
    app.add_handler(delete_event_handler)

    # Edit event
    app.add_handler(edit_event_handler)

    # My profile - menu button
    app.add_handler(
        MessageHandler(
            filters.Regex("^👤 پروفایل من$"),
            my_profile
        )
    )
    
    # Help - menu button
    app.add_handler(
        MessageHandler(
            filters.Regex("^ℹ️ راهنما$"),
            show_guide
        )
    )

    # Test reminders
    app.add_handler(
        CommandHandler("testreminder", test_reminders)
    )

    if app.job_queue is None:
        raise RuntimeError(
            "JobQueue is not available. "
            "Install python-telegram-bot[job-queue]."
        )

    # یادآوری امتحان در روز امتحان - ساعت 7 صبح
    app.job_queue.run_daily(
        callback=morning_exam_reminders,
        time=time(hour=7, minute=0, tzinfo=TEHRAN_TZ),
        name="morning_exam_reminders"
    )

    # یادآوری‌های روزانه - ساعت 10 صبح
    app.job_queue.run_daily(
        callback=daily_reminders,
        time=time(hour=10, minute=0, tzinfo=TEHRAN_TZ),
        name="daily_reminders"
    )

    # یادآوری دوم تکالیف در روز موعد - ساعت 5 عصر
    app.job_queue.run_daily(
        callback=afternoon_homework_reminders,
        time=time(hour=17, minute=0, tzinfo=TEHRAN_TZ),
        name="afternoon_homework_reminders"
    )

    print("Educational Assistant is running...")

    app.run_polling()


if __name__ == "__main__":
    main()
