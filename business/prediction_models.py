import os

import joblib
import numpy as np
import pandas as pd
from django.conf import settings
from django.db import connection
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor


MODEL_DIR = os.path.join(settings.BASE_DIR, 'business', 'ml_models')
PURCHASE_MODEL_PATH = os.path.join(MODEL_DIR, 'purchase_intention_model.joblib')
CITY_MODEL_PATH = os.path.join(MODEL_DIR, 'city_purchase_trend_model.joblib')

PURCHASE_FEATURE_COLS = [
    'category_id', 'user_total_orders', 'user_total_spend', 'user_avg_amount',
    'user_category_orders', 'user_category_spend', 'category_orders',
    'category_spend', 'category_avg_price', 'category_avg_views', 'recency_days'
]
CITY_FEATURE_COLS = ['lag_1', 'rolling_7', 'rolling_14', 'day_of_week', 'order_count', 'user_count']


def _ensure_model_dir():
    os.makedirs(MODEL_DIR, exist_ok=True)


def _fetch_category_data():
    with connection.cursor() as cursor:
        cursor.execute("SELECT id, name FROM category ORDER BY id")
        columns = [col[0] for col in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]


def _fetch_purchase_order_data():
    with connection.cursor() as cursor:
        sql = """SELECT o.id as order_id, o.amount, o.user_id, o.create_time,
                    g.id as goods_id, g.price, g.views,
                    c.id as category_id, c.name as category_name
                 FROM orders o
                 JOIN goods g ON FIND_IN_SET(g.id, o.goodids) > 0
                 JOIN category c ON g.category_id = c.id
                 WHERE o.user_id IS NOT NULL AND o.create_time IS NOT NULL"""
        cursor.execute(sql)
        columns = [col[0] for col in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]


def _prepare_purchase_dataframe(order_data):
    df = pd.DataFrame(order_data)
    if df.empty:
        return df

    df['create_time'] = pd.to_datetime(df['create_time'], errors='coerce')
    df = df.dropna(subset=['create_time', 'user_id', 'category_id'])
    if df.empty:
        return df

    for col in ['amount', 'price', 'views']:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

    line_counts = df.groupby('order_id')['goods_id'].transform('count').replace(0, 1)
    df['line_amount'] = df['amount'] / line_counts
    return df


def _build_purchase_score(df, category_data):
    if df.empty:
        return {cat['id']: 50.0 for cat in category_data}

    recent_cutoff = df['create_time'].max() - pd.Timedelta(days=30)
    prev_cutoff = df['create_time'].max() - pd.Timedelta(days=60)
    total = df.groupby('category_id').agg(
        total_orders=('order_id', 'nunique'),
        total_spend=('line_amount', 'sum'),
        users=('user_id', 'nunique'),
        avg_views=('views', 'mean')
    ).reset_index()
    recent = df[df['create_time'] > recent_cutoff].groupby('category_id').agg(
        recent_orders=('order_id', 'nunique')
    ).reset_index()
    previous = df[
        (df['create_time'] > prev_cutoff) &
        (df['create_time'] <= recent_cutoff)
    ].groupby('category_id').agg(previous_orders=('order_id', 'nunique')).reset_index()
    score_df = total.merge(recent, on='category_id', how='left').merge(previous, on='category_id', how='left')
    score_df = score_df.fillna(0)
    score_df['growth'] = (score_df['recent_orders'] + 1) / (score_df['previous_orders'] + 1)

    def normalize(series):
        max_value = series.max()
        if max_value <= 0:
            return series * 0
        return series / max_value

    score_df['score'] = (
        normalize(score_df['recent_orders']) * 40 +
        normalize(score_df['users']) * 20 +
        normalize(score_df['total_spend']) * 20 +
        normalize(score_df['avg_views']) * 10 +
        normalize(score_df['growth']) * 10
    )
    scores = {
        row['category_id']: max(0, min(100, round(float(row['score']), 2)))
        for _, row in score_df.iterrows()
    }
    for cat in category_data:
        scores.setdefault(cat['id'], 30.0)
    return scores


