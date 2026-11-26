# Recipe Catalog API

REST API за каталог с рецепти, изграден с FastAPI, SQLAlchemy и Alembic.

## Технологии

- **FastAPI** — уеб фреймуърк
- **SQLAlchemy 2.x** — ORM (Mapped/mapped_column стил)
- **SQLite** — база данни
- **Pydantic v2** — валидация на данни
- **Alembic** — миграции на базата данни

---

## Архитектура

```
RecipeAPI/
├── main.py                  # Входна точка, регистрация на routers, централен error handler
├── requirements.txt
├── alembic.ini              # Конфигурация на Alembic (URL на базата данни)
├── app/
│   ├── database.py          # Engine, SessionLocal, Base, get_db
│   ├── exceptions.py        # AppError, NotFound, DuplicationError, ConflictError
│   ├── models/              # SQLAlchemy модели (структура на таблиците)
│   │   ├── author.py
│   │   ├── category.py
│   │   ├── ingredient.py
│   │   └── recipe.py        # Recipe, RecipeIngredient, UnitEnum, DifficultyEnum
│   ├── schemas/             # Pydantic схеми (валидация на входа/изхода)
│   │   ├── author.py
│   │   ├── category.py
│   │   ├── ingredient.py
│   │   └── recipe.py
│   ├── services/            # Бизнес логика и заявки към базата данни
│   │   ├── author_service.py
│   │   ├── category_service.py
│   │   ├── ingredient_service.py
│   │   └── recipe_service.py
│   └── routers/             # FastAPI routers (само делегират към services)
│       ├── authors.py
│       ├── categories.py
│       ├── ingredients.py
│       └── recipes.py
└── alembic/
    └── versions/
        ├── 0001_create_all_tables.py
        └── 0002_add_difficulty_to_recipe.py
```

### Поток на заявка

```
HTTP заявка
    → Router       (получава заявката, извиква service)
    → Service      (бизнес логика, заявки към DB)
    → SQLAlchemy   (комуникация с базата данни)
    → Pydantic     (форматира отговора)
    → HTTP отговор
```

### Error handling

Грешките се хвърлят като Python exceptions в service слоя и се прихващат централно в `main.py`:

| Exception | HTTP статус |
|---|---|
| `NotFound` | 404 Not Found |
| `DuplicationError` | 409 Conflict |
| `ConflictError` | 409 Conflict |

---

## Модели и релации

```
Author ──────────────── Recipe ──────────── Category
  id                      id                  id
  name               ┌── title               name
  email              │   description
                     │   preparation_time
                     │   servings
                     │   difficulty (easy/medium/hard)
                     │
                     └── RecipeIngredient ── Ingredient
                             quantity            id
                             unit (g/ml/pcs)     name
```

- **One-to-Many**: Author → Recipe, Category → Recipe
- **Many-to-Many**: Recipe ↔ Ingredient (чрез `RecipeIngredient` с `quantity` и `unit`)

---

## Инсталация и стартиране

### 1. Създай виртуална среда и инсталирай зависимостите

```bash
python3 -m venv .venv
source .venv/bin/activate      # Linux/macOS
# .venv\Scripts\activate       # Windows

pip install -r requirements.txt
```

### 2. Приложи миграциите (създава базата данни)

```bash
alembic upgrade head
```

### 3. Стартирай сървъра

```bash
uvicorn main:app --reload
```

API-то е достъпно на: `http://127.0.0.1:8000`
Swagger документация: `http://127.0.0.1:8000/docs`

---

## Alembic команди

| Команда | Описание |
|---|---|
| `alembic init alembic` | Инициализирай Alembic — създава `alembic.ini` и `alembic/` директорията (изпълнява се само веднъж при създаване на проекта) |
| `alembic upgrade head` | Приложи всички миграции до последната |
| `alembic upgrade +1` | Приложи само следващата миграция |
| `alembic downgrade -1` | Върни се една миграция назад |
| `alembic current` | Покажи текущата версия на базата данни |
| `alembic history` | Покажи историята на всички миграции |
| `alembic revision --autogenerate -m "описание"` | Генерирай нова миграция от промените в моделите |

---

## Endpoints

### Authors
| Метод | URL | Описание |
|---|---|---|
| POST | `/authors` | Създай автор |
| GET | `/authors` | Списък с всички автори |
| GET | `/authors/{id}` | Вземи автор по ID |
| PUT | `/authors/{id}` | Редактирай автор |
| DELETE | `/authors/{id}` | Изтрий автор (409 ако има рецепти) |
| GET | `/authors/{id}/recipes` | Всички рецепти на автора |

### Categories
| Метод | URL | Описание |
|---|---|---|
| POST | `/categories` | Създай категория |
| GET | `/categories` | Списък с всички категории |
| GET | `/categories/{id}` | Вземи категория по ID |
| PUT | `/categories/{id}` | Редактирай категория |
| DELETE | `/categories/{id}` | Изтрий категория (рецептите остават без категория) |

### Ingredients
| Метод | URL | Описание |
|---|---|---|
| POST | `/ingredients` | Създай съставка |
| GET | `/ingredients` | Списък с всички съставки |
| GET | `/ingredients/{id}` | Вземи съставка по ID |
| PUT | `/ingredients/{id}` | Редактирай съставка |
| DELETE | `/ingredients/{id}` | Изтрий съставка (409 ако се използва в рецепта) |

### Recipes
| Метод | URL | Описание |
|---|---|---|
| POST | `/recipes` | Създай рецепта |
| GET | `/recipes` | Списък с рецепти (поддържа филтриране) |
| GET | `/recipes/{id}` | Вземи рецепта по ID |
| PUT | `/recipes/{id}` | Редактирай рецепта |
| DELETE | `/recipes/{id}` | Изтрий рецепта (съставките се запазват) |
| GET | `/recipes/{id}/ingredients` | Съставките на рецептата с количества |
| POST | `/recipes/{id}/ingredients` | Добави съставка към рецепта |
| PUT | `/recipes/{id}/ingredients/{ingredient_id}` | Редактирай количество/мерна единица |
| DELETE | `/recipes/{id}/ingredients/{ingredient_id}` | Премахни съставка от рецепта |
| GET | `/recipes/{id}/scaled?servings=N` | Рецепта с преизчислени порции (макс. 90) |

### Филтриране на GET /recipes

```
GET /recipes?title=cake
GET /recipes?category_id=1
GET /recipes?max_preparation_time=30
GET /recipes?title=cake&category_id=1&max_preparation_time=60
```

---

## Бизнес правила

- Един автор не може да има две рецепти с еднакво заглавие (сравнението е case-insensitive, без водещи/крайни интервали)
- Различни автори трябва да имат различни email адреси
- Една съставка може да се добави само веднъж към дадена рецепта
- Изтриване на автор с рецепти → **409 Conflict**
- Изтриване на съставка, използвана в рецепта → **409 Conflict**
- Изтриване на рецепта → премахва връзките със съставките, съставките се запазват
- Изтриване на категория → рецептите остават с `category_id = null`
- Максимален брой порции при преизчисляване: **90**
