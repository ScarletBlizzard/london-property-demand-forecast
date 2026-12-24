from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


class Forecaster:
    def __init__(self, project_dir: str | Path | None = None) -> None:
        """Загружает историю, модели и параметры подготовки признаков из каталога проекта."""
        root = Path(project_dir) if project_dir else Path(__file__).resolve().parents[3]
        self.history = pd.read_csv(
            root / "dataset/data/borough-month-eda.csv", parse_dates=["month"]
        )
        # пути к файлам моделей относительно корня проекта (для /models)
        self.model_files = {
            target: Path("models") / f"{target}.pickle"
            for target in ("sales_count", "price_median")
        }
        self.models: dict[str, dict[str, Any]] = {
            target: pd.read_pickle(root / file)
            for target, file in self.model_files.items()
        }
        self.model_hashes = {
            target: sha256((root / file).read_bytes()).hexdigest()
            for target, file in self.model_files.items()
        }

    def _features(
        self,
        borough: str,
        month: pd.Timestamp,
        values: pd.DataFrame,
        saved: dict[str, Any],
    ) -> pd.DataFrame:
        """Собирает признаки одного будущего месяца в том же порядке и масштабе, что при обучении."""
        # Внешние признаки остаются на последнем уровне, обновляем календарь и лаги.
        X = saved["template"].loc[[borough]].copy()
        # Январь был базовым месяцем OHE, отдельного столбца для него нет.
        for number in range(2, 13):
            column = f"month_{number}"
            if column in X:
                X[column] = int(month.month == number)

        deadlines = saved["sdlt_deadlines"]
        after = saved["sdlt_after_months"]
        for column, dates in [
            ("sdlt_deadline", deadlines),
            ("sdlt_after", after),
            ("sdlt_deadline_lag6", deadlines + pd.DateOffset(months=6)),
            ("sdlt_after_lag6", after + pd.DateOffset(months=6)),
        ]:
            if column in X:
                X[column] = int(month in dates)

        # Используем сохранённые скейлеры, чтобы масштаб совпал с обучением.
        for lag in (6, 12):
            raw = values.loc[month - pd.DateOffset(months=lag)]
            scaler = saved[f"lag{lag}_scaler"]
            columns = scaler.feature_names_in_
            scaled = scaler.transform(pd.DataFrame([raw.to_numpy()], columns=columns))[
                0
            ]
            for column, value in zip(columns, scaled):
                if column in X:
                    X[column] = value
            column = f"log_price_lag{lag}"
            if column in X:
                X[column] = np.log(raw["price_median"])
        return X[saved["feature_columns"]]

    def predict(self, borough: str, months: int = 12) -> pd.DataFrame:
        """Прогнозирует продажи и цену для района на months месяцев после конца CSV.

        После шестого месяца в лаги попадают предыдущие прогнозы.
        Возвращает DataFrame с датами в индексе и двумя столбцами прогнозов."""
        if isinstance(months, bool) or not isinstance(months, int) or months < 1:
            raise ValueError("Число месяцев должно быть положительным целым.")
        values = self.history[self.history.borough == borough]
        if values.empty:
            raise ValueError(f"В данных нет района {borough}.")
        values = (
            values.set_index("month")[["sales_count", "price_median"]]
            .sort_index()
            .astype(float)
        )
        if not values.index.is_unique:
            raise ValueError("В истории района повторяются месяцы.")
        expected = pd.date_range(end=values.index.max(), periods=12, freq="MS")
        if (
            not values.index[-12:].equals(expected)
            or values.tail(12).isna().any().any()
        ):
            raise ValueError("Нужны последние 12 месяцев истории без пропусков.")

        rows = []
        future = pd.date_range(
            values.index.max() + pd.offsets.MonthBegin(), periods=months, freq="MS"
        )
        for month in future:
            row: dict[str, float] = {}
            for target, saved in self.models.items():
                X = self._features(borough, month, values, saved)
                value = saved["model"].predict(X)[0]
                value = float(np.exp(value) if saved["log_target"] else value)
                row[target] = max(0, value) if target == "sales_count" else value
            if (
                not np.isfinite([row["sales_count"], row["price_median"]]).all()
                or row["price_median"] <= 0
            ):
                raise ValueError(f"Некорректный прогноз за {month:%Y-%m}.")
            # Обе модели используют одну историю. Добавляем результаты после двух прогнозов.
            values.loc[month] = [row["sales_count"], row["price_median"]]
            rows.append(row)
        return pd.DataFrame(rows, index=pd.DatetimeIndex(future, name="month"))


# содаем сервис при первом вызове, а декоратор lru_cache сохранит результат для следующих вызовов
@lru_cache(maxsize=1)
def get_forecaster() -> Forecaster:
    return Forecaster()