def _build_purchase_training_samples(df, category_data):
    max_date = df['create_time'].max()
    cutoff_date = max_date - pd.Timedelta(days=30)
    history_df = df[df['create_time'] <= cutoff_date].copy()
    future_df = df[df['create_time'] > cutoff_date].copy()

    if (
        history_df.empty or future_df.empty or
        history_df['user_id'].nunique() <= 1 or
        history_df['category_id'].nunique() <= 1
    ):
        return pd.DataFrame(), max_date

    users = history_df['user_id'].dropna().unique()
    categories = [cat['id'] for cat in category_data]
    sample_rows = []
    for user_id in users:
        user_history = history_df[history_df['user_id'] == user_id]
        user_total_orders = user_history['order_id'].nunique()
        user_total_spend = user_history['line_amount'].sum()
        user_avg_amount = user_history['line_amount'].mean() if not user_history.empty else 0
        for category_id in categories:
            category_history = history_df[history_df['category_id'] == category_id]
            user_category_history = user_history[user_history['category_id'] == category_id]
            category_future = future_df[
                (future_df['user_id'] == user_id) &
                (future_df['category_id'] == category_id)
            ]
            recency_days = (
                (cutoff_date - user_category_history['create_time'].max()).days
                if not user_category_history.empty else 999
            )
            sample_rows.append({
                'category_id': category_id,
                'user_total_orders': user_total_orders,
                'user_total_spend': user_total_spend,
                'user_avg_amount': user_avg_amount,
                'user_category_orders': user_category_history['order_id'].nunique(),
                'user_category_spend': user_category_history['line_amount'].sum(),
                'category_orders': category_history['order_id'].nunique(),
                'category_spend': category_history['line_amount'].sum(),
                'category_avg_price': category_history['price'].mean() if not category_history.empty else 0,
                'category_avg_views': category_history['views'].mean() if not category_history.empty else 0,
                'recency_days': recency_days,
                'label': 1 if not category_future.empty else 0
            })
    return pd.DataFrame(sample_rows), max_date


def _build_purchase_current_samples(df, category_data):
    if df.empty:
        return pd.DataFrame()

    max_date = df['create_time'].max()
    users = df['user_id'].dropna().unique()
    categories = [cat['id'] for cat in category_data]
    current_scores = []
    for user_id in users:
        user_history = df[df['user_id'] == user_id]
        user_total_orders = user_history['order_id'].nunique()
        user_total_spend = user_history['line_amount'].sum()
        user_avg_amount = user_history['line_amount'].mean() if not user_history.empty else 0
        for category_id in categories:
            category_history = df[df['category_id'] == category_id]
            user_category_history = user_history[user_history['category_id'] == category_id]
            recency_days = (
                (max_date - user_category_history['create_time'].max()).days
                if not user_category_history.empty else 999
            )
            current_scores.append({
                'category_id': category_id,
                'user_total_orders': user_total_orders,
                'user_total_spend': user_total_spend,
                'user_avg_amount': user_avg_amount,
                'user_category_orders': user_category_history['order_id'].nunique(),
                'user_category_spend': user_category_history['line_amount'].sum(),
                'category_orders': category_history['order_id'].nunique(),
                'category_spend': category_history['line_amount'].sum(),
                'category_avg_price': category_history['price'].mean() if not category_history.empty else 0,
                'category_avg_views': category_history['views'].mean() if not category_history.empty else 0,
                'recency_days': recency_days
            })
    return pd.DataFrame(current_scores)


def train_purchase_intention_model():
    _ensure_model_dir()
    category_data = _fetch_category_data()
    df = _prepare_purchase_dataframe(_fetch_purchase_order_data())
    fallback_scores = _build_purchase_score(df, category_data)
    train_df, max_date = _build_purchase_training_samples(df, category_data) if not df.empty else (pd.DataFrame(), None)

    model = None
    trained = False
    if not train_df.empty and train_df['label'].nunique() > 1:
        X = train_df[PURCHASE_FEATURE_COLS].replace([np.inf, -np.inf], 0).fillna(0)
        y = train_df['label']
        model = RandomForestClassifier(
            n_estimators=120,
            random_state=42,
            max_depth=8,
            min_samples_leaf=2,
            class_weight='balanced'
        )
        model.fit(X, y)
        trained = True

    artifact = {
        'model': model,
        'trained': trained,
        'feature_cols': PURCHASE_FEATURE_COLS,
        'fallback_scores': fallback_scores,
        'trained_at_max_order_time': max_date.isoformat() if max_date is not None else None
    }
    joblib.dump(artifact, PURCHASE_MODEL_PATH)
    return artifact


