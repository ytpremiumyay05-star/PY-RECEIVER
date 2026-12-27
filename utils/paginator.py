from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton


PER_PAGE = 20


def build_accounts_keyboard(sessions, page=0):
    """
    sessions: list of dict (প্রতিটিতে _id, phone_number, user_name, status থাকবে)
    page: 0-based page number
    """
    total = len(sessions)
    total_pages = max(1, (total + PER_PAGE - 1) // PER_PAGE)
    page = max(0, min(page, total_pages - 1))

    start = page * PER_PAGE
    end = start + PER_PAGE
    page_items = sessions[start:end]

    buttons = []
    for s in page_items:
        phone = s.get("phone_number", "Unknown")
        name = s.get("user_name", "") or ""
        status = s.get("status", "active")

        icon = "🟢" if status == "active" else ("🟡" if status == "invalid" else "🔴")
        label = f"{icon} {phone}"
        if name:
            label += f" ({name})"

        buttons.append(
            [InlineKeyboardButton(label, callback_data=f"otp:{s['_id']}")]
        )

    # Navigation row
    nav_row = []
    if page > 0:
        nav_row.append(
            InlineKeyboardButton("◀ Prev", callback_data=f"page:{page - 1}")
        )
    nav_row.append(
        InlineKeyboardButton(f"{page + 1}/{total_pages}", callback_data="noop")
    )
    if page < total_pages - 1:
        nav_row.append(
            InlineKeyboardButton("Next ▶", callback_data=f"page:{page + 1}")
        )
    buttons.append(nav_row)

    # Extra actions
    buttons.append([
        InlineKeyboardButton("🔄 Refresh OTP", callback_data="refresh_otp"),
        InlineKeyboardButton("🔍 Search", callback_data="search_prompt"),
    ])
    buttons.append([
        InlineKeyboardButton("📊 Stats", callback_data="stats"),
        InlineKeyboardButton("🏥 Health Check", callback_data="healthcheck"),
    ])

    return InlineKeyboardMarkup(buttons)
