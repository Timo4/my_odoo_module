# Звіт про міграцію hr_hospital: 19.0.1.0.0 → 19.0.1.3.0

## 1. Середовище та стани коду

Ubuntu 24.04, Odoo 19.0, Python 3.12, PostgreSQL. Користувач БД: `odoo_main`.

Репозиторій: https://github.com/Timo4/my_odoo_module. Стан «до» — гілка `19.0.1.0.0`,
стан «після» — гілка `19.0.1.3.0`. Проміжні гілки: `19.0.1.1.0`, `19.0.1.2.0`.
Номер версії для завдання навмисно встановлено на 19.0.1.0.0.

Команди виконуються з каталогу проєкту при зупиненому Odoo. Репозиторій модулів
лежить у `custom_addons`. Замініть користувача БД на свого.

## 2. База «до» та контрольні числа

    git -C custom_addons switch 19.0.1.0.0
    createdb -U odoo_main -h localhost hospital_upgrade
    python odoo/odoo-bin -c config/odoo.conf -d hospital_upgrade -i hr_hospital --with-demo --stop-after-init

Вручну додано 4 пацієнтів і 4 візитів. Поліси: `123456` (id=3), `007` (id=4),
`AB-1234` (id=5), `9999999999` (id=6).

    pg_dump -U odoo_main -h localhost -Fc hospital_upgrade > before.dump

| Контрольна величина | До | Після 1.1.0 | Після 1.2.0 | Після 1.3.0 |
|---|---|---|---|---|
| Пацієнтів | 6 | 6 | 6 | 6 |
| Візитів | 7 | 7 | 7 | 7 |
| Поліс пацієнта id=5 | AB-1234 | AB-1234 | у примітці | у примітці (AB-1234) |

Запити:

    SELECT count(*) FROM hospital_patient;
    SELECT count(*) FROM hospital_visit;
    SELECT * FROM hospital_patient ORDER BY id;

## 3. Міграції

Команда оновлення (далі «оновлення»):

    python odoo/odoo-bin -c config/odoo.conf -d hospital_upgrade -u hr_hospital --stop-after-init --logfile="$PWD/upgrade.log"
    grep "Running upgrade" upgrade.log

Odoo 19 пише в лог `Running upgrade`, а не `Running migration`, як у тексті завдання.

Відновлення (замість `before.dump` — потрібний дамп):

    pg_restore -U odoo_main -h localhost --clean --if-exists --create -d postgres before.dump

### 3.1. Перейменування (19.0.1.1.0)

**Збій без скрипта.** Версія 19.0.1.1.0 з новою назвою поля, без скрипта.
У лозі: `Deleting 3032@ir.model.fields (hr_hospital.field_hospital_patient__insurance_policy)`. Запит
`SELECT count(policy_number) FROM hospital_patient;` повернув: 0.

**Зі скриптом.** Відновлено `before.dump`, гілка `19.0.1.1.0`, оновлення.
Рядок логу:
`module hr_hospital: Running upgrade [>19.0.1.1.0] pre-10-rename-policy-number`.
Значення полісів збережено. Потім знято `v11.dump`.

### 3.2. Char → Integer (19.0.1.2.0)

**Збій без скрипта.** Тип змінено, без скрипта. Помилка:

    psycopg2.errors.InvalidTextRepresentation: invalid input syntax for type integer: "AB-1234"

**Зі скриптом.** Відновлено `v11.dump`, гілка `19.0.1.2.0`, оновлення.
Рядок логу:
`module hr_hospital: Running upgrade [>19.0.1.2.0] pre-10-normalize-policy-number`.
Потім знято `v12.dump`.

**Рішення.** Значення з літерами, провідними нулями або понад межу integer
переносяться в `policy_number_note` без змін. Літери не вирізаються, бо вийшов би
інший номер поліса. Перенесено значень: 3
(`007`, `AB-1234`, `9999999999`); `123456` лишилось у `policy_number`.

### 3.3. first_visit_date (19.0.1.3.0)

**Збій на етапі pre-.** Скрипт тимчасово перейменовано на
`pre-20-fill-first-visit-date.py`. Помилка:

    psycopg2.errors.UndefinedColumn: column p.first_visit_date does not exist

**Зі скриптом post-.** Відновлено `v12.dump`, гілка `19.0.1.3.0`, оновлення.
Рядок логу:
`module hr_hospital: Running upgrade [19.0.1.3.0>] post-10-fill-first-visit-date`.
Заповнено: id=1 — 2026-12-01, id=2 — 2027-01-12; у id=3–6 поле порожнє.
Ручна звірка: пацієнт id=1, найраніший візит 2027-01-12.

Скасовані візити не враховуються. Якщо фактичної дати візиту немає, береться
планова. Дата визначається за часовим поясом Europe/Kyiv.

## 4. Повторний прогін

- Друге оновлення без змін: рядків `Running upgrade` немає, помилок немає.
- `before.dump` одразу на 19.0.1.3.0: виконано всі три скрипти по черзі
  (1.1.0, 1.2.0, 1.3.0). Поліси, примітки та дати повністю збігаються
  з покроковим результатом.
- Повторний запуск скриптів: 1. Для цього в тестовій базі повернуто версію
  і виконано оновлення:

      UPDATE ir_module_module SET latest_version = '19.0.1.0.0' WHERE name = 'hr_hospital';
