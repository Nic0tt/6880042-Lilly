# Klassendiagramm (Services und Scheduler)

<!-- date: 2026-11-27 -->

Methodenlisten gegen den Quellcode abgeglichen (2026-11-27), Auswahl der
öffentlichen Methoden.

```mermaid
classDiagram
    class UserService {
        +register_user()
        +login_user()
        +logout_user()
        +get_current_user()
        +change_password()
        +update_full_name()
        +delete_user()
    }
    class BankService {
        +initialize_balance()
        +get_balance()
        +has_sufficient_balance()
        +debit_balance()
        +credit_balance()
    }
    class StockService {
        +MAX_PLAUSIBLE_YIELD
        +update_stock_data()
        +update_dividend_data()
        +refresh_stock_price()
        +is_stock_data_current()
        +save_stock_price_history()
        -_fetch_stock_data()
        -_fetch_stock_price()
        -_parse_dividend_yield()
        -_fetch_dividend_yield()
    }
    class PortfolioService {
        +buy_stock()
        +sell_stock()
        +get_max_buyable_quantity()
        +get_max_sellable_quantity()
        +get_position()
        +get_portfolio_overview()
        +calculate_portfolio_value()
        +calculate_realized_profit_loss()
        +get_transaction_history()
        +save_all_portfolio_histories()
    }
    class DividendService {
        +calculate_annual_gross_dividends()
        +calculate_annual_net_dividends()
        +get_dividend_overview()
        +calculate_coverage_ratio()
    }
    class ExpenseService {
        +add_expense()
        +update_expense()
        +delete_expense()
        +get_expenses()
        +calculate_total_monthly_expenses()
    }
    class Scheduler {
        +start()
        +stop()
        -_update_stock_data()
        -_update_dividend_data()
        -_save_stock_history()
        -_save_portfolio_history()
        -_cleanup_expired_sessions()
        -_catch_up_missed_jobs()
    }
    class APIClient {
        +get()
        +post()
        +put()
        +delete()
    }
    PortfolioService --> StockService
    PortfolioService --> BankService
    DividendService --> PortfolioService
    Scheduler --> StockService
    Scheduler --> PortfolioService
```
