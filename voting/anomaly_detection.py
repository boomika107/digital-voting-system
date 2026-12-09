
import pandas as pd
from sklearn.ensemble import IsolationForest

from .models import Vote


def detect_voting_anomalies(election_id):
    """
    Detect unusually high or low voting activity in five-minute intervals.

    An anomaly is only a signal for administrative review.
    It does not prove fraudulent activity.
    """

    timestamps = list(
        Vote.objects.filter(
            election_id=election_id
        ).values_list("voted_at", flat=True)
    )

    if len(timestamps) < 20:
        return {
            "status": "insufficient_data",
            "message": "At least 20 votes are required for this initial analysis.",
            "total_votes": len(timestamps),
            "anomalies": []
        }

    vote_series = pd.Series(
        1,
        index=pd.DatetimeIndex(timestamps)
    ).sort_index()

    interval_counts = (
        vote_series
        .resample("5min")
        .sum()
        .asfreq("5min", fill_value=0)
    )

    if len(interval_counts) < 10:
        return {
            "status": "insufficient_data",
            "message": "Not enough five-minute intervals for reliable analysis.",
            "total_votes": len(timestamps),
            "anomalies": []
        }

    model = IsolationForest(
        contamination=0.1,
        random_state=42
    )

    predictions = model.fit_predict(
        interval_counts.to_frame(name="vote_count")
    )

    scores = model.decision_function(
        interval_counts.to_frame(name="vote_count")
    )

    anomalies = []

    for timestamp, count, prediction, score in zip(
        interval_counts.index,
        interval_counts.values,
        predictions,
        scores
    ):
        if prediction == -1:
            anomalies.append({
                "window_start": timestamp,
                "vote_count": int(count),
                "anomaly_score": round(float(score), 4),
                "status": "Needs admin review"
            })

    return {
        "status": "completed",
        "total_votes": len(timestamps),
        "checked_windows": len(interval_counts),
        "anomalies": anomalies
    }
