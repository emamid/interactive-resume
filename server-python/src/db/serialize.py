# Helpers that make SQLAlchemy values look like Sequelize's toJSON().
# Sequelize reads SQLite, coerces DATE and BOOLEAN, then Express res.json runs JSON.stringify.

from datetime import datetime, timezone


def sequelize_date(value) -> str | None:
    # -> str | None means this returns a string or None (null).
    # A Sequelize DATE becomes a JavaScript Date. JSON.stringify calls toISOString(),
    # so "2018-11-14T00:00:00.000+00:00" in the file is sent as "2018-11-14T00:00:00.000Z".
    if value is None or value == "":
        return None
    text = str(value).replace("Z", "+00:00")
    parsed = datetime.fromisoformat(text)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    parsed = parsed.astimezone(timezone.utc)
    milliseconds = parsed.microsecond // 1000
    # f"..." is a template literal. :03d prints the number in 3 digits, with leading zeros.
    return parsed.strftime("%Y-%m-%dT%H:%M:%S.") + f"{milliseconds:03d}Z"


def sequelize_boolean(value):
    # DataTypes.BOOLEAN. null stays null. SQLite may store 1/0 or the text "true".
    if value is None:
        return None
    # isinstance(value, str) is typeof value === "string".
    # `x in (a, b)` is x === a || x === b. The parentheses build a tuple, a fixed list.
    if isinstance(value, str):
        return value.lower() in ("true", "1")
    return bool(value)
