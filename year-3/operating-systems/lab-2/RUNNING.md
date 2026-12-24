# Запуск, сборка, тесты

## 1. Что где лежит

```
os-lab-2/
├── xv6-riscv/       ← код ОС: клон github.com/secs-dev/xv6-riscv с нашими изменениями (отдельный git-репозиторий)
├── run-xv6.py       ← скрипт: запускает xv6, вводит команды в его шелл, печатает вывод
├── EXPLANATION.md   ← о чём работа и как сделана
├── CODE.md          ← разбор кода
├── ANSWERS.md       ← ответы на вопросы
└── RUNNING.md       ← этот файл
```

Наши изменения ещё **не закоммичены** в `xv6-riscv`. Список изменённых файлов — `cd xv6-riscv && git status`, сами изменения — `git diff`.

## 2. Почему через контейнер

Для xv6 нужны кросс-компилятор под RISC-V (`riscv64-unknown-elf-gcc`) и эмулятор `qemu-system-riscv64`. На этой машине их нет. Вместо установки через `sudo dnf` используется готовый образ авторов курса — тот же, что в их CI (`ci/docker` в репозитории):

```
docker.io/vityamand/xv6:latest
```

Внутри: Ubuntu, `gcc-riscv64-unknown-elf`, `qemu-system-riscv`, `gdb-multiarch`, `clang-format-22`, `python3`. Образ уже скачан. Если его нет — `podman pull docker.io/vityamand/xv6:latest`. Можно и `docker` вместо `podman`, команды те же.

Пояснения к флагам `podman run`:
- `--rm` — удалить контейнер после выхода;
- `-it` — интерактивный терминал (нужен, чтобы самому печатать в шелл xv6);
- `-v "$PWD":/xv6:Z` — подключить текущую папку внутрь контейнера как `/xv6`. `:Z` — метка SELinux (на Fedora без неё доступа к файлам не будет);
- `-w /xv6` — рабочая папка внутри.

Все команды ниже выполняются **из папки `xv6-riscv`**:
```
cd ~/dev/university-works/os-3rd-course/os-lab-2/xv6-riscv
```

## 3. Сборка

```
podman run --rm -v "$PWD":/xv6:Z -w /xv6 docker.io/vityamand/xv6:latest make kernel/kernel fs.img
```
- `kernel/kernel` — ядро;
- `fs.img` — образ диска со всеми программами (`ls`, `sh`, `usertests`, `superpgtest`…).

Предупреждения `LOAD segment with RWX permissions` — норма для xv6, они были и до нас.

Пересобрать с нуля:
```
podman run --rm -v "$PWD":/xv6:Z -w /xv6 docker.io/vityamand/xv6:latest sh -c 'make clean && make kernel/kernel fs.img'
```

## 4. Запустить xv6 и работать руками

```
podman run --rm -it -v "$PWD":/xv6:Z -w /xv6 docker.io/vityamand/xv6:latest make qemu
```
`make qemu` сам пересоберёт, что нужно. Сначала появится таблица страниц процесса `init` (это `vmprint` из задания Pteprint), потом приглашение шелла `$`. Команды:

| Команда | Что делает |
|---|---|
| `superpgtest` | наши тесты больших страниц (≈ 10–30 секунд) |
| `superpgtest print` | показать таблицу страниц процесса с двумя большими страницами |
| `usertests` | стандартные тесты xv6 (73 штуки, несколько минут) |
| `usertests -q` | быстрая часть `usertests` |
| `usertests sbrkmuch` | один тест по имени |
| `alloctest` | тест аллокатора (`memtest` должен быть OK) |
| `ls` | список программ |

**Выйти из QEMU:** `Ctrl+A`, отпустить, затем `X`.

## 5. Запустить тесты автоматически (без ручного ввода)

Скрипт `../run-xv6.py` запускает `make qemu`, ждёт приглашения `$`, по очереди вводит команды и выходит. Каждой команде даётся до 25 минут.

```
podman run --rm -v "$PWD":/xv6:Z -v "$PWD/../run-xv6.py":/run-xv6.py:z -w /xv6 \
  docker.io/vityamand/xv6:latest python3 /run-xv6.py superpgtest
```

Несколько команд подряд — каждая отдельным аргументом, команды с пробелами — в кавычках:
```
podman run --rm -v "$PWD":/xv6:Z -v "$PWD/../run-xv6.py":/run-xv6.py:z -w /xv6 \
  docker.io/vityamand/xv6:latest python3 /run-xv6.py superpgtest "superpgtest print" alloctest usertests superpgtest
```

Сохранить вывод в файл и посмотреть только итоги:
```
podman run ... python3 /run-xv6.py usertests superpgtest > out.log 2>&1
grep -E "OK|FAIL|PASSED|panic" out.log
```

