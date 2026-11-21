import pandas as pd
import numpy as np

df = pd.read_csv("data/daily_features.csv")

df['date'] = pd.to_datetime(df['date'])

rhr_mean = df['rhr_7day_avg'].mean()
rhr_std = df['rhr_7day_avg'].std()

hrv_mean = df['hrv_7day_avg'].mean()
hrv_std = df['hrv_7day_avg'].std()

steps_mean = df['total_steps'].mean()
steps_std = df['total_steps'].std()

print(f"RHR Baseline:   {rhr_mean:.2f} BPM (± {rhr_std:.2f})")
print(f"HRV Baseline:   {hrv_mean:.2f} ms  (± {hrv_std:.2f})")
print(f"Steps Baseline: {steps_mean:.0f} steps (± {steps_std:.0f})")

'---------------------'

df['z_rhr'] = (df['rhr_7day_avg'] - rhr_mean) / rhr_std
df['z_hrv'] = (df['hrv_7day_avg'] - hrv_mean) / hrv_std
df['z_steps'] = (df['total_steps'] - steps_mean) / steps_std

is_flare_warning = (df['z_rhr'] >= 1.5) & (df['z_hrv'] <= -1.5) & (df['z_steps'] <= 0.5)

anomalies = df[is_flare_warning].copy()

print(f"\n[!] Detection Complete.")
print(f"Total days analyzed: {len(df)}")
print(f"Potential flare warnings detected: {len(anomalies)}")

anomalies.to_csv("data/flagged_anomalies.csv", index=False)
print("Anomalies saved to data/flagged_anomalies.csv")