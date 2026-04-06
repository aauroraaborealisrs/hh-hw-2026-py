import pytest

from app.switchboard import Switchboard
from app.users import ForeignUser, LocalUser


def test_register_call_creates_local_and_foreign_users() -> None:
    switchboard = Switchboard()

    active_call = switchboard.register_call(
        "1,Ivan Ivanov,+79990000000,2,John Smith,+15551234567"
    )

    assert isinstance(active_call.caller, LocalUser)
    assert isinstance(active_call.receiver, ForeignUser)
    assert active_call.caller.id == 1
    assert active_call.receiver.id == 2


def test_register_call_counts_active_calls() -> None:
    switchboard = Switchboard()

    switchboard.register_call(
        "1,Ivan Ivanov,+79990000000,2,Petr Petrov,+78880000000"
    )
    switchboard.register_call(
        "3,John Smith,+15551234567,4,Jane Doe,+33123456789"
    )

    assert switchboard.get_active_calls_count() == 2


def test_register_call_counts_calls_between_local_and_foreign_users() -> None:
    switchboard = Switchboard()

    switchboard.register_call(
        "1,Ivan Ivanov,+79990000000,2,John Smith,+15551234567"
    )
    switchboard.register_call(
        "3,Petr Petrov,+78880000000,4,Maria Petrova,+79991112233"
    )
    switchboard.register_call(
        "5,Jane Doe,+33123456789,6,Alex Doe,+442012345678"
    )

    assert switchboard.get_active_calls_count() == 3
    assert switchboard.get_cross_border_calls_count() == 1

def test_register_call_creates_two_local_users() -> None:
    switchboard = Switchboard()

    active_call = switchboard.register_call(
        "10,Marcus Worm,+79991234567,11,Danil Kolbasenko,+78889990000"
    )

    assert isinstance(active_call.caller, LocalUser)
    assert isinstance(active_call.receiver, LocalUser)
    assert active_call.is_cross_border is False


def test_register_call_creates_two_foreign_users() -> None:
    switchboard = Switchboard()

    active_call = switchboard.register_call(
        "20,Robert Roflgator,+15550000000,21,John Cena,+33123456789"
    )

    assert isinstance(active_call.caller, ForeignUser)
    assert isinstance(active_call.receiver, ForeignUser)
    assert active_call.is_cross_border is False


def test_register_call_strips_spaces() -> None:
    switchboard = Switchboard()

    active_call = switchboard.register_call(
        " 1 , Marcus Worm , +79990000000 , 2 , Robert Roflgator , +15551234567 "
    )

    assert active_call.caller.id == 1
    assert active_call.caller.fullname == "Marcus Worm"
    assert active_call.caller.phone == "+79990000000"
    assert active_call.receiver.id == 2
    assert active_call.receiver.fullname == "Robert Roflgator"
    assert active_call.receiver.phone == "+15551234567"

#https://pin.it/3Ll15CDlH

def test_register_call_raises_error_for_invalid_caller_id() -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError, match="User id must be an integer"):
        switchboard.register_call(
            "abc,Marcus Worm,+79990000000,2,Robert Roflgator,+15551234567"
        )


def test_register_call_raises_error_for_empty_caller_name() -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError, match="User fullname cannot be empty"):
        switchboard.register_call(
            "1,   ,+79990000000,2,Robert Roflgator,+15551234567"
        )


def test_register_call_raises_error_for_empty_receiver_name() -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError, match="User fullname cannot be empty"):
        switchboard.register_call(
            "1,Marcus Worm,+79990000000,2,   ,+15551234567"
        )


def test_register_call_raises_error_for_empty_caller_phone() -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError, match="How do you call without a phone?"):
        switchboard.register_call(
            "1,Marcus Worm,   ,2,Robert Roflgator,+15551234567"
        )


def test_register_call_raises_error_for_caller_phone_without_plus() -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError, match=r"User phone must start with '\+'"):
        switchboard.register_call(
            "1,Marcus Worm,79990000000,2,Robert Roflgator,+15551234567"
        )


def test_register_call_raises_error_for_phone_with_letters() -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError, match="User phone must contain only digits after '\\+'"):
        switchboard.register_call(
            "1,Marcus Worm,+7abc123,2,Robert Roflgator,+15551234567"
        )


def test_register_call_raises_error_for_too_short_phone() -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError, match="User phone must be between 7 and 15 digits"):
        switchboard.register_call(
            "1,Marcus Worm,+123456,2,Robert Roflgator,+15551234567"
        )


def test_register_call_raises_error_for_too_long_phone() -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError, match="User phone must be between 7 and 15 digits"):
        switchboard.register_call(
            "1,Marcus Worm,+1234567890123456,2,Robert Roflgator,+15551234567"
        )

def test_register_call_raises_error_for_too_many_fields() -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError, match="raw_call must contain exactly 6 arguments"):
        switchboard.register_call(
            "1,Marcus Worm,+79990000000,2,Robert Roflgator,+15551234567,extra"
        )

