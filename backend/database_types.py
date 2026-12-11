
from sqlalchemy.types import TypeDecorator, Boolean


class CompatibleBoolean(TypeDecorator):
    impl = Boolean
    cache_ok = True

    def process_result_value(self, value, dialect):
        if value is None:
            return None

        if isinstance(value, bool):
            return value

        if isinstance(value, (int, float)):
            return value != 0

        if isinstance(value, bytes):
            value = value.decode("utf-8", errors="replace")

        if isinstance(value, str):
            value = value.strip().lower()

            if value in ("0", "\x00", "false", "f", ""):
                return False

            if value in ("1", "\x01", "true", "t"):
                return True

        raise ValueError(
            f"Unexpected Boolean value from database: {value!r}"
        )