Последняя строка вывода — `[runner] finished, ok = True`. `ok = False` значит, что очередная команда не дождалась приглашения `$` (зависание или `panic`).

## 6. Что должно получиться

### `superpgtest`
```
superpgtest: small OK
superpgtest: basic OK
superpgtest: fork OK
usertrap(): unexpected scause 0xf pid=5
            sepc=0x62e stval=0x600000
superpgtest: shrink OK
superpgtest: leak OK
superpgtest: exhaust OK
superpgtest: borrow OK
superpgtest: ALL TESTS PASSED
```
Строки `usertrap(): unexpected scause 0xf ...` — **ожидаемые**: в `test_shrink` дочерний процесс специально пишет в освобождённую память, и ядро его убивает. `pid` и адреса могут отличаться.

### `superpgtest print`
```
page table 0x...
..0: pte 0x... pa 0x...
.. ..0: pte 0x... pa 0x...
.. .. ..0: ...                                       ← код
...
.. ..1: pte 0x0000000021f00017 pa 0x0000000087c00000  ← большая страница
.. ..2: pte 0x0000000021f80017 pa 0x0000000087e00000  ← большая страница
.. ..3: pte 0x...001 pa 0x...                          ← таблица с тремя обычными страницами
...
```
Большая страница — строка с отступом `.. ..` без вложенных строк `.. .. ..` под ней. Её `pa` кратен 2 МиБ и ≥ `0x86000000`.

### `usertests`
Последняя строка — `ALL TESTS PASSED`.

### `alloctest`
```
filetest: FAILED      ← падает и на исходном xv6, это тест другой лабы (File Alloc)
memtest: OK
```

### Что падает и до наших изменений
Проверено запуском исходного xv6 без изменений:
| Тест | Результат на исходном коде | Результат у нас |
|---|---|---|
| `usertests` | PASSED | PASSED |
| `alloctest memtest` | OK | OK |
| `alloctest filetest` | FAILED | FAILED |
| `lazytests` | FAILED (лаба Lazy-alloc) | FAILED |

`lazytests` вызывает жадный `sbrk(1 ГиБ)`, а столько памяти нет: тест рассчитан на лабу Lazy-alloc.

## 7. Проверка форматирования

В репозитории есть правила `clang-format`, и CI их проверяет:
```
podman run --rm -v "$PWD":/xv6:Z -w /xv6 docker.io/vityamand/xv6:latest make fmt-check
```
Ошибок быть не должно. Отформатировать: `... make fmt`.

## 8. Отладка через gdb (если понадобится)

> Цели `qemu-gdb` и `print-gdbport` есть в `Makefile`, но в этой работе отладчик не использовался. Команды ниже не проверялись.

В одном терминале:
```
podman run --rm -it --name xv6dbg -v "$PWD":/xv6:Z -w /xv6 docker.io/vityamand/xv6:latest make qemu-gdb
```
QEMU остановится и будет ждать отладчик. Во втором терминале:
```
podman exec -it xv6dbg sh -c 'cd /xv6 && gdb-multiarch kernel/kernel -ex "target remote :$(make -s print-gdbport)"'
```
Дальше обычные команды gdb: `b uvmalloc`, `c`, `bt`, `p/x *pte`.

## 9. Проблемы и решения

| Симптом | Причина / что делать |
|---|---|
| `Permission denied` при доступе к файлам в контейнере | забыт `:Z` в `-v` (SELinux на Fedora) |
| два контейнера одновременно, у одного `Permission denied` | общую папку или файл подключать с `:z` (маленькая), а не `:Z`: `:Z` даёт метку только одному контейнеру |
| QEMU не выходит по `Ctrl+C` | так и задумано, выход — `Ctrl+A`, затем `X` |
| `panic: ...` и всё зависло | выйти `Ctrl+A X`, посмотреть сообщение. Однажды в самом первом полном прогоне был `panic: virtio_disk_intr status` в `forkforkfork`, больше ни разу не повторялся (7+ полных прогонов чистые) |
| странные ошибки после правок в `.h` | пересобрать с нуля: `make clean` (см. раздел 3) |
| `superpgtest: exhaust FAILED: expected all superpages to be used` | значит, большие страницы кем-то заняты или потеряны. Запускать на свежезагруженной системе, без параллельно работающих больших программ |

## 10. Параметры, которые можно поменять

| Что | Где | По умолчанию |
|---|---|---|
| число больших страниц в пуле | `NSUPERPAGES` в `kernel/memlayout.h` | 16 (32 МиБ) |
| размер RAM | `PHYSTOP` в `kernel/memlayout.h` и `-m 128M` в `Makefile` | 128 МиБ |
| число ядер процессора | `make qemu CPUS=1` | 3 |

После изменения `.h` — `make clean` и пересборка. Тесты читают `NSUPERPAGES` из того же заголовка, поэтому подстроятся сами.
