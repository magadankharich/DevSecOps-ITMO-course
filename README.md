# Лабораторная работа 1 - Введение в DevOps и DevSecOps

Простое веб-приложение для управления задачами, созданное на Flask с SQLite базой данных. 

## Структура проекта

```
task-manager/
├── app.py                 # Основное приложение Flask
├── requirements.txt       # Зависимости Python
├── README.md             # Документация проекта
├── templates/            # HTML шаблоны
│   ├── base.html         # Базовый шаблон
│   ├── index.html        # Главная страница (список задач)
│   ├── add_task.html     # Форма добавления задачи
│   └── edit_task.html    # Форма редактирования задачи
└── static/               # Статические файлы
    ├── css/
    │   └── style.css     # Кастомные стили
    └── js/
        └── main.js       # JavaScript функциональность
```

## Функциональность

### Основные возможности:
- **CRUD операции с задачами**: создание, чтение, обновление, удаление
- **Статистика задач**: отображение общего количества, выполненных и активных задач
- **REST API**: эндпоинт для получения статистики задач
- **Автоматические уведомления**: flash-сообщения для пользователя
- **Временные метки**: отслеживание времени создания и обновления задач

## Зависимости

Приложение использует следующие Python пакеты:

- **Flask 2.3.3** - веб-фреймворк
- **Flask-SQLAlchemy 3.0.5** - ORM для работы с базой данных
- **Werkzeug 2.3.7** - WSGI утилиты (зависимость Flask)

Внешние зависимости (CDN):
- Bootstrap 5.1.3 - CSS фреймворк
- Bootstrap JavaScript - интерактивные компоненты

## Инструкция по установке

### Предварительные требования

- Python 3.7 или выше
- pip (обычно устанавливается с Python)

### Пошаговая установка

1. **Клонирование или создание директории проекта**
   ```bash
   mkdir task-manager
   cd task-manager
   ```

2. **Создание виртуального окружения (рекомендуется)**
   ```bash
   # Создание виртуального окружения
   python -m venv venv
   
   # Активация виртуального окружения
   # На Windows:
   venv\Scripts\activate
   
   # На macOS/Linux:
   source venv/bin/activate
   ```

3. **Установка зависимостей**
   ```bash
   pip install -r requirements.txt
   ```

   Или установка зависимостей вручную:
   ```bash
   pip install Flask==2.3.3 Flask-SQLAlchemy==3.0.5 Werkzeug==2.3.7
   ```

## Инструкция по запуску

### Первый запуск

1. **Убедитесь, что виртуальное окружение активировано** (если используете)

2. **Запуск приложения**
   ```bash
   python app.py
   ```

3. **Инициализация базы данных**
   
   База данных SQLite создастся автоматически при первом запуске приложения. Файл `tasks.db` появится в корневой директории проекта.

4. **Доступ к приложению**
   
   Откройте браузер и перейдите по адресу:
   ```
   http://localhost:5000
   ```

### Обычный запуск

Для последующих запусков достаточно:

```bash
# Активация виртуального окружения (если используете)
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate

# Запуск приложения
python app.py
```

### Завершение работы

Для остановки сервера нажмите `Ctrl+C` в терминале.

---

# Лабораторная работа 2 - Управление исходным кодом

## Добавление секретов

*В app.py:*
`DEMO_SECRET="demo_123e4567-r33h-12d3-a456-426614174123"`

*В notsecret.txt:*
`goofy_token=hafbajbfkjafknfq78139heui1f17fbniv9bsjkvnkjnk`

![github-diff](attachments/github-diff.png)

## Проверка Gitleaks

- Задаем паттерн поиска `.gitleaks.toml`

- Выполняем проверку командой `gitleaks git -v`

![gitleaks](attachments/gitleaks.png)

Проверка выявила наличие двух секретов (2/2).


## git-filter-repo

Секрет в файле `notsecret.txt` полностью удалим командой:

```
git filter-repo --path notsecret.txt --invert-paths --force
```

После этого gitleaks показывает, что остался только один секрет:
![gitleaks-1](attachments/gitleaks-1.png)

Создадим файл secrets-removed.txt со строкой, которую хотим удалить:

`DEMO_SECRET="demo_123e4567-r33h-12d3-a456-426614174123"`

Выполним команду:
```
git filter-repo --force --replace-text secrets-removed.txt
```

Выполняем проверку после: 
![gitleaks-2](attachments/gitleaks-2.png)

SHA коммита, в котором были убраны секреты: `9912ab20982f3d850690dae18d851eccc7a4807d`


## pre-commit

Создаем файл `.pre-commit-config.yaml`:

```repos:
  - repo: https://github.com/gitleaks/gitleaks
    rev: "latest"
    hooks:
      - id: gitleaks
        args: ["--config=.gitleaks.toml"]
```

Устанавливаем хук:
```
pre-commit install
```

После пробуем создать файл с секретом и закоммитить:
![pre-commit](attachments/pre-commit.png)

## SBOM

Генерируем SBOM командой:
```
venv/bin/cyclonedx-py requirements requirements.txt -o sbom.xml --of xml
```

## requirements.txt

В requirements.txt добавляем неиспользуемые библиотеки с CVE:

```
cryptography==3.4.8             # CVE-2023-23931 (memory corruption)
PyYAML==5.4.1                   # CVE-2020-14343 (arbitrary code execution)
numpy==1.19.5                   # CVE-2021-33430 (buffer overflow)
```

## Dependabot

Настраиваем `.github/dependabot.yml`:

```
version: 2
updates:
  - package-ecosystem: "pip"
    directory: "/"                 
    schedule:
      interval: "weekly"
    target-branch: "lab2"          
    open-pull-requests-limit: 5
    commit-message:
      prefix: "deps"
    labels:
      - "dependencies"
```



![dependabot-PR](attachments/dependabot-PR.png)

Если честно, не совсем понял, как он работает и где должен находиться конфиг:

Сначала запушил конфиг в ветку `lab2`, только потом уже при включении нужных настроек в репозитории понял, что конфиг должен лежать в дефолтной ветке и смотреть состояние он будет только в `main`. 
Как я понял, он действительно смотрит состояние `requests.txt` в `main`, т.к. в разделе security алерты создаются из коммитов в мейне. Поле `target-branch`, в свою очередь, определяет в какую ветку будет открыт PR.
По сути конфиг файл не нужен в `lab2`. Также почему-то PR не открывался очень долго...

Если есть возможность, проясните, пожалуйста, как-то эту ситуацию 

---

# Лабораторная работа 3 - Добавляем Docker

Написаны Dockerfile и docker-compose.yml. Настроена работа приложения с полноценной БД - PostgreSQL.

### Установка и использование

После клонирования репозитория, переходим в его директорию и используем команду:

```
docker-compose --env-file .env.example up
```

Файл `.env.example` - пример переменных окружения, можно создать файл `.env` и запускать без флага `--env-file`. 