def predict_purchase_intention():
    category_data = _fetch_category_data()
    df = _prepare_purchase_dataframe(_fetch_purchase_order_data())
    fallback_scores = _build_purchase_score(df, category_data)

    artifact = None
    if os.path.exists(PURCHASE_MODEL_PATH):
        artifact = joblib.load(PURCHASE_MODEL_PATH)

    model = artifact.get('model') if artifact else None
    feature_cols = artifact.get('feature_cols', PURCHASE_FEATURE_COLS) if artifact else PURCHASE_FEATURE_COLS
    category_scores = fallback_scores

    if model is not None and not df.empty:
        current_df = _build_purchase_current_samples(df, category_data)
        if not current_df.empty:
            current_X = current_df[feature_cols].replace([np.inf, -np.inf], 0).fillna(0)
            current_df['score'] = model.predict_proba(current_X)[:, 1] * 100
            grouped = current_df.groupby('category_id')['score'].mean().reset_index()
            category_scores = {
                row['category_id']: max(0, min(100, round(float(row['score']), 2)))
                for _, row in grouped.iterrows()
            }
            for cat in category_data:
                category_scores.setdefault(cat['id'], fallback_scores.get(cat['id'], 30.0))

    return [
        {"name": cat['name'], "value": category_scores.get(cat['id'], 30.0)}
        for cat in category_data
    ]


def _fetch_city_order_data():
    with connection.cursor() as cursor:
        sql = """SELECT o.id as order_id, o.amount, o.user_id, o.create_time, o.city
                 FROM orders o
                 WHERE o.city IS NOT NULL AND o.city != '' AND o.create_time IS NOT NULL"""
        cursor.execute(sql)
        columns = [col[0] for col in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]


def _prepare_city_daily(order_data):
    df = pd.DataFrame(order_data)
    if df.empty:
        return df

    df['create_time'] = pd.to_datetime(df['create_time'], errors='coerce')
    df['amount'] = pd.to_numeric(df['amount'], errors='coerce').fillna(0)
    df = df.dropna(subset=['create_time', 'city'])
    if df.empty:
        return df

    df['date'] = pd.to_datetime(df['create_time'].dt.date)
    return df.groupby(['city', 'date']).agg(
        amount=('amount', 'sum'),
        order_count=('order_id', 'nunique'),
        user_count=('user_id', 'nunique')
    ).reset_index()


def _build_city_training_frame(daily):
    if daily.empty:
        return pd.DataFrame(), None, None

    max_date = daily['date'].max()
    min_date = daily['date'].min()
    all_dates = pd.date_range(min_date, max_date, freq='D')
    train_frames = []
    for city in daily['city'].dropna().unique():
        city_daily = daily[daily['city'] == city].set_index('date').reindex(all_dates)
        city_daily[['amount', 'order_count', 'user_count']] = city_daily[['amount', 'order_count', 'user_count']].fillna(0)
        city_daily['city'] = city
        city_daily['day_of_week'] = city_daily.index.dayofweek
        city_daily['lag_1'] = city_daily['amount'].shift(1)
        city_daily['rolling_7'] = city_daily['amount'].shift(1).rolling(7, min_periods=1).mean()
        city_daily['rolling_14'] = city_daily['amount'].shift(1).rolling(14, min_periods=1).mean()
        city_daily = city_daily.dropna(subset=['lag_1', 'rolling_7', 'rolling_14'])
        train_frames.append(city_daily.reset_index().rename(columns={'index': 'date'}))

    if not train_frames:
        return pd.DataFrame(), min_date, max_date
    return pd.concat(train_frames, ignore_index=True), min_date, max_date


def train_city_purchase_trend_model():
    _ensure_model_dir()
    daily = _prepare_city_daily(_fetch_city_order_data())
    train_df, min_date, max_date = _build_city_training_frame(daily)

    model = None
    trained = False
    if not train_df.empty:
        X = train_df[CITY_FEATURE_COLS].replace([np.inf, -np.inf], 0).fillna(0)
        model = RandomForestRegressor(
            n_estimators=160,
            random_state=42,
            max_depth=10,
            min_samples_leaf=2
        )
        model.fit(X, train_df['amount'])
        trained = True

    artifact = {
        'model': model,
        'trained': trained,
        'feature_cols': CITY_FEATURE_COLS,
        'trained_date_min': min_date.isoformat() if min_date is not None else None,
        'trained_date_max': max_date.isoformat() if max_date is not None else None
    }
    joblib.dump(artifact, CITY_MODEL_PATH)
    return artifact


