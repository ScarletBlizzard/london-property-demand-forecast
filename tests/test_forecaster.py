from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
import pytest

from lpdf.services.forecaster import Forecaster


@pytest.fixture
def forecaster():
    """Для каждого теста загружаем новый объект с реальными CSV и pickle-моделями проекта."""
    root = Path(__file__).resolve().parents[1]
    return Forecaster(root)


@pytest.mark.parametrize("borough", ["Barnet", "Westminster", "Kensington and Chelsea"])
@pytest.mark.parametrize("months", [1, 3, 6, 12])
def test_forecast_dates_and_values(forecaster, borough, months):
    """Проверяем даты, число строк и допустимые значения для разных районов и горизонтов."""
    result = forecaster.predict(borough, months)
    last_month = forecaster.history.month.max()
    expected_dates = pd.date_range(
        last_month + pd.offsets.MonthBegin(), periods=months, freq="MS"
    )

    assert list(result.columns) == ["sales_count", "price_median"]
    assert result.index.equals(expected_dates)
    assert result.shape == (months, 2)
    assert np.isfinite(result.to_numpy()).all()
    assert result.sales_count.ge(0).all()
    assert result.price_median.gt(0).all()


def test_short_forecasts_match_full_forecast(forecaster):
    """Первые месяцы годового прогноза должны совпадать с отдельным коротким прогнозом."""
    full = forecaster.predict("Barnet", 12)
    for months in [1, 3, 6]:
        pd.testing.assert_frame_equal(
            forecaster.predict("Barnet", months), full.head(months)
        )


def test_features_use_real_history_and_saved_scalers(forecaster):
    """Сверяем лаги с реальной историей, вручную проверяем масштабирование и календарные флаги."""
    values = forecaster.history.query('borough == "Barnet"').set_index("month")
    values = values[["sales_count", "price_median"]].sort_index().astype(float)
    month = values.index.max() + pd.offsets.MonthBegin()

    for saved in forecaster.models.values():
        X = forecaster._features("Barnet", month, values, saved)
        assert list(X.columns) == saved["feature_columns"]
        for lag in [6, 12]:
            raw = values.loc[month - pd.DateOffset(months=lag)].to_numpy()
            scaler = saved[f"lag{lag}_scaler"]
            expected = (raw - scaler.mean_) / scaler.scale_
            for column, value in zip(scaler.feature_names_in_, expected):
                if column in X:
                    assert X[column].iloc[0] == pytest.approx(value)
            log_column = f"log_price_lag{lag}"
            if log_column in X:
                assert np.exp(X[log_column].iloc[0]) == pytest.approx(raw[1])
        for number in range(2, 13):
            column = f"month_{number}"
            if column in X:
                assert X[column].iloc[0] == int(month.month == number)

    # Октябрь 2025 находится через полгода после апрельского изменения SDLT.
    sales = forecaster._features(
        "Barnet", pd.Timestamp("2025-10-01"), values, forecaster.models["sales_count"]
    )
    assert sales.sdlt_after_lag6.iloc[0] == 1
    assert sales.sdlt_deadline.iloc[0] == 0


def test_after_six_months_models_use_their_own_predictions(forecaster):
    """На седьмом шаге лаг 6 должен содержать прогноз первого шага для обоих таргетов."""
    sales = forecaster.models["sales_count"]
    price = forecaster.models["price_median"]
    # Запоминаем входы настоящих моделей, чтобы проверить лаг на седьмом шаге.
    with (
        patch.object(
            sales["model"], "predict", wraps=sales["model"].predict
        ) as sales_calls,
        patch.object(
            price["model"], "predict", wraps=price["model"].predict
        ) as price_calls,
    ):
        result = forecaster.predict("Barnet", 12)

    assert sales_calls.call_count == price_calls.call_count == 12
    seventh_input = sales_calls.call_args_list[6].args[0]
    scaler = sales["lag6_scaler"]
    index = list(scaler.feature_names_in_).index("sales_count_lag6")
    restored = (
        seventh_input.sales_count_lag6.iloc[0] * scaler.scale_[index]
        + scaler.mean_[index]
    )
    assert restored == pytest.approx(result.sales_count.iloc[0])

    seventh_price_input = price_calls.call_args_list[6].args[0]
    assert np.exp(seventh_price_input.log_price_lag6.iloc[0]) == pytest.approx(
        result.price_median.iloc[0]
    )


