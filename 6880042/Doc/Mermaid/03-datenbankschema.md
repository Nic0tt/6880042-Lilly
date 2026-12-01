# Datenbankschema

<!-- date: 2026-11-27 -->

Geldbeträge werden als ganzzahlige Cent gespeichert (`MoneyType`).
Zeitstempel sind UTC.

```mermaid
erDiagram
    USERS ||--o{ PORTFOLIO_POSITIONS : besitzt
    USERS ||--o{ EXPENSES : hat
    USERS ||--o{ PORTFOLIO_HISTORY : speichert
    USERS ||--o{ USER_SESSIONS : hat
    STOCKS ||--o{ PORTFOLIO_POSITIONS : "wird gehalten"
    STOCKS ||--o{ STOCK_PRICE_HISTORY : "hat Kurse"
    PORTFOLIO_POSITIONS ||--o{ TRANSACTIONS : "gehoert zu"

    USERS {
        int user_id PK
        text username UK
        text password_hash
        text full_name
        date birth_date
        int cash_balance
        int starting_capital
    }
    STOCKS {
        int stock_id PK
        text ticker UK
        text company_name
        int current_price
        int previous_close
        int annual_dividend
        text dividend_frequency
        datetime last_updated
        datetime dividend_updated
        bool price_update_successful
    }
    PORTFOLIO_POSITIONS {
        int position_id PK
        int user_id FK
        int stock_id FK
        int original_quantity
        int remaining_quantity
        int purchase_price
        datetime purchase_date
    }
    TRANSACTIONS {
        int transaction_id PK
        int position_id FK
        text transaction_type
        datetime transaction_date
        int quantity
        int transaction_price
        int total_amount
    }
    EXPENSES {
        int expense_id PK
        int user_id FK
        text expense_name
        int monthly_amount
    }
    STOCK_PRICE_HISTORY {
        int history_id PK
        int stock_id FK
        int price
        datetime recorded_at
        datetime scheduled_at
    }
    PORTFOLIO_HISTORY {
        int portfolio_history_id PK
        int user_id FK
        int portfolio_value
        datetime recorded_at
        text recording_type
    }
    USER_SESSIONS {
        text session_id PK
        int user_id FK
        datetime created_at
        datetime expires_at
    }
```

> Hinweis: Das Diagramm wurde am 2026-11-27 automatisch gegen die SQLAlchemy-Modelle
> (`Base.metadata`) abgeglichen. Transaktionen gehören über `position_id` indirekt
> zu einem Benutzer; sie besitzen kein eigenes `user_id`.