def _fallback_city_prediction(daily):
    if daily.empty:
        return []

    max_date = daily['date'].max()
    city_rank = daily[daily['date'] >= max_date - pd.Timedelta(days=30)].groupby('city').agg(
        rank_amount=('amount', 'sum'),
        rank_orders=('order_count', 'sum')
    ).reset_index().sort_values(['rank_amount', 'rank_orders'], ascending=False)
    result = []
    for _, city_row in city_rank.iterrows():
        city_daily = daily[daily['city'] == city_row['city']].sort_values('date')
        recent = city_daily['amount'].tail(7)
        positive = city_daily['amount'][city_daily['amount'] > 0]
        base_value = recent.mean() if not recent.empty else 0
        if base_value <= 0 and not positive.empty:
            base_value = positive.mean()
        if pd.isna(base_value) or base_value <= 0:
            base_value = 0
        values = [round(float(base_value), 2) for _ in range(7)]
        result.append({
            'name': city_row['city'],
            'values': values,
            'total': round(float(sum(values)), 2)
        })
    return result


def predict_city_purchase_trend():
    daily = _prepare_city_daily(_fetch_city_order_data())
    if daily.empty:
        return []

    artifact = None
    if os.path.exists(CITY_MODEL_PATH):
        artifact = joblib.load(CITY_MODEL_PATH)

    model = artifact.get('model') if artifact else None
    feature_cols = artifact.get('feature_cols', CITY_FEATURE_COLS) if artifact else CITY_FEATURE_COLS
    if model is None:
        return _fallback_city_prediction(daily)

    max_date = daily['date'].max()
    min_date = daily['date'].min()
    all_dates = pd.date_range(min_date, max_date, freq='D')
    city_rank = daily[daily['date'] >= max_date - pd.Timedelta(days=30)].groupby('city').agg(
        rank_amount=('amount', 'sum'),
        rank_orders=('order_count', 'sum')
    ).reset_index().sort_values(['rank_amount', 'rank_orders'], ascending=False)

    predictions = []
    for _, city_row in city_rank.iterrows():
        city = city_row['city']
        city_daily = daily[daily['city'] == city].set_index('date').reindex(all_dates)
        city_daily[['amount', 'order_count', 'user_count']] = city_daily[['amount', 'order_count', 'user_count']].fillna(0)
        amount_history = [float(v) for v in city_daily['amount'].tolist()]
        order_history = city_daily['order_count']
        user_history = city_daily['user_count']
        positive_amounts = city_daily['amount'][city_daily['amount'] > 0]
        recent_positive_amounts = city_daily['amount'].tail(14)
        recent_positive_amounts = recent_positive_amounts[recent_positive_amounts > 0]
        baseline_value = recent_positive_amounts.mean()
        if pd.isna(baseline_value) or baseline_value <= 0:
            baseline_value = positive_amounts.mean()
        if pd.isna(baseline_value) or baseline_value <= 0:
            baseline_value = 0

        daily_values = []
        for day in range(7):
            forecast_date = max_date + pd.Timedelta(days=day + 1)
            weekday = forecast_date.dayofweek
            same_weekday_orders = order_history[order_history.index.dayofweek == weekday]
            same_weekday_users = user_history[user_history.index.dayofweek == weekday]
            order_count = same_weekday_orders[same_weekday_orders > 0].tail(4).mean()
            user_count = same_weekday_users[same_weekday_users > 0].tail(4).mean()
            if pd.isna(order_count) or order_count <= 0:
                order_count = order_history[order_history > 0].tail(7).mean()
            if pd.isna(user_count) or user_count <= 0:
                user_count = user_history[user_history > 0].tail(7).mean()

            history_series = pd.Series(amount_history)
            rolling_7 = history_series.tail(7).mean() if len(history_series) else 0
            rolling_14 = history_series.tail(14).mean() if len(history_series) else 0
            if baseline_value > 0:
                rolling_7 = max(float(rolling_7), float(baseline_value) * 0.2)
                rolling_14 = max(float(rolling_14), float(baseline_value) * 0.2)
            pred_input = pd.DataFrame([{
                'lag_1': amount_history[-1] if amount_history else 0,
                'rolling_7': rolling_7,
                'rolling_14': rolling_14,
                'day_of_week': weekday,
                'order_count': 0 if pd.isna(order_count) else float(order_count),
                'user_count': 0 if pd.isna(user_count) else float(user_count)
            }], columns=feature_cols)
            model_value = max(0, float(model.predict(pred_input)[0]))
            if baseline_value > 0:
                daily_value = max(model_value * 0.8 + float(baseline_value) * 0.2, float(baseline_value) * 0.05)
            else:
                daily_value = model_value
            daily_values.append(round(float(daily_value), 2))
            amount_history.append(daily_value)

        predictions.append({
            'name': city,
            'values': daily_values,
            'total': round(float(sum(daily_values)), 2)
        })
    return predictions


def train_all_prediction_models():
    return {
        'purchase': train_purchase_intention_model(),
        'city': train_city_purchase_trend_model()
    }