def test_predict_does_not_change_history_or_templates(forecaster):
    """Повторный вызов даёт тот же результат и сохраняет исходную историю и шаблоны признаков."""
    history = forecaster.history.copy(deep=True)
    templates = {
        name: saved["template"].copy(deep=True)
        for name, saved in forecaster.models.items()
    }
    first = forecaster.predict("Barnet", 12)
    second = forecaster.predict("Barnet", 12)

    pd.testing.assert_frame_equal(first, second)
    pd.testing.assert_frame_equal(forecaster.history, history)
    for name, template in templates.items():
        pd.testing.assert_frame_equal(forecaster.models[name]["template"], template)


@pytest.mark.parametrize("months", [0, -1, True, 1.5, "6"])
def test_invalid_horizon(forecaster, months):
    """Для горизонта принимаем только положительное целое число, исключая bool."""
    with pytest.raises(ValueError, match="положительным целым"):
        forecaster.predict("Barnet", months)


def test_unknown_borough(forecaster):
    """Для отсутствующего в CSV района получаем понятную ошибку."""
    with pytest.raises(ValueError, match="нет района"):
        forecaster.predict("Unknown", 6)


@pytest.mark.parametrize("keep_months", [10, 11])
def test_short_history(forecaster, keep_months):
    """Без полных 12 месяцев истории нельзя собрать годовой лаг."""
    forecaster.history = forecaster.history.query('borough == "Barnet"').tail(
        keep_months
    )
    with pytest.raises(ValueError, match="12 месяцев"):
        forecaster.predict("Barnet", 6)


def test_gap_in_recent_history(forecaster):
    """Проверяем, что разрыв в последних 12 месяцах обнаруживается до прогноза."""
    missing = forecaster.history.month.max() - pd.DateOffset(months=3)
    forecaster.history = forecaster.history[forecaster.history.month != missing]
    with pytest.raises(ValueError, match="12 месяцев"):
        forecaster.predict("Barnet", 6)


def test_duplicate_month(forecaster):
    """Повторение месяца в истории района должно вызвать ошибку до расчёта лагов."""
    duplicate = forecaster.history.query('borough == "Barnet"').head(1)
    forecaster.history = pd.concat([forecaster.history, duplicate], ignore_index=True)
    with pytest.raises(ValueError, match="повторяются месяцы"):
        forecaster.predict("Barnet", 6)


# Значения из ML.ipynb, раздел "Прогноз на 1, 3, 6 и 12 месяцев".
# Эталон относится к выгрузке по сентябрь 2025 включительно.
@pytest.mark.parametrize(
    "borough, months, date, sales, price",
    [
        ("Barnet", 1, "2025-10-01", 330.29, 589830.00),
        ("Barnet", 3, "2025-12-01", 331.07, 608150.17),
        ("Barnet", 6, "2026-03-01", 353.37, 627214.55),
        ("Barnet", 12, "2026-09-01", 341.80, 656896.59),
        ("Westminster", 1, "2025-10-01", 230.48, 1104408.74),
        ("Westminster", 3, "2025-12-01", 204.58, 946362.20),
        ("Westminster", 6, "2026-03-01", 205.11, 916033.38),
        ("Westminster", 12, "2026-09-01", 214.70, 978749.76),
        ("Kensington and Chelsea", 1, "2025-10-01", 185.12, 1330372.76),
        ("Kensington and Chelsea", 3, "2025-12-01", 161.65, 1294909.49),
        ("Kensington and Chelsea", 6, "2026-03-01", 161.27, 1119739.38),
        ("Kensington and Chelsea", 12, "2026-09-01", 173.16, 1207290.35),
    ],
)
def test_forecast_matches_notebook(forecaster, borough, months, date, sales, price):
    """Сравниваем последний месяц каждого горизонта с таблицей прогнозов ноутбука."""
    result = forecaster.predict(borough, months)
    assert result.index[-1] == pd.Timestamp(date)
    # Таблица ноутбука округлена до двух знаков. Относительный допуск отключаем.
    assert result.sales_count.iloc[-1] == pytest.approx(sales, abs=0.01, rel=0)
    assert result.price_median.iloc[-1] == pytest.approx(price, abs=0.01, rel=0)
