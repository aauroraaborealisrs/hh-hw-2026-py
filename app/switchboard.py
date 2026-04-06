from __future__ import annotations

from dataclasses import dataclass

from app.users import User
from app.users.foreign_user import ForeignUser
from app.users.local_user import LocalUser


LOCAL_PHONE_PREFIX = "+7"


@dataclass(slots=True)
class ActiveCall:
    caller: User
    receiver: User

    @property
    def is_cross_border(self) -> bool:
        return type(self.caller) is not type(self.receiver)


class Switchboard:
    def __init__(self) -> None:
        self._active_calls: list[ActiveCall] = []
        self._cross_border_calls_count: int = 0

    @staticmethod
    def _parse_raw_call(raw_call: str) -> tuple[str, str, str, str, str, str]:
        parts = [part.strip() for part in raw_call.split(",")]

        if len(parts) != 6:
            raise ValueError("raw_call must contain exactly 6 arguments")

        caller_id, caller_name, caller_phone, receiver_id, receiver_name, receiver_phone = parts

        if not caller_id or not receiver_id:
            raise ValueError("User id cannot be empty")

        if not caller_name or not receiver_name:
            raise ValueError("User fullname cannot be empty")

        if not caller_phone or not receiver_phone:
            raise ValueError("How do you call without a phone?")

        return (
            caller_id,
            caller_name,
            caller_phone,
            receiver_id,
            receiver_name,
            receiver_phone,
        )

    @staticmethod
    def _parse_user_id(raw_user_id: str) -> int:
        try:
            user_id = int(raw_user_id)
        except ValueError as exc:
            raise ValueError("User id must be an integer") from exc

        if user_id <= 0:
            raise ValueError("User id must be positive")

        return user_id

    @staticmethod
    def _validate_phone(phone: str) -> None:
        if not phone.startswith("+"):
            raise ValueError("User phone must start with '+'")

        digits = phone[1:]
        if not digits.isdigit():
            raise ValueError("User phone must contain only digits after '+'")
        
        if len(digits) < 7 or len(digits) > 15:
            raise ValueError("User phone must be between 7 and 15 digits")
    
    @staticmethod
    def _validate_fullname(fullname: str) -> None:
        if not fullname.strip():
            raise ValueError("User fullname cannot be empty")

        if not all(char.isalpha() or char.isspace() for char in fullname):
            raise ValueError("User fullname must contain only letters and spaces")

        if not any(char.isalpha() for char in fullname):
            raise ValueError("User fullname must contain at least one letter")

    def _create_user(self, user_id: str, fullname: str, phone: str) -> User:
        parsed_user_id = self._parse_user_id(user_id)
        self._validate_fullname(fullname)
        self._validate_phone(phone)

        user_class = LocalUser if phone.startswith(LOCAL_PHONE_PREFIX) else ForeignUser
        return user_class(id=parsed_user_id, fullname=fullname, phone=phone)

    def register_call(self, raw_call: str) -> ActiveCall:
        '''
        Метод должен принимать только 1 строку и возвращать класс ActiveCall.
        На входе строка должна быть вида "caller_id,caller_name,caller_phone,reciever_id,reciever_name,reciever_phone"

        Например: "1001,Иван Петров,+71234567890,1085,Адам Яковлев,+71255556666"
        '''
        (
            caller_id,
            caller_name,
            caller_phone,
            receiver_id,
            receiver_name,
            receiver_phone,
        ) = self._parse_raw_call(raw_call)

        caller = self._create_user(caller_id, caller_name, caller_phone)
        receiver = self._create_user(receiver_id, receiver_name, receiver_phone)

        if caller.id == receiver.id:
            raise ValueError("Caller and receiver must be different users")

        active_call = ActiveCall(caller=caller, receiver=receiver)
        self._active_calls.append(active_call)

        if active_call.is_cross_border:
            self._cross_border_calls_count += 1

        return active_call

    def get_active_calls_count(self) -> int:
        return len(self._active_calls)

    def get_cross_border_calls_count(self) -> int:
        return self._cross_border_calls_count
