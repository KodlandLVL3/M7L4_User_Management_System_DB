import os
import sqlite3

import pytest

from registration.registration import (
    create_db,
    add_user,
    authenticate_user,
    display_users,
    user_choice,
    main,
)


@pytest.fixture(scope="module")
def setup_database():
    create_db()
    yield
    try:
        os.remove('users.db')
    except PermissionError:
        pass


@pytest.fixture
def connection():
    conn = sqlite3.connect('users.db')
    yield conn
    conn.close()


def test_create_db(setup_database, connection):
    """Таблица users должна появиться после create_db."""
    cursor = connection.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users';")
    assert cursor.fetchone()


def test_add_new_user(setup_database, connection):
    """Пользователь сохраняется в базе."""
    add_user('testuser', 'testuser@example.com', 'password123')
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM users WHERE username='testuser';")
    assert cursor.fetchone()


def test_add_user_returns_true(setup_database):
    """При успешном добавлении add_user возвращает True."""
    assert add_user('return_user', 'return@example.com', 'pass') is True


def test_add_existing_username(setup_database, connection):
    """Логин повторно добавить нельзя, старые данные не меняются."""
    add_user('duplicate_user', 'first@example.com', 'pass1')
    assert add_user('duplicate_user', 'second@example.com', 'pass2') is False

    cursor = connection.cursor()
    cursor.execute("SELECT email, password FROM users WHERE username='duplicate_user';")
    rows = cursor.fetchall()
    assert len(rows) == 1
    assert rows[0] == ('first@example.com', 'pass1')


def test_authenticate_success(setup_database):
    """Верные логин и пароль проходят проверку."""
    add_user('auth_user', 'auth@example.com', 'correct_password')
    assert authenticate_user('auth_user', 'correct_password') is True


def test_authenticate_nonexistent_user(setup_database):
    """Несуществующего пользователя не пускает."""
    assert authenticate_user('no_such_user', 'any_password') is False


def test_authenticate_wrong_password(setup_database):
    """С неправильным паролем вход запрещён."""
    add_user('wrong_pass_user', 'wp@example.com', 'right_password')
    assert authenticate_user('wrong_pass_user', 'wrong_password') is False


def test_display_users(setup_database, capsys):
    """display_users печатает логины и почту, пароль не выводит."""
    add_user('display_user', 'display@example.com', 'secret_password')
    display_users()
    out = capsys.readouterr().out
    assert "Логин: display_user, Электронная почта: display@example.com" in out
    assert "secret_password" not in out


def test_user_choice(monkeypatch, capsys):
    """Пункт меню возвращается как строка."""
    monkeypatch.setattr('builtins.input', lambda prompt='': '1')
    assert user_choice() == '1'
    out = capsys.readouterr().out
    assert "1. Авторизоваться" in out
    assert "2. Зарегистрироваться" in out


def test_main_authorization_success(setup_database, monkeypatch, capsys):
    """Вход с правильным паролем через main."""
    add_user('main_auth_user', 'main_auth@example.com', 'main_pass')
    answers = iter(['1', 'main_auth_user', 'main_pass'])
    monkeypatch.setattr('builtins.input', lambda prompt='': next(answers))
    main()
    assert "Авторизация успешна." in capsys.readouterr().out


def test_main_authorization_failure(setup_database, monkeypatch, capsys):
    """Вход с неправильным паролем через main."""
    add_user('main_fail_user', 'main_fail@example.com', 'main_pass')
    answers = iter(['1', 'main_fail_user', 'bad_pass'])
    monkeypatch.setattr('builtins.input', lambda prompt='': next(answers))
    main()
    assert "Неверный логин или пароль." in capsys.readouterr().out


def test_main_registration(setup_database, connection, monkeypatch):
    """Регистрация нового пользователя через main."""
    answers = iter(['2', 'main_new_user', 'main_new@example.com', 'new_pass'])
    monkeypatch.setattr('builtins.input', lambda prompt='': next(answers))
    main()
    cursor = connection.cursor()
    cursor.execute("SELECT email, password FROM users WHERE username='main_new_user';")
    assert cursor.fetchone() == ('main_new@example.com', 'new_pass')


def test_main_invalid_choice(setup_database, monkeypatch, capsys):
    """Неверный пункт меню."""
    answers = iter(['3'])
    monkeypatch.setattr('builtins.input', lambda prompt='': next(answers))
    main()
    assert "Неверный ввод." in capsys.readouterr().out


def test_script_entry_point(setup_database, monkeypatch):
    """Модуль можно запустить как скрипт."""
    import runpy

    answers = iter(['3'])
    monkeypatch.setattr('builtins.input', lambda prompt='': next(answers))
    with pytest.warns(RuntimeWarning):
        runpy.run_module('registration.registration', run_name='__main__')


def test_username_case_sensitive(setup_database):
    """Логины User и user считаются разными."""
    assert add_user('CaseUser', 'case1@example.com', 'pass') is True
    assert add_user('caseuser', 'case2@example.com', 'pass') is True


def test_add_user_without_email(setup_database, connection):
    """Без почты пользователь не добавится, add_user вернёт False."""
    assert add_user('no_email_user', None, 'pass') is False
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM users WHERE username='no_email_user';")
    assert cursor.fetchone() is None


def test_authenticate_empty_password(setup_database):
    """Пустой пароль не подходит к пользователю с обычным паролем."""
    add_user('empty_pass_user', 'empty@example.com', 'some_pass')
    assert authenticate_user('empty_pass_user', '') is False


def test_main_registration_duplicate_username(setup_database, connection, monkeypatch):
    """Через main нельзя зарегистрировать уже занятый логин."""
    add_user('main_dup_user', 'old@example.com', 'old_pass')
    answers = iter(['2', 'main_dup_user', 'new@example.com', 'new_pass'])
    monkeypatch.setattr('builtins.input', lambda prompt='': next(answers))
    main()
    cursor = connection.cursor()
    cursor.execute("SELECT email, password FROM users WHERE username='main_dup_user';")
    assert cursor.fetchall() == [('old@example.com', 'old_pass')]


def test_add_user_invalid_email(setup_database, connection):
    """Почта без @, точки или домена не принимается."""
    for bad_email in ['userexample.com', 'user@example', 'user@.com', 'user@example.', '@example.com', '']:
        assert add_user('bad_email_user', bad_email, 'pass') is False
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM users WHERE username='bad_email_user';")
    assert cursor.fetchone() is None


def test_add_user_valid_email(setup_database):
    """Нормальные адреса с разными доменами проходят."""
    assert add_user('mail_ru_user', 'user@mail.ru', 'pass') is True
    assert add_user('mail_com_user', 'user.name@sub.example.com', 'pass') is True
    assert add_user('mail_org_user', 'u@site.org', 'pass') is True


def test_main_registration_invalid_email(setup_database, connection, monkeypatch, capsys):
    """Через main пользователь с плохой почтой не регистрируется."""
    answers = iter(['2', 'bad_main_email', 'bad-email', 'pass'])
    monkeypatch.setattr('builtins.input', lambda prompt='': next(answers))
    main()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM users WHERE username='bad_main_email';")
    assert cursor.fetchone() is None
    assert "Неверная почта или логин уже занят." in capsys.readouterr().out
