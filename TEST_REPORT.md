# Отчет о тестировании

Проект: User Management System (M7L4_User_Management_System_DB)
Ветка: feature/tests-coverage
Модуль: registration/registration.py
Дата: 27.12.2026

## Как запустить

```
pip install pytest pytest-cov
python -m pytest --cov=registration --cov-report=term-missing
```

## Результат

Всего тестов: 21, все прошли.
Покрытие registration/registration.py: 100% (59 из 59 строк).

```
Name                           Stmts   Miss  Cover   Missing
------------------------------------------------------------
registration\__init__.py           0      0   100%
registration\registration.py      59      0   100%
------------------------------------------------------------
TOTAL                             59      0   100%
```

## Какие тесты есть

1. test_create_db - проверяет, что таблица users создается
2. test_add_new_user - добавление пользователя в базу
3. test_add_user_returns_true - add_user возвращает True при добавлении
4. test_add_existing_username - повторный логин не добавляется и старые данные не меняются
5. test_authenticate_success - вход с правильным паролем
6. test_authenticate_nonexistent_user - вход с несуществующим логином
7. test_authenticate_wrong_password - вход с неправильным паролем
8. test_display_users - вывод пользователей, пароль не печатается
9. test_user_choice - выбор пункта меню
10. test_main_authorization_success - успешный вход через main
11. test_main_authorization_failure - неуспешный вход через main
12. test_main_registration - регистрация через main
13. test_main_invalid_choice - неверный пункт меню
14. test_script_entry_point - запуск модуля как скрипта
15. test_username_case_sensitive - логины User и user разные
16. test_add_user_without_email - без почты пользователь не добавляется
17. test_authenticate_empty_password - пустой пароль не подходит
18. test_main_registration_duplicate_username - через main нельзя занять чужой логин
19. test_add_user_invalid_email - почта без @ и домена не принимается
20. test_add_user_valid_email - нормальные адреса с разными доменами проходят
21. test_main_registration_invalid_email - через main с плохой почтой не зарегистрироваться

## Что изменено

- registration/registration.py - добавил проверку почты (is_valid_email) в add_user и сообщение об ошибке в main
- tests/test_registration.py - добавлены тесты (было 2, стало 21)
- pytest.ini - убраны import_mode и python_paths, pytest на них ругался
- TEST_REPORT.md - этот отчет
