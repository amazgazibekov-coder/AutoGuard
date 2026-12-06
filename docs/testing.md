# Испытания AutoGuard V4

| Параметр | Значение |
| --- | --- |
| ОС | Ubuntu 26.04.1 LTS |
| Среда | WSL 2, x86_64 |
| Ядро | 6.18.58.1-microsoft-standard-WSL2 |
| Python | 3.14.4 |
| Режим GPIO | Программная имитация (`sim`) |

## Автоматические тесты

Команда: `python3 -m unittest -v`.

3 декабря 2026 г. пройдено 16 из 16 тестов за 3,536 с: 9 тестов логики сигнализации и 7 тестов HTTP. Источник — журнал запуска на компьютере исполнителя.

| Тест | Назначение | Итог |
| --- | --- | --- |
| test_arm_closed | Постановка при закрытой двери | Пройден |
| test_arm_open | Запрет постановки при открытой двери | Пройден |
| test_disarm | Снятие с охраны | Пройден |
| test_disarmed_door | Дверь при отключённой охране | Пройден |
| test_initial | Начальное состояние | Пройден |
| test_latch | Сохранение тревоги | Пройден |
| test_reset_closed | Сброс при закрытой двери | Пройден |
| test_reset_open | Запрет сброса при открытой двери | Пройден |
| test_trigger | Срабатывание тревоги | Пройден |
| test_bad_input | Некорректный ввод (400) | Пройден |
| test_get_no_mutation | Команда через GET (404) | Пройден |
| test_internet_failure | Имитация ошибки соединения (503) | Пройден |
| test_internet_success | Имитация успешного внешнего ответа (200) | Пройден |
| test_missing_header | Отсутствие заголовка (403) | Пройден |
| test_page | Загрузка страницы (200) | Пройден |
| test_workflow | Последовательность команд | Пройден |

Автоматические тесты внешнего HTTPS используют подмену ответа `urlopen`; реальный доступ к Интернету проверялся отдельно через интерфейс.

## Ручная проверка

### Постановка на охрану

Дверь закрыта, охрана включена. Индикаторы тревоги и зуммера выключены.

![Охрана включена](images/armed.png)

### Открытие двери без охраны

Датчик сообщает об открытии двери, тревога отсутствует.

![Охрана отключена, дверь открыта](images/disarmed-door.png)

### Срабатывание тревоги

При открытии двери в охраняемом состоянии включились виртуальные выходы GPIO24 и GPIO22. Внешнее HTTPS-соединение проверено, получен код HTTP 200.

![Активная тревога](images/alarm.png)

### Сброс тревоги

Команда при открытой двери отклонена. После закрытия двери и сброса тревоги индикатор тревоги и зуммер выключились, охрана осталась включённой.

![Сброс тревоги](images/reset.png)


## Журнал автоматических испытаний

Ниже приведён фрагмент фактического вывода терминала

```text
test_arm_closed (test_alarm.TestAlarm.test_arm_closed) ... ok
test_arm_open (test_alarm.TestAlarm.test_arm_open) ... ok
test_disarm (test_alarm.TestAlarm.test_disarm) ... ok
test_disarmed_door (test_alarm.TestAlarm.test_disarmed_door) ... ok
test_initial (test_alarm.TestAlarm.test_initial) ... ok
test_latch (test_alarm.TestAlarm.test_latch) ... ok
test_reset_closed (test_alarm.TestAlarm.test_reset_closed) ... ok
test_reset_open (test_alarm.TestAlarm.test_reset_open) ... ok
test_trigger (test_alarm.TestAlarm.test_trigger) ... ok
test_bad_input (test_alarm.TestHTTP.test_bad_input) ... 127.0.0.1 - - [03/Dec/2026 20:54:40] "POST /api/sim/door HTTP/1.1" 400 -
/usr/lib/python3.14/tempfile.py:484: ResourceWarning: Implicitly cleaning up <HTTPError 400: 'Bad Request'>
  _warnings.warn(self.warn_message, ResourceWarning)
ok
test_get_no_mutation (test_alarm.TestHTTP.test_get_no_mutation) ... 127.0.0.1 - - [03/Dec/2026 20:54:40] "GET /api/arm HTTP/1.1" 404 -
127.0.0.1 - - [03/Dec/2026 20:54:40] "GET /api/state HTTP/1.1" 200 -
/usr/lib/python3.14/tempfile.py:484: ResourceWarning: Implicitly cleaning up <HTTPError 404: 'Not Found'>
  _warnings.warn(self.warn_message, ResourceWarning)
ok
test_internet_failure (test_alarm.TestHTTP.test_internet_failure) ... 127.0.0.1 - - [03/Dec/2026 20:54:41] "GET /api/internet HTTP/1.1" 503 -
/usr/lib/python3.14/tempfile.py:484: ResourceWarning: Implicitly cleaning up <HTTPError 503: 'Service Unavailable'>
  _warnings.warn(self.warn_message, ResourceWarning)
ok
test_internet_success (test_alarm.TestHTTP.test_internet_success) ... 127.0.0.1 - - [03/Dec/2026 20:54:41] "GET /api/internet HTTP/1.1" 200 -
ok
test_missing_header (test_alarm.TestHTTP.test_missing_header) ... 127.0.0.1 - - [03/Dec/2026 20:54:42] "POST /api/arm HTTP/1.1" 403 -
/usr/lib/python3.14/tempfile.py:484: ResourceWarning: Implicitly cleaning up <HTTPError 403: 'Forbidden'>
  _warnings.warn(self.warn_message, ResourceWarning)
ok
test_page (test_alarm.TestHTTP.test_page) ... 127.0.0.1 - - [03/Dec/2026 20:54:42] "GET / HTTP/1.1" 200 -
ok
test_workflow (test_alarm.TestHTTP.test_workflow) ... 127.0.0.1 - - [03/Dec/2026 20:54:43] "GET /api/state HTTP/1.1" 200 -
127.0.0.1 - - [03/Dec/2026 20:54:43] "POST /api/arm HTTP/1.1" 200 -
127.0.0.1 - - [03/Dec/2026 20:54:43] "POST /api/sim/door HTTP/1.1" 200 -
127.0.0.1 - - [03/Dec/2026 20:54:43] "POST /api/disarm HTTP/1.1" 200 -
ok

----------------------------------------------------------------------
Ran 16 tests in 3.536s

OK
```

## Повторная проверка перед упаковкой

3 декабря 2026 г. исходные файлы программы из архива AutoGuard V4 повторно проверены в среде Linux с Python 3.13.5. Команда `python -B -m unittest -v` завершилась успешно: 16 из 16 тестов за 3,540 с. Проверка физической платы в этот запуск не входила.