def test_register_call_raises_error_for_too_few_fields() -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError, match="raw_call must contain exactly 6 arguments"):
        switchboard.register_call(
            "1,Marcus Worm,+79990000000,2,Robert Roflgator"
        )

def test_register_call_raises_error_for_empty_caller_id() -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError, match="User id cannot be empty"):
        switchboard.register_call(
            "   ,Marcus Worm,+79990000000,2,Robert Roflgator,+15551234567"
        )


def test_register_call_raises_error_for_empty_receiver_id() -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError, match="User id cannot be empty"):
        switchboard.register_call(
            "1,Marcus Worm,+79990000000,   ,Robert Roflgator,+15551234567"
        )

#https://pin.it/3IUznXhHN

def test_register_call_raises_error_for_empty_receiver_phone() -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError, match="How do you call without a phone?"):
        switchboard.register_call(
            "1,Marcus Worm,+79990000000,2,Robert Roflgator,   "
        )

def test_register_call_raises_error_for_name_with_digits() -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError, match="User fullname must contain only letters and spaces"):
        switchboard.register_call(
            "1,Ivan123 Worm,+79990000000,2,Robert Roflgator,+15551234567"
        )

def test_register_call_raises_error_for_name_with_special_symbols() -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError, match="User fullname must contain only letters and spaces"):
        switchboard.register_call(
            "1,Marcus@ Worm,+79990000000,2,Robert Roflgator,+15551234567"
        )

def test_register_call_raises_error_for_user_id_with_spaces_inside() -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError, match="User id must be an integer"):
        switchboard.register_call(
            "1 2,Marcus Worm,+79990000000,2,Robert Roflgator,+15551234567"
        )

def test_register_call_raises_error_for_phone_with_spaces_inside() -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError, match="User phone must contain only digits after '\\+'"):
        switchboard.register_call(
            "1,Marcus Worm,+7 9990000000,2,Robert Roflgator,+15551234567"
        )

def test_register_call_raises_error_for_phone_with_only_plus() -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError, match="User phone must contain only digits after '\\+'"):
        switchboard.register_call(
            "1,Marcus Worm,+,2,Robert Roflgator,+15551234567"
        )

def test_register_call_accepts_phone_with_min_length() -> None:
    switchboard = Switchboard()

    active_call = switchboard.register_call(
        "1,Marcus Worm,+1234567,2,Robert Roflgator,+15551234567"
    )

    assert active_call.caller.phone == "+1234567"


def test_register_call_accepts_phone_with_max_length() -> None:
    switchboard = Switchboard()

    active_call = switchboard.register_call(
        "1,Marcus Worm,+123456789012345,2,Robert Roflgator,+15551234567"
    )

    assert active_call.caller.phone == "+123456789012345"

def test_register_call_raises_error_for_name_only_digits() -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError):
        switchboard.register_call(
            "1,12345,+79990000000,2,Robert Roflgator,+15551234567"
        )

def test_register_call_raises_error_for_invalid_receiver_id() -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError, match="User id must be an integer"):
        switchboard.register_call(
            "1,Marcus Worm,+79990000000,abc,Robert Roflgator,+15551234567"
        )

#https://pin.it/2EMApnhRC

def test_register_call_raises_error_for_receiver_phone_without_plus() -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError, match=r"User phone must start with '\+'"):
        switchboard.register_call(
            "1,Marcus Worm,+79990000000,2,Robert Roflgator,15551234567"
        )


def test_register_call_raises_error_for_receiver_phone_with_letters() -> None:
    switchboard = Switchboard()

    with pytest.raises(
        ValueError,
        match="User phone must contain only digits after '\\+'",
    ):
        switchboard.register_call(
            "1,Marcus Worm,+79990000000,2,Robert Roflgator,+15abc234567"
        )

def test_invalid_call_does_not_change_counts() -> None:
    switchboard = Switchboard()

    switchboard.register_call(
        "1,Marcus Worm,+79990000000,2,Robert Roflgator,+15551234567"
    )

    with pytest.raises(ValueError):
        switchboard.register_call(
            "abc,Marcus Worm,+79990000000,2,Robert Roflgator,+15551234567"
        )

    assert switchboard.get_active_calls_count() == 1
    assert switchboard.get_cross_border_calls_count() == 1

def test_register_call_raises_error_for_negative_receiver_id() -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError, match="User id must be positive"):
        switchboard.register_call(
            "1,Marcus Worm,+79990000000,-2,Robert Roflgator,+15551234567"
        )

def test_register_call_raises_error_for_negative_receiver_id() -> None:
    switchboard = Switchboard()

    with pytest.raises(ValueError, match="User id must be positive"):
        switchboard.register_call(
            "1,Marcus Worm,+79990000000,-2,Robert Roflgator,+15551234567"
        )